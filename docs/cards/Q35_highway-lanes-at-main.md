# Q35: the highway at Main has turning lanes, and cars turn left without cutting the corner

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now. No river cut touches it.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** 300 m of the highway, `col_-4_2` from z 7750 to 8050, in `tools/make_region.py`; `tools/turn_envelope.py`.
**Must not touch:** the highway outside that stretch, Main's own width, the buildings of Gully's and Motors, the path (Q32), the steering in `mods/base/scripts/ambient.gd`.

**What is true today** (each fact with where it was read)
- It is built on `origin/oxgate/strip` (8e50dba99): four lanes, a flat painted 4.3 m turning lane, lights at Main. Three commits, far behind main. The road's look, `highway_strip`, is on main (from the manager's notes).
- By its entry its check passes and 19 of 19 made faults fail. Not done: the braking test again, traffic watched, pictures, and openings in the kerb where the lots' drives meet the road (the same branch).
- Today no turn mounts the pavement, but left turns cut 3 to 4.6 m into the oncoming lane (DEVLOG, Iteration 787, which withdraws 784's numbers).

**Do**
1. Do not merge the old branch. Bring over its three commits' changes to `tools/make_region.py` and the check `check_oxgate_strip_road.py`. Make the map again.
2. Open the kerb where each lot's drive meets the road, from the lots' own data.
3. Teach `tools/turn_envelope.py` the road's new name and width. Run it on the old corner and the new.
4. Run the braking test, `tools/turn_brake.tscn`, on all four arms.
5. Watch ten minutes of traffic, before and after. Count left turns, and those that enter the oncoming lane.

**Done when**
- Fewer left turns cut into the oncoming lane than before; give both numbers. A car still gets from Motors to Gully's and back.
- **Check:** `check_oxgate_strip_road.py` prints `OXGATE_STRIP_ROAD: PASS`. The braking test passes. `OXGATE_TRIP: PASS`.
- **Shown to fail:** that check's made faults each FAIL.
- **Guest:** a guest sees the new lanes under the same cars as the host.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the corner from above, before and after; the driver's seat in the turning lane; z 7750, where two lanes become four; a drive's opening; one in rain.

**If a choice comes up:** four through lanes and a painted turning lane, no raised middle. If the road touches a lot's building, stop and give Emmett the lot and the distance. If left turns still cut, the steering is a job of its own; report it (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q36, if nobody has it.
