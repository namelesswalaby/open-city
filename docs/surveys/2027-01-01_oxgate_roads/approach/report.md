# The last five Oxgate approaches and their crossings

[Before and built](../as_built.png) · [West approach before](before_west_approach.png) · [After](after_west_approach.png) · [School road before](before_college.png) · [After](after_college.png) · [North row before](before_north_row.png) · [After](after_north_row.png) · [Cameras](views.json)

The five approaches keep their original centreline points. The west boundary, west approach, east feeder, school road and north row use 4.25 m lanes and 1.5 m shoulders in the open. The school and north approaches narrow in two steps over 400 m. The west approach narrows over 200 m before the bridge. The existing streets and bridge decks keep their widths.

The first traffic run passed eight sections. The west approach reached the pin but lost 12 health in contact at the North Shelf crossing. The north row timed out behind a police car after 19 of 31 stretches. The west approach and north row now have priority over the intersecting roads. On the subsequent drives the west approach completed 41/41 and the north row 31/31. Both stopped 2.4 m from the pin, stayed within 2.12 m of the centreline and kept full health. The other eight sections were driven before the priority change. These are individual runs, with traffic on.

The final map matches the starting map for buildings, homes, streets, waterways, rail, highways, ramps and earthwork geometry. The arm's road references follow the split way names. The two road ends at the boat launch remain in place. The generator changed 246 height samples. The drawing can be reproduced with `python3 ../draw.py --built` from this folder.

HOMES, OXGATE_NORTH, OXGATE_BIGRIVER, OXGATE_ARM, ARM_BRIDGES and WAY_SMOOTH passed. The last smoothness run covered 202 ways. The separate city traffic fixture failed at the off-ramp earlier in this work. It does not exercise Oxgate. The full section's results are below.

The full south-west section passed R1, R3, and building clearance. R2 failed at the same seven town junctions recorded on the West Fields build. The changed road approaches have no new R2 faults. WAYS still reports two motorway corners, EARTH three faults at Branches and North Arrivals, and RAMPS 54 failures out of 60. These are the original failures. The whole-map tests were repeated on the final map. The driving results cover one direction on each changed road, both directions on West Fields and North Shelf. No full sweep or continuous end-to-end traffic tour.

The in-game photos show the parent build label. The branch advances the label at commit. The whole-map WAYS, EARTH and RAMPS failures match the baseline. The quick section leaves K1, S2, D2 and A1 owed. Windows and guest checks were not run.
