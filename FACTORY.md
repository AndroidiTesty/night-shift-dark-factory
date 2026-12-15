# FACTORY — Night Shift: Dark Factory

*Written by the team's operator after the run (a human-run step, as the guide asks). The seats'
own working notes are in `PLAN.md`, `DECISIONS.md` and `factory-checks/`. The Lead wrote a
FACTORY.md during the run with detailed measurements per stage; it is in the history at commit
6f69978, and this file replaces it. Section "Corrections to the Lead's FACTORY.md" lists where
we disagree with it.*

A four-seat software factory in one Band room. Outside the room, one message per stage
dispatched the job. Between dispatches nobody outside the band wrote anything into the room.
The band delivered all four stages of `exposure` in one run on 15 December 2026, from 01:40 to
08:22 CET. Our CI ran the organizer's harness in isolated mode on each stage's final commit and
reported `highest contiguous stage: 4`.

**This is our second run in a fresh room.** A first run (room "Exposure", 14–15 Dec) used the
same mandates and also reached stage 4. We are not submitting it. What we changed after it is
under "What we tried that failed". This repository, its room ("Exposure 2") and its seats
(`team1/df2-*`) are new. The seats started with empty memory, and the first run's code was
not in their reach.

## Seats and how they were set up

| Seat (as the room shows it) | Handle | Harness | Model | Effort | Owns |
|---|---|---|---|---|---|
| lead | `team1/df2-lead` | Claude Code (claude-code-cli) | claude-opus-5-5 | not set (harness default) | plan, task order, ports, decisions, safety tag, final report; writes no product code |
| builder | `team1/df2-builder` | Claude Code | claude-opus-5-5 | not set | all code under `stage-N/`: service, `Dockerfile`, `RUN.md`, unit tests |
| spec judge | `team1/df2-spec-judge` | Claude Code | claude-opus-5-5 | not set | conformance probes written from the spec alone (`factory-checks/`), the clauses the shipped checks never ask |
| reviewer | `team1/df2-reviewer` | Claude Code | claude-opus-5-5 | not set | independent ACCEPT or RETURN of an exact pushed hash on a clean clone: harness, hard kill and restart, concurrency, Exposure estimate, rubric |

Mandates: `mandates/<seat>.md`, generic, and fixed before the run. "Effort: not set" means the
Band seat config had `reasoning_effort: null`, so each seat ran at Claude Code's default. The
mandates therefore have no `Effort:` line.

The seat names are lower case because Band refused "Lead" and "Builder" ("name has already been
taken"); those names belong to the seats of our first run. Gate 1 compares names without case or
punctuation, so `mandates/lead.md` … `mandates/spec_judge.md` match.

Each seat was created with the Band CLI (Band 0.6.2, Windows 11), one command per seat:

```powershell
band agent create --name "lead" --handle df2-lead --cwd C:\a158b\band-work\lead `
  --transport claude-code-cli --runtime-auth subscription --runtime-model claude-opus-5-5 `
  --claude-strict-mcp-config --instructions-file mandates\lead.md --json
```

The other three seats used the same command with `builder` / `df2-builder`, `reviewer` /
`df2-reviewer` and `spec judge` / `df2-spec-judge`. Settings that matter: permission mode
`auto`, no sandbox, subscription auth, and a strict MCP config (only Band's own tools). The Lead
opened the room with `band chat new --as team1/df2-lead --with team1/df2-builder --with
team1/df2-reviewer --with team1/df2-spec-judge`. That command timed out while adding the
participants, so we finished it with `band chat add`. We then renamed the room "Exposure 2". The
operator account (Night Shift) is the fifth participant.

The banner "Claude Code integration is not installed" in our Band Desktop screenshots refers to
Band's optional `band-peer` plugin for bringing your own interactive Claude Code sessions into
rooms; we did not install it, and the seats do not use it, because the Band daemon starts each
seat's Claude Code itself through the `claude-code-cli` transport.

Workspace: a fresh bare result repository and one clone per seat, each with `user.name` set to
the seat's name, so every commit can be traced to a seat. The repository started with one human
commit (5248201, "Empty result repository"): a one-line `README.md` and a `.gitignore` that we
wrote. **The `.gitignore` is ours, not the band's.** It lists common build artefacts of several
languages (`__pycache__/`, `*.pyc`, `node_modules/`, `target/`, `bin/`, `obj/`, `*.class`,
`.venv/`, `dist/` and a few more). Its purpose was to keep bytecode out of the history after our
first run committed some. The kickoff package was placed beside the repository **without the
specs of stages 2–4**. Each later spec was put back only when its stage was dispatched.

**Clean start, verified:** there is no global `~/.claude/CLAUDE.md`. The seats' Claude Code
memory folders (`~/.claude/projects/C--a158b-band-work-*/memory`) were created at seat start and
still held 0 files after the run. No seat loaded a skill or started a subagent (0 `Skill` and 0
`Agent` calls in the four session logs).

## The dispatch (the only human input)

A script (`operator/dispatcher.py` in this repository) sent one message per stage. It waited for the Lead's message starting
with `STAGE N FINAL` and only then sent the next stage. It never sent anything else. Every stage
used the same frame, followed by the complete spec of that stage:

```text
@lead Stage N of 4 of the job (track: exposure). This message is the whole task for this stage;
nobody outside this room will answer or add anything until you report this stage final.

Workspace (absolute paths):
- Result repository: <bare repo> (bare, branch main). Each seat works in its own clone: <lead>,
  <builder>, <reviewer>, <spec_judge>. Push to origin main.
- Kickoff package with the harness: <kickoff>. Python with the harness requirements and Chromium:
  <venv python>; run the harness from the kickoff folder. Submission rules: <kickoff>\docs\participant-guide.md.
- Harness output folders: <checks>\<a new folder name for every run>.
- Machine: Windows 11, no container runtime (no Docker, no WSL).

How the band works on this stage:
1. Stage N goes in stage-N/. Copy stage-(N-1)/ to stage-N/ (delete any .git inside the copy) and
   extend the copy. Do not change stage-1/ ... stage-(N-1)/. Each stage folder holds its own
   Dockerfile, RUN.md and source; the service binds PORT.
2. Do not open any file of a later stage (its spec, its test/stage_K/ folder or world_K.py for K > N)
   until the Lead reports this stage final.
3. The coordinator pastes the complete task and spec into every handoff; a pointer to a room
   message is not enough. Every seat replies by @handle.
4. No container runtime is available on this machine. Check a stage with python -m harness run
   --track exposure --base-url http://127.0.0.1:<port> --stages 1 … N --implementation-stage N
   --out <checks>\<new folder> against the service started from the stage folder as its RUN.md says.
   From stage 2 on, also pass --previous-base-url with the service started from stage-(N-1)/.
   Restart checks fail here for that reason: verify persistence yourselves by killing the process
   hard and starting it again. Run one check at a time. The judges build the Dockerfile in a clean
   container with no outbound network.
5. A green run on the shipped checks is not evidence of a stage: before reporting, re-read the
   spec and list what the shipped checks never asked.
6. Each seat commits under its own name (its clone is configured so), with no amend, rebase or squash.
7. Before reporting this stage final: check the stage against the Rubric in the participant guide;
   estimate its Exposure score with the stage's simulator as the guide shows (simulator and test
   code are evidence, not a source to copy; implement from the spec); measure under the spec's
   resource limits, with no other seat generating and one check at a time; commit no build
   artefacts or caches. Then the Lead runs its improve-after-done step on this stage (the Reviewer
   names the remaining weak point, one improvement, kept only if every check still passes), at
   most 2 rounds or 30 minutes; the FINAL message reports the commit that results. When this
   stage is final, the Lead posts one message that starts with STAGE N FINAL, followed by the
   commit, the harness summary lines, and what is left open. If the stage cannot be completed,
   the message starts with STAGE N FINAL BLOCKED and records the blocker and the evidence.

The complete spec of stage N follows.
```

Stage 1 had no "copy" sentence (the repository starts empty, any language). The first half of
item 7 (up to "the FINAL message reports the commit that results") is the only change from our
first run's dispatch. It describes how the band works on every stage and names no weak point
or solution. The four messages as sent were 17,478 / 13,891 / 8,704 / 8,932 characters including
the spec.

## Flow inside the room (from the mandates)

1. The lead writes `PLAN.md` (ordered tasks, one owner each, acceptance, a port per seat), puts
   one task per seat on the Band board and hands off by `@handle` with the full task pasted.
2. The builder implements. In parallel the spec judge writes probes from the spec alone, so the
   review is not anchored on the code or the shipped tests.
3. On each push the spec judge runs its probes and the reviewer runs its own checks on a clean
   clone of that exact hash. Defects go to the builder with input / expected (spec §) / observed /
   commit. The reviewer answers ACCEPT or RETURN.
4. The first commit the reviewer accepts is tagged `stage-N-safe`. The tag moves only to a commit
   that passes every check.
5. Improve-after-done (dispatch item 7): the reviewer names the remaining weak point, the builder
   makes one improvement, and it is kept only if every check passes again.
6. The lead posts `STAGE N FINAL`.

At each stage the lead also posted its plan summary to the operator account (Night Shift). Nobody
answered. Those messages are in the room.

## How the factory catches a bad result (observed in this run)

| Stage | Caught by | What | Fixed in |
|---|---|---|---|
| 1 | reviewer | the planner held a timing constant taken from the simulator | 456ea48 (lead's decision 5: planner uses spec quantities only; estimate 50.3 → 48.8, kept) |
| 1 | builder, of the reviewer's evidence | the reviewer's load script timed TCP connects, not requests | the reviewer re-measured with warm clients before ACCEPT |
| 2 | reviewer, of itself | its own round-2 suggestion (a non-root `USER` in the Dockerfile) was wrong; it withdrew it in the room before it was assigned | — |
| 3 | **reviewer RETURN** (room, 04:18) | correctness ACCEPT, planner RETURN: on one standard quarter the planner lost 22% more than the starting policy (score 0) | 74a22c6; 12-quarter world_3 mean 33.6 → 64.7, none below the starting policy (the lead's figures) |
| 4 | spec judge and **reviewer RETURN** (room, 05:18 and 05:50), independently | the advisory record returned by `POST /advisories` lacked two fields the spec says it always carries | 640d585 (one line); reviewer ACCEPT 06:05 |
| 4 | reviewer | a machine-wide disk-latency episode timed out every service; the reviewer re-ran the accepted hash as a control instead of rejecting the candidate | — |

**Where the reviewer's work is.** Git shows the reviewer with one commit (its mandate), because
its evidence lives outside the repository: reports `checks\reviewer\REPORT-93d7cf7.md`,
`REPORT-S2-67efffb.md`, `REPORT-S3-bad3918.md` and `REPORT-S4-8c36e56.md` on the build machine, plus
its harness output folders. Every ACCEPT and RETURN, with the numbers and the report path, is a
reviewer message in `room.json`. The two RETURNs that changed the work are at 04:18 (stage 3,
planner) and 05:50 (stage 4, publication record), CET. Commits on `main` by seat: lead 23,
builder 19, spec judge 9, reviewer 1, plus one human commit (the empty repository).

## Measured time and spend

| Stage | Dispatch (CET) | `STAGE N FINAL` | Dispatch → final | Final commit | Model cost at list prices |
|---|---|---|---|---|---|
| 1 | 01:40:46 | 02:47:21 | 1 h 07 min | 3c3aa30 | USD 15.57 |
| 2 | 02:48:39 | 03:23:23 | 35 min | ef6d34c | USD 15.32 |
| 3 | 03:24:25 | 04:57:03 | 1 h 33 min | af84ad3 | USD 16.46 |
| 4 | 04:58:25 | 08:22:16 | 3 h 24 min | 9e54247 | USD 31.32 |
| after `STAGE 4 FINAL` | | | | 6f69978 (docs) | USD 3.50 |
| **whole run** | | | **6 h 41 min** | | **USD 82.18** |

All times are CET (UTC+1) on 15 Dec 2026. Stage 4 took longest. After round 1 the reviewer asked
for a quiet machine for about an hour (room, 07:32) so it could measure the improvement with no
other seat generating. That was the rule from dispatch item 7. After `STAGE 4 FINAL` the
lead moved `stage-4-safe` to 6f69978. That commit adds two lines to the lead's FACTORY.md;
`stage-4/` is identical to 9e54247. The spec judge and the reviewer re-checked the tag, and the
last seat message was at 08:30.

Tokens (`usage.json`, all four seats, claude-opus-5-5): input 2,154; cache write 2,974,003;
cache read 254,338,662; output 821,745. At the organizer's price table (`harness/usage.py`,
`PRICES`) that is **USD 82.18**. We ran on a flat Claude subscription, so no per-token charge was
billed. The figure is what the same run would cost at list API prices. Output by seat: builder
290,439; reviewer 227,339; spec judge 190,705; lead 113,262.

Band Desktop shows USD 74.24 next to the room name: that is Band's own estimate (`band usage
rooms`), which prices cache writes at USD 8 per million tokens instead of the harness table's
USD 5 and had read the seats' logs only up to 05:21–07:16 CET, so it lacks the end of the run
(227.8 M tokens against 258.1 M in `usage.json`).

How `usage.json` was made: `python -m harness usage C:\a158b\band-work` counts 0 sessions on
Windows. The tool looks for the workspace path followed by `/`, and the Windows logs hold the
path with escaped backslashes. So we ran the same command once per seat folder
(`C:\a158b\band-work\lead`, `…\builder`, `…\reviewer`, `…\spec_judge`; one session each) and
wrote the sum with the organizer's own functions (`usage._claude`, `usage._add`). The sums match
the four official per-seat runs exactly. `per_seat` and `per_stage` are extra keys. A stage is
counted from its dispatch to the next dispatch, using each model message's own timestamp.

## Estimated Exposure score per stage (local, before judging)

The band estimated each stage with that stage's simulator, against the same build switched to
the starting policy, as the guide shows. These are the figures from the lead's `STAGE N FINAL`
messages; the judges play held quarters we have not seen. The same table, with sources, is
`operator/exposure_estimates.md`.

| Stage | Simulator and quarters | Estimated mean | Notes |
|---|---|---|---|
| 1 | `world_1`, seeds 1, 2, 3, 101, 102 | 48.8 | 50.3 before round 1 removed a constant taken from the simulator |
| 2 | `world_2`, seeds 1, 2, 3, 101, 102 | 58.7 | losses identical after round 1 (dashboard only) |
| 3 | `world_3`, 12 quarters over all three profiles | 64.7 | 33.6 before the reviewer's RETURN; none below the starting policy |
| 4 | `world_4`, 4 profiles × 4 seeds, two passes in fresh processes | 60.3 | none below the starting policy |

## Gate 3: the container

The build machine has no container runtime (no Docker, no WSL). So the band checked services
with `--base-url` and a hard process kill instead of a container restart, and said so in every
final report. Outside the room, our own CI ran the organizer's harness on each stage's final
commit in **isolated mode** (`python -m harness run --repo … --mode isolated`: images built from
the `Dockerfile`s, no outbound network) on GitHub Actions. The CI branch is the seat commit plus
one commit that adds the workflow file. The results were never posted to the room.

| CI run (AndroidiTesty/dark-factory-a158) | Branch | Result |
|---|---|---|
| [49441358945](https://github.com/AndroidiTesty/dark-factory-a158/actions/runs/49441358945) | `ci/run2-stage-1-3c3aa30` | stage 1: 8/8 pass |
| [49446394073](https://github.com/AndroidiTesty/dark-factory-a158/actions/runs/49446394073) | `ci/run2-stage-2-ef6d34c` | stages 1–2: 8/8, 12/12 |
| [49459197450](https://github.com/AndroidiTesty/dark-factory-a158/actions/runs/49459197450) | `ci/run2-stage-3-af84ad3` | stages 1–3: 8/8, 12/12, 6/6 |
| [49487507409](https://github.com/AndroidiTesty/dark-factory-a158/actions/runs/49487507409) | `ci/run2-stage-4-9e54247` | stages 1–4: 8/8, 12/12, 6/6, 6/6; **highest contiguous stage: 4** |

Each run also tried the next stage, which fails as expected before that stage exists. The
results are in each run's "harness isolated" annotation.

## Stated openly

### Reuse of the organizer's simulator code

The guide gives each stage's simulator `world_N.py` as that stage's material ("Like the stage's
spec, it is that stage's material: open it when the stage starts"), and the seats opened each one
only after its stage was dispatched. The kickoff repository, simulators included, is published
under the Apache License 2.0. Parts of our code are derived from it, and we credit it here and in
`README.md`: the version parsers in `stage-2/rules.py` from `world_2.py`, and the graph walk
`tops()` in `stage-3/state.py` and `stage-4/state.py` from `world_3.py`. The builder read
`world_2.py` at 02:49:43, shortly before it wrote `stage-2/rules.py`, and `world_3.py` at
03:24:58 (seat session log). An independent check after the run, token by token without
comments, measured the overlap (identical / identical with identifiers normalised):

- the heron version parser in `rules.py` against `world_2._heron`: 0.92 / 0.93. The same
  unpacking of the match groups, the same line choosing the suffix and the same suffix-order table;
- the crane parser against `world_2._crane`: 0.79 / 0.81;
- `tops()` in `stage-3/state.py` and `stage-4/state.py` against `world_3.tops`: 0.80 / 0.93. The
  algorithm is the same, with different variable names;
- `rules.py` as a whole against the rules of `world_2.py`: 0.44 / 0.42.

The regular expressions follow the spec's grammar, which the spec states exactly; the other
matching choices (how groups are unpacked, the suffix-order table) come from the simulator, not
from the spec. The behaviour itself was fixed by the spec first: the spec judge committed stage-2
probes written from the spec text alone, including the version orders of all three ecosystems
(4c82b73, 02:54:28), before the builder's first stage-2 commit (129a82d, 03:00:22), and the code
passes them. Our dispatch (item 7) had asked the band to treat simulator and test code as evidence and
to implement from the spec; the band reused these parts anyway, so we state it here. The stage
folders are frozen and the code is the band's, so we leave it as the band wrote it.

### Other things a reader should know

- **The builder's mandate file.** In 129a82d the builder committed `mandates/builder.md` with a
  section "Works like this" that is not in the instructions the seat was created with. Otherwise
  the files are the same. The other three mandate files match the seats' instructions.
- **Handoffs partly via the Band board.** Every stage starts with "Task #N for @seat: … Read
  task #N in Work" messages. The full task and spec are pasted in the lead's handoff message
  that follows each set.
- **Known weak points of the result:** the dashboard is unchanged since stage 2, so it does not
  show the stage-3/4 fields (`via`, `as_of`, `known`). (It lists the first 50 exposures, which
  is what the stage-2 spec asks for.) Scores were estimated on local seeds; the judges' quarters are unknown. One reviewer run saw a
  single request over 1 s while the machine was loaded (stage 4, seed 101). Three clean repeats
  stayed under 0.15 s, and the cause was not established.

## Corrections to the Lead's FACTORY.md (commit 6f69978)

- It lists **"a test-copying guard"** as a design choice ("the reviewer flags any constant or
  model taken from the simulator or test code"). In this run the guard caught one thing: the
  stage-1 planner's timing constant (decision 5). It did not flag the reused version parsers in
  `stage-2/rules.py` or `tops()` in `stage-3/state.py` (see "Reuse of the organizer's simulator
  code"). Read it as a reviewer check that worked once, not as a guarantee.
- It says gate 3 is "not verified here". On the build machine that is true. Our CI verified it
  afterwards, outside the room (table above).

## What we tried that failed

**Our first run** (room "Exposure", 14–15 Dec, same mandates, not submitted) reached stage 4 in
4 h 08 min for USD 72.54. We changed four things before this run, all outside the mandates:

- The lead never ran improve-after-done (once declined, then the room went quiet). Item 7 of the
  dispatch now places that step before `STAGE N FINAL`, with a limit of 2 rounds or 30 minutes.
- It committed `.pyc` files → the seed `.gitignore` above and "commit no build artefacts or
  caches" in item 7.
- Its dashboard had no viewport and a fixed grid → "check the stage against the Rubric".
- The screen recorder died when an extra check ran next to the band and the machine ran out of
  memory → the operator ran no checks next to the band this time.

This run took longer (6 h 41 min against 4 h 08 min) and cost more (USD 82.18 against USD
72.54). Most of the extra time went to the improvement rounds and the reviewer's quiet-machine
measurement at stage 4.

**Two practice runs on the toy track** before the event led to mandates v2. The lead had
addressed a human with its plan, so the mandates now say no seat addresses a human. The Band
board failed to save, so a seat that cannot save posts the content in the room once. Two seats
had started services on one port, so the lead now assigns ports. The reviewer had built its
blind set from `PLAN.md`, so it now writes the blind set from the task. The mandates also lacked
`Harness:` / `Model:` lines.

## Stand it up yourself

1. Install Band Desktop and sign in, and have Claude Code installed and logged in.
2. Create a bare result repository with one human commit (README, and optionally a neutral
   `.gitignore`), and one clone per seat with `git config user.name <Seat>`.
3. Create the four seats with the command above, pointing `--instructions-file` at
   `mandates/*.md` and `--cwd` at each seat's clone.
4. Open a room from the lead with the other three seats.
5. Put the kickoff package beside the repository without the specs of later stages.
6. Send the dispatch above with stage 1's spec, addressed to the lead. Send nothing until the lead
   posts `STAGE 1 FINAL`. Then dispatch stage 2 the same way, and so on. `operator/dispatcher.py`
   does exactly this through the Band CLI (`send N` for one stage, `watch` to wait for each
   `STAGE N FINAL` and send the next); set the paths, room and lead id at its top.
7. At the end, download the room in the console (`⋮` → Download → Download full session) as
   `room.json` and run `python -m harness usage` per seat folder.
