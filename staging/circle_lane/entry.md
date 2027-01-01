## Windows <number> (2027-01-01 <time>): cars round the Circle no longer hit the corner shop

*Joined and checked by Claude, on a Mac. The test drive is Codex's.*

**Version.** 0.1.1134.

**What a player sees.** The Circle's lane ran into the corner of the shop where Axis West meets it, so a car keeping its lane hit the building. The lane moved; the building did not. The Circle's 28 parking bays now lie on the marks painted for them, and none reaches into a lane. Nothing parks in them yet. Notes from the reviews of the rails (0.1.1108) and the trees (0.1.1112) are mended in the checks.

**What changed.**
- `tools/make_region.py` and `mods/base/maps/region.json`: the lane of `circle`, its bays, and the ends of the four roads that meet it there (`axis_west`, `axis_south`, `avenue_north_west`, `avenue_south_west`). Nothing else in the map differs.
- `core/ways.gd`: a fence or rail piece that stands turned, or that breaks away piece by piece, keeps its own solids. That is a note from the rails' review.
- `tools/forest_streets.gd`, `tools/rail_scrape.gd` and `tools/tighten.gd`: the review notes.

**Verified.**
- The Circle's lanes and bays: {{PASS cl_circle}}, and with the bays as they were: {{FAIL cl_circle_break}}
- Trees and corners out of the lanes: {{PASS cl_forest}}, and with the old streets: {{FAIL cl_forest_break}}
- Cars slide along the rails, highways and the ring: {{PASS cl_scrape}}, and with the seams back: {{FAIL cl_scrape_break}}
- The same on the ramps: {{PASS cl_scrape_r}}, and on the bridges: {{PASS cl_scrape_d}}
- Roads, rails and water close up: {{RED cl_tighten | it was red before, at 1673 faults, and falls to 1315; most are bridges in Oxgate whose own models have the rails this check looks for}}
- Every square of the real map builds: {{PASS cl_map}}
- The load check: {{PASS cl_load}}
- Looked at: a sedan moved along both of the Circle's lanes and both turns of Axis West on the real map, with a script that is not kept. Before, it touched the corner shop leaving Axis West; now it touches nothing and the least gap to a shop is 1.23 m.
- Looked at: Axis West's mouth from above and from two driver's seats, before and after, on a Mac.

**Not verified.** Windows. Traffic round the Circle beside parked cars, because nothing parks there yet.

**Backlog.** Parked cars round the Circle (NAM-187) can now use the bays.
