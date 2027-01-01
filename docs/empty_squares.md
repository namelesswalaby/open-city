# Empty squares inside the Collar

**973 of 2,115 squares are empty. That's 46.00%.** The old guess of well over half was high. Roads account for 10.26% of the total and water for 6.24%. Counting both as empty would bring the share to 62.51%. The game calls 1,354 squares open country. Of those, 381 carry a road, rail line, water or a named site under the rules below.

[See the map](empty_squares.svg) · [Run the count](../tools/empty_squares.py)

| Kind | Squares |
| --- | ---: |
| Built | 708 |
| Road | 217 |
| Rail | 23 |
| Water | 132 |
| Park | 53 |
| Kept on purpose | 9 |
| **EMPTY** | **973** |
| **Total** | **2,115** |

## The ten biggest patches

These ten hold 935 empty squares. The other 18 hold 38. Read the four sides in order from north around to west. Each lists the main things along that edge. The Collar is the ring road. The Spine runs north to south and the Cutting runs east to west.

The district grid leaves 913 of the 973 empty squares white. The district column gives the best fit from the streets and the history. The figures in parentheses count squares with an actual district letter in that patch. The rest are suggestions. The block names in backticks are existing blocks under `mods/base/blocks/`. Each suggestion applies to a few lots at the edge.

| Patch | Squares | District and neighborhood | North | East | South | West | What fits and where a new block is needed |
| ---: | ---: | --- | --- | --- | --- | --- | --- |
| 1 | 190 | Lakegate and College Hill (14 Northeast) | Collar and Lake Road ramps | Collar and College Cut | Ditch Line, Quarry Branch and estates | Houses, bungalows and the Crescent | Use `retail` by the Lake Road exit and `houses` on the inner streets. The Limes needs a new villa with one door and several bells. Leave the college fields open. The charter protects them. |
| 2 | 170 | Wendbank and Northcar | Collar and water works | Spine and houses | Old Highway and the last houses | Old Highway and the Coldacre ramps | Start with `estate` beside Northcar. Put `shops` on the highway. Make a new garden center from a grower's house and greenhouse for Highway Estate. Keep the greens between the houses. |
| 3 | 158 | The Oval, the Rest and the Yards (19 Industry) | Wend and warehouses | Wend, houses and park | Cutting and docks | Collar, Oval and docks | Use `warehouses` beside the docks. The Oval needs a new board grandstand and ticket huts. Keep the fairground lot clear. Leave the unprotected Wend meadows open for floods. |
| 4 | 137 | Eastfield and Lowside | Ditch Line and Quarry Branch | Sedge and Collar | Sedge | Spine and ramps | Try `terrace` on the dry side of the tracks where the field streets end. Kiln Court needs a new block around the old brickworks chimney. Keep the worn paths across the grass and the riverbank clear. |
| 5 | 87 | Wendbank and Depot Side (5 Industry) | Old Highway and ramps | Old Highway and Clerks' Rows | Wend and Yards ferry | Wend and Coldacre ferry | Use `terrace` near the depot and `village_green` at Coldacre. Ferry Heights needs a new slab with the ferrymen's names. Keep the old common and the low ground by the ferry open. |
| 6 | 73 | The Yards, under the Long Trestle | Cutting and gasworks | Wend and Meet ferry | Collar on the trestle | Collar and Cutting ramps | Use `warehouses` on the dry north edge. Make a new open market with stalls between the trestle legs. Leave room for trucks and the walk to the ferry. |
| 7 | 41 | Northcar and Eastfield (9 East Side, 2 Downtown) | Stadium and prison grounds | Warehouses and works | Ditch Line and ramps | Spine and its exits | Use `shops` at the prison gate for visiting days. Warders' Row needs a new house with no upstairs windows facing the prison. Keep the narrow strip beside the ramps clear. |
| 8 | 31 | Lowside, the Plots | Bungalows, houses and village green | Spine | Sedge and garden plots | Works, terraces and riverbank | Use `bungalows` beside the existing houses on dry ground. Near the water make a new version on three-foot piers, as owners did after the 1947 flood. Keep the gardens and the path to the bank. |
| 9 | 27 | Lowside, Bank Foot | Sedge | Quarry Road and Collar | Collar on the levee | Sedge and Spine | Use `field` for a vegetable plot. A new small shed and the old stone steps would fit under the bank. Leave the rest open. The road took River Row and nobody rebuilt it. |
| 10 | 21 | Lowside, Infirmary Fields | Ditch Line and Cutting ramps | Park and ramps | Terraces, shops and warehouses | Wend and south ramp | Use `shops` at the gate for a drugstore and an undertaker. The old infirmary needs a new block with the wards up a flight of steps and one wing still open. Keep its lawn and the river approach clear. |

## Where to start

Start with the north edge of patch 8 at **(0, 10)**. It touches the last row of houses. Try one bungalow block there and leave the next lot for a garden. Let the raised houses come later, closer to the water. Finish this part of the Plots before moving to another neighborhood.

The history gives a reason for each change in style. A family raised its house after a flood. A shop stayed when the city bought the lots around it. A street stopped at a field line. Keep those breaks. The town lists already give many spare buildings a home outside the city.

## How to read the count

Run `python3 tools/empty_squares.py` from the repository root. It prints one line per square and writes the SVG. The first number goes east and the second goes south. Each square is about 328 feet wide. Hover over a square for its numbers and use.

- The middle must fall inside the closed `ring` way in `region.json`. The layout's detailed ring line gives the same set of centers here. The airport and army base are outside it.
- `open_in()` supplies the game's open squares. Every other square counts as built unless its block is a park, green, sports ground or Ditch Walk.
- For open squares, water comes first. Count listed water cells, centers within a river's stated banks and ground below water at the center. The script averages the four corner heights there. A wet corner alone does too little. The canal follows square edges.
- Next come named sites in the layout. Only the square containing the marked point is kept. The layout gives no lot lines for these sites. The nine are the Oval, college, allotments, barracks, prison, stadium, rail yard, water works and gasworks.
- Rail comes before road. One line or way must run at least half a square's width inside the square, about 164 feet. This measures length along the middle of the route. It includes bridges and skips underground rail. Streets on square edges take no whole square. A short cut across a corner falls below the limit.
- The remaining squares are empty. They join along a shared side. A corner alone leaves two patches. Ties go to the patch with the northernmost square, then the westernmost on that row.

Empty means a gap in this count. The college grounds and flood meadows show why some of those gaps should stay open. The layout marks a few sites where the game already has a different block. For instance, the old infirmary point falls on `works`. The count follows the game there.

The count uses `mods/base/maps/region.json` and `art/map/layout.json` at `7105611ec`. The history comes from [Port Accord](../mods/base/lore/city.md), [the streets](../mods/base/lore/streets.json) and [building codes](building_codes.md). The [town inventory](towns/oxgate_unplaced.md) and [project index](existing_work.md) give the other towns' plans.
