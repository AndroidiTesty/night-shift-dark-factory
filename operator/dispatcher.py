"""Dispatcher of the Night Shift Dark Factory (exposure track). No LLM: it only sends and waits.

This is a cleaned copy of the script that dispatched our submitted run (room "Exposure 2",
15 Dec 2026). The message template, the wait for `STAGE N FINAL` and the stop rules are the same.
Our copy had local paths and ids filled in, Czech comments, and two operator-side steps between
stages that this copy leaves out: pushing the stage's final commit to a separate CI branch (our
isolated-mode check, never posted to the room) and a free-memory check of our build machine.

    python dispatcher.py send N     send the stage-N dispatch (stage N's spec pasted in full)
    python dispatcher.py watch      loop: wait for the lead's "STAGE N FINAL", then send N+1

Between dispatches it sends nothing. State: dispatcher_state.json, log: dispatcher_log.txt
(both next to the script). Set the constants below before use.
"""
import datetime as dt
import json
import pathlib
import re
import subprocess
import sys
import time

BAND = "band"                                   # Band CLI
ROOM = "<room id>"                              # the room the lead opened
LEAD_ID = "<lead agent id>"                     # the lead seat's agent id (band chat participants)
KICK = pathlib.Path(r"<kickoff package>")       # kickoff copy beside the repository, later specs removed
SPEC_SOURCE = pathlib.Path(r"<kickoff original>") / "challenges" / "exposure" / "spec"
W = r"<workspace>"                              # holds origin.git, one clone per seat and checks\
VENV = r"<python with the harness requirements>"
HERE = pathlib.Path(__file__).resolve().parent
STATE = HERE / "dispatcher_state.json"
LOG = HERE / "dispatcher_log.txt"
DEADLINE = dt.datetime(2026, 12, 16, 17, 0)     # no new stage is sent after this


def log(s):
    line = f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} {s}"
    with open(LOG, "a", encoding="utf-8", newline="\n") as f:
        f.write(line + "\n")
    print(line, flush=True)


def state():
    return json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"sent": {}, "final": {}}


def save(s):
    STATE.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")


def message(n):
    spec = (SPEC_SOURCE / f"stage-{n}.md").read_text(encoding="utf-8")
    stages = " ".join(str(i) for i in range(1, n + 1))
    if n == 1:
        folder = ("1. Stage 1 goes in `stage-1/`. The repository starts empty; the service may use any "
                  "language. The stage folder holds its own `Dockerfile`, `RUN.md` and source; the service binds `PORT`.")
        previous = ""
    else:
        folder = (f"1. Stage {n} goes in `stage-{n}/`. Copy `stage-{n-1}/` to `stage-{n}/` (delete any `.git` inside the copy) "
                  f"and extend the copy. Do not change `stage-1/` ... `stage-{n-1}/`. Each stage folder holds its own "
                  "`Dockerfile`, `RUN.md` and source; the service binds `PORT`.")
        previous = (f" From stage 2 on, also pass `--previous-base-url` with the service started from `stage-{n-1}/`.")
    return f"""@[[{LEAD_ID}]] Stage {n} of 4 of the job (track: exposure). This message is the whole task for this stage; nobody outside this room will answer or add anything until you report this stage final.

Workspace (absolute paths):
- Result repository: `{W}\\origin.git` (bare, branch `main`). Each seat works in its own clone: `{W}\\lead`, `{W}\\builder`, `{W}\\reviewer`, `{W}\\spec_judge`. Push to `origin main`.
- Kickoff package with the harness: `{KICK}`. Python with the harness requirements and Chromium: `{VENV}`; run the harness from the kickoff folder. Submission rules: `{KICK}\\docs\\participant-guide.md`.
- Harness output folders: `{W}\\checks\\<a new folder name for every run>`.
- Machine: Windows 11, no container runtime (no Docker, no WSL).

How the band works on this stage:
{folder}
2. Do not open any file of a later stage (its spec, its `test/stage_K/` folder or `world_K.py` for K > {n}) until the Lead reports this stage final.
3. The coordinator pastes the complete task and spec into every handoff; a pointer to a room message is not enough. Every seat replies by @handle.
4. No container runtime is available on this machine. Check a stage with `python -m harness run --track exposure --base-url http://127.0.0.1:<port> --stages {stages} --implementation-stage {n} --out {W}\\checks\\<new folder>` against the service started from the stage folder as its `RUN.md` says.{previous} Restart checks fail here for that reason: verify persistence yourselves by killing the process hard and starting it again. Run one check at a time. The judges build the `Dockerfile` in a clean container with no outbound network.
5. A green run on the shipped checks is not evidence of a stage: before reporting, re-read the spec and list what the shipped checks never asked.
6. Each seat commits under its own name (its clone is configured so), with no amend, rebase or squash.
7. Before reporting this stage final: check the stage against the Rubric in the participant guide; estimate its Exposure score with the stage's simulator as the guide shows (simulator and test code are evidence, not a source to copy; implement from the spec); measure under the spec's resource limits, with no other seat generating and one check at a time; commit no build artefacts or caches. Then the Lead runs its improve-after-done step on this stage (the Reviewer names the remaining weak point, one improvement, kept only if every check still passes), at most 2 rounds or 30 minutes; the FINAL message reports the commit that results. When this stage is final, the Lead posts one message that starts with `STAGE {n} FINAL`, followed by the commit, the harness summary lines, and what is left open. If the stage cannot be completed, the message starts with `STAGE {n} FINAL BLOCKED` and records the blocker and the evidence.

The complete spec of stage {n} follows.

===== stage-{n}.md =====
{spec}"""


def send(n):
    s = state()
    if str(n) in s["sent"]:
        log(f"stage {n} was already sent {s['sent'][str(n)]}, not sending again")
        return False
    # put stage N's spec back into the kickoff copy (the seats did not have it until now)
    target = KICK / "challenges" / "exposure" / "spec" / f"stage-{n}.md"
    if not target.exists():
        target.write_bytes((SPEC_SOURCE / f"stage-{n}.md").read_bytes())
    text = message(n)
    (HERE / f"dispatch_stage{n}.md").write_text(text, encoding="utf-8", newline="\n")
    r = subprocess.run([BAND, "room", "send", ROOM, text, "--mention", LEAD_ID],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    ok = r.returncode == 0
    log(f"dispatch stage {n}: rc={r.returncode} length={len(text)} out={r.stdout.strip()[:200]} err={r.stderr.strip()[:200]}")
    if ok:
        s["sent"][str(n)] = dt.datetime.now().isoformat(timespec="seconds")
        save(s)
    return ok


def lead_texts():
    r = subprocess.run([BAND, "room", "messages", ROOM, "--type", "text", "--json"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        d = json.loads(r.stdout)
    except json.JSONDecodeError:
        return None
    return [m for m in d.get("messages", []) if m.get("sender_id") == LEAD_ID]


def strip_start(t):
    """The start of a message without mentions (@[[id]], @handle), markdown and spaces."""
    t = t or ""
    while True:
        u = re.sub(r"^(\s+|@\[\[[^\]]*\]\]|@[\w./-]+|[*_#>`])", "", t)
        if u == t:
            return t
        t = u


def watch():
    log("watch start")
    errors = 0
    while True:
        s = state()
        sent = sorted(int(k) for k in s["sent"])
        if not sent:
            log("nothing sent yet, watch ends"); return
        n = sent[-1]
        if str(n) in s["final"]:
            log(f"stage {n} is final and no next stage is sent, watch ends"); return
        texts = lead_texts()
        if texts is None:
            errors += 1
            if errors % 10 == 1:
                log(f"reading the room failed ({errors}x)")
            time.sleep(60); continue
        errors = 0
        hit = next((m for m in texts if re.match(rf"STAGE {n} FINAL", strip_start(m.get("content")))), None)
        if hit:
            content = hit["content"]
            blocked = bool(re.match(rf"STAGE {n} FINAL BLOCKED", strip_start(content)))
            s["final"][str(n)] = {"at": hit["inserted_at"], "blocked": blocked, "text": content[:3000]}
            save(s)
            log(f"STAGE {n} FINAL from the lead ({hit['inserted_at']}), blocked={blocked}")
            (HERE / f"final_stage{n}.md").write_text(content, encoding="utf-8", newline="\n")
            if n >= 4:
                log("all 4 stages final, watch ends"); return
            if blocked:
                log(f"stage {n} BLOCKED: next stage not sent, the operator decides"); return
            if dt.datetime.now() > DEADLINE:
                log(f"past {DEADLINE}: stage {n+1} not sent, the operator decides"); return
            time.sleep(30)
            send(n + 1)
        time.sleep(60)


if __name__ == "__main__":
    if sys.argv[1] == "send":
        sys.exit(0 if send(int(sys.argv[2])) else 1)
    if sys.argv[1] == "watch":
        watch()
