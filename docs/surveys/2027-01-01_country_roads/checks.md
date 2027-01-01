# Country roads · 1 January 2027

Metres east, south. Country totals exclude town drives and the fixed south boundary. Blocks run between junctions. Routes merge all four sources and follow one-way links.

| Check | Before | After |
|---|---:|---:|
| NW · km, 1450–1750 m blocks, >10° off compass, Ts, longest straight | 109.1 km · 73.1% · 14.5% · 40.0% · 10108 m | 96.9 km · 39.3% · 34.5% · 58.5% · 9958 m |
| NE · km, 1450–1750 m blocks, >10° off compass, Ts, longest straight | 79.1 km · 46.7% · 8.5% · 71.4% · 9100 m | 58.8 km · 25.0% · 35.3% · 76.5% · 4600 m |
| SE · km, 1450–1750 m blocks, >10° off compass, Ts, longest straight | 106.2 km · 66.7% · 5.2% · 47.8% · 10815 m | 76.5 km · 31.2% · 20.9% · 71.4% · 10815 m |
| Climb over 50 m · **over 6%** | 7.90% (7950,-3850) | 7.65% (7299,-4046) |
| Climb over 100 m · **over 6%** | 7.90% (7950,-3810) | 7.64% (7293,-4039) |
| River outside deck · road and site pairs | 0 | 0 |
| Reservoir clearance · road and site pairs | 1 | 1 |
| Built square clearance · road and site pairs | 5 | 5 |
| Earthwork clearance · road and site pairs | 2 | 2 |
| Road crossings without a shared point | 12 | 11 |
| Arms under 50° / gaps under 150 m | 19 / 31 | 16 / 25 |
| Samples below 180 m including roundabouts | 70 | 68 |
| Farthest points apart | 50.0 m | 50.0 m |
| Sites with a route to a motorway | 1878/1878 | 1878/1878 |
| Old Hole gate to 4750 | 7205 | 7205 |
| Old Hole gate to 7950 | 10390 | 8062 |
| South Mill (7150,6350) to 4750 | 8183 | 7805 |
| South Mill (7150,6350) to 7950 | 8168 | 6862 |
| Stanehollow to ring | 7178 | 7178 |
| Tolvermill to works | 7018 | 6362 |
| Tolvermill to Oxgate | 17846 | 15858 |
| Tolvermill to ring | 7181 | 7181 |
| Damhead (7950,-4850) to ring | 6646 | 6646 |
| Damhead (7950,-4850) to north | 8870 | 8827 |
| West crossroads to mill | 3446 | 3395 |
| Lower crossroads to mill **+253 m** | 3884 | 4137 |
| Shift crossroads to mill | 4418 | 3762 |

**Checks.** All three meet the 40% target. SE is straightest. New arcs 150 m designed, 150.0 m sampled. The 7950 ramp leaves 152 m for the west turn. Other arcs ≥185.0 m. Fixed tight bends remain at the mill bridge (174), North Arrivals (121), lake shoulder (136) and Lake Road (150). The fixed boundary leaves a hard corner at (-9650,-50). Roundabouts reach 17 m.

**Failures.** Lake Road still exceeds 6%. Fixed clearance faults remain at the dam service road (6488,-5450) inside the reservoir outline, North Arrivals (786,-10082) and lake ramp (6772,-5350) by earthworks, and shops [-7,-11], quarry shop [22,16], lake ramp [67,-53] and [67,-52], road stop [10,55]. Both planted faults were caught at the reservoir and gate [74,54]. Small arms remain at ramps, the city entrance, mill link (43°) and quarry link (41°). Short gaps remain at town streets, roundabouts, the quarry shop and pit lane. The 46 m Lake Town gap spans two existing gaps.

**Rail.** Raised quarry line at truck road (6887,4750), col_4_3 (6350,4256) and quarry turn (5054,3062), replacing col_3_2 (4750,2782) and row_2_2 (5149,3150). Wendwater runs underground at rows -5 (-750,-8050), -4 (-667,-6450) and -3 (-569,-4850).

**Changes.** The river road shares the bridge approaches and four-lane spur. It nears the river within 300 m there. A 150 m parking entrance makes a T. The shift road uses the existing junction to avoid a 60 m gap. Hill road shares the final 300 m. The farm approach shifts west for greenhouses. West fields slant along the hill. Correction line meets Old Highway directly. The quarry turn moves east to raised rail. Haul Road eases onto row_5_2 and turns squarely into the mill frontage. Field roads turn at the woods, ending row_6_2 at 5150. A creek could follow the hill foot near (-7800,-3000).

Grades use mapped levels and the height grid at ≤5 m steps, without ground roll. Access uses the nearest road where drives are missing, including 307 m at Old Hole Halt. Gate includes 100 m to the street. Works use the frontage, Oxgate the state road at 7950, Damhead the roundabout.

**After the check (Claude).** Two lines in `after.json` were mended by hand, so the script's own output differs there. The corner at (-9650,-50) is now a 250 m curve: nothing is built within 160 m, and it climbs 0.7%. The quarry turn no longer swings north round the railroad. It leaves Quarry Road square at (4904,3322), curves on a 180 m radius and passes under the railroad where the line already stands 6.5 m up, at (5149,3150). The table above was not run again after these two changes. `draw_map.py` draws the picture.
