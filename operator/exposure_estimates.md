# Estimated Exposure score per stage (local, before judging)

The band's own estimates, made with each stage's simulator (`challenges/exposure/test/world_N.py`)
against the same build switched to the starting policy, as the participant guide shows. The
judges play held quarters we have not seen, so these are estimates, not results.

| Stage | Final commit | Simulator and quarters | Estimated mean | Notes | Source |
|---|---|---|---|---|---|
| 1 | 3c3aa30 | `world_1`, seeds 1, 2, 3, 101, 102 | 48.8 | 50.3 before improve-after-done round 1 removed a planner constant taken from the simulator (DECISIONS.md #5); every audit OK | `STAGE 1 FINAL`, room 02:47 CET |
| 2 | ef6d34c | `world_2`, seeds 1, 2, 3, 101, 102 | 58.7 | round 1 changed only the dashboard, losses identical; every audit OK | `STAGE 2 FINAL`, room 03:23 CET |
| 3 | af84ad3 | `world_3`, 12 quarters over all three profiles | 64.7 | 33.6 before the reviewer's RETURN of the planner (one quarter scored 0); none below the starting policy; every audit OK | `STAGE 3 FINAL`, room 04:57 CET |
| 4 | 9e54247 | `world_4`, 4 profiles × 4 seeds, two passes in fresh processes | 60.3 | none below the starting policy; every audit OK | `STAGE 4 FINAL`, room 08:22 CET |

All times 15 Dec 2026. The messages are in `room.json`.
