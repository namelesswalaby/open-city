Written 2026-12-07 20:47 by `tools/manage.py` from `origin/main` (887dd57), the watch logs and the cost logs. Generated: never edit or merge it; the Mac is its only writer.

**On your phone:** https://namelesswalaby.github.io/open-city/status.html (the same report, reloading itself every minute)

# Status

## For you

### Can you play on the PC now?

- **You are playing**: 1 game window on the PC is yours (no session starts the game while yours is open)

### Waiting on your eye (`NOW.md`, "For walaby to try")

- Nothing waits on you.

### Questions for you (the DEVLOG's "Questions for walaby", newest first; the default is taken if you say nothing)

- **Should a person still be able to carry a dumpster?**. Default: both, by a rule "Strong hands" in the rules panel, **on** as shipped, so nothing you have now is taken away; switched off, the weights count.
- **Should firing a gun where the police see it raise wanted, even at scenery?**. Default: no, as now.
- **Should a shotgun hurt someone sitting in a car?**. Default: as it is until you say.
- **Should the police shoot at someone unarmed at two stars?**. Default: as it is (`shoot_level` 2 in `mods/base/police/response.json`); a mod can set it to 3.
- **Money, so that being caught costs something?**. Default: none until you say so, and an arrest stays a trip back.
- **Weather: six things that are yours to say**. Default: as written until you have played it; every number is in a file, and a host can hold any weather from the rules.
- **Old commits hold private things, already published**. Default: nothing is rewritten; the commits are listed by hash in `docs/release_readiness.md`, the text is not repeated.
- **The `.uid` files: commit them, in one step on both machines**. Default: Claudia queues it as one item: the PC deletes its untracked `.uid` files, the Mac commits its own, the PC pulls.
- And 62 older ones in the DEVLOG.

## Who is doing what

- **Mac** · idle, nothing queued for it
- **Mac 2** · Bea · Bus routes are not on the map, and E at a bus door steals the bus (a playtester, clip 18:55: "you ... · since 20:32
- **Mac 3** · Bea · No way between metro cars: a gangway (a playtester, clip 13:09: "I can't get into a different train ... · since 20:41
- **Mac 4** · Bea · Footsteps and the city's air get a volume each; the air's is called "Ambience" (walaby, playing, ... · since 20:45
- **Mac 5** · Bea · The motorbike: a wheelie key and a gentler lean (a playtester, clip 18:55: "pressing control or ... · since 20:38
- **Mac 6** · Bea · The runabout drops the frame rate badly, even standing near it (a playtester, clip 18:55: "why is ... · since 20:21
- **PC** · Bea · Stuck in a Stanehollow cottage's wall; the mill village's church has no inside · since 20:29
- **PC 2** · idle: nothing queued since 20:04

## Idle now (item 153: the pool is fed from `tools/pool_seed.md` when a slot sits idle over 10 min; 3 lines left in it)

- **Mac**: busy · idle since 20:47 (its last session ended)
- **Mac 2**: busy · in hand: Bus routes are not on the map, and E at a bus door steals ...
- **Mac 3**: busy · in hand: No way between metro cars: a gangway (a playtester, clip ...
- **Mac 4**: busy · in hand: Footsteps and the city's air get a volume each; the air's ...
- **Mac 5**: busy · in hand: The motorbike: a wheelie key and a gentler lean (a ...
- **Mac 6**: busy · in hand: The runabout drops the frame rate badly, even standing near ...
- **PC**: busy · in hand: Stuck in a Stanehollow cottage's wall; the mill village's ...
- **PC 2**: **idle 43 min** · idle since 20:04 (heartbeat 20:40)

**Next for the Mac:** [vera] Check Iteration 426 (2026-12-07 20: 37): a pick on the map is a place to  · [vera] Check Iteration 427 (2026-12-07 20: 38): metro trains stand square at the · [vera] Check Iteration 425 (2026-12-07 20: 36): the handbrake drifts: counter-st · [vera] Check Iteration 422 (2026-12-07 20: 26): a first play is told what it was

**Next for the PC:** [bea] Stuck in a Stanehollow cottage's wall; and the mill village's church has n · [bea] The updater's window: text cut off at the bottom, and "a newer version" sa · [bea] `tools/quarry_station.gd` hangs after its pictures when run with a window  · [bea] A wide gap between platform and train, and South Ditch's underground platf

**The pool** (work any idle slot may take, `tools/pool.py`): 0 lines (the Mac's 0, the PC's 0): empty, so an idle slot waits for Claudia. Today 85 pool sessions took up 2474 min a slot would have sat idle (the Mac 1961, the PC 513).

**NOW.md's size:** 303 KB at the last look (2026-12-07 19:56); over 250 KB the inbox lines older than 8 hours go to `docs/archive/` (`tools/trim_inbox.py`), looked at every 6 hours: that look moved 123 lines, leaving 206 KB.

**The sweep:** none saved yet (`caffeinate -i tools/sweep.sh` in the main folder).

## Needs walaby

- A verifier's report: 2026-12-06 17:40 · Vera, verifier (opus, medium), on the Mac · **A TEST FAILED** VERDICT: FAIL: the full `--bake --map=base:region` crashes in K5 in 3 runs out of 3, so it never prints `BAKE: PASS (
- A verifier's report: 2026-12-06 18:39 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: not verified. No test was run, because walaby's game window was open the whole session. Nothing in the 
- A verifier's report: 2026-12-06 18:41 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: not verified. walaby's windowed game (`.test/pack/OpenCity/OpenCity.exe`, pid 44436) was open for my wh
- A verifier's report: 2026-12-06 18:45 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: not run. Windows 74 could not be checked, because walaby's game was open the whole session. · Report on
- A verifier's report: 2026-12-06 20:28 · Vera, verifier (opus, medium), on the Mac · **A TEST FAILED** VERDICT: FAIL: the two-copy test crashes both copies (FATAL, signal 5) in `core/baked.gd:821` `load_file`, reading a 
- A verifier's report: 2026-12-07 00:42 · Vera, verifier (opus, medium), on the Mac · **A TEST FAILED** VERDICT: FAIL: the two-copy test (`tools/test.ps1`) now fails at "bot drove the parked car": the new 20 m car reach r
- A verifier's report: 2026-12-07 08:29 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: not verified. A copy of the game with a window was open the whole session, so I ran no test. Nothing br
- A verifier's report: 2026-12-07 19:02 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: the windowed `quarry_station` run never finishes. All 11 verdicts pass and the 4 town pictures are save

## Needs Claudia

- Queue warning: high effort with no reason given: 0 line(s)

## Needs attention

- Nothing: no check went red at the last sweep.

## In hand

- Mac 6 · item 229: The runabout drops the frame rate badly, even standing near  · since 20:21
- PC · item 218: Stuck in a Stanehollow cottage's wall; the mill village's ch · since 20:30
- Mac 2 · item 230: Bus routes are not on the map, and E at a bus door steals th · since 20:32
- Mac 5 · item 227: The motorbike: a wheelie key and a gentler lean (a playteste · since 20:38
- Mac 3 · item 224: No way between metro cars: a gangway (a playtester, clip 13: · since 20:41
- Mac 4 · item 238: Footsteps and the city's air get a volume each; the air's is · since 20:45

## Landed (the last 24 hours, newest first; Vera's verdict where she has checked it)

- 20:47 · Iteration 428 (2026-12-07 20:46): the bus's side doors are for riding, its driver's door f · the Mac (builder)
- 20:39 · Iteration 427 (2026-12-07 20:38): metro trains stand square at the platforms; cars on the  · the Mac (builder)
- 20:38 · Iteration 426 (2026-12-07 20:37): a pick on the map is a place to walk to; teleporting is  · the Mac (builder)
- 20:37 · Iteration 425 (2026-12-07 20:36): the handbrake drifts: counter-steer holds the tail out a · the Mac (builder)
- 20:33 · Iteration 424 (2026-12-07 20:33): the sweep's selftest was red since Iteration 402: its ru · the Mac (builder, the sweep covers it)
- 20:31 · Iteration 423 (2026-12-07 20:31): mod hour, new people with their own nerve and temper · the Mac (builder) · Vera: PASS
- 20:26 · Iteration 422 (2026-12-07 20:26): a first play is told what it was not: health always on t · the Mac (builder)
- 20:20 · Iteration 421 (2026-12-07 20:20): people keep out of the driving lanes, and a car that fin · the Mac (builder)
- 20:07 · Iteration 420 (2026-12-07 20:07): the pacing goal counted two test items as open fixes · the Mac (builder, the sweep covers it)
- 20:06 · Iteration 419 (2026-12-07 20:05): the window opens maximized and remembers, and a "Text si · the Mac (builder) · Vera: PASS
- 20:02 · Windows 146 (2026-12-07 19:58): lit windows get lamps of their own, and the shops light up · the PC (builder) · Vera: PASS
- 20:01 · Iteration 418 (2026-12-07 20:00): the metro's benches are seats: you sit on a moving train · the Mac (builder) · Vera: PASS
- 19:58 · Iteration 417 (2026-12-07 19:58): mod hour, a new weapon from the README alone · the Mac (builder)
- 19:48 · Iteration 416 (2026-12-07 19:48): the goal for pacing is tonight's playtest fixes, not a p · the Mac (builder, the sweep covers it)
- 19:47 · Iteration 415 (2026-12-07 19:46): metro riders stand on the floor in the door bays, not fl · the Mac (builder) · Vera: PASS
- 19:46 · Iteration 414 (2026-12-07 19:46): flat out until the week reaches 40%, paced after · the Mac (builder, the sweep covers it)
- 19:43 · Windows 145 (2026-12-07 19:41): Stanehollow lit at night, the station and the halt lit, th · the PC (builder) · Vera: PASS
- 19:40 · Iteration 413 (2026-12-07 19:39): the rain sounded like "diamonds falling": now a pink was · the Mac (builder)
- 19:33 · Iteration 412 (2026-12-07 19:33): walking into people nudges them aside; a run knocks them · the Mac (builder) · Vera: PASS
- 19:30 · Iteration 411 (2026-12-07 19:29): one offer at a time: cars, boards, seats and talk choose · the Mac (builder) · Vera: PASS
- 19:27 · Iteration 410 (2026-12-07 19:25): a guest standing still in a train was seen walking and j · the Mac (builder)
- 19:24 · Windows 144 (2026-12-07 19:20): where the squares meet, measured over the whole map, and t · the PC (builder) · Vera: PASS
- 19:21 · Iteration 409 (2026-12-07 19:17): one key no longer throws the pilot and passenger out of  · the Mac (builder) · Vera: PASS
- 19:18 · Iteration 408 (2026-12-07 19:18): nobody left standing on the metro's rails, and a check t · the Mac (builder)
- 19:08 · Iteration 407 (2026-12-07 19:07): people sit, by their own numbers, and get up for what al · the Mac (builder) · Vera: PASS
- 18:57 · Iteration 406 (2026-12-07 18:56): a new car from the README alone, and what the README did · the Mac (builder) · Vera: PASS
- 18:52 · Iteration 405 (2026-12-07 18:52): a gamepad from start to finish, and three menus mended f · the Mac (builder) · Vera: PASS
- 18:46 · Iteration 404 (2026-12-07 18:45): footsteps on every surface, the same on a guest · the Mac (builder)
- 18:43 · Windows 143 (2026-12-07 18:42): Stanehollow's station in the village, the pit's platform a · the PC (builder) · **Vera: FAIL**
- 18:34 · Iteration 403 (2026-12-07 18:33): metro trains no longer meet head on in the crossovers at · the Mac (builder) · Vera: PASS
- 18:33 · Iteration 402 (2026-12-07 18:32): every action rebound through the Keys tab and kept, and  · the Mac (builder)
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
- 14:54 · Iteration 369 (2026-12-07 14:53): stepping over small things: kerbs, crates, a stair, a be · the Mac (builder)
- 14:53 · Iteration 368 (2026-12-07 14:50): a design: what every thing is, what it does and what a p · the Mac (builder, the sweep covers it)
- 14:47 · Windows 132 (2026-12-07 14:47): the bus's real look: a model of its own, lit inside at nig · the PC (builder) · Vera: PASS
- 14:42 · Iteration 367 (2026-12-07 14:42): the how-to card, the title's window and F1's list fit wh · the Mac (builder) · Vera: PASS
- 14:37 · Iteration 366 (2026-12-07 14:36): talk to people: walk up, face them, [T], and they say so · the Mac (builder) · Vera: PASS
- 14:25 · Iteration 365 (2026-12-07 14:16): a train you can see out of and walk through, car to car · the Mac (builder) · Vera: checked (no verdict line)
- 14:19 · Iteration 364 (2026-12-07 14:16): the long drive to every town and back, measured: nothing · the Mac (builder) · Vera: PASS
- 14:17 · Iteration 363 (2026-12-07 14:12): combat and free hands: a key puts the fists and guns awa · the Mac (builder) · Vera: PASS
- 14:13 · Iteration 362 (2026-12-07 14:12): a bus: a service on the streets, stopping at the shelter · the Mac (builder)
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
- 12:16 · Iteration 351 (2026-12-07 12:16): gore and ragdolls in the places a fight happens: running · the Mac (builder)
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
- 08:46 · Iteration 323 (2026-12-07 08:45): every weapon, one table: three guns carried alike, and n · the Mac (builder)
- 08:45 · Iteration 322 (2026-12-07 08:44): aircraft against the bar: a roof, a hard landing, a buil · the Mac (builder)
- 08:38 · Iteration 321 (2026-12-07 08:38): boats and the water against the bar: the mill's pool was · the Mac (builder)
- 08:32 · Iteration 320 (2026-12-07 08:31): the metro under load: fewer trains so they keep apart on · the Mac (builder)
- 08:27 · Windows 114 (2026-12-07 08:26): the mill's works: a gate, a wheel, a shaft, a belt and the · the PC (builder) · Vera: PASS
- 08:25 · Windows 113 (2026-12-07 08:24): the metro's boards written on their panels, not in the air · the PC (builder) · **Vera: FAIL**
- 08:19 · Iteration 319 (2026-12-07 08:19): Stanehollow lived in: nobody lived there, worked there o · the Mac (builder)
- 08:16 · Windows 112 (2026-12-07 08:15): Stanehollow at dusk and in rain: its windows lit, its cros · the PC (builder) · Vera: PASS
- 08:11 · Iteration 318 (2026-12-07 08:11): weather WS7: lightning, the same strikes on host and gue · the Mac (builder)
- 08:01 · Iteration 317 (2026-12-07 08:01): the morning list brought up to date: what to try first · the Mac (builder, the sweep covers it)
- 07:57 · Iteration 316 (2026-12-07 07:57): the mill's drive: the sluice turns the gate, the wheel,  · the Mac (builder) · Vera: PASS
- 07:50 · Windows 111 (2026-12-07 07:47): the mill village looked at as a whole, and the biggest fiv · the PC (builder) · Vera: PASS
- 07:48 · Iteration 315 (2026-12-07 07:47): the middle from the air: a fifth of the draw calls were  · the Mac (builder) · Vera: PASS
- 07:43 · Windows 110 (2026-12-07 07:41): weather looks, the other three asks: the sky under cloud,  · the PC (builder) · Vera: PASS
- 07:41 · Iteration 314 (2026-12-07 07:41): weather WS8: wipers, spray, the roof's question, and the · the Mac (builder) · Vera: PASS
- 07:36 · Iteration 313 (2026-12-07 07:36): weather WS4: grip, a stop a third longer in the rain, th · the Mac (builder) · Vera: PASS
- 07:35 · Iteration 312 (2026-12-07 07:33): weather WS6: the sound of rain, wind and thunder · the Mac (builder) · Vera: PASS
- 07:33 · Iteration 311 (2026-12-07 07:32): homes on the map played end to end; nobody could walk in · the Mac (builder) · Vera: PASS
- 07:28 · Windows 109 (2026-12-07 07:27): weather looks, the first four asks: rain that stops at roo · the PC (builder) · Vera: PASS
- 07:25 · Iteration 310 (2026-12-07 07:24): a world saved and read back keeps the hour, the trains a · the Mac (builder)
- 07:20 · Iteration 309 (2026-12-07 07:19): weather WS5: people: fewer on foot, umbrellas, a doorway · the Mac (builder)
- 07:08 · Iteration 308 (2026-12-07 07:04): weather WS3: the keeper, the light, the haze, and what t · the Mac (builder)
- 07:03 · Windows 108 (2026-12-07 07:02): the mill's motor room, the tower's first floor on the shor · the PC (builder) · Vera: PASS
- 07:03 · Iteration 307 (2026-12-07 07:02): `--homedoor` V11 was a guest started without its secret; · the Mac (builder, the sweep covers it)
- 06:18 · Iteration 306 (2026-12-07 06:18): the sweep's red `lines`: the lore rule left off the tool · the Mac (builder, the sweep covers it)
- 05:07 · Iteration 305 (2026-12-07 05:07): the sweep's red `walkabout`: a check written before cars · the Mac (builder, the sweep covers it)
- 04:14 · Windows 107 (2026-12-07 04:14): the metro, P5: the Ditch Line's story, and a station's sym · the PC (builder) · Vera: PASS
- 04:09 · Iteration 304 (2026-12-07 04:08): the sweep's red `contributing`: the tools written since  · the Mac (builder, the sweep covers it)
- 04:04 · Iteration 303 (2026-12-07 04:03): the sweep's red `haze`: the far sheet's skirt reaches th · the Mac (builder) · Vera: PASS
- 03:59 · Iteration 302 (2026-12-07 03:58): the sweep's red `land`: the Python copy learns the bare  · the Mac (builder, the sweep covers it)
- 03:52 · Windows 106 (2026-12-07 03:51): the sweep's red `tighten`: the Old Pit's track over its ow · the PC (builder) · Vera: PASS
- 03:49 · Iteration 301 (2026-12-07 03:48): the sweep's red models check: the tunnel's two models re · the Mac (builder) · Vera: PASS
- 03:42 · Windows 105 (2026-12-07 03:42): the metro, P4: the car's model · the PC (builder) · Vera: PASS
- 03:31 · Iteration 300 (2026-12-07 03:31): weather WS2: the sums, the files, the two rules and the  · the Mac (builder) · Vera: PASS
- 03:02 · Windows 104 (2026-12-07 03:01): Stanehollow, step 7: the farm and the walled fields; T1 tu · the PC (builder) · Vera: PASS
- 02:43 · Windows 103 (2026-12-07 02:41): Stanehollow, step 5: the chapel, its graveyard and the man · the PC (builder) · Vera: PASS
- 02:41 · Iteration 299 (2026-12-07 02:40): car crashes, fire and bursts against the bar: a hard kno · the Mac (builder) · Vera: PASS
- 02:38 · Iteration 298 (2026-12-07 02:37): the sweep's red options check: two bells that no slider  · the Mac (builder) · Vera: PASS
- 02:33 · Iteration 297 (2026-12-07 02:33): gore against the bar: a car now hurts people, and blaste · the Mac (builder) · Vera: PASS
- 02:26 · Iteration 296 (2026-12-07 02:23): the metro, L10: one ride from the Yards to the quarry, a · the Mac (builder) · Vera: PASS
- 02:20 · Iteration 295 (2026-12-07 02:20): the police against the bar: roadblocks, sight, and a lev · the Mac (builder) · Vera: PASS
- 02:12 · Iteration 294 (2026-12-07 02:11): the crowd at scale: 350 people hold 60 frames, the top s · the Mac (builder) · Vera: PASS
- 02:09 · Windows 102 (2026-12-07 02:08): player homes on the map, three cottages and the houseboat  · the PC (builder) · Vera: PASS
- 02:04 · Windows 101 (2026-12-07 02:05): Stanehollow, step 3: the stone rows, on their seven square · the PC (builder) · Vera: PASS
- 02:00 · Iteration 293 (2026-12-07 01:59): the sweep, end to end: can every check still go red? · the Mac (builder, the sweep covers it)
- 01:58 · Iteration 292 (2026-12-07 01:58): the people's day T8a: people come out of doors at closin · the Mac (builder) · Vera: PASS
- 01:56 · Iteration 291 (2026-12-07 01:55): weather WS1: the day's number and the seed · the Mac (builder) · Vera: PASS
- 01:54 · Iteration 290 (2026-12-07 01:52): falls, drowning and a car's burst, measured against the  · the Mac (builder) · Vera: PASS
- 01:52 · Iteration 289 (2026-12-07 01:51): the people's day T8b: a keeper in a shop, breaking in, a · the Mac (builder) · Vera: PASS
- 01:45 · Windows 100 (2026-12-07 01:44): the metro's quarry branch on the map, and Stanehollow Quar · the PC (builder)
- 01:43 · Iteration 288 (2026-12-07 01:40): the people's day T8c: the shift change, and roof lights  · the Mac (builder)
- 01:40 · Windows 99 (2026-12-07 01:40): the metro's open stations, Yards and College Hill: platform · the PC (builder) · Vera: PASS
- 01:34 · Iteration 287 (2026-12-07 01:33): weather: rain, fog, wet roads, thunder (a design; nothin · the Mac (architect, the sweep covers it)
- 01:23 · Iteration 286 (2026-12-07 01:23): the people's day T6: the drunk · the Mac (builder) · Vera: PASS
- 01:21 · Iteration 285 (2026-12-07 01:20): release readiness: an honest list of what is missing, no · the Mac (builder, the sweep covers it)
- 01:19 · Iteration 284 (2026-12-07 01:18): the people's day T7: cruisers among the traffic, and a p · the Mac (builder) · Vera: PASS
- 01:17 · Iteration 283 (2026-12-07 01:17): every control can be rebound, and the change is kept · the Mac (builder) · Vera: PASS
- 01:07 · Iteration 282 (2026-12-07 01:06): the big map shows the metro, the quarry and the homes ta · the Mac (builder) · Vera: PASS
- 01:01 · Windows 98 (2026-12-07 00:58): Stanehollow's pit: the bench, the crane, the slip, the Leap · the PC (builder) · Vera: PASS
- 01:01 · Iteration 281 (2026-12-07 01:00): the two-copy test's bot walks up to the parked car; the  · the Mac (builder) · Vera: PASS
- 01:00 · Iteration 280 (2026-12-07 00:58): the pad: can every action be done on a gamepad? · the Mac (builder) · Vera: PASS
- 00:59 · Iteration 279 (2026-12-07 00:58): every sound measured: there, not silent, not clipped, le · the Mac (builder) · Vera: PASS
- 00:58 · Iteration 278 (2026-12-07 00:57): the people's day T3: traffic by the hour · the Mac (builder) · Vera: PASS
- 00:50 · Iteration 277 (2026-12-07 00:48): a modder's first hour: the example mod made whole, and w · the Mac (builder) · Vera: PASS
- 00:48 · Iteration 276 (2026-12-07 00:47): the people's day T4: where people are, the draw and the  · the Mac (builder) · Vera: PASS
- 00:46 · Iteration 275 (2026-12-07 00:44): a thirty-minute soak: what grows, and the people's memor · the Mac (builder) · Vera: PASS
- 00:44 · Iteration 274 (2026-12-07 00:43): the metro L8: people aboard, the police on the platform  · the Mac (builder) · Vera: PASS
- 00:43 · Windows 97 (2026-12-07 00:42): a block for the new city: a shopping mall, its store, its u · the PC (builder) · Vera: PASS
- 00:41 · Iteration 273 (2026-12-07 00:40): the people's day T2: people on foot by the hour · the Mac (builder) · Vera: PASS
- 00:36 · Iteration 272 (2026-12-07 00:35): the people's day T5: shops open and shut · the Mac (builder) · Vera: PASS
- 00:26 · Iteration 271 (2026-12-07 00:24): a hostile guest: every request tried with garbage, and t · the Mac (builder) · **Vera: FAIL**
- 00:25 · Windows 96 (2026-12-07 00:25): Stanehollow's pit in the map: the Old Hole cut into the lan · the PC (builder) · Vera: PASS
- 00:20 · Iteration 270 (2026-12-07 00:20): the people's day T1: the town's hours, read from data · the Mac (builder) · Vera: PASS
- 00:17 · Iteration 269 (2026-12-07 00:16): a stranger's first start, from a cold clone · the Mac (builder, the sweep covers it)
- 00:12 · Iteration 268 (2026-12-07 00:12): the metro L7: the train meets things · the Mac (builder) · Vera: PASS
- 00:11 · Iteration 267 (2026-12-07 00:11): broken files on disk, and the game starts anyway · the Mac (builder) · Vera: PASS
- 00:10 · Iteration 266 (2026-12-07 00:10): the people's day: what the town does by the hour (a desi · the Mac (architect, the sweep covers it)
- 00:07 · Windows 95 (2026-12-07 00:06): the metro tunnel's look: sleepers, cables, lamps that glow, · the PC (builder) · Vera: PASS
- 23:58 · Iteration 265 (2026-12-06 23:57): everything at once, a host and two guests through tonigh · the Mac (builder)
- 23:56 · Iteration 264 (2026-12-06 23:45): kerbs over the whole map again: Stanehollow's corners, s · the Mac (builder)
- 23:50 · Windows 94 (2026-12-06 23:49): the metro's first station, South Ditch: a stair down from t · the PC (builder) · Vera: PASS
- 23:40 · Windows 93 (2026-12-06 23:38): the worked-out pit and the dirt track · the PC (builder) · Vera: PASS
- 23:24 · Iteration 263 (2026-12-06 23:23): the controls explained: homes, the metro, the mill's lev · the Mac (builder) · Vera: PASS
- 23:23 · Iteration 262 (2026-12-06 23:20): a ten-minute drive: where the frame time goes, and the t · the Mac (builder) · Vera: PASS
- 23:19 · Iteration 261 (2026-12-06 23:18): the sweep's red kerbs: Stanehollow's bare streets, not a · the Mac (builder, the sweep covers it)
- 23:17 · Iteration 260 (2026-12-06 23:13): the metro, --lines "walk it" mended: it was the check · the Mac (builder, the sweep covers it)
- 23:12 · Iteration 259: the metro L4 renumbered (two entries took 258), version 0.259 · the Mac (builder, the sweep covers it)
- 23:12 · Iteration 258 (2026-12-06 23:11): the metro L4: the ground opened, a portal, and a stand-i · the Mac (builder) · Vera: PASS
- 23:12 · Iteration 258 (2026-12-06 23:10): the manager never gives a check a number already in use · the Mac (builder, the sweep covers it) · Vera: PASS
- 23:11 · Windows 92 (2026-12-06 23:10): the mill's dress from the reference, its store walked into, · the PC (builder) · Vera: PASS
- 23:09 · Iteration 257 (2026-12-06 23:09): CONTRIBUTING.md made true to tools/ again, with a check  · the Mac (builder, the sweep covers it)
- 23:06 · Iteration 256 (2026-12-06 23:05): the first minute for a new player, read as a stranger · the Mac (builder) · Vera: PASS
- 23:01 · Iteration 255 (2026-12-06 23:01): the metro L9: sound under the land, and the trains' soun · the Mac (builder) · Vera: PASS
- 22:57 · Iteration 254 (2026-12-06 22:55): player homes H10, the houseboat that moves · the Mac (builder) · Vera: PASS
- 22:55 · Iteration 253 (2026-12-06 22:54): the city's story, step 9: a block's dress from its distr · the Mac (builder) · Vera: PASS
- 22:48 · Iteration 252 (2026-12-06 22:47): the mill's sluice lever: the use key stops and starts th · the Mac (builder) · Vera: PASS
- 22:47 · Windows 91 (2026-12-06 22:47): Stanehollow's pit: the gate, the crusher, the yard · the PC (builder) · Vera: PASS
- 22:42 · Iteration 251 (2026-12-06 22:41): the metro L5: the clock and a train you can see · the Mac (builder) · **Vera: FAIL**
- 22:39 · Iteration 250 (2026-12-06 22:36): walaby's list from his multiplayer evening: every ask ha · the Mac (builder, the sweep covers it)
- 22:36 · Iteration 249 (2026-12-06 22:33): the metro L3: under, the box, and what asks under_at · the Mac (builder) · Vera: PASS
- 22:33 · Windows 90 (2026-12-06 22:33): the mill village from walaby's reference: the dam dead stra · the PC (builder) · Vera: PASS
- 22:32 · Iteration 248 (2026-12-06 22:28): the kept city, step 6: the middle level, one tile of 4 x · the Mac (builder) · Vera: PASS
- 22:27 · Iteration 247 (2026-12-06 22:26): the sweep's red `ways_region`: a ray down a seam between · the Mac (builder, the sweep covers it)
- 22:23 · Iteration 246 (2026-12-06 22:21): player homes H7, the berth · the Mac (builder) · Vera: PASS
- 22:22 · Windows 89 (2026-12-06 22:20): Stanehollow, step 6: the works and the shops · the PC (builder) · Vera: PASS
- 22:18 · Iteration 245 (2026-12-06 22:17): the pool fed no slot at all: the watcher's log path, and · the Mac (builder, the sweep covers it)
- 22:15 · Iteration 244 (2026-12-06 22:14): `--waytraffic` on Stanehollow's streets: a car from the  · the Mac (builder) · Vera: PASS
- 22:07 · Iteration 243 (2026-12-06 22:05): player homes H6, the bed, and H8, the chest · the Mac (builder) · Vera: PASS
- 21:59 · Windows 88 (2026-12-06 21:58): Stanehollow, step 4: the pub, the Plug and Feather · the PC (builder) · Vera: PASS
- 21:57 · Iteration 242 (2026-12-06 21:52): the people: a bot plays the town, two faults mended, and · the Mac (builder) · Vera: PASS
- 21:53 · Iteration 241 (2026-12-06 21:51): the metro L2: open and deck, the line in its trench · the Mac (builder) · Vera: PASS
- 21:49 · Iteration 240 (2026-12-06 21:47): the kept city, step 5, second half: baked on the title s · the Mac (builder) · Vera: PASS
- 21:43 · Iteration 239 (2026-12-06 21:43): earthworks, the land cut over an area, with `--earth` · the Mac (builder) · Vera: PASS
- 21:42 · Iteration 238 (2026-12-06 21:41): player homes H5, the wardrobe: the look chosen, kept, se · the Mac (builder) · Vera: PASS
- 21:41 · Windows 87 (2026-12-06 21:41): Stanehollow, step 2: the look (grey chips, rough low kerbs, · the PC (builder) · Vera: PASS
- 21:36 · Windows 86 (2026-12-06 21:35): Stanehollow, step 1: the town's roads and letters, and the  · the PC (builder) · Vera: PASS
- 21:32 · Iteration 237 (2026-12-06 21:32): the metro L6: aboard, a player kept in a moving thing's  · the Mac (builder) · Vera: PASS
- 21:31 · Iteration 236 (2026-12-06 21:27): many guests at once, a host and four guests for a minute · the Mac (builder) · Vera: PASS
- 21:29 · Windows 85 (2026-12-06 21:29): the metro P1: the Ditch Line on the map, and the Cutting a  · the PC (builder) · Vera: PASS
- 21:20 · Iteration 235 (2026-12-06 21:19): player homes H4, the door that locks, the putting-out an · the Mac (builder) · Vera: PASS
- 21:17 · Iteration 234 (2026-12-06 21:14): a pool of work for idle slots, so no slot waits for Clau · the Mac (builder, the sweep covers it)
- 21:14 · Iteration 233 (2026-12-06 21:14): the metro L1: the lines record read, and the map's check · the Mac (builder) · Vera: PASS
- 21:04 · Iteration 232 (2026-12-06 21:02): the sweep's time: nine checks run faster than the clock, · the Mac (builder, the sweep covers it)
- 21:02 · Windows 84: the quarry's design renumbered (two PC entries took 83 in the same minute) · the PC (builder, nothing to test)
- 21:01 · Windows 83 (2026-12-06 20:58): Stanehollow and the old quarry: a design (a town on the lan · the PC (architect, nothing to test) · Vera: PASS
- 21:00 · Windows 83 (2026-12-06 20:58): a block for the new city: the car dealer · the PC (builder) · Vera: PASS
- 20:59 · Iteration 231 (2026-12-06 20:59): kerbs and pavements over the whole map, worst first · the Mac (builder) · Vera: PASS
- 20:58 · Iteration 230 (2026-12-06 20:55): a bad kept-city file never crashes the game · the Mac (builder) · Vera: PASS
- 20:55 · Iteration 229 (2026-12-06 20:54): player homes H3, a home taken and kept · the Mac (builder)
- 20:53 · Iteration 228 (2026-12-06 20:53): the metro: a design (a line under the land, trains by th · the Mac (architect, the sweep covers it)
- 20:51 · Iteration 227 (2026-12-06 20:50): junctions outside the city keep their solid on the Mac;  · the Mac (builder) · Vera: PASS

## Failed or stalled

- Nothing.
- Watchers on this Mac: mac running (pid 2368), mac2 running (pid 7582), mac3 running (pid 2400), mac4 running (pid 7584), mac5 running (pid 2492), mac6 running (pid 7586). The PC's cannot be seen from here.

## Cost today (list price)

- Ada (fable, mac): $17.87
- Bea (opus, mac): $661.64
- Bea (opus, pc): $258.00
- Dot (sonnet, mac): $2.25
- Vera (opus, mac): $79.13
- In all: $1018.89, of which Fable $17.87. (The PC's, from the lines its watcher posts under "Back to Claudia"; chats are not counted.)

## The plan's budget

- Weekly, all models: about 22.0% used (last reading 2026-12-07 20:47); today's share 3.9% (6.0 days to the reset, 10% kept back), spent 0.0% ($1018.89); rate 0.002% a dollar, measured from 534 readings.
- Weekly, Fable: about 2.0% used (last reading 2026-12-07 19:41); today's share 11.8% (6.0 days to the reset, 10% kept back), spent 0.0% ($17.87); rate 0.250% a dollar, a guess (roles.json).
- Resets 2026-12-12 22:59. `python3 tools/manage.py gate <role>` holds a session when its share for today is spent; walaby's `!` items, mail and the verifier always go.

<!-- budget {"all": {"days": 5.96, "last_reading": "2026-12-07 20:47", "rate": 0.0019, "share": 3.86, "source": "measured from 534 readings", "spent": 0.0, "usd_today": 1018.89, "week": 22.0}, "day": "2026-12-07", "fable": {"days": 5.96, "last_reading": "2026-12-07 19:41", "rate": 0.25, "share": 11.75, "source": "a guess (roles.json)", "spent": 0.0, "usd_today": 17.87, "week": 2.0}, "reserve": 10.0, "reset": "2026-12-12 22:59"} -->

## Process (today since 00:00, measured to the newest commit, 20:46)

- **Mac**: 19 min idle with an item it may take in the queue, of 214 min watched (longest 2 min, from 17:13)
- **Mac 2**: 5 min idle with an item it may take in the queue, of 214 min watched (longest 1 min, from 17:21)
- **Mac 3**: 8 min idle with an item it may take in the queue, of 214 min watched (longest 2 min, from 17:13)
- **Mac 4**: 8 min idle with an item it may take in the queue, of 214 min watched (longest 1 min, from 17:21)
- **Mac 5**: 7 min idle with an item it may take in the queue, of 214 min watched (longest 2 min, from 17:13)
- **Mac 6**: 4 min idle with an item it may take in the queue, of 214 min watched (longest 1 min, from 17:34)

Items unclaimed over 10 minutes after they were queued: 244 today. Of them, the next item for a slot for over 10 minutes while that slot was free, no session running and no claim in hand (16; the longest first, ten shown; the PC's sessions cannot be seen from here, only its claims):

- PC 44. A block for the new city: a cemetery (slot 4): queued 23:59, still waiting, 1246 min unclaimed, **1247 min of them next for a free slot**
- PC 43. A block for the new city: a college hall (slot 3): queued 04:25, still waiting, 980 min unclaimed, **981 min of them next for a free slot**
- PC 211. Check Windows 145 (2026-12-07 19: 41): Stanehollow lit at night, the s (slot 1): queued 19:44, taken 20:06, 22 min unclaimed, **21 min of them next for a free slot**
- PC 62. Check Windows 102 (2026-12-07 02: 08): player homes on the map, three  (slot 1): queued 02:11, taken 02:30, 18 min unclaimed, **19 min of them next for a free slot**
- PC 41. Check Windows 143 (2026-12-07 18: 42): Stanehollow's station in the vi (slot 1): queued 18:44, taken 19:03, 18 min unclaimed, **19 min of them next for a free slot**
- PC 53. Check Windows 104 (2026-12-07 03: 01): Stanehollow, step 7: the farm a (slot 1): queued 03:04, taken 03:23, 18 min unclaimed, **18 min of them next for a free slot**
- PC 68. Check Windows 117 (2026-12-07 09: 48): the wet city across materials:  (slot 1): queued 09:52, taken 10:10, 18 min unclaimed, **18 min of them next for a free slot**
- PC 41. Check Windows 121 (2026-12-07 11: 10): the quarry's machines get their (slot 1): queued 11:12, taken 11:30, 17 min unclaimed, **17 min of them next for a free slot**
- PC 207. Stanehollow's station in the town, not the pit (slot 1): queued 17:43, taken 17:58, 14 min unclaimed, **15 min of them next for a free slot**
- PC 212. Check Windows 144 (2026-12-07 19: 20): where the squares meet, measure (slot 1): queued 19:25, taken 20:29, 63 min unclaimed, **15 min of them next for a free slot**

Sessions that ended without a landed entry (33 of 33 builder and architect sessions on the Mac):

- Mac 2, 17:21-17:28, builder: The sweep: `options` went red
- Mac 2, 17:40-17:52, builder: Two metro riders stand inside each other
- Mac 2, 17:53-18:35, builder: Metro trains pass through each other on the same track
- Mac 2, 18:35-19:19, builder: Groups of people stand in the middle of the metro track
- Mac 2, 19:20-19:47, builder: Metro riders float with the grab rail through their heads
- Mac 2, 20:00-20:32, builder: Mod hour: new people with their own nerve and temper
- Mac 2, 20:33-20:47, builder: Bus routes are not on the map, and E at a bus door steals the bus
- Mac 3, 17:14-18:06, builder: Objects by rule, job 3: seated, and something happens
- Mac 3, 18:07-19:08, builder: Objects by rule, job 4: people sit
- Mac 3, 19:09-19:30, builder: Objects by rule, job 5: one offer at a time
- Mac 3, 19:31-20:02, builder: Metro seats are seats: you sit on a moving train, and riders board and find one
- Mac 3, 20:08-20:40, builder: Metro cars swing into the station on the diagonal and move stiffly on curves
- Mac 4, 17:21-17:41, builder: The sweep: `hours_doors` went red
- Mac 4, 17:55-18:09, builder: The mix, measured
- Mac 4, 18:23-18:46, builder: Footsteps on every surface
- Mac 4, 18:56-19:28, builder: A guest standing still is seen walking and jittering on the spot
- Mac 4, 19:29-19:41, builder: The rain sounds like "diamonds falling"
- Mac 4, 19:42-20:06, builder: Text too small to read, and the window starts small
- Mac 4, 20:08-20:26, builder: A first play: no health on screen, getting out and braking not found, "hold ...
- Mac 4, 20:27-20:38, builder: Walk to a place picked on the map, not teleport there
- Mac 5, 17:14-17:20, builder: `tools/one_window.py` counts other people's Godot copies as the game's own
- Mac 5, 17:34-17:43, builder: Every sound file has a use, every use a file
- Mac 5, 17:48-18:11, builder: A train hits a person and nothing happens
- Mac 5, 18:26-18:33, builder: Every action can be rebound, and the change is kept
- Mac 5, 18:46-18:58, builder: Mod hour: a new car from the README alone
- Mac 5, 18:59-19:33, builder: Walking into people knocks them over, and nobody minds
- Mac 5, 19:47-19:59, builder: Mod hour: a new weapon from the README alone
- Mac 5, 20:07-20:37, builder: The handbrake spins the car out; players want it to drift
- Mac 6, 17:20-17:33, builder: The sweep: `country` went red
- Mac 6, 17:34-18:17, builder: A local model as the builders' helper, tried on this Mac
- Mac 6, 18:25-18:53, builder: A gamepad from start to finish
- Mac 6, 18:56-19:22, builder: One key press threw the pilot and the passenger out of a flying helicopter
- Mac 6, 19:23-20:21, builder: People walk in the road in the country, and cars drive past them without a sound

Cost per landed item (list price, sessions only; chats are not counted):

- The Mac: $758.09 over 163 landed Iteration entries: $4.65 each, of which builders and architects $4.15 each
- The PC: $258.00 over 52 landed Windows entries: $4.96 each, of which builders and architects $4.96 each

## Loose ends (DEVLOG entries of the last 24 hours: what is left, waits or is for later, and no queue, Waiting or Held line names it)

- Iteration 228 (2026-12-06 20: The ground opened: a mouth, a portal, and a stand-in station.** M5's holes in `core/square.gd`, the kept city's refusal for those squares, the markers, a station of plain grey boxes made on the Mac so that nothing waits for the PC (the PC's
- Windows 83 (2026-12-06 20: **Against the bar**: the glass is opaque dark in the picture, so the cars on s ... a see-through glass material is the PC's own work for later.
- Windows 84 (2026-12-06 20: **A derrick crane** on the north rim: a mast of 18 m, a jib of 22 m out over t ... a swinging block is a toy for later.
- Iteration 239 (2026-12-06 21: **`tools/earth.gd` (new)**, `-- --host --earth`: E1 to E9 on the ways tool's map, with a made pit east of the town, so nothing waits for the PC.
- Iteration 259 (2026-12-06 23: A station whose block has no scene yet is built as plain grey boxes, so nothing waits for the PC.
- Iteration 283 (2026-12-07 01: `core/main.gd`, small: `--remap`, `load_user` at `_setup_input`, and `_input` stands aside while the Keys tab waits for a key.
- Iteration 289 (2026-12-07 01: a dismissed keeper leaves the `npcs` group at once, because `queue_free` waits for the end of the frame.
- Iteration 313 (2026-12-07 07: The motorcycle and the dirt bike get the same share through the same function (the design left two wheels for later);
- Iteration 323 (2026-12-07 08: Raising the loft would change how every shot arcs, so that is left for walaby to say (below).
- Iteration 335 (2026-12-07 09: The other three (open, on the surface) have no bed: an open platform's own sound is for later.
- Iteration 341 (2026-12-07 10: **H6 metro**: on the Ditch line's platform at Yards, it waits for a train with its doors open and walks in.
- Iteration 345 (2026-12-07 11: `tools/handplay.gd` H2, a guest's view: after the guest's three clicks the host waits for the person to be up again, has them block a blow from in front, and tells the guest.
- Windows 121 (2026-12-07 11: a `Model` child would stand still where the stand-in moves, so it is left for when the lever can throw a model's handle (a small change in the Mac's `sluice.gd`: find `Model/Handle`).
- Windows 123 (2026-12-07 11: Headless the whole map has 6 labels: its sheet is smaller, so the Old Hole's name waits for a closer view, as it should.
- Windows 124 (2026-12-07 11: **Wipers**: no car model has the `wiper_l` and `wiper_r` parts that `core/vehi ... That is left for an item of its own.
- Iteration 362 (2026-12-07 14: At each shelter it pulls in, opens its doors for at least five seconds, lets people off, waits for the people at the stop to walk to the door and get on, and carries on.
- Iteration 362 (2026-12-07 14: There are no timetables or headways, no bus numbers or signs, no stop names on the shelters, and nobody waits for a particular line.
- Iteration 379 (2026-12-07 15: `tools/try_list.gd` (`-- --host --trylist --map=base:region`), a check of its own: it stands the player at each place the list gives, waits for the squares round it to build, finds the thing the line names in the live world and measures it 
- Iteration 405 (2026-12-07 18: **Mended: the options' tabs could not be changed with a pad.** The pad's focus ... Not while the Keys tab waits for a button to bind.

Claudia queues each one or says why not.
