Written 2026-12-08 08:39 by `tools/manage.py` from `origin/main` (fd646c3), the watch logs and the cost logs. Generated: never edit or merge it; the Mac is its only writer.

**On your phone:** https://namelesswalaby.github.io/open-city/status.html (the same report, reloading itself every minute)

# Status

## For you

### Can you play on the PC now?

- **Maybe**: PC runs Vera on item 42, whose own checks may open the game in a window for a minute or two (you can play; if a window opens, it is a test: leave it, it closes itself, and nothing new starts while your game is open)

### Waiting on your eye (`NOW.md`, "For walaby to try")

- Nothing waits on you.

### Questions for you (the DEVLOG's "Questions for walaby", newest first; the default is taken if you say nothing)

- **A guest can no longer remove or weld what another player spawned while that player is in ...**. Default: keep it so.

## Who is doing what

- **Mac** · Vera · Check Iteration 463 (2026-12-08 08: 34): people by the bus's door were flung by someone · since 08:38
- **Mac 2** · Bea · In the helicopter the radio is louder than the helicopter: with it on, the helicopter cannot be ... · since 08:22
- **Mac 3** · idle, nothing queued for it
- **Mac 4** · Bea · Freezes of half a second as the city builds squares, riding the bus: find the build that made it ... · since 07:50
- **Mac 5** · idle, nothing queued for it
- **Mac 6** · idle, nothing queued for it
- **PC** · Vera · Check Windows 161 (2026-12-08 08: 20): walaby's photos mended · since 08:23
- **PC 2** · idle: nothing queued since 07:54

## Idle now (item 153: the pool is fed from `tools/pool_seed.md` when a slot sits idle over 10 min; 0 lines left in it)

- **Mac**: busy · in a session (verifier) since 08:38
- **Mac 2**: busy · in hand: In the helicopter the radio is louder than the helicopter: ...
- **Mac 3**: idle 5 min · idle since 08:33 (its last session ended)
- **Mac 4**: busy · in hand: Freezes of half a second as the city builds squares, riding ...
- **Mac 5**: **idle 498 min** · idle since 00:20 (its last session ended)
- **Mac 6**: idle 4 min · idle since 08:34 (its last session ended)
- **PC**: busy · running (heartbeat 08:34)
- **PC 2**: **idle 45 min** · idle since 07:54 (heartbeat 08:35)

**Next for the Mac:** [vera] Check Iteration 463 (2026-12-08 08: 34): people by the bus's door were fl · [vera] Check Iteration 461 (2026-12-08 08: 20): From the helicopter, the motorwa · [vera] Check Iteration 459 (2026-12-08 07: 54): a note beside each photo: where, · [bea] The sweep: `wheelie` went red at Iteration 457 (72016c2; it last passed at

**Next for the PC:** [bea] (slot 4) A block for the new city: a cemetery (Ada's design, Windows 57 (` · [bea] (slot 3) A block for the new city: a college hall (Ada's design, Windows 5

**The pool** (work any idle slot may take, `tools/pool.py`): 0 lines (the Mac's 0, the PC's 0): empty, so an idle slot waits for Claudia. Today 1 pool session took up 38 min a slot would have sat idle (the Mac 38, the PC 0).

**NOW.md's size:** 307 KB at the last look (2026-12-08 07:56); over 250 KB the inbox lines older than 8 hours go to `docs/archive/` (`tools/trim_inbox.py`), looked at every 6 hours: that look moved 144 lines, leaving 186 KB.

**The sweep:** at Iteration 457 (72016c2), 217 of 288 passing, 198 min; **went red: `aboard`, `airseat`, `blaze`, `blood`, `bugreport`, `bumps_guest`, `busdoor`, `comeback`, `crashclasses`, `goreplaces`, `goreswitch`, `guestsees`, `hours_doors`, `hours_drunk`, `hours_traffic`, `houseboat`, `jshape`, `meets`, `metropeople`, `modpeople`, `modweapon`, `nightjoin`, `regen`, `sights`, `sit`, `skatenet`, `station_lanes`, `sweep_selftest`, `trainharm`, `trains`, `trainseats`, `trainthrough`, `walkto`, `weathers_car`, `weathers_day`, `weathers_grip`, `weathers_light`, `weathers_sums`, `wheelie`, `world`**; also red: `ahead`, `arrive`, `boards`, `bodies`, `bus`, `churn`, `contributing`, `crowd_cap`, `heavy`, `helland`, `hours_keeper`, `hours_people`, `hours_police`, `kerbs`, `landsolid`, `lanes`, `lines`, `mod_docs`, `playinfo`, `playinfo_guest`, `policeguns`, `rain_sound`, `slopes`, `sound_files`, `sounds`, `town_day`, `train_apart`, `troll`, `trylist`, `twocopy`, `weathers_people`; flaky (failed once, passed again): `boatdam`, `longdrive`, `walkabout`; now sweeping 851a931.

## Needs walaby

- A verifier's report: 2026-12-07 00:42 · Vera, verifier (opus, medium), on the Mac · **A TEST FAILED** VERDICT: FAIL: the two-copy test (`tools/test.ps1`) now fails at "bot drove the parked car": the new 20 m car reach r
- A verifier's report: 2026-12-07 08:29 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: not verified. A copy of the game with a window was open the whole session, so I ran no test. Nothing br
- A verifier's report: 2026-12-08 08:36 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: trench check fails on its own verdict count (Windows 161 added a fifth verdict, `parapet`, but left `VE
- The watcher mac stopped (08:34): cannot fast-forward; a human decides (CLAUDE.md, Two machines)

## Needs Claudia

- Queue warning: Queue for the Mac (Claudia), in order: nothing a builder may take for slot(s) 3, 5, 6
- Queue warning: high effort with no reason given: 0 line(s)

## Needs attention

- The sweep: `aboard` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its ABOARD lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `airseat` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its AIRSEAT lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `blaze` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest printed a line it must not print: ERROR: The multiplayer instance isn't currently active.
- The sweep: `blood` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its BLOOD lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `bugreport` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its BUGREPORT lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `bumps_guest` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest printed a line it must not print: ERROR: The multiplayer instance isn't currently active.
- The sweep: `busdoor` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its BUSDOOR lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `comeback` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its COMEBACK lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `crashclasses` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest printed a line it must not print: ERROR: The multiplayer instance isn't currently active.
- The sweep: `goreplaces` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its GOREPLACES lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `goreswitch` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its GORESWITCH lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `guestsees` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest printed a line it must not print: ERROR: The multiplayer instance isn't currently active.
- The sweep: `hours_doors` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its HOURS lines but ended without its summary; its last: BAKE AHEAD: play began at the title's stamps (0 of 0 dear squares, 233 of 1302 ...
- The sweep: `hours_drunk` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its HOURS lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `hours_traffic` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its HOURS lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `houseboat` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its HOUSEBOAT lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `jshape` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its JSHAPE lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `meets` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. 0 lines match ^MEETS: PASS, 1 wanted; MEETS: FAIL (side)
- The sweep: `metropeople` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its METROPEOPLE lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 ...
- The sweep: `modpeople` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest printed a line it must not print: ERROR: The multiplayer instance isn't currently active.
- The sweep: `modweapon` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest printed a line it must not print: ERROR: The multiplayer instance isn't currently active.
- The sweep: `nightjoin` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its NIGHTJOIN lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `regen` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its REGEN lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `sights` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its SIGHTS lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `sit` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its SIT lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); world ...
- The sweep: `skatenet` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its SKATENET lines but ended without its summary; its last: at: cleanup (core/object/object.cpp:2536)
- The sweep: `station_lanes` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. 0 lines match ^STATION_LANES: PASS, 1 wanted; STATION_LANES: FAIL: south_ditch
- The sweep: `sweep_selftest` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. 0 lines match ^SWEEP: PASS, 1 wanted; SWEEP: FAIL: no check runs a window-only tool
- The sweep: `trainharm` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its TRAINHARM lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `trains` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its TRAINS lines but ended without its summary; its last: at: cleanup (core/object/object.cpp:2536)
- The sweep: `trainseats` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its TRAINSEATS lines but ended without its summary; its last: at: clear (core/io/resource.cpp:822)
- The sweep: `trainthrough` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its TRAINTHROUGH lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 ...
- The sweep: `walkto` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its WALKTO lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `weathers_car` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its WEATHERS lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `weathers_day` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its WEATHERS lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `weathers_grip` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its WEATHERS lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `weathers_light` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its WEATHERS lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `weathers_sums` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its WEATHERS lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `wheelie` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its WHEELIE lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...
- The sweep: `world` went red at Iteration 457 (72016c2), failing twice; it last passed at e6b6cc4, so the cause is in e6b6cc4..72016c2. the guest began its WORLD lines but ended without its summary; its last: BAKE AHEAD: play began at the title's lists (0 of 0 dear squares, 0 of 0 stamps); ...

## In hand

- Mac 4 · item 265: Freezes of half a second as the city builds squares, riding  · since 07:50
- Mac 2 · item 267: In the helicopter the radio is louder than the helicopter: w · since 08:22

## Landed (the last 24 hours, newest first; Vera's verdict where she has checked it)

- 08:39 · Iteration 465 (2026-12-08 08:38): the half-second frames on the bus were the walkers and t · the Mac (builder)
- 08:37 · Iteration 464 (2026-12-08 08:37): a watcher is no longer stopped by Godot's own files that · the Mac (builder, the sweep covers it)
- 08:34 · Iteration 463 (2026-12-08 08:34): people by the bus's door were flung by someone getting o · the Mac (builder)
- 08:33 · Iteration 462: guests that printed no verdict now have one the sweep can hold them to (ite · the Mac (builder, the sweep covers it)
- 08:22 · Windows 161 (2026-12-08 08:20): walaby's photos mended in the look: the bus, the rotor, th · the PC (builder) · **Vera: FAIL**
- 08:21 · Iteration 461 (2026-12-08 08:20): From the helicopter, the motorway's far cars no longer b · the Mac (builder)
- 08:18 · Iteration 460 (2026-12-08 08:13): `world` and 33 more guest checks went red because of the · the Mac (builder) · Vera: PASS
- 07:58 · Windows 160 (2026-12-08 07:58): the third recordings are our own game, and answer no study · the PC (builder, nothing to test)
- 07:56 · Iteration 459 (2026-12-08 07:54): a note beside each photo: where, when, and how the game  · the Mac (builder)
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
- 22:12 · Windows 150: the DEVLOG says which fault was line 434 · the PC (builder, nothing to test)
- 22:12 · Windows 150 (2026-12-07 22:13): the quarry station's check ends with a window too (item 22 · the PC (builder, the sweep covers it)
- 22:05 · Iteration 441 (2026-12-07 22:05): police on the metro: a body killed aboard lies on the ca · the Mac (builder) · Vera: PASS
- 22:00 · Iteration 440 (2026-12-07 22:00): every check shows it can fail, or is listed as not yet · the Mac (builder) · Vera: PASS
- 21:58 · Windows 149 (2026-12-07 21:56): the updater's box fits any screen, and says "0.438 to 0.43 · the PC (builder) · Vera: PASS
- 21:54 · Iteration 439 (2026-12-07 21:54): the radio check held a shuffled station to list order · the Mac (builder) · Vera: PASS
- 21:39 · Iteration 438 (2026-12-07 21:36): the helicopter's own keys, an engine switch, a radio; cr · the Mac (builder) · Vera: PASS
- 21:36 · Windows 148 (2026-12-07 21:36): Smoove Off Radio, 96.9, a friend's five songs on a station · the PC (builder) · **Vera: FAIL**
- 21:27 · Iteration 437 (2026-12-07 21:25): what a guest sees, ten things, each within a second · the Mac (builder) · Vera: PASS
- 21:20 · Iteration 436 (2026-12-07 21:20): a free reset of the weekly limit is found in the reading · the Mac (builder, the sweep covers it)
- 21:16 · Windows 147 (2026-12-07 21:08): the cottage's wall walked inside and out by the player's o · the PC (builder) · Vera: PASS
- 21:15 · Iteration 435 (2026-12-07 21:15): each day's share spread over its hours, not spent from m · the Mac (builder, the sweep covers it)
- 21:15 · Iteration 434 (2026-12-07 21:15): the weapon row shows only in fight mode · the Mac (builder) · Vera: PASS
- 21:12 · Iteration 433 (2026-12-07 21:12): the budget counted last week's readings, because the lim · the Mac (builder, the sweep covers it)
- 21:08 · Iteration 432 (2026-12-07 21:07): a car spawned at a wall no longer stands on its nose; th · the Mac (builder) · Vera: PASS
- 21:06 · Iteration 431 (2026-12-07 21:05): from car to car of a real train on its bend, host and gu · the Mac (builder) · Vera: PASS
- 20:56 · Iteration 430 (2026-12-07 20:57): Footsteps and Ambience, two volumes · the Mac (builder) · Vera: PASS
- 20:54 · Iteration 429 (2026-12-07 20:52): the motorbike pulls wheelies, and leans into a turn grad · the Mac (builder) · Vera: PASS
- 20:47 · Iteration 428 (2026-12-07 20:46): the bus's side doors are for riding, its driver's door f · the Mac (builder) · Vera: PASS
- 20:39 · Iteration 427 (2026-12-07 20:38): metro trains stand square at the platforms; cars on the  · the Mac (builder) · Vera: PASS
- 20:38 · Iteration 426 (2026-12-07 20:37): a pick on the map is a place to walk to; teleporting is  · the Mac (builder) · Vera: PASS
- 20:37 · Iteration 425 (2026-12-07 20:36): the handbrake drifts: counter-steer holds the tail out a · the Mac (builder) · Vera: PASS
- 20:33 · Iteration 424 (2026-12-07 20:33): the sweep's selftest was red since Iteration 402: its ru · the Mac (builder, the sweep covers it)
- 20:31 · Iteration 423 (2026-12-07 20:31): mod hour, new people with their own nerve and temper · the Mac (builder) · Vera: PASS
- 20:26 · Iteration 422 (2026-12-07 20:26): a first play is told what it was not: health always on t · the Mac (builder) · Vera: PASS
- 20:20 · Iteration 421 (2026-12-07 20:20): people keep out of the driving lanes, and a car that fin · the Mac (builder) · Vera: PASS
- 20:07 · Iteration 420 (2026-12-07 20:07): the pacing goal counted two test items as open fixes · the Mac (builder, the sweep covers it)
- 20:06 · Iteration 419 (2026-12-07 20:05): the window opens maximized and remembers, and a "Text si · the Mac (builder) · Vera: PASS
- 20:02 · Windows 146 (2026-12-07 19:58): lit windows get lamps of their own, and the shops light up · the PC (builder) · Vera: PASS
- 20:01 · Iteration 418 (2026-12-07 20:00): the metro's benches are seats: you sit on a moving train · the Mac (builder) · Vera: PASS
- 19:58 · Iteration 417 (2026-12-07 19:58): mod hour, a new weapon from the README alone · the Mac (builder) · Vera: PASS
- 19:48 · Iteration 416 (2026-12-07 19:48): the goal for pacing is tonight's playtest fixes, not a p · the Mac (builder, the sweep covers it)
- 19:47 · Iteration 415 (2026-12-07 19:46): metro riders stand on the floor in the door bays, not fl · the Mac (builder) · Vera: PASS
- 19:46 · Iteration 414 (2026-12-07 19:46): flat out until the week reaches 40%, paced after · the Mac (builder, the sweep covers it)
- 19:43 · Windows 145 (2026-12-07 19:41): Stanehollow lit at night, the station and the halt lit, th · the PC (builder) · Vera: PASS
- 19:40 · Iteration 413 (2026-12-07 19:39): the rain sounded like "diamonds falling": now a pink was · the Mac (builder) · Vera: PASS
- 19:33 · Iteration 412 (2026-12-07 19:33): walking into people nudges them aside; a run knocks them · the Mac (builder) · Vera: PASS
- 19:30 · Iteration 411 (2026-12-07 19:29): one offer at a time: cars, boards, seats and talk choose · the Mac (builder) · Vera: PASS
- 19:27 · Iteration 410 (2026-12-07 19:25): a guest standing still in a train was seen walking and j · the Mac (builder) · Vera: PASS
- 19:24 · Windows 144 (2026-12-07 19:20): where the squares meet, measured over the whole map, and t · the PC (builder) · Vera: PASS
- 19:21 · Iteration 409 (2026-12-07 19:17): one key no longer throws the pilot and passenger out of  · the Mac (builder) · Vera: PASS
- 19:18 · Iteration 408 (2026-12-07 19:18): nobody left standing on the metro's rails, and a check t · the Mac (builder) · Vera: PASS
- 19:08 · Iteration 407 (2026-12-07 19:07): people sit, by their own numbers, and get up for what al · the Mac (builder) · Vera: PASS
- 18:57 · Iteration 406 (2026-12-07 18:56): a new car from the README alone, and what the README did · the Mac (builder) · Vera: PASS
- 18:52 · Iteration 405 (2026-12-07 18:52): a gamepad from start to finish, and three menus mended f · the Mac (builder) · Vera: PASS
- 18:46 · Iteration 404 (2026-12-07 18:45): footsteps on every surface, the same on a guest · the Mac (builder) · **Vera: FAIL**
- 18:43 · Windows 143 (2026-12-07 18:42): Stanehollow's station in the village, the pit's platform a · the PC (builder) · **Vera: FAIL**
- 18:34 · Iteration 403 (2026-12-07 18:33): metro trains no longer meet head on in the crossovers at · the Mac (builder) · Vera: PASS
- 18:33 · Iteration 402 (2026-12-07 18:32): every action rebound through the Keys tab and kept, and  · the Mac (builder) · Vera: PASS
- 18:29 · Windows 142 (2026-12-07 18:23): ten walkers at two metres, and the three worst mended · the PC (builder) · Vera: PASS
- 18:17 · Iteration 401 (2026-12-07 18:16): a local model as the builders' helper: the harness is re · the Mac (builder, the sweep covers it)
- 18:11 · Iteration 400 (2026-12-07 18:10): a train hits a person and nothing happens: it passed thr · the Mac (builder) · Vera: PASS
- 18:09 · Iteration 399 (2026-12-07 18:08): the mix, measured as a player hears it: the radio was ov · the Mac (builder) · Vera: PASS
- 18:06 · Iteration 398 (2026-12-07 18:03): seated, and something happens: shot, killed, run over, t · the Mac (builder) · Vera: PASS
- 17:55 · Iteration 397 (2026-12-07 17:55): the PC's watcher did not parse, so the PC stopped; mende · the Mac (builder, the sweep covers it)
- 17:52 · Iteration 396 (2026-12-07 17:52): two metro riders no longer stand inside each other · the Mac (builder) · Vera: PASS
- 17:42 · Iteration 395 (2026-12-07 17:42): every sound file has a use, every use a file, every file · the Mac (builder) · Vera: PASS
- 17:40 · Iteration 394 (2026-12-07 17:40): the sweep's red hours_doors: the tool stood the player 4 · the Mac (builder, the sweep covers it)
- 17:33 · Iteration 393 (2026-12-07 17:33): the country check's rays went past the land to the world · the Mac (builder, the sweep covers it)
- 17:32 · Windows 141 (2026-12-07 17:32): the PC's sessions load only their role's tools too · the PC (builder, the sweep covers it)
- 17:29 · Iteration 392 (2026-12-07 17:29): each session loads only its role's tools: some 27,000 to · the Mac (builder, the sweep covers it)
- 17:28 · Iteration 391 (2026-12-07 17:27): the sweep's `options` red: the platform chimes never fal · the Mac (builder) · Vera: PASS
- 17:20 · Iteration 390 (2026-12-07 17:19): the one-window check counts only the copies it started · the Mac (builder, the sweep covers it)
- 17:19 · Windows 140 (2026-12-07 17:18): effects close and far, and the three worst mended · the PC (builder) · Vera: PASS
- 17:05 · Windows 139 (2026-12-07 17:04): the second recordings read, round corners settled in three · the PC (builder, nothing to test)
- 16:49 · Windows 138 (2026-12-07 16:50): our test windows kept off walaby's screen, by a hook, not  · the PC (builder, the sweep covers it)
- 16:38 · Iteration 389 (2026-12-07 16:37): a turn cap for each role; a session that reaches it hand · the Mac (builder, the sweep covers it)
- 16:37 · Windows 137 (2026-12-07 16:38): the death hang, tried with a window on Windows: not reprod · the PC (builder, the sweep covers it)
- 16:31 · Iteration 388 (2026-12-07 16:29): one command runs the checks a builder names and prints o · the Mac (builder, the sweep covers it)
- 16:29 · Iteration 387 (2026-12-07 16:28): the [F1] list and the how-to card against the input map: · the Mac (builder)
- 16:23 · Iteration 386 (2026-12-07 16:21): the watcher claims and releases the item, so a builder n · the Mac (builder, the sweep covers it)
- 16:16 · Windows 136 (2026-12-07 16:14): a local model on the PC's graphics card, measured against  · the PC (builder, nothing to test)
- 16:14 · Iteration 385 (2026-12-07 16:11): the second game window: nothing in the game starts one,  · the Mac (builder) · **Vera: FAIL**
- 16:08 · Iteration 384 (2026-12-07 16:07): a new player's first minutes: the click into the window  · the Mac (builder) · Vera: PASS
- 16:06 · Iteration 383 (2026-12-07 16:05): a helicopter on a roof stands on what is drawn: the plan · the Mac (builder) · Vera: PASS
- 16:04 · Iteration 382 (2026-12-07 16:01): you can sit on benches: a seat's name every machine work · the Mac (builder) · Vera: PASS
- 16:00 · Windows 135 (2026-12-07 15:58): inside the metro, the train and the bus, day and night, an · the PC (builder) · Vera: PASS
- 15:59 · Iteration 381 (2026-12-07 15:58): the sky check went red: lightning took over the flash op · the Mac (builder, the sweep covers it)
- 15:56 · Iteration 380 (2026-12-07 15:55): the guest's hang after dying: not reproduced in 29 death · the Mac (builder) · Vera: PASS
- 15:40 · Iteration 379 (2026-12-07 15:40): the list "For walaby to try" checked by script: five pla · the Mac (builder) · Vera: PASS
- 15:35 · Iteration 378 (2026-12-07 15:34): the queue lint warns when a builder is tagged high with  · the Mac (builder, the sweep covers it)
- 15:30 · Iteration 377 (2026-12-07 15:29): the sounds check green again: eight new stand-ins given  · the Mac (builder, the sweep covers it)
- 15:18 · Windows 134 (2026-12-07 15:13): fog and storm at five places, and the worst three mended · the PC (builder) · Vera: PASS
- 15:16 · Iteration 376 (2026-12-07 15:15): people on a moving train walk at the car's pace, not the · the Mac (builder) · Vera: PASS
- 15:14 · Iteration 375 (2026-12-07 15:13): objects by rule, job 1: every thing has a record, worked · the Mac (builder)
- 15:12 · Windows 133 (2026-12-07 15:12): a guest's first play, watched: what went wrong, and what t · the PC (builder, nothing to test)
- 15:07 · Iteration 374 (2026-12-07 15:06): the gore switch checked end to end: it held, except for  · the Mac (builder) · Vera: PASS
- 15:00 · Iteration 373 (2026-12-07 15:00): Claude Radio's second story, renumbered from a second 37 · the Mac (builder, the sweep covers it)
- 15:00 · Iteration 372 (2026-12-07 15:00): Claude Radio's second story, "It looked finished" · the Mac (builder, nothing to test) · Vera: PASS
- 14:59 · Iteration 372 (2026-12-07 14:59): cars shrug off kerbs: a blow is split by what it touched · the Mac (builder) · Vera: PASS
- 14:57 · Iteration 371 (2026-12-07 14:57): the roadmap, a draft for walaby before the Discord · the Mac (builder, the sweep covers it)
- 14:56 · Iteration 370 (2026-12-07 14:55): a shot into a hydrant no longer brings the police · the Mac (builder) · Vera: PASS
- 14:54 · Iteration 369 (2026-12-07 14:53): stepping over small things: kerbs, crates, a stair, a be · the Mac (builder) · Vera: PASS
- 14:53 · Iteration 368 (2026-12-07 14:50): a design: what every thing is, what it does and what a p · the Mac (builder, the sweep covers it)
- 14:47 · Windows 132 (2026-12-07 14:47): the bus's real look: a model of its own, lit inside at nig · the PC (builder) · Vera: PASS
- 14:42 · Iteration 367 (2026-12-07 14:42): the how-to card, the title's window and F1's list fit wh · the Mac (builder) · Vera: PASS
- 14:37 · Iteration 366 (2026-12-07 14:36): talk to people: walk up, face them, [T], and they say so · the Mac (builder) · Vera: PASS
- 14:25 · Iteration 365 (2026-12-07 14:16): a train you can see out of and walk through, car to car · the Mac (builder) · Vera: checked (no verdict line)
- 14:19 · Iteration 364 (2026-12-07 14:16): the long drive to every town and back, measured: nothing · the Mac (builder) · Vera: PASS
- 14:17 · Iteration 363 (2026-12-07 14:12): combat and free hands: a key puts the fists and guns awa · the Mac (builder) · Vera: PASS
- 14:13 · Iteration 362 (2026-12-07 14:12): a bus: a service on the streets, stopping at the shelter · the Mac (builder) · **Vera: FAIL**
- 14:01 · Windows 131 (2026-12-07 14:01): a pipeline to read a play session's recording · the PC (builder, the sweep covers it)
- 13:52 · Windows 130 (2026-12-07 13:51): the look of rain on every block, and the worst three mende · the PC (builder) · Vera: PASS
- 13:51 · Iteration 361 (2026-12-07 13:49): the sweep's contributing check green again: five new too · the Mac (builder, the sweep covers it)
- 13:49 · Iteration 360 (2026-12-07 13:49): the manager keeps NOW.md's inboxes short, and reads the  · the Mac (builder, the sweep covers it)
- 13:49 · Iteration 359 (2026-12-07 13:48): an hour on foot with a guest: the soak, and a guest that · the Mac (builder, the sweep covers it)
- 13:44 · Iteration 358 (2026-12-07 13:43): an hour beside the motorway: the traffic holds, and a st · the Mac (builder, the sweep covers it)
- 13:42 · Iteration 357 (2026-12-07 13:42): CONTRIBUTING.md made true again: its commands run in a f · the Mac (builder, the sweep covers it)
- 13:38 · Iteration 356 (2026-12-07 13:29): three guests, thirty minutes of chaos: what they see, wh · the Mac (builder) · Vera: PASS
- 13:29 · Windows 129 (2026-12-07 13:29): models with no far level or no solid: the list, and the wo · the PC (builder) · Vera: PASS
- 13:22 · Windows 128 (2026-12-07 13:22): the far view from five high places: the mill's pool was ol · the PC (builder) · Vera: PASS
- 13:07 · Iteration 355 (2026-12-07 12:59): the water against the bar in the region's own waters: ou · the Mac (builder) · Vera: checked (no verdict line)
- 12:50 · Iteration 354 (2026-12-07 12:50): the crash-class test runs on the airport's runway, on re · the Mac (builder, the sweep covers it)
- 12:47 · Windows 127 (2026-12-07 12:46): ten places at night against the bar, and the worst three m · the PC (builder) · Vera: PASS
- 12:28 · Iteration 353 (2026-12-07 12:26): people wear what the place, the hour and the weather say · the Mac (builder) · Vera: PASS
- 12:26 · Iteration 352 (2026-12-07 12:24): a play overlay on F3 and a play log with F8 marks: frame · the Mac (builder) · Vera: checked (no verdict line)
- 12:21 · Windows 126 (2026-12-07 12:20): Stanehollow's last steps: walked from the street to the tr · the PC (builder) · Vera: PASS
- 12:16 · Iteration 351 (2026-12-07 12:16): gore and ragdolls in the places a fight happens: running · the Mac (builder) · Vera: PASS
- 12:15 · Windows 125 (2026-12-07 12:13): sunrise, noon and sunset across the palette: the dusk sky  · the PC (builder) · Vera: PASS
- 12:12 · Iteration 350 (2026-12-07 12:11): car damage against the bar, every class: two missed blow · the Mac (builder) · Vera: PASS
- 12:06 · Iteration 349 (2026-12-07 12:06): crowds meet a fight: who runs, who watches, who calls th · the Mac (builder) · Vera: PASS
- 12:00 · Windows 124 (2026-12-07 11:59): cars at night and in rain: brake lights, headlight beams i · the PC (builder) · Vera: PASS
- 11:58 · Iteration 348 (2026-12-07 11:58): the quarry's drive against the PC's real parts: every pa · the Mac (builder) · Vera: PASS
- 11:57 · Windows 123 (2026-12-07 11:56): the big map's look: roads by kind, the mill and the pits n · the PC (builder) · Vera: PASS
- 11:41 · Iteration 347 (2026-12-07 11:41): a day in the town, in an hour: sixty game days in Staneh · the Mac (builder, the sweep covers it)
- 11:31 · Iteration 346 (2026-12-07 11:29): the police one star to five in the city and in Staneholl · the Mac (builder) · Vera: PASS
- 11:28 · Windows 122 (2026-12-07 11:27): people's clothes by place and hour, in data, with the code · the PC (builder) · Vera: PASS
- 11:12 · Windows 121 (2026-12-07 11:10): the quarry's machines get their moving parts, named for th · the PC (builder) · Vera: PASS
- 11:09 · Iteration 345 (2026-12-07 11:09): fists, a bat and a knife against the bar: the people you · the Mac (builder) · Vera: PASS
- 11:05 · Iteration 344 (2026-12-07 11:01): the metro's platforms speak in words and chimes: a train · the Mac (builder) · Vera: PASS
- 10:52 · Windows 120 (2026-12-07 10:50): the five weakest blocks in the town, by picture, and mende · the PC (builder) · Vera: PASS
- 10:37 · Iteration 343 (2026-12-07 10:36): the quarry's machines: the crane, the crusher and the be · the Mac (builder) · Vera: PASS
- 10:35 · Iteration 342 (2026-12-07 10:35): fire and explosions among a crowd of 300 for ten minutes · the Mac (builder) · Vera: PASS
- 10:34 · Windows 119 (2026-12-07 10:34): South Ditch's stair out of the street, and a check that no · the PC (builder) · Vera: PASS
- 10:29 · Windows 118 (2026-12-07 10:27): the mill village at night, clear and in rain: lamps, lante · the PC (builder) · Vera: PASS
- 10:29 · Iteration 341 (2026-12-07 10:19): hand-play proof: a guest walks, fights, drives, takes a  · the Mac (builder) · Vera: PASS
- 10:19 · Iteration 340 (2026-12-07 10:19): people get out of the way: of a car, a plane at head hei · the Mac (builder) · Vera: PASS
- 10:12 · Iteration 339 (2026-12-07 10:11): nothing stands in a lane: a check of every road, which f · the Mac (builder) · Vera: PASS
- 09:53 · Iteration 338 (2026-12-07 09:51): pop-in while driving: the city's squares were never it;  · the Mac (builder) · Vera: PASS
- 09:51 · Iteration 337 (2026-12-07 09:50): every key a modder can set, written down, and a check th · the Mac (builder, the sweep covers it)
- 09:51 · Windows 117 (2026-12-07 09:48): the wet city across materials: in a storm nothing was wet  · the PC (builder) · Vera: PASS
- 09:50 · Iteration 336 (2026-12-07 09:49): photo mode: P hides the HUD, a camera on a leash, the ho · the Mac (builder) · Vera: PASS
- 09:41 · Iteration 335 (2026-12-07 09:36): the sound of each place: the mill, the quarry, a metro p · the Mac (builder) · Vera: PASS
- 09:37 · Windows 116 (2026-12-07 09:30): the ground round the mill: a teleport put you under it · the PC (builder) · Vera: PASS
- 09:35 · Iteration 334 (2026-12-07 09:35): guests joining and leaving, twenty in ten minutes: two t · the Mac (builder) · Vera: PASS
- 09:27 · Iteration 333 (2026-12-07 09:24): a check that every place you can walk is solid: the mill · the Mac (builder) · Vera: PASS
- 09:24 · Iteration 332 (2026-12-07 09:24): the trains check stood on the street, not on the platfor · the Mac (builder, the sweep covers it)
- 09:19 · Iteration 331 (2026-12-07 09:19): the game's words and options, read as a new player: the  · the Mac (builder) · Vera: PASS
- 09:17 · Iteration 330 (2026-12-07 09:16): a broken mod does not break the game · the Mac (builder) · Vera: PASS
- 09:09 · Iteration 329 (2026-12-07 09:07): an old save in a new build: the world file's version rul · the Mac (builder) · Vera: PASS
- 09:08 · Iteration 328 (2026-12-07 09:07): the helicopter's uneven frames were the trains under it: · the Mac (builder) · **Vera: FAIL**
- 09:05 · Iteration 327 (2026-12-07 09:04): the manager keeps the slots fed when Claudia is not look · the Mac (builder, the sweep covers it)
- 09:02 · Iteration 326 (2026-12-07 09:01): every car, one table: the ambulance was the van, the pol · the Mac (builder) · Vera: PASS
- 08:55 · Iteration 325 (2026-12-07 08:53): weather WS9: everything at once in a storm, and a guest  · the Mac (builder) · Vera: PASS
- 08:55 · Windows 115 (2026-12-07 08:54): the old quarry from the rim: the conveyor ran through the  · the PC (builder) · Vera: PASS
- 08:53 · Iteration 324 (2026-12-07 08:52): the HUD shows only what is relevant: no weapon bar at th · the Mac (builder) · Vera: PASS
- 08:46 · Iteration 323 (2026-12-07 08:45): every weapon, one table: three guns carried alike, and n · the Mac (builder) · Vera: PASS
- 08:45 · Iteration 322 (2026-12-07 08:44): aircraft against the bar: a roof, a hard landing, a buil · the Mac (builder) · Vera: PASS

## Failed or stalled

- Stopped: mac, 08:34: cannot fast-forward; a human decides (CLAUDE.md, Two machines)
- Watchers on this Mac: mac running (pid 14494), mac2 running (pid 7582), mac3 running (pid 2400), mac4 running (pid 7584), mac5 running (pid 2492), mac6 running (pid 7586). The PC's cannot be seen from here.

## Cost today (list price)

- Ada (fable, mac): $8.60
- Ada (fable, pc): $5.96
- Bea (opus, mac): $39.01
- Bea (opus, pc): $40.26
- Bea (sonnet, mac): $1.80
- Bea (sonnet, pc): $0.51
- Dot (sonnet, mac): $0.58
- Vera (opus, mac): $9.93
- In all: $106.66, of which Fable $14.56. (The PC's, from the lines its watcher posts under "Back to Claudia"; chats are not counted.)

## The plan's budget

- Weekly, all models: about 31.0% used (last reading 2026-12-08 08:39); today's share 13.1% (5.0 days to the reset, 10% kept back), spent 6.0% ($106.66); rate 0.058% a dollar, measured from 199 readings.
- Weekly, Fable: about 4.0% used (last reading 2026-12-08 04:32); today's share 17.8% (5.0 days to the reset, 10% kept back), spent 2.0% ($14.56); rate 0.183% a dollar, measured from 5 readings.
- Resets 2026-12-12 22:59. `python3 tools/manage.py gate <role>` holds a session when its share for today is spent; walaby's `!` items, mail and the verifier always go.

<!-- budget {"all": {"days": 4.96, "last_reading": "2026-12-08 08:39", "rate": 0.0576, "share": 13.11, "source": "measured from 199 readings", "spent": 6.0, "usd_today": 106.66, "week": 31.0}, "day": "2026-12-08", "fable": {"days": 4.96, "last_reading": "2026-12-08 04:32", "rate": 0.183, "share": 17.75, "source": "measured from 5 readings", "spent": 2.0, "usd_today": 14.56, "week": 4.0}, "reserve": 10.0, "reset": "2026-12-12 22:59"} -->

## Process (today since 00:00, measured to the newest commit, 08:38)

- **Mac**: 255 min idle with an item it may take in the queue, of 519 min watched (longest 197 min, from 04:33)
- **Mac 2**: 55 min idle with an item it may take in the queue, of 519 min watched (longest 52 min, from 06:59)
- **Mac 3**: 122 min idle with an item it may take in the queue, of 519 min watched (longest 120 min, from 05:52)
- **Mac 4**: 8 min idle with an item it may take in the queue, of 519 min watched (longest 7 min, from 07:45)
- **Mac 5**: 2 min idle with an item it may take in the queue, of 519 min watched (longest 1 min, from 00:00)
- **Mac 6**: 196 min idle with an item it may take in the queue, of 519 min watched (longest 119 min, from 05:52)

Items unclaimed over 10 minutes after they were queued: 101 today. Of them, the next item for a slot for over 10 minutes while that slot was free, no session running and no claim in hand (16; the longest first, ten shown; the PC's sessions cannot be seen from here, only its claims):

- PC 44. A block for the new city: a cemetery (slot 4): queued 23:55, still waiting, 522 min unclaimed, **519 min of them next for a free slot**
- PC 43. A block for the new city: a college hall (slot 3): queued 23:55, still waiting, 522 min unclaimed, **519 min of them next for a free slot**
- Mac 247. The sweep: `town_day` went red (slot 1): queued 04:29, still waiting, 248 min unclaimed, **197 min of them next for a free slot**
- Mac 260. People walking to the bus's door are flung, then the held mend for the (slot 6): queued 05:51, taken 08:34, 163 min unclaimed, **119 min of them next for a free slot**
- Mac 261. Checks whose guest prints no summary are red in the sweep (slot 3): queued 05:51, taken 08:33, 161 min unclaimed, **119 min of them next for a free slot**
- PC 14. Study: read what the recordings give (slot 1): queued 02:02, taken 07:58, 356 min unclaimed, **104 min of them next for a free slot**
- PC 263. The watcher brings in walaby's photos and lag files by itself (slot 1): queued 06:58, taken 07:55, 56 min unclaimed, **52 min of them next for a free slot**
- Mac 264. A note beside each photo: where, when, and how the game was running (slot 2): queued 06:58, taken 07:56, 58 min unclaimed, **51 min of them next for a free slot**
- Mac 259. `weathers_people`: P1 reads a stale number, and a walker is taken off  (slot 6): queued 02:01, taken 04:19, 138 min unclaimed, **43 min of them next for a free slot**
- Mac 248. The people, deeper: what makes the town's people feel alive, against t (slot 1): queued 23:55, taken 03:41, 226 min unclaimed, **35 min of them next for a free slot**

Sessions that ended without a landed entry (19 of 19 builder and architect sessions on the Mac):

- Mac, 02:06-02:36, builder: A lag recorder that is always on: every hitch and slow stretch written down ...
- Mac, 03:30-03:41, architect: The people, deeper: what makes the town's people feel alive, against the bar, ...
- Mac, 03:42-04:04, builder: The police and guns: a shot seen gives a star, they fire only at the armed ...
- Mac, 04:21-04:32, architect: An economy: where money comes from and where it goes
- Mac, 07:49-08:19, builder: The sweep: `world` went red
- Mac 2, 07:50-07:56, builder: A note beside each photo: where, when, and how the game was running
- Mac 2, 07:57-08:21, builder: Flying over the motorway, cars vanish as you come near them
- Mac 3, 00:00-00:02, builder: The Discord kit: every channel and its text, for walaby to paste in
- Mac 3, 00:03-00:06, builder: The changelog: each pushed build's headline posted to the Discord
- Mac 3, 07:51-08:33, builder: Checks whose guest prints no summary are red in the sweep
- Mac 4, 00:00-00:38, builder: The game on a slow machine
- Mac 4, 07:51-08:39, builder: Freezes of half a second as the city builds squares, riding the bus: find the ...
- Mac 5, 00:00-00:20, builder: A gentle kerb blew the van up
- Mac 6, 00:01-00:19, builder: The sweep reads a guest's failed check as a pass, and the footsteps check's ...
- Mac 6, 00:23-01:02, builder: The bus touches a rider who has just got off, then stands still
- Mac 6, 01:42-02:28, builder: The bus hits cars, and `--bus-break=air` does not make its check fail
- Mac 6, 02:29-02:47, builder: `--folk` fails now that it parses again, and the sweep never ran it
- Mac 6, 03:30-04:19, builder: `weathers_people`: P1 reads a stale number, and a walker is taken off in a ...
- Mac 6, 07:50-08:34, builder: People walking to the bus's door are flung, then the held mend for the walker ...

Cost per landed item (list price, sessions only; chats are not counted):

- The Mac: $56.26 over 20 landed Iteration entries: $2.81 each, of which builders and architects $2.29 each
- The PC: $46.74 over 11 landed Windows entries: $4.25 each, of which builders and architects $4.25 each

## Loose ends (DEVLOG entries of the last 24 hours: what is left, waits or is for later, and no queue, Waiting or Held line names it)

- Iteration 323 (2026-12-07 08: Raising the loft would change how every shot arcs, so that is left for walaby to say (below).
- Iteration 341 (2026-12-07 10: **H6 metro**: on the Ditch line's platform at Yards, it waits for a train with its doors open and walks in.
- Iteration 345 (2026-12-07 11: `tools/handplay.gd` H2, a guest's view: after the guest's three clicks the host waits for the person to be up again, has them block a blow from in front, and tells the guest.
- Windows 121 (2026-12-07 11: a `Model` child would stand still where the stand-in moves, so it is left for when the lever can throw a model's handle (a small change in the Mac's `sluice.gd`: find `Model/Handle`).
- Windows 123 (2026-12-07 11: Headless the whole map has 6 labels: its sheet is smaller, so the Old Hole's name waits for a closer view, as it should.
- Windows 124 (2026-12-07 11: **Wipers**: no car model has the `wiper_l` and `wiper_r` parts that `core/vehi ... That is left for an item of its own.
- Iteration 362 (2026-12-07 14: At each shelter it pulls in, opens its doors for at least five seconds, lets people off, waits for the people at the stop to walk to the door and get on, and carries on.
- Iteration 362 (2026-12-07 14: There are no timetables or headways, no bus numbers or signs, no stop names on the shelters, and nobody waits for a particular line.
- Iteration 379 (2026-12-07 15: `tools/try_list.gd` (`-- --host --trylist --map=base:region`), a check of its own: it stands the player at each place the list gives, waits for the squares round it to build, finds the thing the line names in the live world and measures it 
- Iteration 405 (2026-12-07 18: **Mended: the options' tabs could not be changed with a pad.** The pad's focus ... Not while the Keys tab waits for a button to bind.
- Windows 155 (2026-12-08 02: It is not this item's, and is left for whoever owns the trains' README.
- Iteration 455 (2026-12-08 03: **Kinds with rules of their own** (a playtester's idea for later: a handful of vampires, by night): a kind's file may carry its own reactions, errands, traits, hours and a most-at-once, and one answer, `ask`, hands a verb the core lacks to 
- Iteration 455 (2026-12-08 03: if it cannot, job 1 says so and the first pose waits for the PC.
- Iteration 458 (2026-12-08 04: the form holds fares, a bus's route and piecework at the quarry for later.

Claudia queues each one or says why not.
