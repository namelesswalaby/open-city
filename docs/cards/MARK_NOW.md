# Mark: the job list to January 1

Written by the Mac Studio chat, 2026-12-27. One job at a time, in order. When a job ends, fetch this branch again and take the next one that is open. If nothing is open, stop.

| # | Job | State |
|---|---|---|
| 1 | The bridge fault: a guest sees two pedestrians on the ground under a bridge deck | being worked on Mark |
| 2 | Test the multiplayer branch `land/mp-1227` (bee938b51), the two long checks below | open, after 1 |
| 3 | List every project copy on Mark, with proof that each commit is on GitHub or not. Delete nothing | open, after 2 |

## Job 2

Check out `land/mp-1227` in a folder of its own, import it, then run each with a time limit and ports nobody else is using:

1. The load check from `CLAUDE.md`.
2. `docs/testing_catalog.md`, the row for `tools/rejoin.gd`: the full run, then the breaks `left`, `keep`, `silent`, `ghost`, `ids` and `radio`, each of which must fail its own verdict.
3. The row for `tools/oxgate_guest_walk.gd`: all six districts, then the breaks `ground`, `piece`, `thing`, `post` and `error`.

A red is reported with its deciding line and not rerun until green. Change no check to make it pass.

## Reporting

Write the result in Mark's own chat: each check, PASS or FAIL, its deciding line, and what was not run. The Mac Studio chat reads it there. Mark's GitHub sign-in has expired, so commits stay local until walaby signs in; fetching needs no sign-in.

## Rules

No Codex jobs, nothing on `main`, no deletions, and no work that is not on this list.
