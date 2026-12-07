Written 2026-12-07 15:36 by `tools/manage.py` from `origin/main` (03df4a8), the watch logs and the cost logs. Generated: never edit or merge it; the Mac is its only writer.

**On your phone:** https://namelesswalaby.github.io/open-city/status.html (the same report, reloading itself every minute)

# Status

## For you

### Can you play on the PC now?

- **Maybe**: PC runs Bea on item 181, whose own checks may open the game in a window for a minute or two; PC 2 runs Bea on item ?, whose own checks may open the game in a window for a minute or two (you can play; if a window opens, it is a test: leave it, it closes itself, and nothing new starts while your game is open)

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

- **Mac** · Bea · The sweep: `skylook` went red at Windows 121 (af4e506; it last passed at f0d469e, so the · since 15:36
- **Mac 2** · Bea · a new player's first minutes (first click swallowed, prompts name their key, health on foot when it ... · since 15:14
- **Mac 3** · Bea · sit, for a player (core/seats.gd, the sit pose, seats in _use, request_sit, getting up, --sit check) · since 15:15
- **Mac 4** · Bea · the guest's hang after death and respawn at the cottage (reproduce, mend, stall watchdog, log ring, ... · since 15:14
- **Mac 5** · Bea · pool P82: The "For walaby to try" list is true (the seed, 15:08). For each item in NOW.md's list: ... · since 15:09
- **Mac 6** · Bea · the helicopter sinks into a roof it lands on (landing on roofs, decks, bridge, car park, train, ... · since 15:17
- **PC** · Bea · experiment, a local model on the PC's graphics card against 10 finished items · since 15:13
- **PC 2** · Bea · pool P84: Inside the train and the bus, day and night (the seed, 15:34). Pictures of the game alone ... · since 15:35

## Idle now (item 153: the pool is fed from `tools/pool_seed.md` when a slot sits idle over 10 min; 15 lines left in it)

- **Mac**: busy · in a session (builder) since 15:36
- **Mac 2**: busy · in hand: a new player's first minutes (first click swallowed, ...
- **Mac 3**: busy · in hand: sit, for a player (core/seats.gd, the sit pose, seats in ...
- **Mac 4**: busy · in hand: the guest's hang after death and respawn at the cottage ...
- **Mac 5**: busy · in hand: pool P82: The "For walaby to try" list is true (the seed, ...
- **Mac 6**: busy · in hand: the helicopter sinks into a roof it lands on (landing on ...
- **PC**: busy · in hand: experiment, a local model on the PC's graphics card against ...
- **PC 2**: busy · in hand: pool P84: Inside the train and the bus, day and night (the ...

**Next for the Mac:** [bea] (alongside) The watcher claims and releases the item, so a builder never o · [bea] (slot 6) One command runs the checks a builder names and prints only their · [bea] (alongside) A turn cap for builders: stop at about 150 turns and hand on w · [bea] The sweep: `skylook` went red at Windows 121 (af4e506; it last passed at f

**Next for the PC:** [vera] Check Windows 134 (2026-12-07 15: 13): fog and storm at five places, and  · [bea] (slot 4) A block for the new city: a cemetery (Ada's design, Windows 57 (` · [bea] (slot 3) A block for the new city: a college hall (Ada's design, Windows 5 · [bea] Study: read what the recordings give (the PC's watcher, 2026-12-07 13:48, 

**The pool** (work any idle slot may take, `tools/pool.py`): 1 line (the Mac's 1, the PC's 0), next: P83 The controls card and [F1] against the input map (the seed, 15:13). Ev .... Today 70 pool sessions took up 2156 min a slot would have sat idle (the Mac 1766, the PC 390).

**NOW.md's size:** 201 KB at the last look (2026-12-07 13:50); over 250 KB the inbox lines older than 8 hours go to `docs/archive/` (`tools/trim_inbox.py`), looked at every 6 hours.

**The sweep:** at Windows 121 (af4e506), 184 of 200 passing, 232 min; **went red: `country`, `hours_doors`, `options`, `skylook`, `sounds`**; also red: `ahead`, `boards`, `check_quarry_ground`, `churn`, `contributing`, `landsolid`, `lanes`, `lines`, `mod_docs`, `town_day`, `twocopy`; flaky (failed once, passed again): `metro_sound`, `quarry_slip`, `troll`; now sweeping 61cbe48.

## Needs walaby

- A verifier's report: 2026-12-06 17:40 · Vera, verifier (opus, medium), on the Mac · **A TEST FAILED** VERDICT: FAIL: the full `--bake --map=base:region` crashes in K5 in 3 runs out of 3, so it never prints `BAKE: PASS (
- A verifier's report: 2026-12-06 18:39 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: not verified. No test was run, because walaby's game window was open the whole session. Nothing in the 
- A verifier's report: 2026-12-06 18:41 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: not verified. walaby's windowed game (`.test/pack/OpenCity/OpenCity.exe`, pid 44436) was open for my wh
- A verifier's report: 2026-12-06 18:45 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: not run. Windows 74 could not be checked, because walaby's game was open the whole session. · Report on
- A verifier's report: 2026-12-06 20:28 · Vera, verifier (opus, medium), on the Mac · **A TEST FAILED** VERDICT: FAIL: the two-copy test crashes both copies (FATAL, signal 5) in `core/baked.gd:821` `load_file`, reading a 
- A verifier's report: 2026-12-07 00:42 · Vera, verifier (opus, medium), on the Mac · **A TEST FAILED** VERDICT: FAIL: the two-copy test (`tools/test.ps1`) now fails at "bot drove the parked car": the new 20 m car reach r
- A verifier's report: 2026-12-07 08:29 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: not verified. A copy of the game with a window was open the whole session, so I ran no test. Nothing br

## Needs Claudia

- Queue warning: Queue for the Mac (Claudia), in order: nothing a builder may take for slot(s) 4
- Queue warning: Queue for the Mac (Claudia), in order: item 191 is tagged [bea high] but does not say why (high is for a bug wrong only sometimes, a race or hang, or a design; mend: say why, or drop to [bea])
- Queue warning: Queue for the Mac (Claudia), in order: item 188 is tagged [bea high] but does not say why (high is for a bug wrong only sometimes, a race or hang, or a design; mend: say why, or drop to [bea])
- Queue warning: Queue for the Mac (Claudia), in order: item 189 is tagged [bea high] but does not say why (high is for a bug wrong only sometimes, a race or hang, or a design; mend: say why, or drop to [bea])
- Queue warning: high effort with no reason given: 3 line(s)

## Needs attention

- The sweep: `country` went red at Windows 121 (af4e506), failing twice; it last passed at f0d469e, so the cause is in f0d469e..af4e506. 0 lines match ^COUNTRY: PASS, 1 wanted; COUNTRY: FAIL: ground out there; gone again
- The sweep: `hours_doors` went red at Windows 121 (af4e506), failing twice; it last passed at f0d469e, so the cause is in f0d469e..af4e506. 0 lines match ^HOURS: PASS, 1 wanted; HOURS: FAIL (1 of 7 verdicts)
- The sweep: `options` went red at Windows 121 (af4e506), failing twice; it last passed at f0d469e, so the cause is in f0d469e..af4e506. 0 lines match ^OPTIONS: PASS, 1 wanted; OPTIONS: FAIL (1)
- The sweep: `skylook` went red at Windows 121 (af4e506), failing twice; it last passed at f0d469e, so the cause is in f0d469e..af4e506. 0 lines match ^SKYLOOK: PASS, 1 wanted; SKYLOOK: FAIL (2)
- The sweep: `sounds` went red at Windows 121 (af4e506), failing twice; it last passed at f0d469e, so the cause is in f0d469e..af4e506. 0 lines match ^SOUNDS: PASS, 1 wanted; SOUNDS: FAIL (138 files, 134 named, 9 faults)

## In hand

- PC · item 181: experiment, a local model on the PC's graphics card against  · since 15:17
- Mac 5 · pool P82: The "For walaby to try" list is true (the seed, 15:08). For  · since 15:09
- Mac 4 · item 190: the guest's hang after death and respawn at the cottage (rep · since 15:14
- Mac 2 · item 193: a new player's first minutes (first click swallowed, prompts · since 15:14
- Mac 3 · item 186: sit, for a player (core/seats.gd, the sit pose, seats in _us · since 15:15
- Mac 6 · item 192: the helicopter sinks into a roof it lands on (landing on roo · since 15:17
- PC 2 · pool P84: Inside the train and the bus, day and night (the seed, 15:34 · since 15:35

## Landed (the last 24 hours, newest first; Vera's verdict where she has checked it)

- 15:35 · Iteration 378 (2026-12-07 15:34): the queue lint warns when a builder is tagged high with  · the Mac (builder, the sweep covers it)
- 15:30 · Iteration 377 (2026-12-07 15:29): the sounds check green again: eight new stand-ins given  · the Mac (builder, the sweep covers it)
- 15:18 · Windows 134 (2026-12-07 15:13): fog and storm at five places, and the worst three mended · the PC (builder)
- 15:16 · Iteration 376 (2026-12-07 15:15): people on a moving train walk at the car's pace, not the · the Mac (builder)
- 15:14 · Iteration 375 (2026-12-07 15:13): objects by rule, job 1: every thing has a record, worked · the Mac (builder)
- 15:12 · Windows 133 (2026-12-07 15:12): a guest's first play, watched: what went wrong, and what t · the PC (builder, nothing to test)
- 15:07 · Iteration 374 (2026-12-07 15:06): the gore switch checked end to end: it held, except for  · the Mac (builder)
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
- 20:46 · Iteration 226 (2026-12-06 20:44): the kept city, step 5, first half: the whole map baked i · the Mac (builder) · Vera: PASS
- 20:43 · Windows 82 (2026-12-06 20:40): a block for the new city: the motel · the PC (builder) · Vera: PASS
- 20:40 · Windows 81 (2026-12-06 20:39): the map's QC walk: kerbs, pavements and junctions, 24 place · the PC (builder, the sweep covers it)
- 20:33 · Iteration 225 (2026-12-06 20:33): the city's story, step 11: the lore read, and the distri · the Mac (builder) · Vera: PASS
- 20:04 · Iteration 224 (2026-12-06 20:03): the sweep's `ways` red was the check's ray on the kerb's · the Mac (builder, the sweep covers it)
- 20:01 · Iteration 223 (2026-12-06 20:00): who is that: the card worked, and nobody was told · the Mac (builder) · Vera: PASS
- 19:51 · Windows 80 (2026-12-06 19:51): the look of the night: a dusk with colour, stars, a moon, l · the PC (builder) · Vera: PASS
- 19:43 · Iteration 222 (2026-12-06 19:42): dusk and dawn as data, and a start that shows dusk · the Mac (builder) · Vera: PASS
- 19:31 · Iteration 221 (2026-12-06 19:30): the monument in the circle is solid · the Mac (builder) · Vera: PASS
- 19:28 · Iteration 220 (2026-12-06 19:28): a motorboat, the first thing that floats · the Mac (builder) · Vera: PASS
- 19:22 · Iteration 219 (2026-12-06 19:21): player homes H2, one function for where a player comes b · the Mac (builder) · Vera: PASS
- 19:19 · Iteration 218 (2026-12-06 19:17): player homes, step H1: the world file and the mark · the Mac (builder) · Vera: PASS
- 19:17 · Iteration 217 (2026-12-06 19:16): the day moves by default, so night is seen · the Mac (builder) · Vera: PASS
- 19:08 · Iteration 216 (2026-12-06 19:08): player homes, the houseboat first (a design; nothing bui · the Mac (architect, the sweep covers it)
- 19:07 · Iteration 215 (2026-12-06 19:06): health comes back, and the health bar goes · the Mac (builder) · Vera: PASS
- 19:02 · Iteration 214 (2026-12-06 19:02): a driving HUD · the Mac (builder) · Vera: PASS
- 18:53 · Iteration 213 (2026-12-06 18:52): the kept city, step 4, last part: a square's buildings k · the Mac (builder) · Vera: PASS
- 18:52 · Iteration 212 (2026-12-06 18:51): no more cars popping in and out of sight on the motorway · the Mac (builder) · Vera: PASS
- 18:51 · Windows 79 (2026-12-06 18:49): the falls' ledges judged by their whole footprint, not thei · the PC (verifier)
- 18:48 · Iteration 211 (2026-12-06 18:48): players can get into the airliner, at its doors · the Mac (builder) · Vera: PASS
- 18:45 · Iteration 210 (2026-12-06 18:44): bug reports from the escape menu, and a troll cannot hur · the Mac (builder) · Vera: PASS
- 18:40 · Iteration 209 (2026-12-06 18:39): aim down the sights · the Mac (builder) · Vera: PASS
- 18:37 · Windows 78 (2026-12-06 18:36): the edge of the built squares, unseen from the jet: no blue · the PC (builder) · **Vera: FAIL**
- 18:36 · Iteration 208 (2026-12-06 18:35): the corner map zooms out with speed · the Mac (builder) · Vera: PASS
- 18:30 · Iteration 207 (2026-12-06 18:29): a square's buildings made over several frames, and the g · the Mac (builder) · Vera: PASS
- 18:28 · Iteration 206 (2026-12-06 18:26): controls explained: a how-to-play card at the first spaw · the Mac (builder) · Vera: PASS
- 18:27 · Windows 77 (2026-12-06 18:27): the mill village, step 7: the wheel close and the stones in · the PC (builder, the sweep covers it)
- 18:19 · Windows 76 (2026-12-06 18:17): the mill village, step 6: the village round the mill · the PC (builder) · **Vera: FAIL**
- 18:10 · Iteration 205 (2026-12-06 18:09): the kept city, step 4, fifth part: a block scene's piece · the Mac (builder) · Vera: PASS
- 18:09 · Iteration 204 (2026-12-06 18:08): a hard hit flips a car, and most flips land on the wheel · the Mac (builder) · Vera: PASS
- 18:05 · Windows 75 (2026-12-06 18:04): the mill village, step 5: trees, reeds, boulders and ledges · the PC (builder) · **Vera: FAIL**
- 17:59 · Iteration 203 (2026-12-06 17:57): the kept city, step 4, fourth part: the buildings' mater · the Mac (builder) · Vera: PASS
- 17:57 · Iteration 202 (2026-12-06 17:57): a person beside a car's corner no longer takes its side  · the Mac (builder) · Vera: PASS
- 17:53 · Windows 74 (2026-12-06 17:53): the mill village, step 4: banks that meet the falls set · the PC (builder) · **Vera: FAIL**
- 17:51 · Iteration 201 (2026-12-06 17:51): the kept city, step 4, third part: a square's trees kept · the Mac (builder) · **Vera: FAIL**
- 17:44 · Iteration 200 (2026-12-06 17:43): a lane change no longer tips a car; a hard hit does not  · the Mac (builder) · Vera: PASS
- 17:41 · Iteration 199 (2026-12-06 17:36): the kept city, step 4, second part: a square's street th · the Mac (builder) · Vera: PASS
- 17:37 · Windows 73 (2026-12-06 17:35): the mill village, step 3: the falls set stands on the Wend, · the PC (builder) · Vera: PASS
- 17:34 · Windows 72 (2026-12-06 17:34): why the window draws 30 frames a second in the air: the scr · the PC (builder) · Vera: PASS
- 17:31 · Iteration 198 (2026-12-06 17:31): the kept city, step 4, first part: a square's heights an · the Mac (builder) · **Vera: FAIL**
- 17:16 · Iteration 197 (2026-12-06 17:15): no grass through a deck's end · the Mac (builder) · Vera: PASS
- 17:14 · Iteration 196 (2026-12-06 17:13): the manager measures its own process, and lints the queu · the Mac (builder, the sweep covers it)
- 17:13 · Iteration 195 (2026-12-06 17:13): what gore, wrecks and a full street of traffic add to th · the Mac (builder, the sweep covers it)
- 17:12 · Iteration 194 (2026-12-06 17:10): traffic goes round a wreck · the Mac (builder) · Vera: PASS
- 17:10 · Windows 71 (2026-12-06 17:07): the mill village, step 2: the falls, the mill and the bridg · the PC (builder) · Vera: PASS
- 17:05 · Iteration 193 (2026-12-06 17:05): the kept city, step 3: a square's building code moved ou · the Mac (builder) · Vera: PASS
- 16:56 · Iteration 192 (2026-12-06 16:54): a deck on a corner keeps its height · the Mac (builder) · Vera: PASS
- 16:53 · Windows 70 (2026-12-06 16:53): the mill village, step 1: the falls over the dam, the water · the PC (builder) · Vera: PASS
- 16:52 · Iteration 191 (2026-12-06 16:51): the roundabout's square built in pieces · the Mac (builder) · Vera: PASS
- 16:41 · Windows 69 (2026-12-06 16:41): the city's story, step 3: the looks (setts, slabs, verges,  · the PC (builder) · Vera: PASS
- 16:34 · Iteration 190 (2026-12-06 16:32): the sweep runs its timing checks alone · the Mac (builder, the sweep covers it)
- 16:25 · Windows 68 (2026-12-06 16:17): bridges with piers, and barriers with no notch · the PC (builder) · Vera: PASS
- 16:23 · Iteration 189 (2026-12-06 16:22): paint and slots: the junction paints its crossings and l · the Mac (builder) · Vera: PASS
- 16:21 · Iteration 188 (2026-12-06 16:20): `--country`'s round, 5.0 ms against 4: the code, not the · the Mac (builder) · Vera: PASS
- 16:11 · Iteration 187 (2026-12-06 16:11): the sweep's red ways_region: the check, not the roads · the Mac (builder, the sweep covers it)
- 16:10 · Windows 67 (2026-12-06 16:09): walaby's play recording read for faults; the frame cutter f · the PC (builder, the sweep covers it)
- 15:58 · Windows 66 (2026-12-06 15:58): the city's story, step 1: the layout gets the ring of 1968, · the PC (builder) · Vera: PASS
- 15:56 · Iteration 186 (2026-12-06 15:55): the kept city, step 2: the stamp and the index, and the  · the Mac (builder) · Vera: PASS
- 15:52 · Windows 65 (2026-12-06 15:51): two planks off the banks · the PC (builder) · Vera: PASS
- 15:47 · Iteration 185 (2026-12-06 15:46): the city's story, step 2: districts read · the Mac (builder) · Vera: PASS
- 15:41 · Windows 64 (2026-12-06 15:40): the heartbeat says which game windows are open, and whose;  · the PC (builder, the sweep covers it)
- 15:39 · Iteration 184 (2026-12-06 15:38): the city's story, step 4: the Mac's answers, and a way s · the Mac (builder) · Vera: PASS
- 15:36 · Windows 63 (2026-12-06 15:36): the menus dressed like a desktop of the late nineties, a sk · the PC (builder) · Vera: PASS

## Failed or stalled

- Stopped: mac6, 02:19: the checkout (a drive's folder)acDrive/open-city/.test/wt_mac6 cannot go to origin/main (work left in it?); a human lo
- Watchers on this Mac: mac running (pid 94141), mac2 running (pid 89168), mac3 running (pid 69695), mac4 running (pid 77950), mac5 running (pid 77976), mac6 running (pid 22144). The PC's cannot be seen from here.

## Cost today (list price)

- Ada (fable, mac): $17.87
- Bea (opus, mac): $502.86
- Bea (opus, pc): $204.27
- Dot (sonnet, mac): $1.34
- Vera (opus, mac): $63.06
- In all: $789.41, of which Fable $17.87. (The PC's, from the lines its watcher posts under "Back to Claudia"; chats are not counted.)

## The plan's budget

- Weekly, all models: about 10.0% used (last reading 2026-12-07 15:35); today's share 3.9% (6.0 days to the reset, 10% kept back), spent 0.0% ($789.41); rate 0.025% a dollar, measured from 456 readings.
- Weekly, Fable: about 0.0% used (last reading 2026-12-07 14:53); today's share 11.8% (6.0 days to the reset, 10% kept back), spent 0.0% ($17.87); rate 0.040% a dollar, measured from 9 readings.
- Resets 2026-12-12 22:59. `python3 tools/manage.py gate <role>` holds a session when its share for today is spent; walaby's `!` items, mail and the verifier always go.

<!-- budget {"all": {"days": 5.96, "last_reading": "2026-12-07 15:35", "rate": 0.0253, "share": 3.86, "source": "measured from 456 readings", "spent": 0.0, "usd_today": 789.41, "week": 10.0}, "day": "2026-12-07", "fable": {"days": 5.96, "last_reading": "2026-12-07 14:53", "rate": 0.0396, "share": 11.75, "source": "measured from 9 readings", "spent": 0.0, "usd_today": 17.87, "week": 0.0}, "reserve": 10.0, "reset": "2026-12-12 22:59"} -->

## Process (today since 00:00, measured to the newest commit, 15:35)

- **Mac**: 81 min idle with an item it may take in the queue, of 936 min watched (longest 3 min, from 15:31)
- **Mac 2**: 22 min idle with an item it may take in the queue, of 936 min watched (longest 2 min, from 01:08)
- **Mac 3**: 16 min idle with an item it may take in the queue, of 936 min watched (longest 1 min, from 00:27)
- **Mac 4**: 20 min idle with an item it may take in the queue, of 936 min watched (longest 3 min, from 01:45)
- **Mac 5**: 53 min idle with an item it may take in the queue, of 936 min watched (longest 40 min, from 09:51)
- **Mac 6**: 183 min idle with an item it may take in the queue, of 936 min watched (longest 176 min, from 06:47)

Items unclaimed over 10 minutes after they were queued: 174 today. Of them, the next item for a slot for over 10 minutes while that slot was free, no session running and no claim in hand (12; the longest first, ten shown; the PC's sessions cannot be seen from here, only its claims):

- PC 44. A block for the new city: a cemetery (slot 4): queued 23:59, still waiting, 936 min unclaimed, **936 min of them next for a free slot**
- PC 43. A block for the new city: a college hall (slot 3): queued 04:25, still waiting, 670 min unclaimed, **670 min of them next for a free slot**
- PC 62. Check Windows 102 (2026-12-07 02: 08): player homes on the map, three  (slot 1): queued 02:11, taken 02:30, 18 min unclaimed, **19 min of them next for a free slot**
- PC 53. Check Windows 104 (2026-12-07 03: 01): Stanehollow, step 7: the farm a (slot 1): queued 03:04, taken 03:23, 18 min unclaimed, **18 min of them next for a free slot**
- PC 68. Check Windows 117 (2026-12-07 09: 48): the wet city across materials:  (slot 1): queued 09:52, taken 10:10, 18 min unclaimed, **18 min of them next for a free slot**
- PC 41. Check Windows 121 (2026-12-07 11: 10): the quarry's machines get their (slot 1): queued 11:12, taken 11:30, 17 min unclaimed, **17 min of them next for a free slot**
- PC 41. Check Windows 118 (2026-12-07 10: 27): the mill village at night, clea (slot 1): queued 10:30, taken 10:57, 26 min unclaimed, **13 min of them next for a free slot**
- PC 45. Check Windows 83 (2026-12-06 20: 58): a block for the new city: the ca (slot 1): queued 23:59, taken 03:34, 214 min unclaimed, **12 min of them next for a free slot**
- PC 52. Check Windows 95 (2026-12-07 00: 06): the metro tunnel's look: sleeper (slot 1): queued 00:08, taken 00:19, 11 min unclaimed, **11 min of them next for a free slot**
- PC 72. The ground round the mill is not solid in places (slot 1): queued 08:31, taken 08:42, 10 min unclaimed, **11 min of them next for a free slot**

Sessions that ended without a landed entry (1 of 114 builder and architect sessions on the Mac):

- Mac, 09:18-09:18, builder: Mend the `--trains` "near" check that Iteration 328 turned red

Cost per landed item (list price, sessions only; chats are not counted):

- The Mac: $585.14 over 114 landed Iteration entries: $5.13 each, of which builders and architects $4.57 each
- The PC: $204.27 over 40 landed Windows entries: $5.11 each, of which builders and architects $5.11 each

## Loose ends (DEVLOG entries of the last 24 hours: what is left, waits or is for later, and no queue, Waiting or Held line names it)

- Iteration 198 (2026-12-06 17: So: the heights are where the file pays, and a square wanted at once (`_load`) no longer waits for a job.
- Iteration 218 (2026-12-06 19: The write when the game quits, through `_exit_tree`: W1 to W6 call `save()` themselves, and G1 waits for the timed write.
- Iteration 223 (2026-12-06 20: it failed only the three parts not yet made (the empty card's words, the hint, the how-to row).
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

Claudia queues each one or says why not.
