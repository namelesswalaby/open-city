# Street bridges and the south-to-west turn
All distances and heights are in metres. New crossings need 6.70 road to road.
The old decks give 6.50 at the centre. Narrowing alone cannot recover the missing 0.20.

Bridge | Road gap at lane axis | Under 1.2 | Under 0.6 | Under 0.6 at outer edge
east_bridge | 5.869 | 4.669 | 5.269 | 5.132
south_bridge | 6.353 | 5.153 | 5.753 | 5.722

The outer edge is 23.765 from the highway axis. Both south sides agree within 0.002.
At 12.5 out the road gaps are still only 6.096 and 6.406.
The bus is the tallest road vehicle. Its collision roof is 0.35 + 1.10 + 1.58 = 3.03.
Even at the outer edge it has 2.10 and 2.69 to spare. Normal driving fits.
The tallest vehicle overall is the airliner. Its solid tail reaches 7.20. It cannot taxi through.

# Raising the crowns
The crossing centres are x 413.9 and z 197.8. The saved decks have pointed crowns.
The lane axes lack 0.831 and 0.347. The outer edges lack 0.969 and 0.379.
Taper the lift from 1.20 and 0.50 at the crown to zero at the old ends. This clears 6.70.

Bridge | Crown before and after | Starts | Old and new peak deck grade
East | 14.6 to 15.8 | x 283.9 and 543.9 | 6.00% to 6.93%
South | 8.5 to 9.0 | z 77.8 and 317.8 | 1.50% to 1.92%

A flat crown to 24 each side at 15.6 and 8.9 needs 7.17% east and 1.77% south.
At 5% the east flat crown needs starts at x 237.9 and 587.9.
That crosses the terrace junction at 250 and the slip junction at 570.
At 1.5% the south flat crown needs z 60.5 and 335.1. At 1.25% it needs z 37.8 and 357.8.
The longer run crosses the school junction at 50 and the slip paving near 360. The old bank hits 1.90%.
The present deck lengths clear all lots and doors. The nearest lots start at x 250 and z 50.
Only the highway crosses inside those lengths. The east slips pass within 16.8 of the end.

# Lowering the highways
A cut across the full strip needs about 1.0 east and 0.4 south.
That takes the land from 8.1 to 7.1 and 2.0 to 1.6. Water is at zero.
Hold the cut for 10 each side and return over 50 each way. Grades are 2% and 0.8%.
Other slip edges stay 44 and 63 from the cut axes. The south tunnel edge stays 61 away.
Cut the land and grade both lanes together. Heights alone would make a deck.
This changes the banks under the shared lanes. Keep both streets and highways as drawn.

# Lane decisions
East. End the northbound entry at z -440.18. Use 40 parallel and 100 taper.
That leaves 2.52 to the deck and keeps the slip connection at z -340.05.
South. Keep the westbound 57 taper to x -233.39. It stops 9.31 short.
Start the eastbound exit at x -240.11, 2.59 clear. Use 84 taper and 91 for swapping.
Join the slip at x -155.86. These are short lanes. Check 6.70 on new crossings.

# Pillars for downtown_south_to_west
Use 1.5 square columns. Index the built run from zero. Measure d from point i toward i+1.
Offset is right positive. Ground is at the centre. Base is the lowest of nine samples less 1.5.
i | d | Offset | x | z | Ground | Base | Shoulder gap | Rail gap
21 | 6 | +3.35 | 411.101 | 392.268 | 7.818 | 6.314 | 1.66 | 1.26
24 | 5 | -7.85 | 376.325 | 317.547 | 5.238 | 3.524 | 1.76 | 1.36
30 | 9.5 | -4.25 | 252.185 | 190.074 | 2.000 | 0.475 | 1.57 | 1.17
33 | 2 | +4.75 | 175.834 | 157.517 | 2.000 | 0.500 | 1.78 | 1.38
Gaps subtract the 1.061 corner radius. The rail is 15.9 out. Heights use the shaped land.
Keep the end columns. The 133.66 span becomes 36.41, 82.42, 17.82. The 119.05 becomes 10.41, 83.00, 28.39.
Along the deck the middle runs are 82.96 and 82.45. Both meet 84.
Minimum gaps to the other seven drawn turns, including shoulders, across all four sites
West to North 8.28 | West to South 58.11 | North to East 224.18 | North to West 19.16
East to South 6.67 | East to North 297.44 | South to East 18.42
Other streets clear 99, shared lanes 235, the Ditch Line 144 and water 1000.
# Planner
Use four ramp looks with within circles of radius 1 at each piece midpoint. Set across to offset / 4.265.
Keep the normal size, sink, clearance and minimum height. Set shift to zero and station to d.
A small core change is needed. The deck ends 4.265 out. Two column centres lie beyond it.
In ways.gd _piers at line 2386, let an optional station replace i times step before clipping.
Line 2406 already accepts the offsets. Lines 2428–2444 can drop or truncate the cap.
For these four only, extend the cap to the column's far face. Check clearance at cap height.
Keep the normal road checks at the feet. Reject a blocked cap and report it in piers_left.
