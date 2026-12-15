# Night Shift: Dark Factory — result repository

Track: **exposure**. Team: Night Shift (Band org `team1`). Result: all four stages,
`highest contiguous stage: 4` (organizer's harness in isolated mode on the final commit).

A four-seat factory (lead, builder, spec judge, reviewer; Claude Code, claude-opus-5-5) built
this repository in one Band room, "Exposure 2", on 15 December 2026, between 01:40 and 08:22 CET.
The only human input was four dispatch messages, one per stage. This is our second run in a
fresh room. The first run is not submitted, and `FACTORY.md` says what we changed after it.
How the factory is built, what it cost, how it catches bad work and how to stand it up yourself:
**`FACTORY.md`**.

## Run it

Each stage is a complete service with its own `Dockerfile` and `RUN.md`:

```sh
docker build -t exposure-stage-4 stage-4 && docker run --rm -e PORT=8080 -p 8080:8080 -v exposure-stage-4-data:/data exposure-stage-4
```

Then open `http://127.0.0.1:8080/dashboard`. Without Docker, each `RUN.md` shows how to start the
service with plain Python 3.12 (standard library only).

## What is where

| Path | What it is | Written by |
|---|---|---|
| `stage-1/` … `stage-4/` | one service per stage, each carried forward from the previous one | builder (band) |
| `factory-checks/stage-N/` | conformance probes written from the spec text only | spec judge (band) |
| `mandates/` | one generic mandate per seat; harness and model on the first lines | operator before the run; committed by the seats |
| `PLAN.md`, `DECISIONS.md` | the lead's plan per stage and its recorded decisions | lead (band) |
| `room.json` | the whole room, downloaded unchanged from the Band console (full room transcript) | Band |
| `usage.json` | tokens per model, plus per seat and per stage (`python -m harness usage`, per seat folder) | operator, after the run |
| `FACTORY.md`, this `README.md` | how the factory works, measured time and spend, what we state openly | operator, after the run |
| `.gitignore` | a language-neutral ignore list in the first commit | operator, before the run |
| `operator/dispatcher.py` | the script that sent the four dispatch messages and waited for each `STAGE N FINAL` (cleaned copy, see its header) | operator |
| `operator/exposure_estimates.md` | the band's local Exposure estimates per stage, with sources | operator, after the run |

Tags `stage-1-safe` … `stage-4-safe` mark the commit of each stage that the reviewer accepted.
The history is the seats' own, with no amend, rebase or squash. Human commits are only the first
one (README, `.gitignore`) and the last one (this README, `FACTORY.md`, `room.json`,
`usage.json`, `operator/`). No human wrote anything under `stage-N/`.

## Reused code

Parts of `stage-2/rules.py` (version parsers) and `tops()` in `stage-3/state.py` and
`stage-4/state.py` are derived from the organizer's stage simulators `world_2.py` and
`world_3.py` in the kickoff repository, published under the Apache License 2.0.
`FACTORY.md` gives the measured overlap.
