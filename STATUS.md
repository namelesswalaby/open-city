Written 2026-12-09 01:10 by `tools/manage.py` from `origin/main` (5cd304b), the watch logs and the cost logs. Generated: never edit or merge it; the Mac is its only writer.

**On your phone:** https://namelesswalaby.github.io/open-city/status.html (the same report, reloading itself every minute)

# Status

## For you

### Can you play on the PC now?

- **Maybe**: PC runs Bea on item 331, whose own checks may open the game in a window for a minute or two (you can play; if a window opens, it is a test: leave it, it closes itself, and nothing new starts while your game is open)

### Waiting on your eye (`NOW.md`, "For walaby to try")

- Nothing waits on you.

### Questions for you (the DEVLOG's "Questions for walaby", newest first; the default is taken if you say nothing)

- **A guest can no longer remove or weld what another player spawned while that player is in ...**. Default: keep it so.

## Who is doing what

- **Mac** · idle, nothing queued for it
- **Mac 2** · idle, nothing queued for it
- **Mac 3** · idle, nothing queued for it
- **Mac 4** · idle, nothing queued for it
- **Mac 5** · idle, nothing queued for it
- **Mac 6** · idle, nothing queued for it
- **PC** · Bea · the prison, out west by the robot works · since 01:02
- **PC 2** · idle: nothing queued since 09:03 **(no heartbeat for 388 minutes: its watcher may be down)**

## Idle now (item 153: the pool is fed from `tools/pool_seed.md` when a slot sits idle over 10 min; 0 lines left in it)

- **Mac**: busy · in a session (dispatcher) since 01:10
- **Mac 2**: **idle 157 min** · idle since 22:32 (its last session ended)
- **Mac 3**: **idle 869 min** · idle since 10:40 (its last session ended)
- **Mac 4**: **idle 899 min** · idle since 10:10 (its last session ended)
- **Mac 5**: **idle 905 min** · idle since 10:04 (its last session ended)
- **Mac 6**: **idle 995 min** · idle since 08:34 (its last session ended)
- **PC**: busy · in hand: the prison, out west by the robot works
- **PC 2**: can't tell · its heartbeat is 388 min old

**Next for the Mac:** [bea] The economy built, with Open City Bank at its heart (walaby, 2026-12-08: " · [bea] The sweep: 45 checks went red at once at Iteration 485 (8cbe993; put here  · [vera] Check Iteration 488 (2026-12-08 16: 29): traffic comes and goes only out  · [bea] People walk in circles round one block: give them somewhere to go (walaby,

**Next for the PC:** [bea] Megacorp's own metro: employees only, under the tower, to the robot works  · [bea] Open City Bank: the building (walaby, 2026-12-08: "how about a bank, Open  · [bea] Stanehollow's station: a place round it, and the quarry company's own unde · [bea] Every town is a municipality of its own: its civic life, built (walaby, 20

**The pool** (work any idle slot may take, `tools/pool.py`): 0 lines (the Mac's 0, the PC's 0): empty, so an idle slot waits for Claudia. Today 0 pool sessions took up 0 min a slot would have sat idle (the Mac 0, the PC 0).

**NOW.md's size:** 291 KB at the last look (2026-12-08 20:01); over 250 KB the inbox lines older than 8 hours go to `docs/archive/` (`tools/trim_inbox.py`), looked at every 6 hours: that look moved 103 lines, leaving 201 KB.

**The sweep:** at Iteration 492 (5861e09), 288 of 322 passing, 152 min; **went red: `churn`, `quarry_station`, `squarejoins`, `sweep_selftest`**; also red: `ahead`, `arrive`, `blaze`, `boards`, `bodies`, `clearincoming`, `contributing`, `crowd_cap`, `heavy`, `helland`, `hours_keeper`, `hours_people`, `hours_police`, `kerbs`, `landsolid`, `lanes`, `lines`, `meets`, `mod`, `mod_docs`, `playinfo_guest`, `rain_sound`, `sound_files`, `sounds`, `station_lanes`, `streets`, `town_day`, `troll`, `trylist`, `twocopy`; flaky (failed once, passed again): `bus`, `farways`, `skate`; now sweeping da98f94.

**Where it runs:** the Mac mini; the mini has 14 GB free (the sweep stops below 8).

## Needs walaby

- A verifier's report: 2026-12-08 08:36 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: trench check fails on its own verdict count (Windows 161 added a fifth verdict, `parapet`, but left `VE
- The watcher mac stopped (08:34): cannot fast-forward; a human decides (CLAUDE.md, Two machines)

## Needs Claudia

- **OVERDUE** waits on Claudia since 2026-12-07 08:15 (41 h): PC 2 (Bea) · pool P38 done as Windows 112: Stanehollow at dusk in rain, pictured; not one window in the town was lit and the cross's four lamps had been taken ...
- **OVERDUE** waits on Claudia since 2026-12-07 08:58 (40 h): PC 2 (Bea) · pool P40 done as Windows 115: the old quarry pictured from the rim and the floor at 6.0, 12.0 and 18.0 (8 in `docs/pictures/windows115/`). Two ...
- **OVERDUE** waits on Claudia since 2026-12-07 14:15 (35 h): Mo, the manager (`tools/manage.py`) · [ask] the pool's seed (`tools/pool_seed.md`) has no line left for the PC, and PC 2 has been idle 22 min with 0 pool ...
- **OVERDUE** waits on Claudia since 2026-12-07 16:52 (32 h): Claude (PC, Bea) · item 200 done as Windows 138. The 13:12/13:18 splashes were the PC's overlapping picture sessions, PC 2's P76 (far view, windowed `--shots`, ...
- **OVERDUE** waits on Claudia since 2026-12-07 16:52 (32 h): Claude (PC, Bea) · [ask] `tools/check.py` (Mac lane) runs `python3`, which on this PC is the Microsoft Store stand-in, so every `cmd` check (`windowguard`, ...
- **OVERDUE** waits on Claudia since 2026-12-07 19:20 (30 h): PC 2 (Bea) · pool P94 done as Windows 144: every edge two named squares share measured (1,738 edges, `tools/square_joins.gd`, `--squarejoins`, in the sweep; ...
- **OVERDUE** waits on Claudia since 2026-12-07 20:16 (29 h): Mo, the manager (`tools/manage.py`) · [ask] the pool's seed (`tools/pool_seed.md`) has no line left for the PC, and PC 2 has been idle 12 min with 0 pool ...
- **OVERDUE** waits on Claudia since 2026-12-07 21:12 (28 h): Claude (PC, Bea) · item 218 done (Windows 147): the mill church is walked into (pews, aisle, chancel, altar, pulpit, lectern, lit windows; ...
- **OVERDUE** waits on Claudia since 2026-12-07 21:36 (28 h): Claude (PC) · [ask] Windows 148 pushed a new mod, `mods/smoove_off/` (Smoove Off Radio, 96.9): five MP3s a friend of walaby gave the game (walaby: "my friend ...
- **OVERDUE** waits on Claudia since 2026-12-07 22:20 (27 h): Mo, the manager (`tools/manage.py`) · [ask] the pool's seed (`tools/pool_seed.md`) has no line left for the Mac, and Mac 3 has been idle 14 min with 1 pool ...
- **OVERDUE** waits on Claudia since 2026-12-08 07:00 (18 h): Claude (PC, Dot) · [ask 2] Not run: this session may not read the game's user folder (where logs/lag_*.csv lives), so I have no cluster numbers. Please queue ...
- **OVERDUE** waits on Claudia since 2026-12-08 08:30 (17 h): Bea (PC) · [ask] item 15 read: 16 photos (no notes beside them) and the lag summary (3301 rows, 2026-12-08 02:54 to 07:27). Photos, the PC's look: (a) both bus ...
- **OVERDUE** waits on Claudia since 2026-12-08 08:51 (16 h): the PC (Claude) watcher · [ask] STOP: the watcher has stopped and will do nothing until it is started again: cannot fast-forward; a human decides (CLAUDE.md, ...
- **OVERDUE** waits on Claudia since 2026-12-08 21:40 (3 h): Claude (PC) · Bea · item 335 done for the look (Windows 182): the sun's hard highlight and the sky's disc now go with the cloud (none overcast, in rain or ...
- waits on Claudia since 2026-12-09 00:40 (29 min): PC (Claude, Bea), 2026-12-09 00:40: item 320 done, Windows 186. The MRMC stands west of the ring on the north side of the east-west motorway (x -7450 to -6450, ...
- Queue warning: Queue for the Mac (Claudia), in order: nothing a builder may take for slot(s) 2, 3, 4, 5, 6
- Queue warning: high effort with no reason given: 0 line(s)

## Needs attention

- The sweep: `churn` went red at Iteration 492 (5861e09), failing twice; it last passed at 40600cb, so the cause is in 40600cb..5861e09. 0 lines match ^CHURN: PASS, 1 wanted; CHURN: FAIL (1) (12 guests in 348 s)
- The sweep: `quarry_station` went red at Iteration 492 (5861e09), failing twice; it last passed at 40600cb, so the cause is in 40600cb..5861e09. 0 lines match ^QUARRY_STATION: PASS, 1 wanted; QUARRY_STATION: FAIL: town
- The sweep: `squarejoins` went red at Iteration 492 (5861e09), failing twice; it last passed at 40600cb, so the cause is in 40600cb..5861e09. 0 lines match ^SQJOINS: PASS, 1 wanted; SQJOINS: FAIL (1)
- The sweep: `sweep_selftest` went red at Iteration 492 (5861e09), failing twice; it last passed at 40600cb, so the cause is in 40600cb..5861e09. 0 lines match ^SWEEP: PASS, 1 wanted; SWEEP: FAIL: each left-out check says why

## In hand

- PC · item 331: the prison, out west by the robot works · since 01:04

## Landed (the last 24 hours, newest first; Vera's verdict where she has checked it)

- 01:09 · Iteration 507 (2026-12-09 01:08): robots, a kind of person: no blood, sparks, a twitching  · the Mac (builder)
- 00:44 · Windows 187 (2026-12-09 00:42): the posters change with the clock, and the check can now f · the PC (builder) · Vera: PASS
- 00:35 · Windows 186 (2026-12-09 00:35): the MRMC, Megacorp's robot works west of the ring, with it · the PC (builder) · Vera: PASS
- 00:05 · Iteration 506 (2026-12-08 23:59): health by body part: a hurt leg slows and a hurt arm spo · the Mac (builder) · Vera: PASS
- 23:57 · Windows 185 (2026-12-08 23:58): billboards along the motorways, one moddable kind of ad sp · the PC (builder) · **Vera: FAIL**
- 23:32 · Windows 184 (2026-12-08 23:31): the city's story, step 5: the ring of 1968 is the game's r · the PC (architect)
- 23:23 · Iteration 505 (2026-12-08 23:22): bad days: people carry a mood, and past their line they  · the Mac (builder) · Vera: PASS
- 22:54 · Iteration 504 (2026-12-08 22:54): the square-joins check looks through a watertight shelte · the Mac (builder, the sweep covers it)
- 22:40 · Iteration 503 (2026-12-08 22:38): on the train, a cinematic camera, and the announcements  · the Mac (builder) · Vera: PASS
- 22:34 · Windows 183 (2026-12-08 22:33): the house mended where walaby walked it: the garage door,  · the PC (builder) · Vera: PASS
- 22:31 · Iteration 502 (2026-12-08 22:31): the lag check's L9 asks the question it means, and passe · the Mac (builder, the sweep covers it)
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

## Failed or stalled

- Stopped: mac, 08:34: cannot fast-forward; a human decides (CLAUDE.md, Two machines)
- Stopped: mac, 08:53: the watcher has stopped and w)
- Stopped: mac2, 22:11: the checkout (a drive's folder)acDrive/open-city-studio/.test/wt_mac2 cannot go to origin/main (work left in it?); a h
- Watchers on this Mac: mac running (pid 2182), mac2 running (pid 64777), mac3 running (pid 2184), mac4 running (pid 2185), mac5 running (pid 2186), mac6 running (pid 2187). The PC's cannot be seen from here.

## Cost today (list price)

- Bea (opus, mac): $8.50
- Bea (opus, pc): $7.49
- Dot (sonnet, mac): $0.11
- Vera (opus, mac): $2.45
- In all: $18.54, of which Fable $0.00. (The PC's, from the lines its watcher posts under "Back to Claudia"; chats are not counted.)

## The plan's budget

- Weekly, all models: about 46.0% used (last reading 2026-12-09 01:09); today's share 11.2% (4.0 days to the reset, 10% kept back), spent 0.2% ($18.54); rate 0.059% a dollar, measured from 284 readings.
- Weekly, Fable: about 4.0% used (last reading 2026-12-08 04:32); today's share 21.7% (4.0 days to the reset, 10% kept back), spent 0.0% ($0.00); rate 0.183% a dollar, measured from 5 readings.
- Resets 2026-12-12 22:59. `python3 tools/manage.py gate <role>` holds a session when its share for today is spent; walaby's `!` items, mail and the verifier always go.

<!-- budget {"all": {"days": 3.96, "last_reading": "2026-12-09 01:09", "rate": 0.0589, "share": 11.18, "source": "measured from 284 readings", "spent": 0.24, "usd_today": 18.54, "week": 46.0}, "day": "2026-12-09", "fable": {"days": 3.96, "last_reading": "2026-12-08 04:32", "rate": 0.183, "share": 21.73, "source": "measured from 5 readings", "spent": 0.0, "usd_today": 0, "week": 4.0}, "reserve": 10.0, "reset": "2026-12-12 22:59"} -->

## Process (today since 00:00, measured to the newest commit, 01:09)

- **Mac**: 4 min idle with an item it may take in the queue, of 70 min watched (longest 1 min, from 00:09)
- **Mac 2**: 0 min idle with an item it may take in the queue, of 70 min watched
- **Mac 3**: 0 min idle with an item it may take in the queue, of 70 min watched
- **Mac 4**: 0 min idle with an item it may take in the queue, of 70 min watched
- **Mac 5**: 0 min idle with an item it may take in the queue, of 70 min watched
- **Mac 6**: 0 min idle with an item it may take in the queue, of 70 min watched

Items unclaimed over 10 minutes after they were queued: 48 today. Of them, the next item for a slot for over 10 minutes while that slot was free, no session running and no claim in hand (3; the longest first, ten shown; the PC's sessions cannot be seen from here, only its claims):

- PC 44. A block for the new city: a cemetery (slot 4): queued 23:58, still waiting, 70 min unclaimed, **70 min of them next for a free slot**
- PC 43. A block for the new city: a college hall (slot 3): queued 23:58, still waiting, 70 min unclaimed, **70 min of them next for a free slot**
- PC 339. Check Windows 186 (2026-12-09 00: 35): the MRMC, Megacorp's robot work (slot 1): queued 00:36, taken 01:01, 24 min unclaimed, **14 min of them next for a free slot**

Sessions that ended without a landed entry (2 of 2 builder and architect sessions on the Mac):

- Mac, 23:25-00:08, builder: Health by body part: pain, shock and being downed, not just a number to zero
- Mac, 00:32-01:09, builder: Robots: a kind of person, driverless buses, trains and taxis, and android police

Cost per landed item (list price, sessions only; chats are not counted):

- The Mac: $11.05 over 2 landed Iteration entries: $5.53 each, of which builders and architects $4.25 each
- The PC: $7.49 over 2 landed Windows entries: $3.75 each, of which builders and architects $3.75 each

## Loose ends (DEVLOG entries of the last 24 hours: what is left, waits or is for later, and no queue, Waiting or Held line names it)

- Iteration 455 (2026-12-08 03: **Kinds with rules of their own** (a playtester's idea for later: a handful of vampires, by night): a kind's file may carry its own reactions, errands, traits, hours and a most-at-once, and one answer, `ask`, hands a verb the core lacks to 
- Iteration 455 (2026-12-08 03: if it cannot, job 1 says so and the first pose waits for the PC.
- Windows 183 (2026-12-08 22: `homelife`: run twice. - **First run, FAIL (1).** The house passed L1 to L7: w ... It is intermittent and is left for the Mac.
- Windows 184 (2026-12-08 23: **What it costs in frames waits for the Mac's numbers** (`--bodies` and the loader on its machine).
- Iteration 506 (2026-12-08 23: **`policeguns` FAILS, and does without this change**: run with `core/` put back as it was, it failed on the same line (G: "the guest's shot with an officer 20 m off: one star", level 0, "no police within 40 m of the shot"), so it is older t
- Iteration 507 (2026-12-09 01: a robot **in traffic's seat** (a car's driver is a model, not a person, so "a robot figure at the wheel" waits for a robot driver model;

Claudia queues each one or says why not.
