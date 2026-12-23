# H04: more cars and people on the street by default, and traffic that reaches further out (the cheap way, data only)

**Who:** not yet given. **Model:** Opus. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** H01's table is in the DEVLOG. Oxgate's pieces come first; this starts when a machine has room.
**Lands on:** main, one number a commit, each after its own measure.

**Touches:** `mods/base/rules/traffic.json` and `mods/base/rules/pedestrians.json` (the defaults), `mods/base/traffic/reach.json` (`near`, `far`, `gone`, `seen_near`, and the bus pair if the cars' pass them), the `crowd` line of the district files in `mods/base/districts/` if needed.
**Must not touch:** any traffic script (`mods/base/scripts/ambient.gd`, `core/vehicle.gd`, `core/far_crowd.gd`): far traffic stepped as arrays is the dear way and is not ordered. The wreck limits, `wreck_secs` and `wrecks_most`: they are in `reach.json` itself and are a settled play decision. The thinking beats in `reach.json`.

**What is true today** (each fact with where it was read)
- Traffic's default is 16 cars, 40 at most (`mods/base/rules/traffic.json`). People's default is 60, 300 at most (`mods/base/rules/pedestrians.json`).
- A person costs a guest about 1 kB/s of the host's upload: 60 is some 140 kB/s a guest (`mods/base/rules/pedestrians.json`, help line).
- A car is put on no nearer than 30 m and no further than 90 m, and taken off past 120 m. Before item 373 these were 45, 140 and 175 (`mods/base/traffic/reach.json`: `near`, `far`, `gone`).
- The rule is not the only cap. There is at most one car for every 80 m of road within `far`, over the district's crowd figure (`mods/base/scripts/ambient.gd:59`, `:587`). That 80 is in a script. So a higher rule adds no car to a street already at its cap; `far` and a district's `crowd` do.
- The wreck limits are 60 s and 8 (`mods/base/traffic/reach.json`: `wreck_secs`, `wrecks_most`).
- The load check counts walkers and cars in `roaming` (`core/main.gd:3911`). Higher defaults move N out of 66 to 89. That range is written in `CLAUDE.md`, which is walaby's page.
- The check `carsnear` fails when `gone` is over 130 m (`tools/cost_tour.gd:54`, `:421`).
- The check `stepcost` holds downtown's median step of scripts under 8.5 ms on the Mac, headless (`tools/sweep.json:481`). The aim is comfortably under 6.5 ms (`tools/step_cost.gd`, header).
- A step downtown, headless, the Mac: 7.27 ms median. In it: the traffic script 2.3 ms for about 20 cars and the walkers it drives; the cars' own script 1.3 ms for 33 to 42 cars; people 0.7 ms for 36 to 78 (DEVLOG, Iteration 623).
- "About 0.1 ms a car a step, so 100 cars is 10 ms and does not fit" (from the manager's notes; it adds the two car lines above).
- Far cars have thought on a beat since then; the same step went from 8.51 to 7.24 ms (DEVLOG, Windows 439). Cost a car today: NOT MEASURED.
- A release program: the step's scripts 6.91 ms against 8.23, models missing (`docs/perf_overnight.md:127`). H01 measures it properly.
- The main thread is full in busy places: 9.5 to 11 ms a frame on a street with 58 vehicles, 30 to 35 ms on the station platform. Load on the other 11 cores: NOT MEASURED (from the manager's notes).
- The weakest Mac is Mark. Its step time: NOT MEASURED for this.

**Do**
1. Measure first, with both programs if H01 found a way to run the release one: script cost a car a step (`--stepcost` with the Traffic rule at 0, 16 and 40, by `--rule=base:traffic=N`), and the load on each core. On the Windows PC and on Mark.
2. Count the "before" at three places (E: downtown (0, 0), the Yards (-800, -300), Oxgate's crossroads): cars and people in view, and the step time. Host and guest.
3. Raise one number, measure, land it. Order (E): `far` and `gone`, then Traffic's default, then Pedestrians' default. Stop each where the step's median on the slower of the two machines comes within 1 ms of the check's ceiling.
4. Count the "after" at the same three places, host and guest.
5. Before the first number lands, tell Emmett the cost of the two rules in the way: the load check's range for N, and `carsnear`'s 130 m.

**Done when**
- At each of the three places there are more cars and people in view than before, on the host and on a guest, with both counts and the step time in the DEVLOG.
- **Check:** `-- --host --stepcost --map=base:region` prints `STEPCOST: PASS` on the Mac and its median is given for the Windows PC. `roadlife` passes.
- **Shown to fail:** with the Traffic rule's default set to its most and `far` doubled, `STEPCOST` FAILs or its median is over the ceiling. If it does not, the ceiling is not what holds this card: say so.
- **Guest:** a guest sees the same cars as the host at the three places, and the host's upload a guest is given, before and after.
- The load check passes with its new range, once Emmett has it agreed. The DEVLOG entry says which old checks changed and whether each got stricter or looser, and what was not verified.

**If a choice comes up:** if a number cannot rise without touching a script, leave it and say which line holds it (E). If `carsnear` or the load check's range blocks a number, do not work round it: stop at the limit and report (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett.
