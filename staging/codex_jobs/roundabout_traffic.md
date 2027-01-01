Traffic in the roundabouts (item 774, NAM-128). Starts after the ramps and the round Circle are on main. One job, no subagents.

The fault, measured: cars cut inside the lane (RT1, 1.25 m off, 1 m allowed), and a follower stands behind a van held at the give-way line (RT2, 19.5 s, 8 s allowed). Nine runs of 180 game seconds on a6224fbbd: Road Stop east passed 1 of 3, Road Stop west 0 of 3, East End south 0 of 3. Everything traced moved on by itself. The traces, geometry and failure lines are in roundabout_traffic_runs.md, beside this file; older findings are in the "off" notes of the rbtraffic rows in tools/sweep.json.

1. Read first: staging/claude_pc/spec_west_roundabouts.md (RT1 to RT5), DEVLOG.md on item 774 (Iterations 769 and 770), docs/, tools/roundabout_traffic.gd, and how mods/base/scripts/ambient.gd steers and gives way. Write ten lines on what was tried and decided.
2. RT1: find why a car turning in from a radial arm cuts inside the 17.5 m lane, and mend that cause (its aim on a tight curve), not the limit.
3. RT2: a follower behind a car held at the line is a queue, and the held car's own wait is the real figure. First find why the van waited 19.4 s: a true stream of cars, or gaps it did not take. Mend the gap rule if gaps were missed. Say so if the check counts a plain queue as a fault, but do not change the check without an answer.
4. Never loosen a limit. Keep the cost per car as it is; measure it before and after.
5. Checks: three runs each, before and after, on both Road Stop rings, both East End rings, lake fields and lake town; each --rbt-break must still FAIL; WAYTRAFFIC, RAMPJOIN, four lanes (host and guest, run by the other worker), and the load check. Game runs take turns by the lock in ../exitjob/game.lock.
No commits. Report at most 50 lines: a table of every run before and after, the cause, the change, what is still red.
