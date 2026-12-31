# The current milestone

**Retired. History only; no rule here applies.** See `CLAUDE.md` and `NOW.md`.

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
   The "before", from his picture of 0.539 (the debug copy, on the PC, 2026-12-09 afternoon): 22 fps, worst 64 ms,
   cpu 17.8 ms, gpu 12.3 ms, on foot by a house plot at x 271 z -629, overcast; the PC's own meter read GPU 43%,
   CPU 14%, so the machine was mostly idle: the frame waits on one thread, or on something neither timer counts.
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

**Frozen 2026-12-10 11:44** (walaby: one builder, one list): this ranked list no longer feeds anything. What is next is `NOW.md`, "Queue for the Mac", kept by Claudia. The lines below stay as the record.

*The manager (`tools/manage.py`, item 402) queues the top line not yet `[queued as N]` for a standing Mac slot idle ten
minutes with nothing queued for it: slot 1 any line, slot 2 only one marked `(parallel)` (it touches only files of its
own). A line marked `(by hand)` (it waits on something, or is not the Mac's to start) is never queued by the script; a
line needs its `(M1.n)`, `(red)` or `(play fix)` tag to be queued.*

Queued now: plan steps 1 and 2 (Mac 2), 380 and 381 (Mac), 347 steps 1 and 2 (PC), 349 and 348 part 1 (PC 2).

[queued as 387] 00. **Red: the police yard's guard is put at the gate but about 10 m under the ground** at the station by the spawn (Vera FAIL 2026-12-09 18:14 on Iteration 542). First on Mac slot 1 when the pause lifts. (red)
[queued as 388] 0. **Play fault, reviewed 2026-12-09 17:04: walkers cannot get up the kerb and twitch at its foot** (walaby, a picture of 0.539 at x 261 z -635 by a house plot, near a crossing: "these npcs cant get over the curb and are twtiching out"). Urgency: not spoiling play now (the player is not stuck), so first on Mac slot 1 when the pause lifts, before the reds. Mac lane (`core/npc.gd`, the walkers' step over a kerb; Iteration 512 mended the wait at a kerb, not the step). Vera writes the failing check first (Ada's idea 6): a walker sent across a road at a crossing reaches the far pavement within N s, its height rising onto the kerb, with no back-and-forth. (M1.7)
[queued as 392] 0a. **Every update throws the kept city away** (reviewed 2026-12-09 19:59, from walaby's 0.546 lag report: 12 min on the PC). The start went back from 2 freezes (0.542) to 75, worst 444 ms; the first drive read 8 squares from the kept file and built 780 live, 685 of them "stale". The kept squares' stamp holds the code of 14 shaping scripts, `core/city.gd` among them ("until setup()'s shaping is out of it too", Iteration 193), and city.gd changed 15 times in two days (Iteration 543 the last), so nearly every update makes every player's kept city stale and the first drive after it is the slow one. Take the shaping out of city.gd so it leaves the stamp. The rest of the report is 0b's: standing at x 218 z -2341 with 0 waiting ran 19 to 27 fps, physics 21 to 128 ms and scripts 20 to 41 ms, people near 34. (M1.2)
[queued as 398] 0b. **Standing still is already slow: physics and scripts, not building** (reviewed 2026-12-09 17:22, from walaby's 0.539 lag report: 18 min on the PC, 892 moments). On foot at x 270 z -629 with **0 squares waiting**, seconds ran at 14 to 24 fps, with physics 20 to 45 ms (about 87 bodies awake) and the game's scripts about 20 ms; one 625 ms physics frame at 17:03:36. In the helicopter, bodies awake rose to 120 to 170 and physics to 40 to 60 ms, with up to 109 squares waiting. 380 (Iteration 539) is in this build, but it was his first session on 0.539, so every kept square was stale (211 of 245 at the start; expected after an update, Iteration 539 says why): the report cannot yet show whether reading works on Windows. Urgency: not above M1; it is line 2. Mac lane, after 381, before 374: why ~87 bodies stay awake with the player standing still, and whether physics runs several steps a frame once a frame is slow (a spiral: slow frame, more steps, slower frame). Read `docs/lessons/` first (plan step 12's rule) and name the row, or "none found". (M1.2)
    After 380 and 381 (walaby's 0.542 report, read 2026-12-09 18:21, 26 min on the PC): reading kept squares works on Windows (1,617 read, 273 of 484 by 17:57); the start went from 45 freezes (worst 170 ms) to 2 (worst 79 ms); 353 moments in 26 min against 892 in 18. Left: standing still is still 24 to 26 fps (physics about 20 ms, scripts about 20 ms), the helicopter at low height over new ground still 10 to 14 fps with up to 83 squares waiting, and one 722 ms frame on foot at x -776 z -327 (18:20:35, cause not shown).
[queued as 399] 0c. **Walkers and cars in the wrong proportion, the same everywhere** (reviewed 2026-12-09 17:25; walaby: "theres also a lot more people walking than there are cars driving which doesnt feel right for a city, maybe in some areas but not everywhere"). Today one number each for the whole map: the Pedestrians rule, 60 near the players (`mods/base/rules/`), and the Traffic rule, 16 cars at 13:00; districts only weigh which kinds of car. Give each district a share of each, in its file (`mods/base/districts/*.json`, data a mod can change): busy roads downtown and in the industry with fewer walkers, more walkers in the squares, the shops and the college, quiet residential streets with few of either. It also answers part of 0b: fewer walkers where nobody should be walking means fewer bodies awake. Urgency: not above M1; a fault against what is there, and speed. Mac lane (people and traffic read the map); the shares in the district files are data. Check (can fail): in a downtown square cars near outnumber walkers near by a set margin, and in a residential square both stay under a ceiling. (M1.2, M1.7)
0d. **Corner radii, the remaining sections** (347 steps 1 and 2; the gate and the start landed in Windows 218, 219 and 221; item 384 closed at the start 2026-12-09 17:34 for the pause). The centre and the rest, a section at a time, on the PC. (by hand) (the PC's look and walaby's eye, while the PC is held) (by hand) (M1.7)
[queued as 389 (step 3)] 1. Plan steps 3 to 6, one at a time on Mac 2, each after the one before lands (they share `tools/manage.py`). (M1.5)
2. The red checks, grouped by cause, on Mac slot 1 after 381: 215 `walkabout_rain`, 216 `standing`,
   218 `station_lanes`, 227 `meets`, 247 `town_day`, 248 `skate`, 249 `playinfo`, 250 `bus`, then the rest the
   sweep lists. (split into the lines below) (by hand) (M1.1)
   Grouped 2026-12-10 08:07 from the sweep of 953e65c (Iteration 553, 2026-12-10 00:40 to 03:32: 366 of 403 passing; 34 FAIL, 3 TIMEOUT): each line below is one item.
[queued as 404] 2a. Sounds: `rain_sound`, `sound_files`, `sound_rates`, `sounds` (205 files, 207 named, 35 faults). (red)
[queued as 405] 2b. Documents and mods: `contributing` (272), `mod_docs` (5), `mod`; and `clearincoming`, which needs PowerShell: retire it on the Mac or mark it the PC's. (red)
[queued as 407] 2c. The town's hours: `hours_keeper`, `hours_people`, `hours_police`. (red) (parallel)
[queued as 409] 2d. People and traffic: `bus` (regressed: the bus touched a pedestrian), `arrive`, `crowd_cap`, `meets`, `metropolice`, `heavy`, `troll`, `churn`. (red)
[queued as 413] 2e. The ground and the junctions: `jshape`, `junctionsolid`, `kerbs`, `landsolid`, `squarejoins`, `slopes`, `lanes`, `station_lanes`, `quarry_station`, `lines` (the map's lane, the Mac's while the PC is held). (red)
2f. Building and cost: `bodies` (252 blocks never built), `ahead` (18 of 114). (red)
[queued as 414] 2k. `boards`: FAIL on "reads" (4 verdicts; the billboards' check, after Windows 217). Its own files. (red) (parallel)
[queued as 415] 2l. `twocopy`: no RESULT line, ends in 2 s, so the two-copy test does not start on the Mac (a script fault, not the game?). `tools/` only. (red) (parallel)
2m. `ways_region`: FAIL "built; trees off the ways" (the open country's ways). After 2e, which may touch the same shaping. (red)
[queued as 408] 2g. Timeouts: `helland`, `playinfo_guest`, `train_apart` (regressed): slow, or stuck? (red) (parallel)
[queued as 410] 2h. Plan step 16, the pace line (`docs/org/plan.md`, section 5): share of the week spent against share of the week gone, and where the week ends at today's rate; a Rounds line at a forecast over the budget's end and when one day spends twice its share. `tools/manage.py`. (parallel) (M1.6)
[queued as 411] 2i. Plan step 15, the daily note: the manager drafts it at a fixed hour at the top of `STATUS.md` (what landed, a count; to play, five at most; the budget's pace; reds; questions with their dates). `tools/manage.py`. (parallel) (M1.4)
[queued as 412] 2j. Plan step 13, no time later than the clock: the push guard checks every time with today's date in the added lines of `NOW.md`, `DEVLOG.md` and `docs/`, not only DEVLOG headings. `tools/heading_time.py`, `tools/hooks/pre-push`. (parallel) (M1.6)
[queued as 406] 3. 370: the lag recorder says "on foot" on a moving train (his lag reports are how speed is judged). (parallel) (M1.2)
4. 374: use the other cores, only if line 2 is still "no" once 380 and 381 have landed. (by hand) (M1.2)
5. 368: the release build against the debug copy. The PC's half landed 15:24; the rest waits on walaby running one
   command on the PC, put to him in the daily note. (by hand) (M1.2)
[queued as 390] 6. The PC verifier's failing `trench` check. (M1.1)
7. Bet: 304 (mod data read strictly, loading measured). (A tenth of the week is kept for bets.) (by hand)
[queued as 391] 8. Postcards (Ada's idea 2): each night the PC takes pictures from the same dozen camera spots, yesterday beside
   today, so walaby sees the game change in a minute. PC lane, one item; first after the pause. (M1.3, his play hour)
[queued as 400] 9. Robot player (Ada's idea 1), at its smallest: extend the walkabout and the speed tour to roam at random and log
   one fault kind (stuck ten seconds). After the reds are down. (M1.1)

## Ways of working walaby agreed (Ada's ideas, 2026-12-09 16:23: "I love all of that")

- **Now, no build:** every fault item has Vera write the failing check before Bea codes (idea 6). Every item Claudia
  writes carries a price guess, compared later with `.test/usage.csv` (idea 5; the script is one small item).
- **At M1's end:** a taking-away stretch, five days at most (walaby: a full week would leave usage unspent): nothing added, dead scripts, retired checks and stale documents removed, the
  sweep green after each removal (idea 7).
- **In M2:** one Circle feature built as a mod, outside `mods/base/`, from the public docs, `core/` untouched; every
  place it needs `core/` is a line on a gap list (idea 3).
- **After the robot player:** the most-heard list, ranking stand-in sounds by how often they play, for walaby's
  recording time (idea 4).

## The next milestone (agreed: the Circle)

**M2: one place worth staying in, the Circle** (walaby agreed Ada's pick, 2026-12-09): its park and fountain, cars
in its bays (286), keepers and tills in its shops (234), who owns what (283), footsteps (233), walkers dressed for
the place and hour. Ada writes its one-page spec when M1 closes; roughed out first, then detailed.
