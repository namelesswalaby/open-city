# Road jobs for Codex (NAM-128)

Work down this list alone, in order.

Rules
- One job at a time. If a job is stuck or fails twice, write down where, and go to the next.
- One copy of the game at a time, silent, headless or muted. Start one only when fewer than two run on the machine.
- No merging, no deleting, no buying, no downloading, no force, no skipped hooks. Nothing goes to main.
- Never loosen a check. Never edit region.json by hand: change `tools/make_region.py` and run it.
- No private details in any file, commit or picture.

## Job 1: every ramp a smooth curve, on `nam-128/downtown-bridges-build`
The ramps look like straight pieces that turn a little at each joint. They should be curves.
Find out why, mend it once where ramps are made or drawn, in plan and in height: surface, edge lines, rails, deck sides, underside. Build no more downtown bridges.
Done when: a new check, `tools/ramp_curves`, passes and fails with the old straight pieces; the other road checks are as before; the cost in speed is written down; before and after pictures from the same cameras, from the air and from the driver's seat, show no kinks.

## Job 2: the last checks on the country curves, `nam-128/country-curves` at d3c72a027
Two rounds of the two-player drive (host and guest) against main's map. Before and after pictures are taken already.
Done when: the numbers of both rounds and the pictures are written down. No change to the branch.
Known: every other check has been run. The long water check is red by one dry dot, and the game without the curves shows the same.

## Job 3: the Road Stop's exit, `nam-128/road-stop-exit-build`
1. The banks at the two southern ramps' feet: a pale slab and an upright wall stand there. Make them smooth grass banks.
2. The joining lanes are 183 m already; keep them so.
3. Traffic at the east roundabout fails its check (a car 1.25 m off its lane, a wait of 19.5 s). Three runs each of both new roundabouts and an East End one. Mend the shape if it is the cause; if it is the traffic's own known fault, show that.
Done when: the exit's checks are run again, and the pictures show clean banks.

## Not now
More downtown bridges, the ring's crossings, the south-east roads, the Road Stop's move (built, on `nam-128/road-stop-move`), and smoothing the country curves' own straight pieces with job 1's method.
