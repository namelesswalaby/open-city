# The current milestone

*Kept by Claudia (`docs/org/plan.md`, section 6; agreed by walaby 2026-12-09, afternoon). One milestone is current.
The queues hold only its next few items; the rest wait here, ranked. A queue item says which line it serves:
`(serves M1.n)`, `(red)` or `(play fix)`. `tools/milestone.py` (plan step 7, not built yet) will print each finish
line's state.*

## M1: Runs well, nothing red

Started 2026-12-09 16:01 by the clock.

**What it is about.** The floor. walaby is waiting to play a fast build, and about forty checks are red, so nobody
can tell a new break from an old one. Until both are mended, new things land on sand.

**Finished when** (each line answered yes or no by a script or by walaby):

1. The sweep is green: every red mended, retired with a DEVLOG line saying why, or marked flaky and counted.
2. The speed tour passes its ceilings at every one of its moments.
3. walaby has played the speed build (after 380 and 381) and given a verdict.
4. The "to play" list in `NOW.md` is five lines or fewer, none older than a week.
5. Steps 1 to 6 of the plan (`docs/org/plan.md`, section 5) are built and their checks are in the sweep.
6. No exception without an end; no `[ask]` older than a day.
7. The faults walaby saw while playing on 2026-12-09 morning are mended: billboards (349), the junctions' corners
   (347, steps 1 and 2), the far motorway (348, part 1).

**Out for now** (to the idea list, `docs/org/ideas.md`, each answered at the first weekly plan): every new place,
shop, brand, station, landmark and system. From the hold: 252, 283, 286, 288, 233, 234, 326, 327, 329, 351, 299,
301, 308 to 311, 359, 363, 379, the two blocks for slots 3 and 4, the ferry, the night soak, vampires, the study,
the city's story steps, 348 part 2 (the open country's land), and 347 steps 3 to 6 with the Mac's junction record
(Windows 207, Part 4). None is thrown away.

## The ranked list (not yet queued)

Queued now: plan steps 1 and 2 (Mac 2), 380 and 381 (Mac), 347 steps 1 and 2 (PC), 349 and 348 part 1 (PC 2).

1. Plan steps 3 to 6, one at a time on Mac 2, each after the one before lands (they share `tools/manage.py`). (M1.5)
2. The red checks, grouped by cause, on Mac slot 1 after 381: 215 `walkabout_rain`, 216 `standing`,
   218 `station_lanes`, 227 `meets`, 247 `town_day`, 248 `skate`, 249 `playinfo`, 250 `bus`, then the rest the
   sweep lists. (M1.1)
3. 370: the lag recorder says "on foot" on a moving train (his lag reports are how speed is judged). (M1.2)
4. 374: use the other cores, only if line 2 is still "no" once 380 and 381 have landed. (M1.2)
5. 368: the release build against the debug copy. The PC's half landed 15:24; the rest waits on walaby running one
   command on the PC, put to him in the daily note. (M1.2)
6. The PC verifier's failing `trench` check. (M1.1)
7. Bet: 304 (mod data read strictly, loading measured). (A tenth of the week is kept for bets.)

## The next milestone (agreed: the Circle)

**M2: one place worth staying in, the Circle** (walaby agreed Ada's pick, 2026-12-09): its park and fountain, cars
in its bays (286), keepers and tills in its shops (234), who owns what (283), footsteps (233), walkers dressed for
the place and hour. Ada writes its one-page spec when M1 closes; roughed out first, then detailed.
