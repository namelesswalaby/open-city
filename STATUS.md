Written 2026-12-08 22:29 by `tools/manage.py` from `origin/main` (153c4ec), the watch logs and the cost logs. Generated: never edit or merge it; the Mac is its only writer.

**On your phone:** https://namelesswalaby.github.io/open-city/status.html (the same report, reloading itself every minute)

# Status

## For you

### Can you play on the PC now?

- **Maybe**: PC runs Bea on item 336, whose own checks may open the game in a window for a minute or two (you can play; if a window opens, it is a test: leave it, it closes itself, and nothing new starts while your game is open)

### Waiting on your eye (`NOW.md`, "For walaby to try")

- Nothing waits on you.

### Questions for you (the DEVLOG's "Questions for walaby", newest first; the default is taken if you say nothing)

- **A guest can no longer remove or weld what another player spawned while that player is in ...**. Default: keep it so.

## Who is doing what

- **Mac** · Bea · On the train: a cinematic camera, and the station announcements spoken in Claudia's voice (walaby, ... · since 22:11
- **Mac 2** · Bea · `lagrec` L9 fails on a single hitch: its test, not the fix (Vera, 2026-12-08 22:10, on Iteration ... · since 22:18
- **Mac 3** · idle, nothing queued for it
- **Mac 4** · idle, nothing queued for it
- **Mac 5** · idle, nothing queued for it
- **Mac 6** · idle, nothing queued for it
- ****PC (Claude, Bea), since 2026-12-08 22:05**: item 336, the house mended (art/lib/house_plan.py, tools/make_house.py, the house block, the spawn). 336. [bea] **The house, mended where walaby walked it** (walaby, 2026-12-08 22:00, after walking through Windows 181's house: "the garage door isnt tall enough or wide enough, the front door doesnt work, the foyer is very narrow, there is furniture blocking the doors, theres no space for the staircase to land its pretty much right up on the front door, characters legs clip thru the staricase while walking up it, when prompted to lie down character just stands there and the day is reset."). In `art/lib/house_plan.py` (then `python art/build.py house` and `tools/make_house.py`, never the scene by hand): (1) **the garage door** taller and wider: an opening for two cars, about 5 m wide and 2.4 m clear (or two 2.6 m doors), and the drum above it; check a van and the pickup go in and out with the door up; (2) **the front door works**: find why it does not open (the door marker, its lock, its swing hitting the hood or the stairs) and make it open for the owner and lock as homes do; (3) **the hall wider**, some 2.4 to 3 m, a real entrance; (4) **no furniture in a doorway's swing or path**: a check over the plan that every doorway has 1 m clear on both sides and every room is reachable from the front door by a walking body (a path search over the plan's floor); (5) **the stairs land with room**: turn them (a quarter-turn or a straight flight starting deep in the hall, away from the door), with a landing of at least 1.2 m clear at the bottom and the top; (6) the stairs **as steps that the walk can climb** (risers of about 18 cm and treads of 28, or a smooth slope under drawn steps if the body needs one: ask the Mac what the character wants under "Back to Claudia"). Then the cottages' plans checked the same way. Pictures of the hall, the stairs, the garage with a car in it, judged here. **And Vera's FAIL on Windows 181** (2026-12-08 22:03, 2 runs of 2): `homelife` fails at the new house because the map's spawn now sits on the host's path to the front door, so the guest's body blocks the walk; put the spawn in the garden clear of the path (and of the drive), and `homelife` must pass again (it passed with the cottage at Windows 178).** · Bea · PC (Claude, Bea), since 2026-12-08 22:05 · since 22:05 (its watcher is not running here)
- **PC** · Bea · The house, mended where walaby walked it · since 22:04
- **PC 2** · idle: nothing queued since 09:03 **(no heartbeat for 227 minutes: its watcher may be down)**

## Idle now (item 153: the pool is fed from `tools/pool_seed.md` when a slot sits idle over 10 min; 0 lines left in it)

- **Mac**: busy · in hand: On the train: a cinematic camera, and the station ...
- **Mac 2**: busy · in hand: `lagrec` L9 fails on a single hitch: its test, not the fix ...
- **Mac 3**: **idle 708 min** · idle since 10:40 (its last session ended)
- **Mac 4**: **idle 738 min** · idle since 10:10 (its last session ended)
- **Mac 5**: **idle 744 min** · idle since 10:04 (its last session ended)
- **Mac 6**: **idle 834 min** · idle since 08:34 (its last session ended)
- **PC**: busy · running (heartbeat 22:26)
- **PC 2**: can't tell · its heartbeat is 227 min old

**Next for the Mac:** [bea] (alongside) `lagrec` L9 fails on a single hitch: its test, not the fix (Ve · [bea] On the train: a cinematic camera, and the station announcements spoken in  · [bea] The people, deeper, built: Iteration 455's design, with mood and bad days  · [bea] Health by body part: pain, shock and being downed, not just a number to ze

**Next for the PC:** [bea high] The city's story, step 5: the ring remade in `region.json` (Ada's des · [bea] Billboards and ad spaces, one moddable system, and the Discord on some of  · [bea] The Megacorp Robot Manufacturing Center (MRMC): the site on the map (walab · [bea] The prison, out west by the robot works (walaby, 2026-12-08, of consequenc

**The pool** (work any idle slot may take, `tools/pool.py`): 0 lines (the Mac's 0, the PC's 0): empty, so an idle slot waits for Claudia. Today 1 pool session took up 38 min a slot would have sat idle (the Mac 38, the PC 0).

**NOW.md's size:** 291 KB at the last look (2026-12-08 20:01); over 250 KB the inbox lines older than 8 hours go to `docs/archive/` (`tools/trim_inbox.py`), looked at every 6 hours: that look moved 103 lines, leaving 201 KB.

**The sweep:** at Windows 175 (40600cb), 282 of 317 passing, 143 min; **went red: `crowd_fight`, `skylook`, `slopes`, `streets`**; also red: `ahead`, `arrive`, `blaze`, `boards`, `bodies`, `clearincoming`, `contributing`, `crowd_cap`, `heavy`, `helland`, `hours_drunk`, `hours_keeper`, `hours_people`, `hours_police`, `kerbs`, `landsolid`, `lanes`, `lines`, `meets`, `mod`, `mod_docs`, `playinfo_guest`, `rain_sound`, `roadlife`, `sound_files`, `sounds`, `station_lanes`, `town_day`, `troll`, `trylist`, `twocopy`; flaky (failed once, passed again): `boatdam`, `bus`, `takecar`; now sweeping 5861e09.

**Where it runs:** the Mac mini (lent for business hours today); the mini has 11 GB free (the sweep stops below 8).

## Needs walaby

- A verifier's report: 2026-12-07 00:42 · Vera, verifier (opus, medium), on the Mac · **A TEST FAILED** VERDICT: FAIL: the two-copy test (`tools/test.ps1`) now fails at "bot drove the parked car": the new 20 m car reach r
- A verifier's report: 2026-12-07 08:29 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: not verified. A copy of the game with a window was open the whole session, so I ran no test. Nothing br
- A verifier's report: 2026-12-08 08:36 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: trench check fails on its own verdict count (Windows 161 added a fifth verdict, `parapet`, but left `VE
- A verifier's report: 2026-12-08 22:03 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: homelife fails at the new house (2 runs of 2). The guest's body blocks the host's walk to the front doo
- A verifier's report: 2026-12-08 22:10 · Vera, verifier (opus, medium), on the Mac · **A TEST FAILED** VERDICT: FAIL: lagrec's new check L9 failed in all 3 plain runs (`LAGREC: FAIL (1)` each time). Its "steady" test wan
- The watcher mac stopped (08:34): cannot fast-forward; a human decides (CLAUDE.md, Two machines)

## Needs Claudia

- **OVERDUE** waits on Claudia since 2026-12-07 08:15 (38 h): PC 2 (Bea) · pool P38 done as Windows 112: Stanehollow at dusk in rain, pictured; not one window in the town was lit and the cross's four lamps had been taken ...
- **OVERDUE** waits on Claudia since 2026-12-07 08:58 (37 h): PC 2 (Bea) · pool P40 done as Windows 115: the old quarry pictured from the rim and the floor at 6.0, 12.0 and 18.0 (8 in `docs/pictures/windows115/`). Two ...
- **OVERDUE** waits on Claudia since 2026-12-07 14:15 (32 h): Mo, the manager (`tools/manage.py`) · [ask] the pool's seed (`tools/pool_seed.md`) has no line left for the PC, and PC 2 has been idle 22 min with 0 pool ...
- **OVERDUE** waits on Claudia since 2026-12-07 16:52 (29 h): Claude (PC, Bea) · item 200 done as Windows 138. The 13:12/13:18 splashes were the PC's overlapping picture sessions, PC 2's P76 (far view, windowed `--shots`, ...
- **OVERDUE** waits on Claudia since 2026-12-07 16:52 (29 h): Claude (PC, Bea) · [ask] `tools/check.py` (Mac lane) runs `python3`, which on this PC is the Microsoft Store stand-in, so every `cmd` check (`windowguard`, ...
- **OVERDUE** waits on Claudia since 2026-12-07 19:20 (27 h): PC 2 (Bea) · pool P94 done as Windows 144: every edge two named squares share measured (1,738 edges, `tools/square_joins.gd`, `--squarejoins`, in the sweep; ...
- **OVERDUE** waits on Claudia since 2026-12-07 20:16 (26 h): Mo, the manager (`tools/manage.py`) · [ask] the pool's seed (`tools/pool_seed.md`) has no line left for the PC, and PC 2 has been idle 12 min with 0 pool ...
- **OVERDUE** waits on Claudia since 2026-12-07 21:36 (25 h): Claude (PC) · [ask] Windows 148 pushed a new mod, `mods/smoove_off/` (Smoove Off Radio, 96.9): five MP3s a friend of walaby gave the game (walaby: "my friend ...
- **OVERDUE** waits on Claudia since 2026-12-08 07:00 (15 h): Claude (PC, Dot) · [ask 2] Not run: this session may not read the game's user folder (where logs/lag_*.csv lives), so I have no cluster numbers. Please queue ...
- **OVERDUE** waits on Claudia since 2026-12-08 08:30 (14 h): Bea (PC) · [ask] item 15 read: 16 photos (no notes beside them) and the lag summary (3301 rows, 2026-12-08 02:54 to 07:27). Photos, the PC's look: (a) both bus ...
- **OVERDUE** waits on Claudia since 2026-12-08 08:51 (13 h): the PC (Claude) watcher · [ask] STOP: the watcher has stopped and will do nothing until it is started again: cannot fast-forward; a human decides (CLAUDE.md, ...
- waits on Claudia since 2026-12-08 21:40 (39 min): Claude (PC) · Bea · item 335 done for the look (Windows 182): the sun's hard highlight and the sky's disc now go with the cloud (none overcast, in rain or ...
- Queue warning: Queue for the Mac (Claudia), in order: nothing a builder may take for slot(s) 3, 4, 5, 6
- Queue warning: high effort with no reason given: 0 line(s)

## Needs attention

- The sweep: `crowd_fight` went red at Windows 175 (40600cb), failing twice; it last passed at 8cbe993, so the cause is in 8cbe993..40600cb. 0 lines match ^CROWD: PASS, 1 wanted; CROWD: FAIL (1)
- The sweep: `skylook` went red at Windows 175 (40600cb), failing twice; it last passed at 8cbe993, so the cause is in 8cbe993..40600cb. 0 lines match ^SKYLOOK: PASS, 1 wanted; SKYLOOK: FAIL (1)
- The sweep: `slopes` went red at Windows 175 (40600cb), failing twice; it last passed at 8cbe993, so the cause is in 8cbe993..40600cb. 0 lines match ^SLOPES: PASS, 1 wanted; SLOPES: FAIL (2)
- The sweep: `streets` went red at Windows 175 (40600cb), failing twice; it last passed at 8cbe993, so the cause is in 8cbe993..40600cb. 0 lines match ^STREETS: PASS, 1 wanted; STREETS: FAIL (1)

## In hand

- Mac · item 323: On the train: a cinematic camera, and the station announceme · since 22:11
- Mac 2 · item 338: `lagrec` L9 fails on a single hitch: its test, not the fix ( · since 22:18
- **PC (Claude, Bea), since 2026-12-08 22:05**: item 336, the house mended (art/lib/house_plan.py, tools/make_house.py, the house block, the spawn). 336. [bea] **The house, mended where walaby walked it** (walaby, 2026-12-08 22:00, after walking through Windows 181's house: "the garage door isnt tall enough or wide enough, the front door doesnt work, the foyer is very narrow, there is furniture blocking the doors, theres no space for the staircase to land its pretty much right up on the front door, characters legs clip thru the staricase while walking up it, when prompted to lie down character just stands there and the day is reset."). In `art/lib/house_plan.py` (then `python art/build.py house` and `tools/make_house.py`, never the scene by hand): (1) **the garage door** taller and wider: an opening for two cars, about 5 m wide and 2.4 m clear (or two 2.6 m doors), and the drum above it; check a van and the pickup go in and out with the door up; (2) **the front door works**: find why it does not open (the door marker, its lock, its swing hitting the hood or the stairs) and make it open for the owner and lock as homes do; (3) **the hall wider**, some 2.4 to 3 m, a real entrance; (4) **no furniture in a doorway's swing or path**: a check over the plan that every doorway has 1 m clear on both sides and every room is reachable from the front door by a walking body (a path search over the plan's floor); (5) **the stairs land with room**: turn them (a quarter-turn or a straight flight starting deep in the hall, away from the door), with a landing of at least 1.2 m clear at the bottom and the top; (6) the stairs **as steps that the walk can climb** (risers of about 18 cm and treads of 28, or a smooth slope under drawn steps if the body needs one: ask the Mac what the character wants under "Back to Claudia"). Then the cottages' plans checked the same way. Pictures of the hall, the stairs, the garage with a car in it, judged here. **And Vera's FAIL on Windows 181** (2026-12-08 22:03, 2 runs of 2): `homelife` fails at the new house because the map's spawn now sits on the host's path to the front door, so the guest's body blocks the walk; put the spawn in the garden clear of the path (and of the drive), and `homelife` must pass again (it passed with the cottage at Windows 178). · - **PC (Claude, Bea), since 2026-12-08 22:05**: item 336, the house me · since 22:05

## Landed (the last 24 hours, newest first; Vera's verdict where she has checked it)

- 22:17 · Iteration 501 (2026-12-08 22:16): a slot's watcher no longer dies on a `.import` file its  · the Mac (builder, the sweep covers it)
- 21:55 · Iteration 500 (2026-12-08 21:54): feet on the stairs, and lying down in the bed before the · the Mac (builder) · Vera: PASS
- 21:38 · Windows 182 (2026-12-08 21:39): no sun in the puddles under cloud, and why the readout sai · the PC (builder) · Vera: PASS
- 21:29 · Iteration 499 (2026-12-08 21:29): the city is Port Accord, "the AC", and its courts are ru · the Mac (builder) · Vera: PASS
- 21:19 · Iteration 498 (2026-12-08 21:19): the lag recorder dropped walaby's evening because the mo · the Mac (builder) · **Vera: FAIL**
- 21:17 · Iteration 497 (2026-12-08 21:16): `crowd_fight` went red because the test looked late, not · the Mac (builder, the sweep covers it)
- 21:16 · Windows 181 (2026-12-08 21:14): the home by the start is a six-bedroom family house with a · the PC (builder) · **Vera: FAIL**
- 21:00 · Iteration 496 (2026-12-08 20:59): the watcher never idles under a claim that is really fin · the Mac (builder, the sweep covers it)
- 20:38 · Iteration 495 (2026-12-08 20:37): `slopes` was red twice over: the bus drove through its b · the Mac (builder) · Vera: PASS
- 20:31 · Windows 180 (2026-12-08 20:30): `streets` was red because the lore's year was still 1986 a · the PC (builder) · Vera: PASS
- 20:22 · Iteration 494 (2026-12-08 20:20): Iteration 491 checked; its quick check had no reason for · the Mac (builder, the sweep covers it)
- 20:21 · Iteration 493 (2026-12-08 20:20): the manager says what waits on Claudia, and drops the as · the Mac (builder, the sweep covers it)
- 20:12 · Iteration 492 (2026-12-08 20:08): no officer follows you down the train car once you are n · the Mac (builder) · Vera: PASS
- 19:51 · Iteration 491 (2026-12-08 19:51): pop-in from the helicopter measured by kind; squares at  · the Mac (builder)
- 19:44 · Windows 179 (2026-12-08 19:44): models with no holes: a check over every model, and the fi · the PC (builder) · Vera: PASS
- 19:22 · Windows 178 (2026-12-08 19:22): the home by the start is a house now, and the game starts  · the PC (builder) · Vera: PASS
- 19:17 · Iteration 490 (2026-12-08 19:17): the rules menu's help box keeps one size (item 312) · the Mac (builder) · Vera: PASS
- 18:49 · Windows 177 (2026-12-08 18:48): the night fog settles between its two checks (item 307) · the PC (builder) · Vera: PASS
- 18:31 · Windows 176 (2026-12-08 18:30): the look against the remasters' mistakes, part four: heat  · the PC (builder) · Vera: PASS
- 18:15 · Iteration 489 (2026-12-08 18:14): a stale "An officer has hold of you" no longer stays up  · the Mac (builder) · Vera: PASS
- 17:29 · Windows 175 (2026-12-08 17:28): a rainbow after the rain, and the wires put back from a ba · the PC (builder) · Vera: PASS
- 17:20 · Windows 174 (2026-12-08 17:20): the look against the remasters' mistakes, part two: rain o · the PC (builder) · Vera: PASS
- 16:30 · Iteration 488 (2026-12-08 16:29): traffic comes and goes only out of sight, the far car sw · the Mac (builder)
- 16:27 · Windows 173 (2026-12-08 16:26): the look against the remasters' mistakes, part one: the su · the PC (builder) · **Vera: FAIL**
- 15:46 · Windows 172 (2026-12-08 15:46): the Circle's fountain jets are CPU particles, so they make · the PC (builder) · Vera: PASS
- 15:34 · Iteration 487 (2026-12-08 15:34): a block that streams in while buildings are hidden now c · the Mac (builder) · Vera: PASS
- 15:21 · Windows 171 (2026-12-08 15:20): Megacorp's pharmaceutical works north of the city, Wendwat · the PC (builder) · Vera: PASS
- 15:10 · Iteration 486 (2026-12-08 15:10): `bridges` was red because the metro cut's new parapet st · the Mac (builder) · Vera: PASS
- 14:41 · Iteration 485 (2026-12-08 14:31): a testers' debug menu, part one: five overlays that show · the Mac (builder) · **Vera: FAIL**
- 14:35 · Windows 170 (2026-12-08 14:34): the Circle made downtown's park: a fountain, paths and ben · the PC (builder) · Vera: PASS
- 14:25 · Iteration 484 (2026-12-08 14:25): `churn` was red on its memory check, which was weighing  · the Mac (builder, the sweep covers it)
- 13:55 · Iteration 483 (2026-12-08 13:55): `folk` was red: Megacorp's jobs wait for their blocks, a · the Mac (builder, the sweep covers it)
- 13:37 · Windows 169 (2026-12-08 13:36): Megacorp's shops look like one company, the families' like · the PC (builder) · Vera: PASS
- 13:19 · Iteration 482 (2026-12-08 13:19): `longdrive` was red from the motorway's swept guard rail · the Mac (builder) · Vera: PASS
- 12:57 · Windows 168 (2026-12-08 12:47): the arterial road from walaby's photo: mast-arm signals, u · the PC (builder) · Vera: PASS
- 12:56 · Iteration 481 (2026-12-08 12:56): Claude Radio's third story, "Counted twice", written but · the Mac (builder, the sweep covers it)
- 12:52 · Iteration 480 (2026-12-08 12:50): the helicopter's pop was its turbine loop clicking at ev · the Mac (builder) · Vera: PASS
- 12:50 · Iteration 479 (2026-12-08 12:49): the cut's new parapet no longer stands across Stanehollo · the Mac (builder) · Vera: PASS
- 12:26 · Iteration 478 (2026-12-08 12:25): the pickup check counts what its data names, not 17 (ite · the Mac (builder) · Vera: PASS
- 12:12 · Iteration 477 (2026-12-08 12:11): no bell under your feet downtown: an avenue's footway st · the Mac (builder) · Vera: PASS
- 12:06 · Windows 167 (2026-12-08 12:05): the pickup's cab, inside: a full-size truck's dash, cluste · the PC (builder) · **Vera: FAIL**
- 11:35 · Windows 166 (2026-12-08 11:24): the old city in its quarry stone: the Circle's fronts, Sta · the PC (builder) · Vera: PASS
- 10:44 · Iteration 476 (2026-12-08 10:44): Oxgate's people: graziers and dealers, named, dressed an · the Mac (builder) · Vera: PASS
- 10:40 · Iteration 475 (2026-12-08 10:39): Oxgate's draw calls on the Mac: merging a block's houses · the Mac (builder) · Vera: PASS
- 10:33 · Windows 165 (2026-12-08 10:34): Megacorp's beginning: the Merrocks, two brothers and a qua · the PC (builder) · Vera: PASS
- 10:30 · Iteration 474 (2026-12-08 10:29): a van can wear Megacorp's livery, and some of traffic's  · the Mac (builder) · Vera: PASS
- 10:23 · Windows 164 (2026-12-08 10:22): Oxgate built out, the first town in its settlers' style: a · the PC (builder) · Vera: PASS
- 10:10 · Iteration 473 (2026-12-08 10:10): the steady low frame rate at the Green was three walkers · the Mac (builder) · Vera: PASS
- 10:03 · Iteration 472 (2026-12-08 10:03): a guest quitting after its host left writes a lag row wi · the Mac (builder) · Vera: PASS
- 09:44 · Iteration 471 (2026-12-08 09:44): "Copy lag report" leads with where play was slow longest · the Mac (builder) · Vera: PASS
- 09:39 · Iteration 470 (2026-12-08 09:39): Megacorp in data: the brand's loader, and Mega Mart and  · the Mac (builder) · Vera: PASS
- 09:32 · Iteration 469 (2026-12-08 09:32): many checks red in one sweep are one item, grouped by wh · the Mac (builder, the sweep covers it)
- 09:30 · Windows 163 (2026-12-08 09:31): Megacorp: its mark, a Mega Mart by the motorway, and its t · the PC (builder) · Vera: PASS
- 09:24 · Iteration 468 (2026-12-08 09:24): traffic no longer drives the town street that has the me · the Mac (builder) · Vera: PASS
- 09:15 · Iteration 467 (2026-12-08 09:15): the tracker says where the sweep runs, and how full the  · the Mac (builder, the sweep covers it)
- 09:05 · Windows 162 (2026-12-08 09:04): the PC's watcher clears Godot's own incoming files before  · the PC (builder, the sweep covers it)
- 08:42 · Iteration 466 (2026-12-08 08:41): In the helicopter the rotor and turbine sit over the rad · the Mac (builder) · Vera: PASS
- 08:39 · Iteration 465 (2026-12-08 08:38): the half-second frames on the bus were the walkers and t · the Mac (builder) · Vera: PASS
- 08:37 · Iteration 464 (2026-12-08 08:37): a watcher is no longer stopped by Godot's own files that · the Mac (builder, the sweep covers it)
- 08:34 · Iteration 463 (2026-12-08 08:34): people by the bus's door were flung by someone getting o · the Mac (builder) · Vera: PASS
- 08:33 · Iteration 462: guests that printed no verdict now have one the sweep can hold them to (ite · the Mac (builder, the sweep covers it)
- 08:22 · Windows 161 (2026-12-08 08:20): walaby's photos mended in the look: the bus, the rotor, th · the PC (builder) · **Vera: FAIL**
- 08:21 · Iteration 461 (2026-12-08 08:20): From the helicopter, the motorway's far cars no longer b · the Mac (builder) · Vera: PASS
- 08:18 · Iteration 460 (2026-12-08 08:13): `world` and 33 more guest checks went red because of the · the Mac (builder) · Vera: PASS
- 07:58 · Windows 160 (2026-12-08 07:58): the third recordings are our own game, and answer no study · the PC (builder, nothing to test)
- 07:56 · Iteration 459 (2026-12-08 07:54): a note beside each photo: where, when, and how the game  · the Mac (builder) · Vera: PASS
- 07:55 · Windows 159 (2026-12-08 07:54): the watcher brings in walaby's photos and lag files by its · the PC (builder, the sweep covers it)
- 05:12 · Windows 158 (2026-12-08 05:10): the city's story, step 5, first half: the ring of 1968 bui · the PC (builder) · Vera: PASS
- 04:32 · Iteration 458 (2026-12-08 04:31): an economy: where money comes from and where it goes (a  · the Mac (builder, the sweep covers it)
- 04:28 · Windows 157 (2026-12-08 04:28): building codes by era, and the older buildings they let st · the PC (builder, nothing to test)
- 04:19 · Iteration 457 (2026-12-08 04:18): `weathers_people` catches the walker taken off in view o · the Mac (builder, the sweep covers it)
- 04:03 · Iteration 456 (2026-12-08 04:02): the police and guns: a shot they hear gives a star, they · the Mac (builder) · Vera: PASS
- 03:44 · Windows 156 (2026-12-08 03:43): the city's history street by street: 47 neighbourhoods, wh · the PC (builder) · Vera: PASS
- 03:41 · Iteration 455 (2026-12-08 03:40): the people, deeper: what a person answers and does, agai · the Mac (builder, the sweep covers it)
- 02:56 · Windows 155 (2026-12-08 02:55): Yards becomes a port: the Wend ferry's three landings, and · the PC (builder) · Vera: PASS
- 02:47 · Iteration 454 (2026-12-08 02:46): `--folk` passes again, can no longer hang, and the sweep · the Mac (builder, the sweep covers it)
- 02:34 · Iteration 453 (2026-12-08 02:34): a lag recorder that is always on, and "Copy lag report"  · the Mac (builder) · Vera: PASS
- 02:28 · Iteration 452 (2026-12-08 02:28): the bus cut left turns into cars at their line, and ride · the Mac (builder) · Vera: PASS
- 02:19 · Windows 154 (2026-12-08 02:18): the far city lights up at night, seen from the air (item 2 · the PC (builder) · Vera: PASS
- 02:01 · Windows 153 (2026-12-08 02:00): the kerb sign reads as no parking, not no entry (item 237) · the PC (builder) · Vera: PASS
- 01:47 · Iteration 451 (2026-12-08 01:47): `tools/folk.gd` parses again, and what it finds is queue · the Mac (builder, the sweep covers it)
- 01:18 · Windows 152 (2026-12-08 01:17): the motorway's guard rails are one run along the road (ite · the PC (builder) · Vera: PASS
- 01:02 · Iteration 450 (2026-12-08 01:01): people waiting for the bus were put 9 m up and fell besi · the Mac (builder) · **Vera: FAIL**
- 00:37 · Iteration 449 (2026-12-08 00:37): the game on a slow machine: what the options save, and t · the Mac (builder) · Vera: PASS
- 00:35 · Windows 151 (2026-12-08 00:34): the platforms meet the trains, and South Ditch has a stair · the PC (builder) · Vera: PASS
- 00:19 · Iteration 448 (2026-12-08 00:19): a kerb at town speed costs nothing, a post at 50 km/h de · the Mac (builder) · Vera: PASS
- 00:19 · Iteration 447: the sweep reads the guest's log, and the footsteps guest's tiles floor (ite · the Mac (builder, the sweep covers it)
- 00:05 · Iteration 446: the changelog poster for the Discord (item 254) · the Mac (builder, the sweep covers it)
- 00:02 · Iteration 445: the Discord kit: every channel and its text · the Mac (builder, the sweep covers it)
- 22:52 · Iteration 444 (2026-12-07 22:52): a queue item edited while its session ran is still taken · the Mac (builder, the sweep covers it)
- 22:36 · Iteration 443 (2026-12-07 22:35): Stanehollow's people walk on its stone flags, not on the · the Mac (builder) · Vera: PASS
- 22:32 · Iteration 442 (2026-12-07 22:31): more drivers on the roads for a traveller: cars put on a · the Mac (builder) · Vera: PASS

## Failed or stalled

- Stopped: mac, 08:34: cannot fast-forward; a human decides (CLAUDE.md, Two machines)
- Stopped: mac, 08:53: the watcher has stopped and w)
- Stopped: mac2, 22:11: the checkout (a drive's folder)acDrive/open-city-studio/.test/wt_mac2 cannot go to origin/main (work left in it?); a h
- Watchers on this Mac: mac running (pid 2182), mac2 running (pid 64777), mac3 running (pid 2184), mac4 running (pid 2185), mac5 running (pid 2186), mac6 running (pid 2187). The PC's cannot be seen from here.

## Cost today (list price)

- Ada (fable, mac): $8.60
- Ada (fable, pc): $5.96
- Bea (opus, mac): $120.58
- Bea (opus, pc): $133.12
- Bea (sonnet, mac): $2.89
- Bea (sonnet, pc): $0.51
- Dot (sonnet, mac): $1.33
- Vera (opus, mac): $23.69
- In all: $296.69, of which Fable $14.56. (The PC's, from the lines its watcher posts under "Back to Claudia"; chats are not counted.)

## The plan's budget

- Weekly, all models: about 44.0% used (last reading 2026-12-08 22:17); today's share 13.1% (5.0 days to the reset, 10% kept back), spent 19.0% ($296.69); rate 0.059% a dollar, measured from 272 readings.
- Weekly, Fable: about 4.0% used (last reading 2026-12-08 04:32); today's share 17.8% (5.0 days to the reset, 10% kept back), spent 2.0% ($14.56); rate 0.183% a dollar, measured from 5 readings.
- Resets 2026-12-12 22:59. `python3 tools/manage.py gate <role>` holds a session when its share for today is spent; walaby's `!` items, mail and the verifier always go.

<!-- budget {"all": {"days": 4.96, "last_reading": "2026-12-08 22:17", "rate": 0.0587, "share": 13.11, "source": "measured from 272 readings", "spent": 19.0, "usd_today": 296.69, "week": 44.0}, "day": "2026-12-08", "fable": {"days": 4.96, "last_reading": "2026-12-08 04:32", "rate": 0.183, "share": 17.75, "source": "measured from 5 readings", "spent": 2.0, "usd_today": 14.56, "week": 4.0}, "reserve": 10.0, "reset": "2026-12-12 22:59"} -->

## Process (today since 00:00, measured to the newest commit, 22:19)

- **Mac**: 434 min idle with an item it may take in the queue, of 1340 min watched (longest 197 min, from 04:33)
- **Mac 2**: 106 min idle with an item it may take in the queue, of 1340 min watched (longest 52 min, from 06:59)
- **Mac 3**: 124 min idle with an item it may take in the queue, of 1340 min watched (longest 120 min, from 05:52)
- **Mac 4**: 9 min idle with an item it may take in the queue, of 1340 min watched (longest 7 min, from 07:45)
- **Mac 5**: 3 min idle with an item it may take in the queue, of 1340 min watched (longest 1 min, from 00:00)
- **Mac 6**: 196 min idle with an item it may take in the queue, of 1340 min watched (longest 119 min, from 05:52)

Items unclaimed over 10 minutes after they were queued: 209 today. Of them, the next item for a slot for over 10 minutes while that slot was free, no session running and no claim in hand (27; the longest first, ten shown; the PC's sessions cannot be seen from here, only its claims):

- PC 44. A block for the new city: a cemetery (slot 4): queued 23:55, still waiting, 1344 min unclaimed, **1340 min of them next for a free slot**
- PC 43. A block for the new city: a college hall (slot 3): queued 23:55, still waiting, 1344 min unclaimed, **1340 min of them next for a free slot**
- Mac 247. The sweep: `town_day` went red (slot 1): queued 04:29, still waiting, 1069 min unclaimed, **197 min of them next for a free slot**
- Mac 260. People walking to the bus's door are flung, then the held mend for the (slot 6): queued 05:51, taken 08:34, 163 min unclaimed, **119 min of them next for a free slot**
- Mac 261. Checks whose guest prints no summary are red in the sweep (slot 3): queued 05:51, taken 08:33, 161 min unclaimed, **119 min of them next for a free slot**
- PC 14. Study: read what the recordings give (slot 1): queued 02:02, taken 07:58, 356 min unclaimed, **104 min of them next for a free slot**
- PC 263. The watcher brings in walaby's photos and lag files by itself (slot 1): queued 06:58, taken 07:55, 56 min unclaimed, **52 min of them next for a free slot**
- Mac 264. A note beside each photo: where, when, and how the game was running (slot 2): queued 06:58, taken 07:56, 58 min unclaimed, **51 min of them next for a free slot**
- Mac 259. `weathers_people`: P1 reads a stale number, and a walker is taken off  (slot 6): queued 02:01, taken 04:19, 138 min unclaimed, **43 min of them next for a free slot**
- Mac 248. The people, deeper: what makes the town's people feel alive, against t (slot 1): queued 23:55, taken 03:41, 226 min unclaimed, **35 min of them next for a free slot**

Sessions that ended without a landed entry (57 of 57 builder and architect sessions on the Mac):

- Mac, 02:06-02:36, builder: A lag recorder that is always on: every hitch and slow stretch written down ...
- Mac, 03:30-03:41, architect: The people, deeper: what makes the town's people feel alive, against the bar, ...
- Mac, 03:42-04:04, builder: The police and guns: a shot seen gives a star, they fire only at the armed ...
- Mac, 04:21-04:32, architect: An economy: where money comes from and where it goes
- Mac, 07:49-08:19, builder: The sweep: `world` went red
- Mac, 09:59-10:00, builder: The sweep: `sweep_selftest` went red
- Mac, 12:22-12:26, builder: The pickup check expects 17 parts; the pickup now has 19
- Mac, 12:44-12:50, builder: The sweep: `quarry_station` went red
- Mac, 12:51-13:19, builder: The sweep: `longdrive` went red
- Mac, 13:47-13:55, builder: The sweep: `folk` went red
- Mac, 13:56-14:26, builder: The sweep: `churn` went red
- Mac, 14:27-15:10, builder: The sweep: `bridges` went red
- Mac, 15:30-15:34, builder: `debugmenu` D4 fails when a block streams in mid-check
- Mac, 16:03-18:51, builder: People walk in circles round one block: give them somewhere to go
- Mac, 19:13-19:17, builder: The rules menu's help box must not change size
- Mac, 19:20-19:52, builder: Pop-in from the helicopter: measure every kind, then mend the worst
- Mac, 19:53-20:22, builder: Check Iteration 491 (2026-12-08 19: 51): pop-in from the helicopter measured by ...
- Mac, 20:23-20:38, builder: The sweep: `slopes` went red
- Mac, 20:39-20:41, builder: The sweep: `skylook` went red
- Mac, 20:58-21:17, builder: The sweep: `crowd_fight` went red
- Mac, 21:33-21:55, builder: In the house: legs through the stairs, and lying down that only resets the day
- Mac 2, 07:50-07:56, builder: A note beside each photo: where, when, and how the game was running
- Mac 2, 07:57-08:21, builder: Flying over the motorway, cars vanish as you come near them
- Mac 2, 08:22-08:45, builder: In the helicopter the radio is louder than the helicopter: with it on, the ...
- Mac 2, 08:46-09:25, builder: Cars leave the road into the metro cut, and the bus tips onto two wheels
- Mac 2, 09:26-09:39, builder: Megacorp in data: the brand, and a lot of people who work for it
- Mac 2, 10:19-10:30, builder: A livery on a vehicle: a driven van can wear Megacorp's mark
- Mac 2, 10:31-10:45, builder: Oxgate's people: graziers and dealers, in data
- Mac 2, 11:42-12:12, builder: Downtown's pavements ring a bell under your feet
- Mac 2, 12:13-12:53, builder: A popping sound in the helicopter
- Mac 2, 12:53-12:56, builder: Radio: a story from the day, if there is one
- Mac 2, 14:19-14:41, builder: A testers' debug menu, part one: overlays that show why
- Mac 2, 15:27-16:11, builder: From the air, cars still vanish in view, and some are drawn as a cloud of dots
- Mac 2, 16:12-16:31, builder: From the air, cars still vanish in view, and some are drawn as a cloud of dots
- Mac 2, 18:10-18:15, builder: A stale "An officer has hold of you" stays on screen after dying
- Mac 2, 19:48-20:12, builder: An officer keeps following on foot inside a train car after the wanted level is
- Mac 2, 20:13-20:21, builder: The manager says when a held item waits on Claudia
- Mac 2, 20:54-21:00, builder: The watcher never idles under a claim that is really finished
- Mac 2, 21:01-21:19, builder: Tonight's play left no lag rows: find why, and do not count a steady 30 fps as ...
- Mac 2, 21:20-21:29, builder: The city is Port Accord, "the AC"
- Mac 2, 22:13-22:17, builder: A slot's watcher dies when the PC commits a `.import` file its Godot rewrote
- Mac 3, 00:00-00:02, builder: The Discord kit: every channel and its text, for walaby to paste in
- Mac 3, 00:03-00:06, builder: The changelog: each pushed build's headline posted to the Discord
- Mac 3, 07:51-08:33, builder: Checks whose guest prints no summary are red in the sweep
- Mac 3, 09:33-09:44, builder: "Copy lag report" shows where play was slow, not only start-up freezes, and ...
- Mac 3, 10:25-10:40, builder: Oxgate's draw calls: 163 to 809 at its centre
- Mac 4, 00:00-00:38, builder: The game on a slow machine
- Mac 4, 07:51-08:39, builder: Freezes of half a second as the city builds squares, riding the bus: find the ...
- Mac 4, 09:33-10:10, builder: 2000 lights in play, and physics at 24 ms standing still: the steady low frame ...
- Mac 5, 00:00-00:20, builder: A gentle kerb blew the van up
- Mac 5, 09:33-10:04, builder: The sweep: 6 guests print "ERROR: The multiplayer instance isn't currently ...
- Mac 6, 00:01-00:19, builder: The sweep reads a guest's failed check as a pass, and the footsteps check's ...
- Mac 6, 00:23-01:02, builder: The bus touches a rider who has just got off, then stands still
- Mac 6, 01:42-02:28, builder: The bus hits cars, and `--bus-break=air` does not make its check fail
- Mac 6, 02:29-02:47, builder: `--folk` fails now that it parses again, and the sweep never ran it
- Mac 6, 03:30-04:19, builder: `weathers_people`: P1 reads a stale number, and a walker is taken off in a ...
- Mac 6, 07:50-08:34, builder: People walking to the bus's door are flung, then the held mend for the walker ...

Cost per landed item (list price, sessions only; chats are not counted):

- The Mac: $157.10 over 57 landed Iteration entries: $2.76 each, of which builders and architects $2.32 each
- The PC: $139.59 over 32 landed Windows entries: $4.36 each, of which builders and architects $4.36 each

## Loose ends (DEVLOG entries of the last 24 hours: what is left, waits or is for later, and no queue, Waiting or Held line names it)

- Iteration 455 (2026-12-08 03: **Kinds with rules of their own** (a playtester's idea for later: a handful of vampires, by night): a kind's file may carry its own reactions, errands, traits, hours and a most-at-once, and one answer, `ask`, hands a verb the core lacks to 
- Iteration 455 (2026-12-08 03: if it cannot, job 1 says so and the first pose waits for the PC.

Claudia queues each one or says why not.
