Written 2026-12-08 18:15 by `tools/manage.py` from `origin/main` (ef77a72), the watch logs and the cost logs. Generated: never edit or merge it; the Mac is its only writer.

**On your phone:** https://namelesswalaby.github.io/open-city/status.html (the same report, reloading itself every minute)

# Status

## For you

### Can you play on the PC now?

- **You are playing**: 1 game window on the PC is yours (no session starts the game while yours is open)

### Waiting on your eye (`NOW.md`, "For walaby to try")

- Nothing waits on you.

### Questions for you (the DEVLOG's "Questions for walaby", newest first; the default is taken if you say nothing)

- **A guest can no longer remove or weld what another player spawned while that player is in ...**. Default: keep it so.

## Who is doing what

- **Mac** · Bea · People walk in circles round one block: give them somewhere to go (walaby, 2026-12-08, playing on ... · since 16:03
- **Mac 2** · idle, nothing queued for it
- **Mac 3** · idle, nothing queued for it
- **Mac 4** · idle, nothing queued for it
- **Mac 5** · idle, nothing queued for it
- **Mac 6** · idle, nothing queued for it
- **PC** · Bea · a gun seen through a car window, pylons not flickering, heat shimmer, pictures and frames · since 17:56
- **PC 2** · idle: nothing queued since 09:03

## Idle now (item 153: the pool is fed from `tools/pool_seed.md` when a slot sits idle over 10 min; 0 lines left in it)

- **Mac**: busy · in hand: People walk in circles round one block: give them somewhere ...
- **Mac 2**: busy · idle since 18:15 (its last session ended)
- **Mac 3**: **idle 454 min** · idle since 10:40 (its last session ended)
- **Mac 4**: **idle 484 min** · idle since 10:10 (its last session ended)
- **Mac 5**: **idle 490 min** · idle since 10:04 (its last session ended)
- **Mac 6**: **idle 580 min** · idle since 08:34 (its last session ended)
- **PC**: busy · in hand: a gun seen through a car window, pylons not flickering, ...
- **PC 2**: **idle 552 min** · idle since 09:03 (heartbeat 18:10)

**Next for the Mac:** [bea] The rules menu's help box must not change size (walaby, 2026-12-08, playin · [bea high] Pop-in from the helicopter: measure every kind, then mend the worst ( · [bea] The sweep: 45 checks went red at once at Iteration 485 (8cbe993; put here  · [vera] Check Iteration 488 (2026-12-08 16: 29): traffic comes and goes only out 

**Next for the PC:** [bea] The look against the remasters' mistakes: weather, distance, skin and glas · [bea] `skylook` S5 went red at Windows 173: night fog is now 0.212, the check wa · [bea] The home by the start: a real house, and the game starts you there (walaby · [bea] The look's small details that a port threw away (walaby, 2026-12-08, sent 

**The pool** (work any idle slot may take, `tools/pool.py`): 0 lines (the Mac's 0, the PC's 0): empty, so an idle slot waits for Claudia. Today 1 pool session took up 38 min a slot would have sat idle (the Mac 38, the PC 0).

**NOW.md's size:** 232 KB at the last look (2026-12-08 13:56); over 250 KB the inbox lines older than 8 hours go to `docs/archive/` (`tools/trim_inbox.py`), looked at every 6 hours.

**The sweep:** at Iteration 485 (8cbe993), 235 of 314 passing, 172 min; **went red: `airseat`, `blaze`, `bumps_guest`, `cardrops`, `cartable`, `clothes`, `crashclasses`, `faroff`, `firsthints`, `footsteps`, `footsteps_region`, `fxlook`, `gorebar`, `goreplaces`, `goreswitch`, `guestsees`, `helikeys`, `helimix`, `hours`, `hours_doors`, `hours_drunk`, `hours_traffic`, `hours_where`, `hudfocus_guest`, `kerbknocks`, `lagrec`, `livery`, `load`, `megacorp_jobs`, `megacorp_jobs_region`, `mod`, `modcar`, `modpeople`, `modweapon`, `oxgate`, `oxgate_folk`, `pavement_bell`, `pickupcab`, `policeguns`, `pursuit`, `rail_look`, `roadlife`, `storm`, `textsize`, `walkabout_rain`, `wheelie`**; also red: `ahead`, `arrive`, `arterial`, `boards`, `bodies`, `bridges`, `clearincoming`, `contributing`, `crowd_cap`, `debugmenu`, `heavy`, `helipops`, `helland`, `hours_keeper`, `hours_people`, `hours_police`, `kerbs`, `landsolid`, `lanes`, `lines`, `meets`, `mod_docs`, `playinfo_guest`, `rain_sound`, `shopfronts`, `shopfronts_region`, `sound_files`, `sounds`, `station_lanes`, `town_day`, `troll`, `trylist`, `twocopy`; flaky (failed once, passed again): `station`, `takecar`, `trains`, `weathers_grip`; now sweeping 40600cb.

**Where it runs:** the Mac mini (lent for business hours today); the mini has 14 GB free (the sweep stops below 8).

## Needs walaby

- A verifier's report: 2026-12-07 00:42 · Vera, verifier (opus, medium), on the Mac · **A TEST FAILED** VERDICT: FAIL: the two-copy test (`tools/test.ps1`) now fails at "bot drove the parked car": the new 20 m car reach r
- A verifier's report: 2026-12-07 08:29 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: not verified. A copy of the game with a window was open the whole session, so I ran no test. Nothing br
- A verifier's report: 2026-12-08 08:36 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: trench check fails on its own verdict count (Windows 161 added a fifth verdict, `parapet`, but left `VE
- A verifier's report: 2026-12-08 16:46 · Vera, verifier (opus, medium), on the PC · **A TEST FAILED** VERDICT: FAIL: skylook S5. Windows 173 raised `fog_night` to #3e3f44, so fog at 22:00 now has luminance 0.212, and S5 
- The watcher mac stopped (08:34): cannot fast-forward; a human decides (CLAUDE.md, Two machines)

## Needs Claudia

- Queue warning: Queue for the Mac (Claudia), in order: nothing a builder may take for slot(s) 2, 3, 4, 5, 6
- Queue warning: Queue for the Mac (Claudia), in order: item 315 is tagged [bea high] but does not say why (high is for a bug wrong only sometimes, a race or hang, or a design; mend: say why, or drop to [bea])
- Queue warning: high effort with no reason given: 1 line(s)

## Needs attention

- The sweep: `airseat` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `blaze` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `bumps_guest` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `cardrops` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `cartable` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `clothes` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `crashclasses` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `faroff` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `firsthints` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `footsteps` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `footsteps_region` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `fxlook` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `gorebar` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `goreplaces` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `goreswitch` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `guestsees` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `helikeys` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `helimix` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `hours` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `hours_doors` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `hours_drunk` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `hours_traffic` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `hours_where` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `hudfocus_guest` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `kerbknocks` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `lagrec` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `livery` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `load` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `megacorp_jobs` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. over its 180 s
- The sweep: `megacorp_jobs_region` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. over its 240 s
- The sweep: `mod` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. 0 lines match ^MOD: PASS, 1 wanted; MOD: FAIL
- The sweep: `modcar` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `modpeople` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `modweapon` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `oxgate` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `oxgate_folk` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `pavement_bell` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `pickupcab` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `policeguns` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `pursuit` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `rail_look` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `roadlife` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `storm` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. 0 lines match ^STORM: PASS, 1 wanted; STORM: FAIL
- The sweep: `textsize` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.
- The sweep: `walkabout_rain` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. 0 lines match ^WALKABOUT: PASS, 1 wanted; WALKABOUT: FAIL (1)
- The sweep: `wheelie` went red at Iteration 485 (8cbe993), failing twice; it last passed at e28fce6, so the cause is in e28fce6..8cbe993. a line it must not print: ERROR: 1 RID allocations of type 'N13RendererDummy15MaterialStorage11DummyShaderE' were leaked at exit.

## In hand

- PC · item 296 (part four): a gun seen through a car window, pylons not flic · since 17:58
- Mac · item 292: People walk in circles round one block: give them somewhere  · since 16:03 (2 h)

## Landed (the last 24 hours, newest first; Vera's verdict where she has checked it)

- 18:15 · Iteration 489 (2026-12-08 18:14): a stale "An officer has hold of you" no longer stays up  · the Mac (builder)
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

## Failed or stalled

- Stopped: mac, 08:34: cannot fast-forward; a human decides (CLAUDE.md, Two machines)
- Stopped: mac, 08:53: the watcher has stopped and w)
- Over its time: mac, started 16:03:  Bea (builder: opus, medium) on Mac: 292. [bea] **People walk in circles ro, past its 90 minutes: 
- Watchers on this Mac: mac running (pid 2182), mac2 running (pid 2183), mac3 running (pid 2184), mac4 running (pid 2185), mac5 running (pid 2186), mac6 running (pid 2187). The PC's cannot be seen from here.

## Cost today (list price)

- Ada (fable, mac): $8.60
- Ada (fable, pc): $5.96
- Bea (opus, mac): $95.78
- Bea (opus, pc): $110.24
- Bea (sonnet, mac): $2.89
- Bea (sonnet, pc): $0.51
- Dot (sonnet, mac): $1.25
- Vera (opus, mac): $20.49
- In all: $245.72, of which Fable $14.56. (The PC's, from the lines its watcher posts under "Back to Claudia"; chats are not counted.)

## The plan's budget

- Weekly, all models: about 41.0% used (last reading 2026-12-08 18:15); today's share 13.1% (5.0 days to the reset, 10% kept back), spent 16.0% ($245.72); rate 0.058% a dollar, measured from 251 readings.
- Weekly, Fable: about 4.0% used (last reading 2026-12-08 04:32); today's share 17.8% (5.0 days to the reset, 10% kept back), spent 2.0% ($14.56); rate 0.183% a dollar, measured from 5 readings.
- Resets 2026-12-12 22:59. `python3 tools/manage.py gate <role>` holds a session when its share for today is spent; walaby's `!` items, mail and the verifier always go.

<!-- budget {"all": {"days": 4.96, "last_reading": "2026-12-08 18:15", "rate": 0.0579, "share": 13.11, "source": "measured from 251 readings", "spent": 16.0, "usd_today": 245.72, "week": 41.0}, "day": "2026-12-08", "fable": {"days": 4.96, "last_reading": "2026-12-08 04:32", "rate": 0.183, "share": 17.75, "source": "measured from 5 readings", "spent": 2.0, "usd_today": 14.56, "week": 4.0}, "reserve": 10.0, "reset": "2026-12-12 22:59"} -->

## Process (today since 00:00, measured to the newest commit, 18:13)

- **Mac**: 411 min idle with an item it may take in the queue, of 1094 min watched (longest 197 min, from 04:33)
- **Mac 2**: 66 min idle with an item it may take in the queue, of 1094 min watched (longest 52 min, from 06:59)
- **Mac 3**: 124 min idle with an item it may take in the queue, of 1094 min watched (longest 120 min, from 05:52)
- **Mac 4**: 9 min idle with an item it may take in the queue, of 1094 min watched (longest 7 min, from 07:45)
- **Mac 5**: 3 min idle with an item it may take in the queue, of 1094 min watched (longest 1 min, from 00:00)
- **Mac 6**: 196 min idle with an item it may take in the queue, of 1094 min watched (longest 119 min, from 05:52)

Items unclaimed over 10 minutes after they were queued: 171 today. Of them, the next item for a slot for over 10 minutes while that slot was free, no session running and no claim in hand (21; the longest first, ten shown; the PC's sessions cannot be seen from here, only its claims):

- PC 44. A block for the new city: a cemetery (slot 4): queued 23:55, still waiting, 1098 min unclaimed, **1094 min of them next for a free slot**
- PC 43. A block for the new city: a college hall (slot 3): queued 23:55, still waiting, 1098 min unclaimed, **1094 min of them next for a free slot**
- Mac 247. The sweep: `town_day` went red (slot 1): queued 04:29, still waiting, 824 min unclaimed, **197 min of them next for a free slot**
- Mac 260. People walking to the bus's door are flung, then the held mend for the (slot 6): queued 05:51, taken 08:34, 163 min unclaimed, **119 min of them next for a free slot**
- Mac 261. Checks whose guest prints no summary are red in the sweep (slot 3): queued 05:51, taken 08:33, 161 min unclaimed, **119 min of them next for a free slot**
- PC 14. Study: read what the recordings give (slot 1): queued 02:02, taken 07:58, 356 min unclaimed, **104 min of them next for a free slot**
- PC 263. The watcher brings in walaby's photos and lag files by itself (slot 1): queued 06:58, taken 07:55, 56 min unclaimed, **52 min of them next for a free slot**
- Mac 264. A note beside each photo: where, when, and how the game was running (slot 2): queued 06:58, taken 07:56, 58 min unclaimed, **51 min of them next for a free slot**
- Mac 259. `weathers_people`: P1 reads a stale number, and a walker is taken off  (slot 6): queued 02:01, taken 04:19, 138 min unclaimed, **43 min of them next for a free slot**
- Mac 248. The people, deeper: what makes the town's people feel alive, against t (slot 1): queued 23:55, taken 03:41, 226 min unclaimed, **35 min of them next for a free slot**

Sessions that ended without a landed entry (43 of 43 builder and architect sessions on the Mac):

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

- The Mac: $128.30 over 44 landed Iteration entries: $2.92 each, of which builders and architects $2.42 each
- The PC: $116.71 over 25 landed Windows entries: $4.67 each, of which builders and architects $4.67 each

## Loose ends (DEVLOG entries of the last 24 hours: what is left, waits or is for later, and no queue, Waiting or Held line names it)

- Iteration 405 (2026-12-07 18: **Mended: the options' tabs could not be changed with a pad.** The pad's focus ... Not while the Keys tab waits for a button to bind.
- Windows 155 (2026-12-08 02: It is not this item's, and is left for whoever owns the trains' README.
- Iteration 455 (2026-12-08 03: **Kinds with rules of their own** (a playtester's idea for later: a handful of vampires, by night): a kind's file may carry its own reactions, errands, traits, hours and a most-at-once, and one answer, `ask`, hands a verb the core lacks to 
- Iteration 455 (2026-12-08 03: if it cannot, job 1 says so and the first pose waits for the PC.
- Iteration 458 (2026-12-08 04: the form holds fares, a bus's route and piecework at the quarry for later.

Claudia queues each one or says why not.
