# Oxgate: the layout and build order

**Not a complete development plan, and not ready to sign off** (walaby asked, 2026-12-22, whether it was one; it is not). It settles where things go and which piece comes first. Nothing on it is dug or built until he says so.

**The slice, pieces 1 to 3, now has its own full plan: [Oxgate's slice](oxgate_slice.md).** Still missing for the rest: the same detail for pieces 4 to 9, and every district listed at the end as never drawn.

![The whole town, with the gorge](../../art/map/oxgate_master_plan.png)

`python tools/plan_oxgate_master.py --draw` draws it and checks it (`PLAN_MASTER: PASS`). It puts together what he has decided: the gorge (2026-12-21), the town's layout (draft 6, agreed 2026-12-14), the six signed drawings, and his river, island and railway (2026-12-20, item 777). [oxgate.md](oxgate.md) has the detail behind each.

## What changes from what he agreed

| | On this plan | Why |
|---|---|---|
| **The second channel's north arm** | round the outside of the town, at z 5200, where draft 6 had the river | Nothing he agreed is under water. Item 777's course (z 6440) runs through the second shopping corner and down `row_4_1`; one at z 6175 drowns the grain elevator, a park and a school. It is a longer dig. |
| **The channel's west side** | 100 m further west, at x -8300 | It makes room for the riverside park, cut out of the gorge's side: 80 m wide and flat by the water, then a bank 93 m long climbing 27 m to Water Street. Nothing is built over there. At 60 m west the game's grid pinches the river to 44 m wide. |
| **Two parks, each with its school** | moved off the Wend: one to the south end of the big old houses, one north of the grain elevator | The Wend's bend lies over them |
| **The strip's south end** | stops at Viaduct Street | The highway's bridge over the Wend starts there |
| **The railway** | one line: the town's first railroad runs on up the river to Port Accord | Item 777 had a second track beside it. One line keeps the signed crossings, lies on the land (0.25 m of cut or fill at most) and the highway needs no dip. |
| **The boulevard** | College Avenue, from the university's door to Viaduct Street, lights at Main and at Viaduct Street | He asked for one scenic boulevard; the street is Claude's proposal |
| **The highway** | five lanes with a flush turning lane, no raised middle | His word on medians. Gemini reports his yes to this one (New Crucible, 435); Claude has not seen it in his own words. |

## The build order

**1 to 3 are the vertical slice**: from Gully's, up to the corner, down Main Street past the green, over the river and down to the park. About 2 km. They are finished to the full standard before 4 is started.

| | What is built | Who | It is done when |
|---|---|---|---|
| **1** | **The highway strip.** The corner of Main, five lanes, the lights over the road, Oxgate Motors and Gully's lit at night, their driveways (Motors' exit at z 7820.5, clear of the bench) | PC: the road and the look. Macs: the strip's look (787, merged, not accepted), the lights (788), traffic's turns (782, 783) | you drive it in the rain at night, park, go in, come out, and traffic turns without cutting the corner |
| **2** | **Main Street, down to the river.** The shop fronts, the green, the courthouse, a block at a time from Water Street and from the highway | PC | you can walk it end to end, and go in at the doors that should open |
| **3** | **The river at Main.** The gorge from z 7560 to 8320, Main's bridge, the river road, the stair, the riverside park with its walk, bandshell and boat ramp | PC | you drive the bridge, drive down, launch a boat and climb back up |
| **4** | **The river, south.** Water Street's side, the flats' bank, Bottom Road's bridge | PC | a boat goes from the park to the flats |
| **5** | **The river, round the north.** The bridges of `row_4_1`, Water Street, the highway and `col_-3_2` | PC | you drive in from the country over any of the four |
| **6** | **The Wend, down from Lowside.** Seven road bridges in the town and its country | PC. Macs: traffic over the bridges | a boat goes from Lowside to the park |
| **7** | **The railway and Union Station**, Viaduct Street over the line, Mill Street under the second one | PC: the line. Macs: the trains | a train stops across Main and you still reach the hospital |
| **8** | **District by district**: the cereal works, the glass works, the university and the boulevard, the big old houses | PC | each matches its signed drawing |
| **9** | **The streets of houses**: north side, south side, east side, then the edges | PC, after each is drawn | each is drawn, agreed and built in turn |

Each piece is its own commit, on a branch until its checks pass and its pictures from the game have been shown.

## What was measured

- The gorge was laid in the game's own height grid: none of the 119 built blocks is lowered, and all 1,515 signed buildings and lots are dry, the nearest 135 m from a bank.
- 13 road bridges, all level with the land. The least room for a boat is 11 m under `col_-2_2`, out by Lowside; it needs 9.
- The hospital can be reached with any one bridge shut (3.2 km further at worst), and with a train stopped the length of either line, by Viaduct Street or Mill Street.
- The railway's tightest curve is 329 m, at the station. It is 21 m or more from every signed building, and its eight level crossings are all on dry land.
- The strip's 18 lots clear the five-lane road, its grass and its walk by 5.95 m (Codex measured the same).
- Five made faults each fail for their own reason: `--break=arm`, `pinch`, `park`, `grade` and `train`.

## Not checked, and not drawn

- **Nothing here has been driven, walked or seen in the game.** The river's banks are the grid's 100 m ones; the park and the river road are shaped when 3 is built.
- The channel pinches to about 35 m wide at its north-west bend, by the game's grid. It wants widening when 5 is built.
- The railway's curve at the station is 329 m, where item 777's own rule was 400 m (Codex measured it too). It is eased, or the rule changed, before piece 7.
- How deep Mill Street dips under the second railroad.
- Where the two railroads go beyond this drawing, to the south, east and west.
- **Never drawn in detail**: the north, south and east sides, the second shopping corner, the rail yards, the fairgrounds, the college and the west bank. Each needs its own drawing before 9 reaches it.
- Street lamps, trees, drains, bus stops and what each shop sells: settled block by block as 2, 8 and 9 are built.
