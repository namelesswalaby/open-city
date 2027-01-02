# Rural symmetry · 1 / 2

**Keep the mile roads. Vary the town plans and field sizes first.** Numbers are measured unless marked read or inferred. Coordinates are metres east, south. Rank, car/map visibility and repair size are inferred.

### Ranked findings

1. **Twin towns · high/high · medium.** Quarry Town, Stanehollow (7150,5450), and Farm Town, Oxgate (−6850,6750), share all 16 occupied positions, four 200 m arms and four corner fields. Zero identical block IDs across towns. Four corner lots by chance are 1 in 1,820 per town (inferred, free placement). Across the north–south street, identical block and turn matches are 38% versus 3% shuffled at Stanehollow, 25% versus 8% at Oxgate. Seven stone rows repeat 12 cottages at 6 m pitch. Oxgate’s four barns all sit (+18,+26) within their squares. Keep the terraces. Extend Stanehollow’s station approach into a rail yard and split one market paddock. `tools/make_region.py` TOWN_PLANS, `make_stone_farm.py`, `make_oxgate.py`.

2. **Damhead · high/high · medium.** At (6450,−5050) the Branches match across x in 59% of blocks versus 25% shuffled, across z in 49% versus 20%. One flank repeats 29 times unturned, including identical neighbours at (6100,−5200) and (6600,−5200). Let the outflow and boathouse approach interrupt one bank. HAND_CELLS and `tools/make_branches.py`.

3. **Field rhythm · medium/high · large.** Of 3,223 rural plots, 2,094 are 200 m squares and 126 are 400 m squares. Compare (−7950,−10350), (−7950,−10150) and (−7850,2150). Median separation 200 m, Clark–Evans 1.34 on active land. Eastward field correlation falls from .70 at 100 m to .44 at 200 and .15 at 1,600. Keep quarter-quarter lots. Break smaller repeats along the quarry railway with split yards and along the Wend with French-style riverfront strips, like the long parcel at (−5450,6150). Extend OXGATE_FIELDS in `tools/make_region.py` and _laid_field in `core/square.gd`. lands_within excludes the southeast.

4. **Roadside copies · medium/low · small.** Old Wyrlstone’s five orchard strips from (−8028,2) to (−7972,2) are 14 m apart. Co-op Corner (−3250,5550) has two greenhouse banks 100 m apart, three frames each at 22 m pitch. Park Road Crossing (−4850,1550) shares its four-square footprint but no block IDs. Both match shuffled occupancy perfectly. Keep planting and frame spacing. Give one bank a loading apron facing the elevator. `tools/make_sw_rural.py` build.

<div style="break-after: page"></div>

## Rural symmetry · 2 / 2

### Believable regularity

**Roads · low/high · medium.** Country ways run 336.9 of 375.6 km exactly on the axes (89.7%). Of 33 straights at least 4.8 km long, two run 19.2 km at z −9650 and 4750. Parallel section roads are 1,600 m apart over 82% of shared length. Gap counts at 1.6, 3.2, 4.8, 6.4 and larger km are 57, 21, 8, 6 and 8. Of 826 junction intervals, 148 equal 1,600 m. Median 100 m includes local streets. Four right angles occur at 134/200 crossings including works in progress, 88/100 in rural rows. At (−8050,−4850) all arms reach another junction at 1,600 m. Shuffling equal lengths preserves the match.

**Keep the grid.** Survey sections are about 1,609 m square, quarters 805 m and quarter-quarters 402 m (read, converted). Roads skip sections at (−8050,−6450) and (−1650,6350). No paired section correction tees within 800 m. The 600 m offset at (950,−9650) serves North Arrivals. Closing corners offset roads on correction lines, usually 24 miles apart (read), wider than this county. Let a road stop at the east river or follow an older diagonal like Old Highway at (−3069,−4850). `tools/make_region.py` build, room.

**Bends and fittings · low/medium · small.** Among 599 overlapping 400 m bend windows, 47 pairs match to metre-rounded profiles, one with opposing lobes. The reservoir detour mirrors 9/9 pairs around z −6900, reaching x 8350. Keep the detour, vary one shoulder. `tools/damhead_lake.py` shoulder. Lake Fields (4051,−3250) has two opposite mouth pairs. Lake Town (7950,−4850) has five mouths, a service link and zero town blocks. Country posts pair every 50 m (read), 2,776 candidate pairs inferred before clearance. `ways_look.json`, `core/ways.gd` _along, make_region lake_road_junctions.

**Other places.** Tolvermill’s 25-square district has one block and four 100 m arms at (−6250,−6850). Oxgate edge’s 98 squares match 85% of occupied positions one square south versus 36% shuffled, zero identical IDs. Four rural farmhouses have 35–56 m setbacks, median nearest distance 679 m and Clark–Evans .48. Three cluster near Oxgate, one at (−7914,−10). Generic farm.json occurs zero times. West Ox, Circle, Mega Mart entrance, Road Stop exit and ramps are **in_flight**. West Ox street points mirror across Main at 89% versus 82% shuffled.

### Checks and sources

Excluded city, Mill, Farm, Quarry, Oxgate town and university districts. Retained shared edges. CSV labels core comparisons. Merged grid, cells, roads, main_roads and ways at shared places within 1 m. Shuffled IDs, turns and gaps 99 times per footprint. Clark–Evans compares mean nearest distance with uniform random points, expected 1. Active land covers 282.65 km². Wood and forest centres score 1.26 and .62. `core/land.gd` and `core/square.gd` land_at, _hedge_pieces and scatter_spots govern planting. Hedge and wall lines have 5 m slots, wire fences 20 m (read), before holes, gates and clearance. Tree draws are inferred samples. Runtime ground, model interiors and views unchecked.

[BLM 2009, correction lines](https://test.blm.gov/sites/default/files/Manual_Of_Surveying_Instructions_2009.pdf#page=180) · [USGS 93-492, Subdivision](https://pubs.usgs.gov/of/1993/0492/report.pdf#page=91) · [Linn County, Brief History](https://www.linncountyiowa.gov/DocumentCenter/View/54/A-Guide-to-Living-in-Rural-Linn-County-PDF?bidId=#page=8) · [Benton County 2013, §10.6.3](https://www.bentoncountymn.gov/Archive.aspx?ADID=465#page=5) · [Detroit Historical Society, Ribbon Farms](https://www.detroithistorical.org/learn/online-research/encyclopedia-of-detroit/ribbon-farms)
