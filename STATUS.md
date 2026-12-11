Written 2026-12-11 10:46 by `tools/manage.py` from `origin/main` (0a912a2), the watch logs and the cost logs. Generated: never edit or merge it; the Mac is its only writer.

# The Rounds

ROUNDS: 4 at 2026-12-11 10:46
- **2 waits on Claudia over 2 h** (the oldest: Claude (PC, Bea) · [ask] item 423 not started: the session's tool ...) · since 2026-12-10 13:10 · Claudia's · fallback: her wake script (`tools/claudia_wake.sh`) wakes her · at its next look
- **1 check went red at the sweep** (weathers_bolt) · since Iteration 609 · Claudia's · fallback: the manager queues each one (`sweep_moves`) · at its next write
- **The week is forecast over the budget** (all models: 87.0% spent at 72.1% of the week gone; at this pace it ends at 120% by the reset, 2026-12-12 22:59) · Claudia's · fallback: the daily gate holds each day at its share · at her next look
- **24 reds in the Mac's lane** (more than 5: arrive, churn, country, crowd_cap ...) · since Iteration 609 · Claudia's · fallback: the Mac's first slot takes reds only · at once

## The daily note (2026-12-10 19:00; drafted by `tools/manage.py` at 2026-12-10 19:03, kept until tomorrow's)

### What landed

- 48 items in the 24 hours to 19:00: 48 from the Mac, 0 from the PC.

### To play (`NOW.md`, "For walaby to try")

- Nothing waits on you.

### The budget's pace

- 79.0% of the week spent at 60.0% of it gone; at this pace the week ends at 131%.

### Reds

- 20 in the Mac's lane: arrive, churn, contributing, country, crowd_cap, helland, jshape, junctionsolid and 12 more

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

- **Yes**: PC is idle (nothing in a window; a session that wants the game waits for yours) (since 05:08)

### Waiting on your eye (`NOW.md`, "For walaby to try")

- Nothing waits on you.

### Questions for you (the DEVLOG's "Questions for walaby", newest first; the default is taken if you say nothing)

- None open.

## Who is doing what

- **Mac** · Bea · A teleport or a respawn leaves the player "aboard" a train (walaby's lag report of 0.614, ... · since 10:45
- **PC** · idle: nothing queued since 05:08
- **PC 2** · idle: PC 2 has a claim in hand: - PC 2 · paused: walaby is moving the machines (Claudia) · since 2026-12-09 18:14 · ... **(no heartbeat for 2420 minutes: its watcher may be down)**

## Idle now (item 402: a standing slot idle 10 min with nothing queued for it gets the next line of `docs/org/milestone.md`'s ranked list; 2 lines left for slot 1, 0 for slot 2; standing slots: the Mac 1, the PC 0)

- **Mac**: busy · in hand: A teleport or a respawn leaves the player "aboard" a train ...

**Next for the Mac:** [opus] A teleport or a respawn leaves the player "aboard" a train (walaby's lag  · [opus] Downtown's physics scripts take 10 to 15 ms a step, with single steps of  · [bea] Somebody fighting a person goes on hitting them after a player hits the fi · [bea] A guest sees the crowd round another player frozen past 175 m (walaby, 202

**Next for the PC:** its queue is empty

**The pool** (work any idle slot may take, `tools/pool.py`): 0 lines (the Mac's 0, the PC's 0): empty, so an idle slot waits for Claudia. Today 0 pool sessions took up 0 min a slot would have sat idle (the Mac 0, the PC 0).

**NOW.md's size:** 102 KB at the last look (2026-12-11 10:34); over 250 KB the inbox lines older than 8 hours go to `docs/archive/` (`tools/trim_inbox.py`), looked at every 6 hours.

**The sweep:** at Iteration 609 (36e8695), 410 of 434 passing, 171 min; **went red: `hours_people`, `playinfo`, `weathers_bolt`, `wreck`**; also red: `arrive`, `churn`, `country`, `crowd_cap`, `goreplaces`, `helland`, `hours`, `jshape`, `junctionsolid`, `kerbs`, `landsolid`, `lanes`, `lines`, `mod_docs`, `quarry_station`, `runabout_frames`, `squarejoins`, `station_lanes`, `twocopy`, `ways_region`; flaky (failed once, passed again): `fare_gates`, `homelife`, `metropeople`, `walkabout`, `walkabout_rain`; now sweeping d0ed086.

**Where it runs:** the Mac mini; the mini has 12 GB free (the sweep stops below 8).

## Needs walaby

- Nothing.

## Needs Claudia

- **OVERDUE** waits on Claudia since 2026-12-10 13:10 (22 h): Claude (PC, Bea) · [ask] item 423 not started: the session's tool permissions refuse reading walaby's Downloads folder (only the project folder may be listed ...
- **OVERDUE** waits on Claudia since 2026-12-10 13:10 (22 h): the PC (Claude) watcher · [ask] the top of the PC's queue was started once and is still there, so the watcher will not start it again until it changes or is ...
- Queue warning: high effort with no reason given: 0 line(s)

## Needs attention

- The sweep: `hours_people` went red at Iteration 609 (36e8695), failing twice; it last passed at 2a89394, so the cause is in 2a89394..36e8695. 0 lines match ^HOURS: PASS, 1 wanted; HOURS: FAIL (1 of 6 verdicts)
- The sweep: `playinfo` went red at Iteration 609 (36e8695), failing twice; it last passed at 2a89394, so the cause is in 2a89394..36e8695. 0 lines match ^PLAYINFO: PASS, 1 wanted; PLAYINFO: FAIL (11 verdicts, 1 failed)
- The sweep: `weathers_bolt` went red at Iteration 609 (36e8695), failing twice; it last passed at 2a89394, so the cause is in 2a89394..36e8695. 0 lines match ^WEATHERS: PASS, 1 wanted; WEATHERS: FAIL (8 verdicts, 1 failed)
- The sweep: `wreck` went red at Iteration 609 (36e8695), failing twice; it last passed at 2a89394, so the cause is in 2a89394..36e8695. 0 lines match ^WRECK: PASS, 1 wanted; WRECK: FAIL ( a car was taken out of the traffic)
- Reds and their age (24; the ways out: mended, retired with a DEVLOG line, or marked `flaky` in `tools/sweep.json`): `arrive` 31 h, `crowd_cap` 31 h, `helland` 31 h, `jshape` 31 h, `junctionsolid` 31 h, `kerbs` 31 h, `landsolid` 31 h, `lanes` 31 h, `lines` 31 h, `squarejoins` 31 h, `station_lanes` 31 h, `twocopy` 31 h, `ways_region` 31 h, `country` 17 h, `churn` 10 h, `goreplaces` 7 h, `hours` 7 h, `mod_docs` 7 h, `quarry_station` 7 h, `runabout_frames` 7 h, `hours_people` 3 h, `playinfo` 3 h, `weathers_bolt` 3 h, `wreck` 3 h

## In hand

- PC 2 · hold: development moved off the PC (walaby, 2026-12-10 07:41) (Claudia · since 07:41 (27 h)
- Mac · item 463: A teleport or a respawn leaves the player "aboard" a train ( · since 10:45
- **FLAG** PC 2's claim (hold: development moved off the PC (wala) has had no push touching its files for over 2 hours (since 08:23)

## Landed (the last 24 hours, newest first; Vera's verdict where she has checked it)

- 10:44 · Iteration 621 (2026-12-11 10:43): the whole map open no longer costs 190 ms a frame: the b · the Mac (builder)
- 10:34 · Iteration 620 (2026-12-11 10:33): the Ditch Line's south-west portal moved off the Plat's  · the Mac (builder)
- 10:20 · Iteration 619 (2026-12-11 10:19): the Ditch Line's portal: hole off the street, a slot and · the Mac (builder)
- 09:56 · Iteration 618 (2026-12-11 09:57): contributing green again: four tools and seven checks na · the Mac (builder, the sweep covers it)
- 09:54 · Iteration 617: hours green again: the together curve stops at 23 (item 468) · the Mac (builder)
- 08:23 · Windows 224 (2026-12-11 08:23): a review of the last 24 hours; the drop folder's holes shu · the PC (builder, the sweep covers it)
- 06:59 · Iteration 616 (2026-12-11 06:58): people go into shops, carry shopping home, stand about a · the Mac (builder)
- 06:26 · Iteration 615 (2026-12-11 06:26): a body in the street is found: kneel, run, call, film, g · the Mac (builder)
- 06:00 · Iteration 614 (2026-12-11 06:00): a friend hurt is answered: fight, run and call, or kneel · the Mac (builder)
- 05:37 · Iteration 613 (2026-12-11 05:37): the map names the city's districts and the mill's (item  · the Mac (builder)
- 05:32 · Iteration 612 (2026-12-11 05:31): the hours README gives `together` and `party_size` their · the Mac (builder, the sweep covers it)
- 05:30 · Iteration 611 (2026-12-11 05:29): people on a crossing wait for the bus driving past inste · the Mac (builder)
- 05:06 · Windows 223 (2026-12-11 05:06): the drop folder takes pictures and sound, and makes a drop · the PC (builder, the sweep covers it)
- 04:49 · Windows 222 (2026-12-11 04:49): a drop folder on the PC: data and documents left in .test/ · the PC (builder, the sweep covers it)
- 04:47 · Iteration 610: poster PNGs read off the main thread, with no export warning (item 448) · the Mac (builder)
- 04:40 · Iteration 609: CONTRIBUTING.md slimmed, its test table and watcher notes moved (item 447) · the Mac (builder, the sweep covers it)
- 23:34 · Iteration 608 (2026-12-10 23:34): a tap pins the person card (item 440) · the Mac (builder)
- 23:20 · Iteration 607 (2026-12-10 23:20): a guest is sent only the people near them (item 446, doc · the Mac (builder)
- 22:57 · Iteration 606 (2026-12-10 22:56): people walk out together (item 445, docs/people.md Job 3 · the Mac (builder)
- 22:06 · Iteration 605 (2026-12-10 22:06): a person can go after a person (item 444, docs/people.md · the Mac (builder)
- 21:44 · Iteration 604 (2026-12-10 21:44): the game's calendar starts on 1 June 2030 (item 426) · the Mac (builder)
- 21:36 · Iteration 603 (2026-12-10 21:35): somebody a gun is aimed at answers it: the reactions tab · the Mac (builder)
- 21:23 · Iteration 602 (2026-12-10 21:23): the idle bake stays within 10 rings of the player and do · the Mac (builder)
- 21:05 · Iteration 601 (2026-12-10 21:05): the motorway, overpass and ramp read from kept files dra · the Mac (builder)
- 21:00 · Iteration 600 (2026-12-10 20:59): people by the bus door are no longer flung at 100 to 250 · the Mac (builder)
- 20:59 · Iteration 599 (2026-12-10 20:59): the relay's mirror carries the project's state beside it · the Mac (builder, the sweep covers it)
- 20:44 · Iteration 598 (2026-12-10 20:43): a helicopter taken over in the air keeps its rotor turni · the Mac (builder)
- 20:27 · Iteration 597 (2026-12-10 20:20): a respawn 140 m away no longer reads as 280 m/s and queu · the Mac (builder)
- 20:13 · Iteration 596 (2026-12-10 20:14): the lag recorder reads a hitch's own physics steps; the  · the Mac (builder)
- 19:41 · Iteration 595 (2026-12-10 19:41): the relay mirrors a file a script, and the PC's Play pas · the Mac (builder, the sweep covers it)
- 19:34 · Iteration 594 (2026-12-10 19:34): the PC's relay: the source out to its `.test/` as Markdo · the Mac (builder)
- 18:32 · Iteration 593 (2026-12-10 18:32): a person's medical history, kept in their cast record an · the Mac (builder)
- 18:23 · Iteration 592 (2026-12-10 18:23): taking a standing car never puts its driver inside somet · the Mac (builder)
- 18:02 · Iteration 591 (2026-12-10 18:00): the watcher frees a dead claim before it waits on mail,  · the Mac (builder, the sweep covers it)
- 17:40 · Iteration 590 (2026-12-10 17:39): from a helicopter over the centre, the far stand-in cars · the Mac (builder)
- 17:01 · Iteration 589 (2026-12-10 17:01): three lines of the lag report that misled are put right: · the Mac (builder)
- 16:53 · Iteration 588 (2026-12-10 16:53): the idle camera goes round an aircraft slowly, a circle  · the Mac (builder)
- 16:42 · Iteration 587 (2026-12-10 16:41): the kept city was read on the train; the lag report coun · the Mac (builder)
- 13:38 · Iteration 586 (2026-12-10 13:37): namelesswalaby Radio, 91.7: three of walaby's own record · the Mac (builder)
- 12:44 · Iteration 583 (2026-12-10 12:43): the frozen organisation's rules move out of CLAUDE.md to · the Mac (builder, the sweep covers it)
- 12:42 · Iteration 582 (2026-12-10 12:42): the budget gate builds its figure in place; a session's  · the Mac (builder, the sweep covers it)
- 12:42 · Iteration 581 (2026-12-10 12:37): the lag report says what a physics step is made of: scri · the Mac (builder)
- 12:36 · Iteration 580 (2026-12-10 12:36): the core set is the gate: 38 checks that guard play; a r · the Mac (builder, the sweep covers it)
- 12:31 · Iteration 581 (2026-12-10 12:30): a square kept in memory keeps its heights too, so waking · the Mac (builder)
- 12:02 · Iteration 580 (2026-12-10 12:02): `bodies` waits while the city is still being built: its  · the Mac (builder, the sweep covers it)
- 11:44 · Iteration 579 (2026-12-10 11:44): back to one builder and one list; the manager reports an · the Mac (builder, the sweep covers it)
- 11:37 · Iteration 578 (2026-12-10 11:36): the check runners find a script's program off PATH, and  · the Mac (builder, the sweep covers it)
- 11:20 · Iteration 577 (2026-12-10 11:19): `boards` green again: a board showing its platform annou · the Mac (builder, the sweep covers it)
- 10:46 · Iteration 576 (2026-12-10 10:46): no time later than the clock: the push guard checks ever · the Mac (builder, the sweep covers it)

## Failed or stalled

- Nothing.
- Watchers on this Mac: mac running (pid 9539). The PC's cannot be seen from here.

## Cost today (list price)

- Bea (opus, mac): $22.12
- Bea (sonnet, mac): $0.66
- In all: $22.77, of which Fable $0.00. (The PC's, from the lines its watcher posts under "Back to Claudia"; chats are not counted.)

## The plan's budget

- Weekly, all models: about 87.0% used (last reading 2026-12-11 10:44); today's share 9.2% (2.0 days to the reset, 0% kept back), spent 5.0% ($22.77); rate 0.067% a dollar, measured from 451 readings.
- Weekly, Fable: about 7.0% used (last reading 2026-12-09 15:13); today's share 47.5% (2.0 days to the reset, 0% kept back), spent 0.0% ($0.00); rate 0.257% a dollar, measured from 6 readings.
- Pace, all models: 87.0% of the week spent at 72.1% of it gone; at this pace the week ends at 120%.
- Pace, Fable: 7.0% of the week spent at 72.1% of it gone; at this pace the week ends at 10%.
- Resets 2026-12-12 22:59. `python3 tools/manage.py gate <role>` holds a session when its share for today is spent; walaby's `!` items, mail and the verifier always go.

<!-- budget {"all": {"days": 1.96, "last_reading": "2026-12-11 10:44", "rate": 0.0667, "share": 9.19, "source": "measured from 451 readings", "spent": 5.0, "start_week": 1.0, "usd_today": 22.77, "week": 87.0}, "day": "2026-12-11", "fable": {"days": 1.96, "last_reading": "2026-12-09 15:13", "rate": 0.2565, "share": 47.51, "source": "measured from 6 readings", "spent": 0.0, "start_week": 0.0, "usd_today": 0, "week": 7.0}, "reserve": 0.0, "reset": "2026-12-12 22:59"} -->

## Process (today since 00:00, measured to the newest commit, 10:45)

- **Mac**: 160 min idle with an item it may take in the queue, of 646 min watched (longest 149 min, from 07:19); 436 min idle in all

Items unclaimed over 10 minutes after they were queued: 25 today. Of them, the next item for a slot for over 10 minutes while that slot was free, no session running and no claim in hand (0; the longest first, ten shown; the PC's sessions cannot be seen from here, only its claims):

- None.

Sessions that ended without a landed entry (14 of 14 builder and architect sessions on the Mac):

- Mac, 04:36-04:42, builder: Slim `CONTRIBUTING.md` to cut the builder's context cost
- Mac, 04:43-04:47, builder: `core/ads.gd` loads poster PNGs on the main thread, and warns on export
- Mac, 04:48-05:30, builder: The bus brushes walkers at its side while driving
- Mac, 05:31-05:32, builder: `mod_docs` is red on main: `together` and `party_size` are in no table
- Mac, 05:32-05:37, builder: Wire the city's and the mill's districts in `tools/make_region.py`
- Mac, 05:38-06:01, builder: `docs/people.md` Job 4: the `friend_hurt` reaction
- Mac, 06:01-06:27, builder: `docs/people.md` Job 5: `body_found`, the crowd and the helpers
- Mac, 06:28-06:59, builder: `docs/people.md` Job 6: the `errand` slot and the first street errands
- Mac, 07:00-07:19, builder: The Ditch Line's portal at (-215, 55): a wall of ground across the tunnel ...
- Mac, 09:47-09:55, builder: First, before anything else
- Mac, 09:55-09:56, builder: (red) `contributing` is red again, 11 faults: four new tools and their checks ...
- Mac, 09:57-10:20, builder: The Ditch Line's portal at (-215, 55), narrowed to fit 80 turns: the hole on ...
- Mac, 10:21-10:34, builder: A portal never comes up beside a road: the buried box runs on under it
- Mac, 10:35-10:44, builder: The whole map ([M]) open costs 190 ms a frame

Cost per landed item (list price, sessions only; chats are not counted):

- The Mac: $22.77 over 13 landed Iteration entries: $1.75 each, of which builders and architects $1.75 each
- The PC: $0.00 over 3 landed Windows entries: $0.00 each, of which builders and architects $0.00 each

## Loose ends (DEVLOG entries of the last 24 hours: what is left, waits or is for later, and no queue, Waiting or Held line names it)

- Iteration 614 (2026-12-11 06: the call is made only about a player (a call about a person waits for the police's design, as Job 2 left it);
- Iteration 615 (2026-12-11 06: The call is the event `body_reported {entity, body, by, by_who}` for mods, and `crowd_called` (heat) only about a player who did it: a call about a person still waits for the police's design, as in Jobs 2 and 4.

Claudia queues each one or says why not.
