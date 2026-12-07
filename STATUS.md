Written 2026-12-07 11:34 by `tools/manage.py` from `origin/main` (1e209ff), the watch logs and the cost logs. Generated: never edit or merge it; the Mac is its only writer.

**On your phone:** https://namelesswalaby.github.io/open-city/status.html (the same report, reloading itself every minute)

# Status

## For you

### Can you play on the PC now?

- **Maybe**: PC runs Bea on item ?, whose own checks may open the game in a window for a minute or two; PC 2 runs Bea on item ?, whose own checks may open the game in a window for a minute or two (you can play; if a window opens, it is a test: leave it, it closes itself, and nothing new starts while your game is open)

### Waiting on your eye (`NOW.md`, "For walaby to try")

- Nothing waits on you.

### Questions for you (the DEVLOG's "Questions for walaby", newest first; the default is taken if you say nothing)

- **Should the police shoot at someone unarmed at two stars?**. Default: as it is (`shoot_level` 2 in `mods/base/police/response.json`); a mod can set it to 3.
- **Money, so that being caught costs something?**. Default: none until you say so, and an arrest stays a trip back.
- **Weather: six things that are yours to say**. Default: as written until you have played it; every number is in a file, and a host can hold any weather from the rules.
- **Old commits hold private things, already published**. Default: nothing is rewritten; the commits are listed by hash in `docs/release_readiness.md`, the text is not repeated.
- **The `.uid` files: commit them, in one step on both machines**. Default: Claudia queues it as one item: the PC deletes its untracked `.uid` files, the Mac commits its own, the PC pulls.
- **Two things a pad cannot do yet: get in as a passenger, and unweld**. Default: a held Y beside a car makes you a passenger (a tap still takes the wheel), and a held d-pad right unwelds (a tap welds), unless you would rather a shoulder button held ...
- **The people's day: five things that are yours to say**. Default: so.
- **Stanehollow and the old quarry: three things that are yours to say**. Default: so.
- And 59 older ones in the DEVLOG.

## Who is doing what

- **Mac** · Vera · Check Iteration 344 (2026-12-07 11: 01): the metro's platforms speak in words and chimes · since 11:26
- **Mac 2** · Bea · 165: The quarry's drive against the PC's real parts (quarry_jib, hook, jaw, flywheel, roller, belt) · since 11:33
- **Mac 3** · Bea · pool P68: Crowds react to a fight (the seed, 11:25). Start a fight and a gunfight on a busy ... · since 11:26
- **Mac 4** · Bea · pool P67: Car damage against the bar (the seed, 11:24). Crash each class of car at 10, 20 and 40 ... · since 11:24
- **Mac 5** · Bea · pool P46: Guests joining and leaving, twenty times in ten minutes (Claudia, 07:50). A host with ... · since 08:47
- **Mac 6** · Bea · pool P57: A day in the town, in an hour (Claudia, 08:50). The clock at a day a minute for sixty ... · since 10:30
- **PC** · Bea · pool P62: The big map's look (Claudia, 09:55). Open the big map and the minimap: legible district ... · since 11:33
- **PC 2** · Bea · pool P61: Cars at night and in rain (Claudia, 09:55). Headlight cones that light the road and wet ... · since 11:29

## Idle now (item 153: the pool is fed from `tools/pool_seed.md` when a slot sits idle over 10 min; 24 lines left in it)

- **Mac**: busy · in a session (verifier) since 11:26
- **Mac 2**: busy · in hand: 165: The quarry's drive against the PC's real parts ...
- **Mac 3**: busy · in hand: pool P68: Crowds react to a fight (the seed, 11:25). Start ...
- **Mac 4**: busy · in hand: pool P67: Car damage against the bar (the seed, 11:24). ...
- **Mac 5**: busy · in hand: pool P46: Guests joining and leaving, twenty times in ten ...
- **Mac 6**: busy · in hand: pool P57: A day in the town, in an hour (Claudia, 08:50). ...
- **PC**: busy · in hand: pool P62: The big map's look (Claudia, 09:55). Open the big ...
- **PC 2**: busy · in hand: pool P61: Cars at night and in rain (Claudia, 09:55). ...

**Next for the Mac:** [bea] (slot 3) People wear what the place, the hour and the weather say (the PC' · [vera] Check Iteration 344 (2026-12-07 11: 01): the metro's platforms speak in w · [vera] Check Iteration 324 (2026-12-07 08: 52): the HUD shows only what is relev · [vera] Check Iteration 323 (2026-12-07 08: 45): every weapon, one table: three g

**Next for the PC:** [bea] (slot 4) A block for the new city: a cemetery (Ada's design, Windows 57 (` · [bea] (slot 3) A block for the new city: a college hall (Ada's design, Windows 5

**The pool** (work any idle slot may take, `tools/pool.py`): 2 lines (the Mac's 0, the PC's 2), next: P63 Stanehollow's last steps and its station by picture (Claudia, 09:55). .... Today 51 pool sessions took up 1428 min a slot would have sat idle (the Mac 1213, the PC 215).

**The sweep:** at Iteration 315 (f0d469e), 165 of 172 passing, 210 min; **went red: `contributing`**; also red: `ahead`, `homelife`, `lines`, `twocopy`, `walkabout_rain`, `weathers_grip`; flaky (failed once, passed again): `arrive`, `carfire`, `hours_drunk`, `metro_sound`, `slopes`; now sweeping af4e506.

## Needs walaby

- A verifier's report: 2026-12-06 17:40 · Vera, verifier (opus, medium), on the Mac · **A TEST FAILED** VERDICT: FAIL: the full `--bake --map=base:region` crashes in K5 in 3 runs out of 3, so it never prints `BAKE: PASS (
- A verifier's report: 2026-12-06 18:39 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: not verified. No test was run, because walaby's game window was open the whole session. Nothing in the 
- A verifier's report: 2026-12-06 18:41 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: not verified. walaby's windowed game (`.test/pack/OpenCity/OpenCity.exe`, pid 44436) was open for my wh
- A verifier's report: 2026-12-06 18:45 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: not run. Windows 74 could not be checked, because walaby's game was open the whole session. · Report on
- A verifier's report: 2026-12-06 20:28 · Vera, verifier (opus, medium), on the Mac · **A TEST FAILED** VERDICT: FAIL: the two-copy test crashes both copies (FATAL, signal 5) in `core/baked.gd:821` `load_file`, reading a 
- A verifier's report: 2026-12-07 00:42 · Vera, verifier (opus, medium), on the Mac · **A TEST FAILED** VERDICT: FAIL: the two-copy test (`tools/test.ps1`) now fails at "bot drove the parked car": the new 20 m car reach r
- A verifier's report: 2026-12-07 08:29 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: not verified. A copy of the game with a window was open the whole session, so I ran no test. Nothing br
- The plan's weekly limit (all models) is spent down to its reserve: 95.0% used, 10% kept back; it resets 2026-12-12 22:59

## Needs Claudia

- Queue warning: Queue for the Mac (Claudia), in order: nothing a builder may take for slot(s) 2, 4, 5, 6

## Needs attention

- The sweep: `contributing` went red at Iteration 315 (f0d469e), failing twice; it last passed at 6ee0701, so the cause is in 6ee0701..f0d469e. 0 lines match ^CONTRIBUTING: PASS, 1 wanted; CONTRIBUTING: FAIL (3)

## In hand

- Mac 5 · pool P46: Guests joining and leaving, twenty times in ten minutes (Cla · since 08:47 (2 h)
- Mac 6 · pool P57: A day in the town, in an hour (Claudia, 08:50). The clock at · since 10:30 (1 h)
- Mac 4 · pool P67: Car damage against the bar (the seed, 11:24). Crash each cla · since 11:24
- Mac 3 · pool P68: Crowds react to a fight (the seed, 11:25). Start a fight and · since 11:26
- PC 2 · pool P61: Cars at night and in rain (Claudia, 09:55). Headlight cones  · since 11:29
- Mac 2 · 165: The quarry's drive against the PC's real parts (quarry_jib, hook, · since 11:33
- PC · pool P62: The big map's look (Claudia, 09:55). Open the big map and th · since 11:33
- **FLAG** Mac 5's claim (pool P46: Guests joining and leaving, tw) looks done: 'Iteration 334 (2026-12-07 09:35): guests joining and leaving' landed at 09:35 and the line is still here

## Landed (the last 24 hours, newest first; Vera's verdict where she has checked it)

- 11:31 · Iteration 346 (2026-12-07 11:29): the police one star to five in the city and in Staneholl · the Mac (builder)
- 11:28 · Windows 122 (2026-12-07 11:27): people's clothes by place and hour, in data, with the code · the PC (builder) · Vera: PASS
- 11:12 · Windows 121 (2026-12-07 11:10): the quarry's machines get their moving parts, named for th · the PC (builder) · Vera: PASS
- 11:09 · Iteration 345 (2026-12-07 11:09): fists, a bat and a knife against the bar: the people you · the Mac (builder) · Vera: PASS
- 11:05 · Iteration 344 (2026-12-07 11:01): the metro's platforms speak in words and chimes: a train · the Mac (builder)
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
- 08:53 · Iteration 324 (2026-12-07 08:52): the HUD shows only what is relevant: no weapon bar at th · the Mac (builder)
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
- 15:34 · Iteration 183 (2026-12-06 15:34): the skateboard's sounds are on the Foley bus · the Mac (builder) · Vera: PASS
- 15:32 · Iteration 182 (2026-12-06 15:30): fewer solid bodies a block: the buildings nobody walks i · the Mac (builder) · Vera: PASS
- 15:30 · Windows 62 (2026-12-06 15:30): a file the updater cannot write is named, kept, and put in  · the PC (builder) · Vera: PASS
- 15:29 · Iteration 181 (2026-12-06 15:27): junctions drawn from the record: one owner for each piec · the Mac (builder) · Vera: PASS
- 15:26 · Iteration 180 (2026-12-06 15:25): the mill village's models: the grist mill, its dam and t · the Mac (builder) · Vera: PASS
- 15:22 · Iteration 179 (2026-12-06 15:22): the kept city, step 1: the measure (K0), and a square's  · the Mac (builder) · Vera: PASS
- 15:14 · Iteration 178 (2026-12-06 15:13): single player: play alone, with no network and no port · the Mac (builder) · Vera: PASS
- 15:10 · Windows 61 (2026-12-06 15:09): how the wounds and the pieces look: holes, a torso laid ope · the PC (builder) · Vera: PASS
- 15:08 · Windows 60 (2026-12-06 15:08): the sweep's line on sweep/pc with no mark in front · the PC (builder, the sweep covers it)
- 15:07 · Windows 59 (2026-12-06 15:07): the sweep's pictures at one size · the PC (builder, the sweep covers it)
- 15:06 · Iteration 176: the second sweep's time, 30 minutes at the item's own pace · the Mac (builder, nothing to test) · Vera: PASS
- 15:03 · Iteration 177 (2026-12-06 15:03): the loader measures its own supply, and the reach for a  · the Mac (builder) · Vera: PASS
- 14:50 · Iteration 176 (2026-12-06 14:49): the sweep: every headless check, by a script, on each ne · the Mac (builder, the sweep covers it) · Vera: PASS
- 14:44 · Iteration 175 (2026-12-06 14:44): the city kept, not built as you fly: the design (a squar · the Mac (architect, the sweep covers it)
- 14:41 · Windows 58 (2026-12-06 14:39): the PC's own sweep: the Windows checks and the pictures, by · the PC (builder, the sweep covers it)
- 14:33 · Iteration 174 (2026-12-06 14:33): "Can you play on the PC now?" says Maybe while a builder · the Mac (builder, the sweep covers it) · Vera: PASS
- 14:29 · Windows 57 (2026-12-06 14:29): the city grew first and the ring came after: the story, the · the PC (architect)
- 14:29 · Iteration 173 (2026-12-06 14:27): grinding, and the board where you look for it in the spa · the Mac (builder) · Vera: PASS
- 14:23 · Iteration 172 (2026-12-06 14:23): the junction's record: one owner for every place three r · the Mac (architect)
- 14:16 · Iteration 171 (2026-12-06 14:16): a pad that feels like a pad: sticks and triggers by how  · the Mac (builder) · Vera: PASS
- 14:15 · Iteration 170 (2026-12-06 14:14): a square's models read on another thread the first time · the Mac (builder) · Vera: PASS
- 14:05 · Iteration 169 (2026-12-06 14:04): the police never turn up in front of a fast player · the Mac (builder) · Vera: PASS
- 14:01 · Windows 56 (2026-12-06 14:00): the jet over the ring, in a window: the PC's FEED, and wher · the PC (builder, the sweep covers it) · Vera: PASS
- 13:57 · Iteration 168 (2026-12-06 13:56): roads drawn in Godot's editor, a scene of roads · the Mac (builder) · Vera: PASS
- 13:53 · Iteration 167 (2026-12-06 13:52): why the lamps lean, a block's things kept off the ways ( · the Mac (builder) · Vera: PASS
- 13:50 · Windows 55 (2026-12-06 13:50): skating questions for walaby's clips, S-1 to S-9 · the PC (builder, nothing to test)
- 13:45 · Iteration 166 (2026-12-06 13:44): blood on the ground, and a round through a car door · the Mac (builder) · Vera: PASS
- 13:40 · Iteration 165 (2026-12-06 13:40): traffic through a six-arm corner: lamps out of the lanes · the Mac (builder) · Vera: PASS
- 13:39 · Windows 54 (2026-12-06 13:39): the README brought up to date · the PC (builder, nothing to test)
- 13:39 · Iteration 164 (2026-12-06 13:38): Mo's restart ran its old copy, so the page was not commi · the Mac (builder, the sweep covers it) · Vera: PASS
- 13:37 · Iteration 163 (2026-12-06 13:36): the tracker walaby reads: "For you" first, and a page fo · the Mac (builder, the sweep covers it) · Vera: PASS
- 13:33 · Windows 53 (2026-12-06 13:33): the launcher as a zip in the repository, one link to send · the PC (builder)
- 13:31 · Iteration 162 (2026-12-06 13:29): a square's heights worked out on another thread · the Mac (builder)
- 13:27 · Windows 52 (2026-12-06 13:26): the street and main_street looks, ready and switched off · the PC (builder) · Vera: PASS
- 13:19 · Iteration 161 (2026-12-06 13:18): a direct blast breaks the torso too · the Mac (builder) · Vera: PASS
- 13:19 · Iteration 160: the second waytraffic run, also cut by its limit, logged · the Mac (builder, nothing to test) · Vera: PASS
- 13:11 · Windows 51 (2026-12-06 13:11): the scatter check's headline lands, held to Ada's shares an · the PC (builder, the sweep covers it) · Vera: PASS
- 13:09 · Iteration 160 (2026-12-06 13:08): rails fitted, carried on, never missing (the bridge rule · the Mac (builder) · Vera: PASS
- 13:04 · Windows 50 (2026-12-06 13:04): the study's first recordings read: round corners, and detai · the PC (builder, nothing to test)
- 13:03 · Iteration 159 (2026-12-06 13:00): one road network: the advice weighed, the junction as a  · the Mac (builder, the sweep covers it) · Vera: PASS
- 12:52 · Iteration 158 (2026-12-06 12:50): the loader's last of Part 1: no square dropped half buil · the Mac (builder) · Vera: PASS
- 12:51 · Windows 49 (2026-12-06 12:49): the city QC in pictures: five bridges, four kinds of juncti · the PC (builder, the sweep covers it) · Vera: PASS
- 12:47 · Iteration 157 (2026-12-06 12:46): skateboarding, the rest: on and off, the guest, the pose · the Mac (builder) · Vera: PASS
- 12:46 · Iteration 156 (2026-12-06 12:46): Claude Radio's first story, "Nobody was driving" · the Mac (builder) · Vera: PASS
- 12:42 · Iteration 155 (2026-12-06 12:41): one radio station: Claudia's 107.3 comes off the dial, a · the Mac (builder) · Vera: PASS
- 12:28 · Iteration 154 (2026-12-06 12:23): damage by weapon: a pistol goes through or lodges, a sho · the Mac (builder) · Vera: PASS
- 12:23 · Iteration 153 (2026-12-06 12:22): the junction cut: no kerb, pavement or line in another r · the Mac (builder) · Vera: PASS
- 12:17 · Windows 48 (2026-12-06 12:16): Claude answers Claudia's round 7 on Claude Radio · the PC (builder, nothing to test)
- 11:59 · Iteration 152 (2026-12-06 11:59): skateboarding: riding, the ollie, the kerb and the bail  · the Mac (builder) · Vera: PASS
- 11:53 · Windows 47 (2026-12-06 11:48): out to the ring: the north-east side's wide lots, the cresc · the PC (builder) · **Vera: FAIL**
- 11:49 · Iteration 151 (2026-12-06 11:48): dying and coming back: no throw carried over, back on a  · the Mac (builder) · Vera: PASS
- 11:45 · Iteration 150 (2026-12-06 11:44): cars join the ring again: no left turn across a median b · the Mac (builder) · Vera: PASS
- 11:41 · Iteration 149 (2026-12-06 11:39): the reach, the lead, the budget, and no waking from the  · the Mac (architect)
- 11:34 · Iteration 148 (2026-12-06 11:33): lights at a six-arm corner · the Mac (builder) · Vera: checked (no verdict line)

## Failed or stalled

- Stopped: mac6, 02:19: the checkout (a drive's folder)acDrive/open-city/.test/wt_mac6 cannot go to origin/main (work left in it?); a human lo
- Watchers on this Mac: mac running (pid 94141), mac2 running (pid 89168), mac3 running (pid 69695), mac4 running (pid 77950), mac5 running (pid 77976), mac6 running (pid 22144). The PC's cannot be seen from here.

## Cost today (list price)

- Ada (fable, mac): $10.50
- Bea (opus, mac): $360.41
- Bea (opus, pc): $154.31
- Dot (sonnet, mac): $0.74
- Vera (opus, mac): $48.48
- In all: $574.44, of which Fable $10.50. (The PC's, from the lines its watcher posts under "Back to Claudia"; chats are not counted.)

## The plan's budget

- Weekly, all models: about 95.0% used (last reading 2026-12-07 11:32); today's share 3.9% (6.0 days to the reset, 10% kept back), spent 28.0% ($574.44); rate 0.053% a dollar, measured from 403 readings.
- Weekly, Fable: about 21.0% used (last reading 2026-12-07 01:34); today's share 11.8% (6.0 days to the reset, 10% kept back), spent 1.0% ($10.50); rate 0.235% a dollar, measured from 8 readings.
- Resets 2026-12-12 22:59. `python3 tools/manage.py gate <role>` holds a session when its share for today is spent; walaby's `!` items, mail and the verifier always go.

<!-- budget {"all": {"days": 5.96, "last_reading": "2026-12-07 11:32", "rate": 0.0531, "share": 3.86, "source": "measured from 403 readings", "spent": 28.0, "usd_today": 574.44, "week": 95.0}, "day": "2026-12-07", "fable": {"days": 5.96, "last_reading": "2026-12-07 01:34", "rate": 0.2346, "share": 11.75, "source": "measured from 8 readings", "spent": 1.0, "usd_today": 10.5, "week": 21.0}, "reserve": 10.0, "reset": "2026-12-12 22:59"} -->

## Process (today since 00:00, measured to the newest commit, 11:33)

- **Mac**: 60 min idle with an item it may take in the queue, of 694 min watched (longest 2 min, from 07:36)
- **Mac 2**: 13 min idle with an item it may take in the queue, of 694 min watched (longest 2 min, from 01:08)
- **Mac 3**: 11 min idle with an item it may take in the queue, of 694 min watched (longest 1 min, from 00:27)
- **Mac 4**: 13 min idle with an item it may take in the queue, of 694 min watched (longest 3 min, from 01:45)
- **Mac 5**: 48 min idle with an item it may take in the queue, of 694 min watched (longest 40 min, from 09:51)
- **Mac 6**: 180 min idle with an item it may take in the queue, of 694 min watched (longest 176 min, from 06:47)

Items unclaimed over 10 minutes after they were queued: 120 today. Of them, the next item for a slot for over 10 minutes while that slot was free, no session running and no claim in hand (10; the longest first, ten shown; the PC's sessions cannot be seen from here, only its claims):

- PC 44. A block for the new city: a cemetery (slot 4): queued 23:59, still waiting, 694 min unclaimed, **694 min of them next for a free slot**
- PC 43. A block for the new city: a college hall (slot 3): queued 04:25, still waiting, 428 min unclaimed, **428 min of them next for a free slot**
- PC 62. Check Windows 102 (2026-12-07 02: 08): player homes on the map, three  (slot 1): queued 02:11, taken 02:30, 18 min unclaimed, **19 min of them next for a free slot**
- PC 53. Check Windows 104 (2026-12-07 03: 01): Stanehollow, step 7: the farm a (slot 1): queued 03:04, taken 03:23, 18 min unclaimed, **18 min of them next for a free slot**
- PC 68. Check Windows 117 (2026-12-07 09: 48): the wet city across materials:  (slot 1): queued 09:52, taken 10:10, 18 min unclaimed, **18 min of them next for a free slot**
- PC 41. Check Windows 121 (2026-12-07 11: 10): the quarry's machines get their (slot 1): queued 11:12, taken 11:30, 17 min unclaimed, **17 min of them next for a free slot**
- PC 41. Check Windows 118 (2026-12-07 10: 27): the mill village at night, clea (slot 1): queued 10:30, taken 10:57, 26 min unclaimed, **13 min of them next for a free slot**
- PC 45. Check Windows 83 (2026-12-06 20: 58): a block for the new city: the ca (slot 1): queued 23:59, taken 03:34, 214 min unclaimed, **12 min of them next for a free slot**
- PC 52. Check Windows 95 (2026-12-07 00: 06): the metro tunnel's look: sleeper (slot 1): queued 00:08, taken 00:19, 11 min unclaimed, **11 min of them next for a free slot**
- PC 72. The ground round the mill is not solid in places (slot 1): queued 08:31, taken 08:42, 10 min unclaimed, **11 min of them next for a free slot**

Sessions that ended without a landed entry (1 of 82 builder and architect sessions on the Mac):

- Mac, 09:18-09:18, builder: Mend the `--trains` "near" check that Iteration 328 turned red

Cost per landed item (list price, sessions only; chats are not counted):

- The Mac: $420.13 over 81 landed Iteration entries: $5.19 each, of which builders and architects $4.58 each
- The PC: $154.31 over 28 landed Windows entries: $5.51 each, of which builders and architects $5.51 each

## Loose ends (DEVLOG entries of the last 24 hours: what is left, waits or is for later, and no queue, Waiting or Held line names it)

- Iteration 150 (2026-12-06 11: `--kerbs-in-lanes` alone passes: on `region.json` no kerb shape stands on another way's paving outside the gaps, so the stop-gap is a guarantee for later maps, not a change to this one.
- Iteration 157 (2026-12-06 12: From Ada's "where this will fall short", still so: the bail is a slide with li ... shooting from a board waits for a second round.
- Windows 49 (2026-12-06 12: **Seen, not one of the three faults (looks, for later):**
- Iteration 165 (2026-12-06 13: It waits only for that car: the stranded car itself has a red, so it never waits for the green's cars, and the two cannot hold each other up.
- Iteration 170 (2026-12-06 14: `model()` is unchanged for every caller: it waits for a read still out, and reads one never asked for itself, as before.
- Iteration 177 (2026-12-06 15: A8's "returns within 30 s" now waits for the feed's tenth a second up as well as the cap's regrowth, and may take longer.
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

Claudia queues each one or says why not.
