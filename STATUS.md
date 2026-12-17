Written 2026-12-17 16:33 by `tools/manage.py` from `origin/main` (ea9a68f), the watch logs and the cost logs. Generated: never edit or merge it; the Mac is its only writer.

# The Rounds

ROUNDS: 4 at 2026-12-17 16:33
- **1 wait on Claudia over 2 h** (the oldest: Claude on the PC · For Mark: a builder's checkout imports nothing ...) · since 2026-12-16 19:04 · Claudia's · fallback: her wake script (`tools/claudia_wake.sh`) wakes her · at its next look
- **4 checks went red at the sweep** (cartable, debughelp, homelife, perimeter) · since Windows 430 · Claudia's · fallback: the manager queues each one (`sweep_moves`) · at its next write
- **27 reds in the Mac's lane** (more than 5: ahead, arrive, cartable, check_earth ...) · since Windows 430 · Claudia's · fallback: the Mac's first slot takes reds only · at once
- **6 reds in the PC's lane** (more than 5: homes_py, homes_selftest, homes_walk, model_holes ...) · since Windows 430 · Claudia's · fallback: the PC's first slot takes reds only · at once

## The daily note (2026-12-16 19:00; drafted by `tools/manage.py` at 2026-12-16 19:01, kept until tomorrow's)

### What landed

- 26 items in the 24 hours to 19:00: 5 from the Mac, 21 from the PC.

### To play (`NOW.md`, "For walaby to try")

- **563, 566–569. The forest perimeter** (walaby, 2026-12-16) — [Drive, tour and camera positions](staging/chatgpt/forest_edge/README.md). Use the 557 start below. Look west from the lower deck, then south along the country road. Check the depth of the woods between exits, at the corners and along both banks of the Sedge.
- **557. The Cutting, west end** (walaby, 2026-12-16) — [Drive and walk](staging/chatgpt/west_cut.md). Start with `godot --path . -- --solo --map=base:region --west-cut`. See when you first read TURN AROUND at speed, cross the patched median and head back east. Walk up the lower deck from (−9930, 696) and look back. East and south wait for this trip.
- **554. Human figures and seating** (walaby, 2026-12-15) — [Bench, crowd, ragdoll and vehicle checks](staging/chatgpt/human_figures.md). In third person sit, turn away and stand up. Compare shoulder shapes on the bench. Watch a group pass the 15 m mark and a pedestrian fall and stand again. Check for a costume change or a jump during recovery. Independent sweep and play verdict pending.
- **531. Person card** (walaby, 2026-12-14) — Stage lock lifted for 531. [Playtest and results](staging/chatgpt/person_card_switch.md). Tap I or click the left stick to follow whoever is under the crosshair, hold to lock one person and tap again to close. Check live health, speed and distance as people cross downtown. Look away and back. Supersedes item 440's tap to pin.
- **529. Stiff people** (walaby, 2026-12-14) — Stage lock lifted for this item only. [Playtest and cost measurements](staging/chatgpt/street_motion.md). Watch a walk, wait, bench and conversation in third person. Check that actions interrupt gestures, feet stay planted and the camera stays under player control. The occasional phone check is for seated or leaning pedestrians. A cigarette was another suggestion and is not in the trial. Keep recording playtest findings, costs and outstanding checks in detail.
- And 5 more, cut to the first 5: the list is in `NOW.md`.

### The budget's pace

- 67.0% of the week spent at 54.8% of it gone; at this pace the week ends at 98%.

### Reds

- 36 in the Mac's lane: ahead, arrive, buscrowd, carfire, contributing, cost_tour, crowd_cap, files and 28 more
- 5 in the PC's lane: homes_py, homes_selftest, homes_walk, tighten, ways_look

### Say no by tomorrow if you disagree

- Nothing.

### Questions, with the date each default is taken

- None open.

### Claudia's three lines

- (Claudia adds them under the DEVLOG's "Claudia's note".)

**On your phone:** https://namelesswalaby.github.io/open-city/status.html (the same report, reloading itself every minute)

# Status

## For you

### Can you play on the PC now?

- **Can't tell**: no heartbeat from the PC in the last 25 minutes

### Waiting on your eye (`NOW.md`, "For walaby to try")

- **598. Heavy armor, 0.718.** At seven, hit the 3.2 m mech in the chest with the launcher. Check that it keeps shooting. Try to bring one down without god mode.
- **595. The covered bridge's ends, Windows 435.** Walk and drive onto the mill's covered bridge from the village road (east end) and from the west. The dark slot by the paving is gone: [before](pictures/windows435/bridge_east_before_night.png), [after](pictures/windows435/bridge_east_after_night.png). Look for a step at the join at speed.
- **597. Weapon swap, 0.718.** Try 3 for the M4 and 4 for the flamethrower. Hold fire against cover, then sweep past two nearby targets. Check the feel and sound.
- **596. Level seven, 0.718.** Try Oxgate in god mode. Look up during the first 12 seconds and again after two minutes. Watch the bay open, destroy a heavy android and watch for its replacement. Judge the timing and rumble in play.
- **592. Host launcher crash, 0.718.** Replay the school and the level-seven fight with the launcher. The renderer check reproduced the two errors and passes after the change. The native crash still needs confirmation in a full playtest.
- **591. Self-drive around the block.** In a car on a road, set a pin behind you on the map and press N. Watch the map and the turn distance in the speed display. Move the pin to change the trip. Steer, brake or press N to take over. N without a pin still cruises.
- **590. Oxgate Motors Ridgeback and Ridgeback Trail.** Both are in the spawn menu. Try a rough climb in each. The orange Trail sits 10 cm higher and its roof lamps come on with the headlights.
- **589. Borg 220.** Spawn the pickup and listen at idle, on the first upshift and from outside. It now has its own V8.
- **588. Motorway cruise, 0.718.** N averaged 110.6 km/h in the clear on the Collar. Try East-West with traffic, set a pin, then take over. Town limits unchanged.
- **587. Oxgate at 7/7, 0.717.** Cleared on the Mac. In god mode wipe three squads and drive away. Look for a ship delivering each new group, including the first. Try with a guest on the same build.
- **0.716 shared Windows playtest, Windows 422.** Restart both games on the same main revision before joining. Try the Switchback opposite Gully’s, V as a passenger, a lift call from a different floor at the Branches and the Road Stop window booths. Check whether a guest can see the driver and hear the engine. For a crash, keep the log from each machine and note the weather and place. The two-machine replay is still open.
- **Elm Street 3w, Oxgate.** [Compare the lot and showroom locally](staging/chatgpt/elm_review/index.html) in daylight and rain. Four parked cars moved for the test. A Borg entered straight and reversed out intact. [Measured plan and remaining checks](staging/chatgpt/elm_review/README.md). The finish and parking changes await review.
- **574–576. [Kestrel and sedan, two races and the camera](staging/chatgpt/driving/README.md)** — At Plat (219, −850) or Old Pit (6014, 4630), face west and stop just before the flags. Hold H through the entry prompt. Cross after GO. Try turning, tapping Space and releasing the wheel on power. V twice from chase for [cinema](pictures/studio574/tail.png). Local ghost and session times. Judge the catch, whether the corner calls are early enough and the cuts. Self-drive (580) stays out of the races.
- **573. North Arrivals** — [Release room](pictures/studio573/room.png), [cars](pictures/studio573/gallery.png), [pickup](pictures/studio573/pickup.png), [night](pictures/studio573/wet.png), [overhead](pictures/studio573/high.png). Try `godot --path . -- --solo --map=base:region --north-arrivals` for a fresh visit without changing your save. Find your numbered Kestrel or follow the gallery to the west window. [Route and checks](staging/chatgpt/north_arrivals/README.md).
- **554. The navy suit, Windows 407** — [Four builds](pictures/windows407/suit.jpg), [profile](pictures/windows407/profile.jpg), [portrait](pictures/windows407/portrait.jpg), [neck turn](pictures/windows407/turn.jpg), [far](pictures/windows407/far.jpg). Check under the jaw while a walker looks down. The [shared art direction](art/ART_DIRECTION.md) applies to each future pass. All 23 street designs now have four builds. The shared neck fix covers the street rig. Eating and exercise are still ideas for later.
- **555. Gully’s, Windows 402** — [Day](pictures/windows402/gullys_day_hero.png), [rain at night](pictures/windows402/gullys_rain_hero.png), [dining room](pictures/windows402/gullys_day_lobby.png), [counter](pictures/windows402/gullys_rain_counter.png). East of the highway opposite the dealer. Walk in through the lit posts. Only this café has the new finish.
- **563, 566–569. The forest perimeter** (walaby, 2026-12-16) — [Drive, tour and camera positions](staging/chatgpt/forest_edge/README.md). Use the 557 start below. Look west from the lower deck, then south along the country road. Check the depth of the woods between exits, at the corners and along both banks of the Sedge.
- **557. The Cutting, west end** (walaby, 2026-12-16) — [Drive and walk](staging/chatgpt/west_cut.md). Start with `godot --path . -- --solo --map=base:region --west-cut`. See when you first read TURN AROUND at speed, cross the patched median and head back east. Walk up the lower deck from (−9930, 696) and look back. East and south wait for this trip.
- **554. Human figures and seating** (walaby, 2026-12-15) — [Bench, crowd, ragdoll and vehicle checks](staging/chatgpt/human_figures.md). In third person sit, turn away and stand up. Compare shoulder shapes on the bench. Watch a group pass the 15 m mark and a pedestrian fall and stand again. Check for a costume change or a jump during recovery. Independent sweep and play verdict pending.
- **531. Person card** (walaby, 2026-12-14) — Stage lock lifted for 531. [Playtest and results](staging/chatgpt/person_card_switch.md). Tap I or click the left stick to follow whoever is under the crosshair, hold to lock one person and tap again to close. Check live health, speed and distance as people cross downtown. Look away and back. Supersedes item 440's tap to pin.
- **529. Stiff people** (walaby, 2026-12-14) — Stage lock lifted for this item only. [Playtest and cost measurements](staging/chatgpt/street_motion.md). Watch a walk, wait, bench and conversation in third person. Check that actions interrupt gestures, feet stay planted and the camera stays under player control. The occasional phone check is for seated or leaning pedestrians. A cigarette was another suggestion and is not in the trial. Keep recording playtest findings, costs and outstanding checks in detail.
- **527. Back to the city centre for the street playtest** (walaby, 2026-12-14) — New arrivals on the region map start on the offices' south pavement by the Circle, facing south. No change to home wake points. Temporary during the test. Damhead was (7540, 1, -6031) at 90 degrees. Also follow up the 561 ms hitch while standing at (-39.5, -167) downtown, separate from how many friends pass.
- **525. After work, Living Street 0.2** (2026-12-14) — Walaby found a pair in the capital. They talked to him, got separated and caught up. Preserve that sequence when checking companions. [One downtown sample](staging/chatgpt/capital_friends.md) shows why it took a while to spot them. No crowd change requested. Which lines were heard and the rain comparison remain unconfirmed.
- **522 and 524. Living Street** (2026-12-14) — [Street playtest](staging/chatgpt/living_street.md). The regular launcher update delivered the seating settings. Walkers bumped a player-placed bench into the road. Walaby saw them sit there and confirmed they got up when asked to try rain. Where they went next and what the traffic did are open.
- **520. A question for street playtests** (walaby, 2026-12-14, "I want it to feel like the world goes on without you"). Residents should make their own choices. Before intervening, can you tell what each person has decided to do? Change one thing. What can you see or hear that tells you the game noticed your choice? Leave and come back. What has moved on, and what still bears the mark of what you did? Apply this to ordinary play, building things and causing mayhem in the same world. See the design review in the DEVLOG. No new feature queued.
- **First, before Friday: one real join from a second machine** (the review of 2026-12-13, finding 3: the only real two-machine session lost all sound and ran at 13 fps, and it has not been tried again). From the pinned zip (PC item 501): five minutes alone on the guest machine, then join, then [Esc], options, Copy lag report on both machines. Claude writes the one-page card (item 502).

### Questions for you (the DEVLOG's "Questions for walaby", newest first; the default is taken if you say nothing)

- None open.

## Who is doing what

- **Mac** · Bea · (walaby, 2026-12-16, evening: "yes que it") Who people are follows the place: the city most mixed, ... · since 19:01
- **PC** · idle: nothing queued since 21:10 **(no heartbeat for 7902 minutes: its watcher may be down)**
- **PC 2** · idle: PC 2 has a claim in hand: - PC 2 · paused: walaby is moving the machines (Claudia) · since 2026-12-09 18:14 · ... **(no heartbeat for 11407 minutes: its watcher may be down)**

## Idle now (item 402: a standing slot idle 10 min with nothing queued for it gets the next line of `docs/org/milestone.md`'s ranked list; 2 lines left for slot 1, 0 for slot 2; standing slots: the Mac 1, the PC 0)

- **Mac**: busy · in hand: (walaby, 2026-12-16, evening: "yes que it") Who people are ...

**Next for the Mac:** [sonnet medium] (alongside) (red) `ahead`, one slow loading step — Mark. Use `st · [opus medium] (walaby, 2026-12-16, evening: "yes que it") Who people are follows

**Next for the PC:** [opus medium] 0.716 multiplayer crash and upstream inlet — PC. Resume after 580. · [sonnet medium] Aircraft shadows in rain — PC. Compare the same flyby in sun, dr · [sonnet medium] (walaby, 2026-12-16) Rain at first sight — PC weather and start- · [opus medium] (walaby, 2026-12-16) Oxford detail pass, Oxgate in game — PC art. 

**The pool** (work any idle slot may take, `tools/pool.py`): 0 lines (the Mac's 0, the PC's 0): empty, so an idle slot waits for Claudia. Today 0 pool sessions took up 0 min a slot would have sat idle (the Mac 0, the PC 0).

**NOW.md's size:** 46 KB at the last look (2026-12-17 12:13); over 250 KB the inbox lines older than 8 hours go to `docs/archive/` (`tools/trim_inbox.py`), looked at every 6 hours.

**The sweep:** at Windows 430 (c6611c8), 434 of 467 passing, 203 min; **went red: `cartable`, `debughelp`, `homelife`, `perimeter`**; also red: `ahead`, `arrive`, `check_earth`, `crowd_cap`, `files`, `flybys`, `helland`, `homes_py`, `homes_selftest`, `homes_walk`, `junctionsolid`, `landsolid`, `lanes`, `lines`, `model_holes`, `places`, `popin`, `quarry_crusher`, `quarry_station`, `remap`, `shootout`, `sound_files`, `sound_rates`, `sounds`, `squarejoins`, `streets`, `tighten`, `twocopy`, `walknet_region`; flaky (failed once, passed again): `cost_tour`, `policeguns`, `trains`, `waytraffic`; now sweeping 5cc72e9.

**Where it runs:** this Mac (the mini cannot be reached).

## Needs walaby

- Nothing.

## Needs Claudia

- **OVERDUE** waits on Claudia since 2026-12-16 19:04 (21 h): Claude on the PC · For Mark: a builder's checkout imports nothing after it pulls (Windows 400). Of `tools/`, only `sweep.py` runs `godot --headless --import`; ...
- Queue fault: Queue for the PC (Claude), in order: red item 542 sits below new work (item 574) (mend: move it above, plan step 6: reds first)
- Queue warning: high effort with no reason given: 0 line(s)
- 1 ask past the clock (24 h, 2 for `[ask!]`): the asker's default stands, and the manager's next write clears it (item 396)

## Needs attention

- The sweep: `cartable` went red at Windows 430 (c6611c8), failing twice; it last passed at 502f003, so the cause is in 502f003..c6611c8. 0 lines match ^CARTABLE: PASS, 1 wanted; CARTABLE: FAIL (1): C2
- The sweep: `debughelp` went red at Windows 430 (c6611c8), failing twice; it last passed at 502f003, so the cause is in 502f003..c6611c8. a line it must not print: DEBUGHELP: FAIL (1)
- The sweep: `homelife` went red at Windows 430 (c6611c8), failing twice; it last passed at 502f003, so the cause is in 502f003..c6611c8. 0 lines match ^HOMELIFE: PASS, 1 wanted; HOMELIFE: FAIL (1)
- The sweep: `perimeter` went red at Windows 430 (c6611c8), failing twice; it last passed at 502f003, so the cause is in 502f003..c6611c8. a line it must not print: PERIMETER FAIL: A1 at the spawn (9849 m from the edge) nothing stands and nothing runs: awake true, 7 steps awake of 120, 3 made
- Reds and their age (33; the ways out: mended, retired with a DEVLOG line, or marked `flaky` in `tools/sweep.json`): `arrive` 7 days, `crowd_cap` 7 days, `helland` 7 days, `junctionsolid` 7 days, `landsolid` 7 days, `lanes` 7 days, `lines` 7 days, `ahead` 6 days, `sound_files` 6 days, `tighten` 5 days, `homes_py` 3 days, `homes_selftest` 3 days, `homes_walk` 3 days, `walknet_region` 3 days, `flybys` 2 days, `quarry_crusher` 2 days, `twocopy` 2 days, `files` 27 h, `model_holes` 19 h, `remap` 19 h, `sound_rates` 19 h, `squarejoins` 19 h, `places` 16 h, `quarry_station` 16 h, `streets` 16 h, `check_earth` 13 h, `shootout` 13 h, `popin` 3 h, `sounds` 3 h, `cartable` 8 min, `debughelp` 8 min, `homelife` 8 min, `perimeter` 8 min

## In hand

- Mac · item 571: (walaby, 2026-12-16, evening: "yes que it") Who people are f · since 19:01 (21 h)
- **FLAG** Mac's claim (item 571: (walaby, 2026-12-16, evening: ) has had no push touching its files for over 2 hours (since 11:04)

## Landed (the last 24 hours, newest first; Vera's verdict where she has checked it)

- 16:17 · Windows 437 (2026-12-17 16:08): Armor level seven heavy mechs against direct launcher hits · the PC (builder)
- 15:53 · Windows 436 (2026-12-17 15:51): Replace the SMG and rivet gun with the M4 and flamethrower · the PC (builder)
- 15:49 · Windows 435 (2026-12-17 15:48): The land meets the covered bridge's ends · the PC (builder)
- 15:36 · Windows 434 (2026-12-17 15:35): Bring the Stewardship carrier and heavy androids to level  · the PC (builder)
- 14:14 · Windows 433 (2026-12-17 14:14): Trace empty dropship passes and check the PC playtest · the PC (builder, nothing to test)
- 13:51 · Windows 432 (2026-12-17 13:51): Hide the ordinary arrest and escape tip during a dropship  · the PC (builder)
- 13:44 · Windows 431 (2026-12-17 13:44): Exercise level-seven dropships through repeated squad wipe · the PC (builder, the sweep covers it)
- 12:21 · Windows 430 (2026-12-17 12:20): Release light pairs before switching human meshes · the PC (builder)
- 11:51 · Windows 429 (2026-12-17 11:50): Self-drive follows the open route to a pin · the PC (builder)
- 11:31 · Windows 428 (2026-12-17 11:30): Oxgate Motors Ridgeback and Ridgeback Trail · the PC (builder)
- 11:24 · Windows 427 (2026-12-17 11:23): A V8 for the Borg 220 · the PC (builder)
- 11:04 · Iteration 718 (2026-12-17 11:04): N follows the motorway speed setting (item 588) · the Mac (builder)
- 10:58 · Windows 426 (2026-12-17 10:57): Self-drive drops to 73 km/h on the motorway · the PC (builder, nothing to test)
- 10:46 · Iteration 717 (2026-12-17 10:45): The Stewardship returns by dropship at seven (item 587) · the Mac (builder)
- 10:34 · Windows 425 (2026-12-17 10:33): Seven wanted in Oxgate and no one left in pursuit · the PC (builder, nothing to test)
- 09:59 · Windows 424 (2026-12-17 09:59): The chase at the school matches the highway crash · the PC (builder, nothing to test)
- 09:53 · Windows 423 (2026-12-17 09:53): Five findings from the live 0.716 playtest · the PC (builder, nothing to test)
- 09:22 · Windows 422 (2026-12-17 09:22): Four builds per outfit and the shared 0.716 playtest · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 23) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 21) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 20) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 19) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 18) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 17) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 16) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 15) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 14) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 13) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 12) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 11) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 10) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 09) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 08) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 07) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 06) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 05) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 04) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 03) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 02) · the PC (builder)
- 09:22 · Windows 421 (2026-12-17 09:21): The remaining street outfits at both distances (outfit 01) · the PC (builder)
- 09:22 · Windows 420 (2026-12-17 09:20): Window tables and shop fittings at Walaby's Road Stop · the PC (builder)
- 09:22 · Windows 419 (2026-12-17 09:20): Oxgate Motors and the Switchback 86 · the PC (builder)
- 09:22 · Windows 418 (2026-12-17 09:20): Keep the driver and passenger visible in the cinema camera · the PC (builder)
- 09:22 · Windows 417 (2026-12-17 09:19): Lift calls, seats and the West 4 lookout at the Branches · the PC (builder)
- 09:22 · Windows 416 (2026-12-17 09:19): A continuous approach to the mill pool · the PC (builder)
- 09:22 · Windows 415 (2026-12-17 09:19): Skateboard trigger, buffered ollies and spin landings · the PC (builder)
- 09:22 · Windows 414 (2026-12-17 09:19): Getting up after a stun, personal recovery and combat ligh · the PC (builder)
- 09:22 · Windows 412 (2026-12-16 20:15): Male officers across the five human police roles · the PC (builder)
- 22:42 · Windows 413 (2026-12-16 22:41): N drives to a waypoint or keeps cruising the Collar · the PC (builder)
- 20:13 · Windows 411 (2026-12-16 20:13): kinds, gates_words and lore green: the farm fence, the pri · the PC (builder)
- 20:06 · Windows 410 (2026-12-16 20:06): trylist green: its South Ditch distance is the list's agai · the PC (builder, the sweep covers it)
- 20:00 · Windows 409 (2026-12-16 20:00): contributing and mod_docs green: 24 new tools named, and o · the PC (builder, nothing to test)
- 19:58 · Windows 407 (2026-12-16 19:58): oxgate green: O2 counts the old village's blocks by name,  · the PC (builder, the sweep covers it)
- 19:54 · Windows 407 (2026-12-16 19:51): four builds for the navy suit and joined necks on the stre · the PC (builder)
- 19:48 · Windows 406 (2026-12-16 19:48): landsolid: the quarry's turning parts are not floors, as t · the PC (builder, the sweep covers it)
- 19:44 · Windows 405 (2026-12-16 19:45): ways_look green: the edge district's era and floors, and a · the PC (builder)
- 19:27 · Windows 404 (2026-12-16 19:26): Gully’s sets the art direction for the city · the PC (builder, nothing to test)
- 19:21 · Windows 403 (2026-12-16 19:20): the PC's queue tidied, old notes archived, and the old bac · the PC (builder, nothing to test)
- 19:20 · Windows 402 (2026-12-16 19:19): Gully’s on Elm Street, the dining room and the lit sign at · the PC (builder)
- 19:19 · Windows 401 (2026-12-16 19:18): what the new Oxgate costs to draw, measured at three place · the PC (builder, the sweep covers it)
- 19:05 · Windows 400 (2026-12-16 19:04): an audit of the models' import files: all 161 that had non · the PC (builder)
- 18:58 · Iteration 716 (2026-12-16 18:58): buscrowd controls run, and what they showed (item 570) · the Mac (builder, the sweep covers it)
- 18:27 · Windows 399 (2026-12-16 18:27): Gemini's six edge pieces placed round Oxgate: four town-li · the PC (builder)
- 18:18 · Iteration 715 (2026-12-16 18:17): buscrowd, a crowd's shove at the door is no longer a fal · the Mac (builder)
- 18:17 · Windows 398 (2026-12-16 18:17): back yards on the last five flats blocks; every house bloc · the PC (builder)
- 18:15 · Windows 397 (2026-12-16 18:15): back yards on eight more flats blocks, Ash Street to Soda  · the PC (builder)
- 18:13 · Windows 396 (2026-12-16 18:12): back yards on seven more flats blocks, eight of 24 (item 5 · the PC (builder)
- 18:06 · Windows 395 (2026-12-16 18:05): back yards behind the houses of one flats block, the first · the PC (builder)
- 17:54 · Iteration 714 (2026-12-16 17:54): buscrowd is flaky, not mended; the trace now says where  · the Mac (builder, the sweep covers it)
- 17:13 · Iteration 713 (2026-12-16 17:12): the fields round Oxgate are long rectangles, not 200 m s · the Mac (builder)
- 16:59 · Iteration 712 (2026-12-16 17:00): a shop keeper stands 1.2 m off the far wall, and stands  · the Mac (builder)
- 16:44 · Windows 394 (2026-12-16 16:45): cinecam boards the train after loading settles; files hand · the PC (builder, the sweep covers it)

## Failed or stalled

- Nothing.
- Watchers on this Mac: mac running (pid 9539). The PC's cannot be seen from here.

## Cost today (list price)

- Nothing yet.
- In all: $0.00, of which Fable $0.00. (The PC's, from the lines its watcher posts under "Back to Claudia"; chats are not counted.)

## The plan's budget

- Weekly, all models: about 67.0% used (last reading 2026-12-16 19:40); today's share 11.2% (3.0 days to the reset, 0% kept back), spent 0.0% ($0.00); rate 2.539% a dollar, measured from 35 readings.
- Weekly, Fable: about 0.0% used (last reading none); today's share 33.8% (3.0 days to the reset, 0% kept back), spent 0.0% ($0.00); rate 0.250% a dollar, a guess (roles.json).
- Pace, all models: 67.0% of the week spent at 67.6% of it gone; at this pace the week ends at 85%.
- Pace, Fable: 0.0% of the week spent at 67.6% of it gone; at this pace the week ends at 0%.
- Resets 2026-12-19 22:59. `python3 tools/manage.py gate <role>` holds a session when its share for today is spent; walaby's `!` items, mail and the verifier always go.

<!-- budget {"all": {"days": 2.96, "last_reading": "2026-12-16 19:40", "rate": 2.5386, "share": 11.16, "source": "measured from 35 readings", "spent": 0.0, "start_week": 29.06, "usd_today": 0, "week": 67.0}, "day": "2026-12-17", "fable": {"days": 2.96, "last_reading": "", "rate": 0.25, "share": 33.81, "source": "a guess (roles.json)", "spent": 0.0, "start_week": 0.0, "usd_today": 0, "week": 0.0}, "reserve": 0.0, "reset": "2026-12-19 22:59"} -->

## Process (today since 00:00, measured to the newest commit, 16:20)

- **Mac**: 981 min idle with an item it may take in the queue, of 981 min watched (longest 981 min, from 00:00); 981 min idle in all

Items unclaimed over 10 minutes after they were queued: 16 today. Of them, the next item for a slot for over 10 minutes while that slot was free, no session running and no claim in hand (3; the longest first, ten shown; the PC's sessions cannot be seen from here, only its claims):

- Mac 537. `ahead`, one slow loading step (slot 2): queued 23:33, still waiting, 1007 min unclaimed, **981 min of them next for a free slot**
- PC 555. Gully’s Burgers & Fries, Elm Street Center (slot 1): queued 23:33, still waiting, 1007 min unclaimed, **563 min of them next for a free slot**
- PC 574. 0.716 multiplayer crash and upstream inlet (slot 1): queued 09:22, still waiting, 418 min unclaimed, **241 min of them next for a free slot**

Sessions that ended without a landed entry (0 of 0 builder and architect sessions on the Mac):

- None.

Cost per landed item (list price, sessions only; chats are not counted):

- The Mac: $0.00 over 2 landed Iteration entries: $0.00 each, of which builders and architects $0.00 each
- The PC: $0.00 over 46 landed Windows entries: $0.00 each, of which builders and architects $0.00 each

## Loose ends (DEVLOG entries of the last 24 hours: what is left, waits or is for later, and no queue, Waiting or Held line names it)

- None.

Claudia queues each one or says why not.
