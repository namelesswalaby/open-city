# Oxgate country roads · 1 January 2027

[Today and proposed](today_and_proposed.png) · [Fast seat](seat_fast.png) · [Slow seat](seat_slow.png) · [Drawing source](draw.py)

Review drawing for country_south_west, based on main 291e144b6. Metres east and south, north up. The view runs from x −10300 to −982 and z 100 to 10251. The dark highway at the top and the Wend at right bound the work. Grey blocks mark occupied squares. The seats use a 1.2 m eye in the right lane and 75° horizontal field of view. Trees, fences, poles and sky illustrate the view. The yellow dot on the slow profile marks the driver, 2340 m from the west end.

## Routes

| Line | Squares, inclusive | Length | Radius | Reason |
|---|---|---:|---:|---|
| North shelf · row_1_1 | −96 to −80, 16 to 17 | 1650 m | 650 m | Follow the lower edge of the western rise, then run straight to the feeder. Fast seat at 135 m. |
| West fields · row_2_1 | −96 to −64, 29 to 37 | 4050 m | 240 / 210 m | Follow the low ground west of the rise, then climb across its shoulder. Move the crossing at x −8050 from z 3150 to 3450. |
| East fields · col_-2_2 | −35 to −31, 30 to 48 | 1960 m | 200 m | Move the open field end to (−3490,3030). Follow the slope up to the truck road. Keep the bridge and college frontage south of it. |
| River fields · col_-1_2 | −19 to −15, 48 to 64 | 1975 m | 125 m | Follow the dry strip between the arm and the Wend. Turn west into the last approach point at (−1775,6350), before the bridge. |
| South return · col_-2_2 and row_6_1 | −48 to −32, 82 to 96 | 2372 m | 185 m | Leave the college approach at (−3250,8150) and cut inland from the water. Meet the school road at (−4850,9550). The old square corner at the water goes. |

The truck road keeps its existing west bend and direct line across both decks. The x −6450 state road, its diamond and the other north approaches stay on their present lines. West Ox keeps its bridge to Main. A direct north road from West Ox would cross the water at z 5500. The plan keeps the existing crossings and all town streets. There is no railway in these fields.

Fast country sections use 4.25 m lanes and 1.5 m shoulders at 20 m/s. The four slow routes use 3.5 m lanes and 0.3 m edges at 13.4 m/s. Keep existing street widths and speeds in town. The gold bands show proposed 400 m transitions into town. The college approach uses the narrow section in this proposal. Treat its band as a speed change. At the river bend narrow the fast approach to the slow width after the deck. Confirm available taper length and sight before building. Passing lanes belong to the separate state road design.

## Ground

The raw height grid is too gentle for the intended rolls. Each mark gives a centre (x,z) and a change in metres. Blend to zero over 200 m either way along the road and 220 m each side. Keep the junctions and decks at their existing levels. The seat profiles use the proposed heights.

| Road | Crests | Hollows |
|---|---|---|
| West fields | (−9280,2918) +3.8, (−7792,3522) +4.2, (−6969,3025) +3.4 | (−8722,3139) −3.3, (−7288,3639) −3.5 |
| East fields | (−3318,3381) +3.6, (−3270,4431) +3.2 | (−3119,3930) −3.5 |
| River fields | (−1855,5099) +3.3 | (−1517,5728) −2.2 |
| South return | (−3512,8511) +3.5, (−4355,9506) +3.5 | (−3917,9030) −3.3 |

## Review checks

Run `python3 draw.py` with Pillow. The drawing checks passed for the joins, tangent arcs, sampled clearance from occupied squares and the three main water outlines. Peak grades on the five changed lines in table order were 0.21%, 3.41%, 3.03%, 3.97% and 3.07%. The four slow lines stayed below 0.20 m/s² at 14 m/s with the 8 m second difference. These estimates sample the raw grid plus the proposed rolls. They exclude game grading, junction blending, final bridge levels and shoulder cuts.

First candidate after approval is West fields alone. Check the relocated crossing, each site's route, sight over the crests and both directions of travel before extending the work. The drawing has no game changes. Road, smoothness, traffic, whole-map, access and driving checks remain for construction.

References used were the country roads survey on nam-189/country-roads-draft, the road register and profile criteria on nam-193/two-kinds-of-road, the tangent and junction treatment on nam-193/haul-road and section 4 of docs/ideas/post_jan1_specs.md.
