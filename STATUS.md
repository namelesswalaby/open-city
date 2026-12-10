Written 2026-12-10 08:43 by `tools/manage.py` from `origin/main` (35e2432), the watch logs and the cost logs. Generated: never edit or merge it; the Mac is its only writer.

# The Rounds

ROUNDS: 3 at 2026-12-10 08:43
- **3 waits on Claudia over 2 h** (the oldest: Claude (PC) · Bea · item 368, still owed [ask 2]: started again at ...) · since 2026-12-09 15:28 · Claudia's · fallback: her wake script (`tools/claudia_wake.sh`) wakes her · at its next look
- **1 check went red at the sweep** (bus) · since Iteration 553 · Claudia's · fallback: the manager queues each one (`sweep_moves`) · at its next write
- **36 reds in the Mac's lane** (more than 5: ahead, arrive, boards, bodies ...) · since Iteration 553 · Claudia's · fallback: the Mac's first slot takes reds only · at once

**On your phone:** https://namelesswalaby.github.io/open-city/status.html (the same report, reloading itself every minute)

# Status

## For you

### Can you play on the PC now?

- **Can't tell**: no heartbeat from the PC in the last 25 minutes

### Waiting on your eye (`NOW.md`, "For walaby to try")

- Nothing waits on you.

### Questions for you (the DEVLOG's "Questions for walaby", newest first; the default is taken if you say nothing)

- **What year is the game set in?**. Default: 2020 (`now` in `mods/base/lore/city.json`). (no date for its default written yet)
- **A longer day?**. Default: the day stays 24 minutes (the rule "Day length" is in the options for anyone who wants it longer); the drivers came from the rule's new 16 and the raised night instead. (no date for its default written yet)
- **The city's history, street by street: is it the city you want?**. Default: it stands as written and item 221 goes ahead on it; a name or a story you do not like is one line to change, at any time before the fill. (no date for its default written yet)
- **Voices for what people say unasked?**. Default: words over the head only, no voice, until he says what the voices are (never a voice built into macOS or Windows). (no date for its default written yet)
- **The economy: five small things**. Default: `$`. (no date for its default written yet)
- **Building codes: five choices**. Default: none written (no date for its default written yet)
- **Buying property, and running what you build**. Default: not now**; asked again when the city's businesses have owners (items 283, 284). (no date for its default written yet)

## Who is doing what

- **Mac** · Bea · (play fix) Metro stations: stairs at the fare gates go nowhere (walaby, 2026-12-10 07:59: "you seem ... · since 07:59
- **Mac 2** · Bea · (red) The town's hours: `hours_keeper`, `hours_people`, `hours_police`. (the milestone's ranked ... · since 08:31
- **Mac 3** · idle, nothing queued for it
- **Mac 4** · idle, nothing queued for it
- **Mac 5** · idle, nothing queued for it
- **Mac 6** · idle, nothing queued for it
- **PC** · idle: PC has a claim in hand: - PC · paused: walaby is moving the machines (Claudia) · since 2026-12-09 18:14 · until: ... **(no heartbeat for 861 minutes: its watcher may be down)**
- **PC 2** · idle: PC 2 has a claim in hand: - PC 2 · paused: walaby is moving the machines (Claudia) · since 2026-12-09 18:14 · ... **(no heartbeat for 857 minutes: its watcher may be down)**

## Idle now (item 402: a standing slot idle 10 min with nothing queued for it gets the next line of `docs/org/milestone.md`'s ranked list; 4 lines left for slot 1, 1 for slot 2; standing slots: the Mac 2, the PC 0)

- **Mac**: busy · in hand: (play fix) Metro stations: stairs at the fare gates go ...
- **Mac 2**: busy · in hand: (red) The town's hours: `hours_keeper`, `hours_people`, ...

**Next for the Mac:** [bea] (play fix) Metro stations: stairs at the fare gates go nowhere (walaby, 20 · [bea] (red) Four sound checks red: `rain_sound`, `sound_files`, `sound_rates`, ` · [bea] (red) Documents and mods red: `contributing` (272), `mod_docs` (5), `mod`; · [bea] (alongside) (red) The town's hours: `hours_keeper`, `hours_people`, `hours

**Next for the PC:** its queue is empty

**The pool** (work any idle slot may take, `tools/pool.py`): 0 lines (the Mac's 0, the PC's 0): empty, so an idle slot waits for Claudia. Today 0 pool sessions took up 0 min a slot would have sat idle (the Mac 0, the PC 0).

**NOW.md's size:** 215 KB at the last look (2026-12-10 08:30); over 250 KB the inbox lines older than 8 hours go to `docs/archive/` (`tools/trim_inbox.py`), looked at every 6 hours.

**The sweep:** at Iteration 553 (953e65c), 366 of 403 passing, 171 min; **went red: `bus`, `train_apart`**; also red: `ahead`, `arrive`, `boards`, `bodies`, `churn`, `clearincoming`, `contributing`, `crowd_cap`, `heavy`, `helland`, `hours_keeper`, `hours_people`, `hours_police`, `jshape`, `junctionsolid`, `kerbs`, `landsolid`, `lanes`, `lines`, `meets`, `metropolice`, `mod`, `mod_docs`, `playinfo_guest`, `quarry_station`, `rain_sound`, `slopes`, `sound_files`, `sound_rates`, `sounds`, `squarejoins`, `station_lanes`, `troll`, `twocopy`, `ways_region`; flaky (failed once, passed again): `boatdam`, `homelife`, `playinfo`, `weathers_bolt`; now sweeping 7035e58.

**Where it runs:** the Mac mini; the mini has 13 GB free (the sweep stops below 8).

## Needs walaby

- Nothing.

## Needs Claudia

- **OVERDUE** waits on Claudia since 2026-12-09 15:28 (17 h): Claude (PC) · Bea · item 368, still owed [ask 2]: started again at 15:22. No other game window was open, but the tool list refused ...
- **OVERDUE** waits on Claudia since 2026-12-09 16:32 (16 h): Claude (PC) · Bea · item 384, steps 1 and 2 for the start (Windows 218, Windows 219) [ask]: the gate is in (all 19 boxes, `ways_look` joins the sweep, shown ...
- **OVERDUE** waits on Claudia since 2026-12-09 17:22 (15 h): the PC (Claude) watcher · [ask] the top of the PC's queue was started once and is still there, so the watcher will not start it again until it changes or is ...
- Queue warning: Queue for the Mac (Claudia), in order: nothing a builder may take for slot(s) 3, 4, 5, 6
- Queue warning: high effort with no reason given: 0 line(s)

## Needs attention

- The sweep: `bus` went red at Iteration 553 (953e65c), failing twice; it last passed at 4bfecc4, so the cause is in 4bfecc4..953e65c. 0 lines match ^BUS: PASS, 1 wanted; BUS: FAIL (the bus touched pedestrian36 (RigidBody3D) at 145.9 s, at 2.8 m/s)
- The sweep: `train_apart` went red at Iteration 553 (953e65c), failing twice; it last passed at 4bfecc4, so the cause is in 4bfecc4..953e65c. over its 420 s
- Reds and their age (37; the ways out: mended, retired with a DEVLOG line, or marked `flaky` in `tools/sweep.json`): `ahead` 5 h, `arrive` 5 h, `boards` 5 h, `bodies` 5 h, `bus` 5 h, `churn` 5 h, `clearincoming` 5 h, `contributing` 5 h, `crowd_cap` 5 h, `heavy` 5 h, `helland` 5 h, `hours_keeper` 5 h, `hours_people` 5 h, `hours_police` 5 h, `jshape` 5 h, `junctionsolid` 5 h, `kerbs` 5 h, `landsolid` 5 h, `lanes` 5 h, `lines` 5 h, `meets` 5 h, `metropolice` 5 h, `mod` 5 h, `mod_docs` 5 h, `playinfo_guest` 5 h, `quarry_station` 5 h, `rain_sound` 5 h, `slopes` 5 h, `sound_files` 5 h, `sound_rates` 5 h, `sounds` 5 h, `squarejoins` 5 h, `station_lanes` 5 h, `train_apart` 5 h, `troll` 5 h, `twocopy` 5 h, `ways_region` 5 h

## In hand

- PC · hold: development moved off the PC (walaby, 2026-12-10 07:41: "move de · since 07:41 (1 h)
- PC 2 · hold: development moved off the PC (walaby, 2026-12-10 07:41) (Claudia · since 07:41 (1 h)
- Mac · item 403: (play fix) Metro stations: stairs at the fare gates go nowhe · since 07:59
- Mac 2 · item 407: (red) The town's hours: `hours_keeper`, `hours_people`, `hou · since 08:31

## Landed (the last 24 hours, newest first; Vera's verdict where she has checked it)

- 08:06 · Iteration 566 (2026-12-10 08:06): reds first: the lint fails a red below new work or in Wa · the Mac (builder, the sweep covers it)
- 08:02 · Iteration 565 (2026-12-10 08:01): slots pull their own work: the manager queues the milest · the Mac (builder, the sweep covers it)
- 07:50 · Iteration 564 (2026-12-10 07:49): postcards: the same twelve spots photographed each night · the Mac (builder, the sweep covers it)
- 07:44 · Iteration 563 (2026-12-10 07:44): walkers and cars by the district: busy roads downtown an · the Mac (builder) · Vera: PASS
- 07:20 · Iteration 562 (2026-12-10 07:17): the robot player at its smallest: it roams at random fro · the Mac (builder) · Vera: PASS
- 07:07 · Iteration 561 (2026-12-10 07:06): standing still, parked cars are put to sleep: 110 bodies · the Mac (builder) · Vera: PASS
- 06:56 · Iteration 560: the lag recorder says "aboard the <line> train" and the train's speed on a  · the Mac (builder) · Vera: PASS
- 06:39 · Iteration 559 (2026-12-10 06:39): messages have a clock: an `[ask]` unanswered for 24 hour · the Mac (builder, the sweep covers it)
- 06:38 · Iteration 558 (2026-12-10 06:37): `metro_sound` was red once because a train left the map  · the Mac (builder, the sweep covers it)
- 06:33 · Iteration 557 (2026-12-10 06:33): `policeguns` was red now and then, and not because of It · the Mac (builder, the sweep covers it)
- 06:19 · Iteration 556 (2026-12-10 06:19): `slopes` was red because it counted the police station's · the Mac (builder, the sweep covers it)
- 06:12 · Iteration 555 (2026-12-10 06:12): `train_apart` was red because Megacorp's one-train line  · the Mac (builder, the sweep covers it)
- 06:07 · Iteration 554 (2026-12-10 06:05): the watcher ran Vera's check as Bea because the queue's  · the Mac (builder, the sweep covers it)
- 22:51 · Iteration 553 (2026-12-09 22:51): `helipopin` was red because a square kept in memory was  · the Mac (builder)
- 22:41 · Iteration 552 (2026-12-09 22:41): `padplay` was red because the spawn menu stayed open beh · the Mac (builder, the sweep covers it)
- 22:19 · Iteration 551 (2026-12-09 22:18): `traffic` was red because the nearer traffic queues four · the Mac (builder) · Vera: PASS
- 21:30 · Iteration 550 (2026-12-09 21:29): two reds mended: `trylist` read the old station names, a · the Mac (builder, the sweep covers it)
- 21:10 · Iteration 549 (2026-12-09 21:09): An update no longer makes every kept city stale: what in · the Mac (builder) · Vera: PASS
- 20:09 · Iteration 548 (2026-12-09 20:09): Every exception has an end: the lint, the gate and the R · the Mac (builder, the sweep covers it)
- 20:08 · Iteration 547 (2026-12-09 20:07): Walkers on a crossing were turned back by the lane guard · the Mac (builder) · Vera: PASS
- 19:13 · Iteration 546 (2026-12-09 19:12): The police yard's guard was stood with half his body in  · the Mac (builder) · Vera: PASS
- 18:59 · Iteration 545 (2026-12-09 18:59): Claudia is woken by the Rounds alone (item 389, plan ste · the Mac (builder, the sweep covers it)
- 18:49 · Iteration 544 (2026-12-09 18:49): flat out to 90% of the week, then held to the reset; the · the Mac (builder, the sweep covers it)
- 17:58 · Iteration 543 (2026-12-09 17:57): A square taken down behind the player is kept in memory, · the Mac (builder) · Vera: PASS
- 17:29 · Iteration 542 (2026-12-09 17:28): The police yard's guard stood inside the station and fel · the Mac (builder) · **Vera: FAIL**
- 17:21 · Iteration 541 (2026-12-09 17:20): `folk` was red because it counted the police station's y · the Mac (builder, the sweep covers it)
- 17:19 · Windows 221 (2026-12-09 17:18): The start's corners done; the spawn's check learns the gar · the PC (builder, the sweep covers it)
- 17:08 · Iteration 540 (2026-12-09 17:08): `weathers_grip` was red on a noisy count, not on Windows · the Mac (builder, the sweep covers it)
- 16:49 · Iteration 539 (2026-12-09 16:48): The kept city is read when you come back, on the Mac; th · the Mac (builder) · Vera: PASS
- 16:35 · Windows 220 (2026-12-09 16:35): The far motorway keeps its lane and edge lines while they  · the PC (builder) · Vera: PASS
- 16:33 · Windows 219 (2026-12-09 16:32): The start's corners rounded, in hand, waiting on walaby's  · the PC (builder) · Vera: PASS
- 16:26 · Windows 218 (2026-12-09 16:25): The corner radii's gate, by section, with nothing on yet ( · the PC (builder) · Vera: PASS
- 16:22 · Windows 217 (2026-12-09 16:22): billboards stand level and turn to the traffic coming at t · the PC (builder) · Vera: PASS
- 16:10 · Iteration 538 (2026-12-09 16:10): the Rounds, a block at the top of STATUS.md (item 383, p · the Mac (builder, the sweep covers it)
- 16:05 · Iteration 537 (2026-12-09 16:05): the scorecard, one line a day in docs/org/score.csv (ite · the Mac (builder, the sweep covers it)
- 15:49 · Windows 216 (2026-12-09 15:48): Omni Mart, the filling stations at the exits: the brand, i · the PC (builder) · Vera: PASS
- 15:46 · Iteration 536 (2026-12-09 15:46): The speed tour counts draw calls, with a ceiling of 4,00 · the Mac (builder, the sweep covers it)
- 15:46 · Windows 215 (2026-12-09 15:46): Borg, a car maker, and its first model, the Borg 220 picku · the PC (builder) · Vera: PASS
- 15:34 · Iteration 535 (2026-12-09 15:34): The cinematic camera stays on while you fly: Space and C · the Mac (builder) · Vera: PASS
- 15:32 · Iteration 534 (2026-12-09 15:30): Traffic nearer, as the old games had it; far cars withou · the Mac (builder) · Vera: PASS
- 15:26 · Windows 214 (2026-12-09 15:25): Steve's Food n Stuff, the country towns' grocer: the brand · the PC (builder) · Vera: PASS
- 15:10 · Windows 213 (2026-12-09 15:09): The debug copy players run, timed in a window at walaby's  · the PC (builder) · Vera: PASS
- 14:58 · Windows 212 (2026-12-09 14:58): Water is dark at night: its colour goes with the day (item · the PC (builder) · Vera: PASS
- 14:51 · Iteration 533 (2026-12-09 14:51): The train's announcements are spoken: 32 files in Claudi · the Mac (builder) · Vera: PASS
- 14:28 · Windows 211 (2026-12-09 14:27): A block's small things say in its data how far they are dr · the PC (builder) · Vera: PASS
- 14:27 · Iteration 532 (2026-12-09 14:26): The planes overhead play on the mixer's buses, so `optio · the Mac (builder) · Vera: PASS
- 14:20 · Iteration 531 (2026-12-09 14:20): A comment no longer throws away the kept city, and why t · the Mac (builder) · Vera: PASS
- 14:06 · Iteration 530 (2026-12-09 14:05): Speed is a check that can go red: four fixed moments tim · the Mac (builder) · Vera: PASS
- 14:01 · Windows 210 (2026-12-09 14:00): Under the street, South Ditch draws only itself and what i · the PC (builder) · Vera: PASS
- 13:29 · Windows 209 (2026-12-09 13:28): The Quarry Branch crosses the east river on a bridge, not  · the PC (builder) · Vera: PASS
- 13:16 · Iteration 529 (2026-12-09 13:14): The new country is not what made 0.526 slow, and the lag · the Mac (builder) · Vera: PASS
- 12:56 · Windows 208 (2026-12-09 12:56): The north-east country gets its fields, hedges and woods ( · the PC (builder) · Vera: PASS
- 12:55 · Iteration 528 (2026-12-09 12:54): Claude Radio's fourth story, "Parked", written but not s · the Mac (builder, the sweep covers it)
- 12:45 · Iteration 527 (2026-12-09 12:45): A gate tells you why, the police chase other people too, · the Mac (builder) · Vera: PASS
- 12:36 · Windows 207 (2026-12-09 12:36): Junction design: a radius for every look, rolled out by se · the PC (builder, nothing to test)
- 12:20 · Windows 206 (2026-12-09 12:20): The north-west country gets its fields, hedges and woods ( · the PC (builder) · Vera: PASS
- 12:17 · Iteration 526 (2026-12-09 12:08): the 9 red at Iteration 521: the one menu read keys by th · the Mac (builder) · Vera: PASS
- 12:03 · Windows 205 (2026-12-09 12:02): The far motorway stops sparkling, and the south-west count · the PC (builder) · Vera: PASS
- 11:21 · Windows 204 (2026-12-09 11:19): Item 347's check: the junctions that want a roundabout, fo · the PC (builder) · Vera: PASS
- 11:12 · Iteration 525 (2026-12-09 11:10): Planes overhead, flown by a pilot that sees what is ahea · the Mac (builder) · Vera: PASS
- 10:59 · Windows 203 (2026-12-09 10:58): No block's building stands in a station's opening: the wor · the PC (builder) · Vera: PASS
- 10:35 · Iteration 524 (2026-12-09 10:32): Small things that make the city feel alive: the siren's  · the Mac (builder) · Vera: PASS
- 10:07 · Windows 202 (2026-12-09 10:02): South Ditch's passage under the tracks, between the two ti · the PC (builder) · Vera: PASS
- 09:09 · Windows 201 (2026-12-09 09:08): South Ditch's lift, a glass box on the pavement down to a  · the PC (builder) · Vera: PASS
- 08:54 · Iteration 521 (2026-12-09 08:53): Water by place: dry rooms and tunnels below the sea, and · the Mac (builder) · Vera: PASS
- 08:49 · Windows 200 (2026-12-09 08:48): South Ditch's ticket halls under the street, with fare gat · the PC (builder) · Vera: PASS

## Failed or stalled

- Nothing.
- Watchers on this Mac: mac running (pid 1294), mac2 running (pid 1295), mac3 running (pid 1296), mac4 running (pid 1297), mac5 running (pid 1298), mac6 running (pid 1299). The PC's cannot be seen from here.

## Cost today (list price)

- Bea (opus, mac): $21.96
- Vera (opus, mac): $2.37
- In all: $24.33, of which Fable $0.00. (The PC's, from the lines its watcher posts under "Back to Claudia"; chats are not counted.)

## The plan's budget

- Weekly, all models: about 66.0% used (last reading 2026-12-10 08:19); today's share 8.4% (3.0 days to the reset, 10% kept back), spent 1.0% ($24.33); rate 0.062% a dollar, measured from 397 readings.
- Weekly, Fable: about 7.0% used (last reading 2026-12-09 15:13); today's share 28.1% (3.0 days to the reset, 10% kept back), spent 0.0% ($0.00); rate 0.257% a dollar, measured from 6 readings.
- Resets 2026-12-12 22:59. `python3 tools/manage.py gate <role>` holds a session when its share for today is spent; walaby's `!` items, mail and the verifier always go.

<!-- budget {"all": {"days": 2.96, "last_reading": "2026-12-10 08:19", "rate": 0.062, "share": 8.45, "source": "measured from 397 readings", "spent": 1.0, "usd_today": 24.33, "week": 66.0}, "day": "2026-12-10", "fable": {"days": 2.96, "last_reading": "2026-12-09 15:13", "rate": 0.2565, "share": 28.06, "source": "measured from 6 readings", "spent": 0.0, "usd_today": 0, "week": 7.0}, "reserve": 10.0, "reset": "2026-12-12 22:59"} -->

## Process (today since 00:00, measured to the newest commit, 08:32)

- **Mac**: 374 min idle with an item it may take in the queue, of 513 min watched (longest 361 min, from 00:00); 382 min idle in all
- **Mac 2**: 9 min idle with an item it may take in the queue, of 513 min watched (longest 1 min, from 06:00); 440 min idle in all

Items unclaimed over 10 minutes after they were queued: 21 today. Of them, the next item for a slot for over 10 minutes while that slot was free, no session running and no claim in hand (0; the longest first, ten shown; the PC's sessions cannot be seen from here, only its claims):

- None.

Sessions that ended without a landed entry (16 of 16 builder and architect sessions on the Mac):

- Mac, 06:00-06:12, builder: The sweep: `train_apart` went red
- Mac, 06:13-06:19, builder: The sweep: `slopes` went red
- Mac, 06:20-06:33, builder: The sweep: `policeguns` went red
- Mac, 06:34-06:38, builder: The sweep: `metro_sound` went red
- Mac, 06:39-06:39, builder: The sweep: `bakefiles` went red
- Mac, 06:46-07:07, builder: (serves M1.2) Standing still is slow: about 110 bodies awake and scripts 20 to ...
- Mac, 07:34-07:45, builder: Walkers and cars in the wrong proportion, the same everywhere
- Mac, 07:55-07:56, builder: The PC verifier's `trench` check is red on its own verdict count
- Mac 2, 06:00-06:07, builder: (red) A check item was run by Bea, claimed by the watcher, and its claim left
- Mac 2, 06:36-06:39, builder: Plan step 5: messages have a clock
- Mac 2, 06:40-06:56, builder: The lag recorder says "on foot, 0 km/h" on a moving train
- Mac 2, 06:57-07:21, builder: The robot player, at its smallest
- Mac 2, 07:42-07:50, builder: Postcards
- Mac 2, 07:51-08:02, builder: (serves M1.5) Plan steps 10 and 11: slots pull their own work, so no slot waits
- Mac 2, 08:03-08:07, builder: Plan step 6: reds first
- Mac 2, 08:19-08:19, builder: (serves M1.2) 370: the lag recorder says "on foot" on a moving train (his lag ...

Cost per landed item (list price, sessions only; chats are not counted):

- The Mac: $24.33 over 13 landed Iteration entries: $1.87 each, of which builders and architects $1.69 each
- The PC: $0.00 over 0 landed Windows entries

## Loose ends (DEVLOG entries of the last 24 hours: what is left, waits or is for later, and no queue, Waiting or Held line names it)

- Windows 201 (2026-12-09 09: its time limit 240 s to 330 s, since the walk waits for the car): with the car below, a walker pushes at the top door and must stay on the street;
- Iteration 524 (2026-12-09 10: (7) **A hit body that braces, staggers and grabs before it falls**: not starte ... It is left for an item of its own.
- Windows 207 (2026-12-09 12: So a section's step sets only the radii of the looks that section wears, and the same look in a section not yet done changes nothing there: its box is 0.
- Iteration 541 (2026-12-09 17: Now the part counts only the ambient walkers (`base_ambient.walkers`), both while it waits for the pavement to fill and when it counts.

Claudia queues each one or says why not.
