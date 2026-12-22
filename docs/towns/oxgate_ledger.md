# What is left of Oxgate

Read on 2026-12-22 from 12:53, from main at c1718c2af, the branches as pushed, and the town's plan (`docs/towns/oxgate_town.md` on `oxgate/town`). Reading only: no game was started. A square is 100 m a side. "Squares" is how many a place touches, by its buildings and car parks.

**The short of it.** None of the plan's 50 places outside downtown stands yet, on main or on any pushed branch. Nearly all have a model, and 33 have their main building painted. Ten places could start today, once one art branch is merged. And 113 squares of signed drawings are in nobody's build order.

## The ledger

**Model**: *painted* means a painted copy exists on the branch named. *Plain* means only the old many-surface one does. Every place below is **nowhere** unless it says otherwise.

| Place | Squares | Model | Waits for |
|---|---|---|---|
| **On main or on a branch** | | | |
| Old village, strip, crossroads, hospital, mall, half the flats | 119 | on main; painted on `place-homes` | landing |
| Main Street, 15 blocks | 30, of them 27 new | `town`; painted on `painted` | landing |
| Gorge at Main, bridge, stair, park | 4 new | `river`; the north road down is not pushed yet | the bridge's own model and the lift are not placed |
| **North side** (taken, not pushed) | | | |
| Second corner | 4 | painted, `claude-schools`; the bar on `paint-small` | Corner Street |
| Mill Street church hall | 1 | painted, `claude-schools` | Mill Street |
| Warp Street corner bar | 1 | plain, main | Warp Street |
| Beepis housing office | 1 | painted, `claude-schools` | Mill Street |
| Mill School; North School | 2; 2 | both painted, `claude-schools` | Plover Street; Mill Street |
| Mill Park | 2 | plain, main | nothing: 34 m from a road |
| Old village market | 1 | a car park only | nothing |
| **Station and yards** | | | |
| Rail yards | 7 | office painted, `claude-schools`; sheds plain | the freight railway |
| Station car park | 2 | covered walk plain, `claude-schools` | Station Street, the passenger railway |
| **Highway** (taken, not pushed) | | | |
| Truck stop; lumber yard | 12; 6 | plain, main | nothing |
| Self-storage | 5 | painted, `paint-strip` | nothing |
| Grain elevator | 4 | plain, main, **too small** | a bigger model |
| Bowling alley | 2 | plain, main, **too small** | a bigger model |
| Motel; tyres | 2; 1 | painted, `paint-big`; `paint-small` | nothing |
| Chicken; pawn; roadside bar; bait stall | 2 each | painted, `claude-schools` | nothing |
| Used cars; machinery; fruit stand; boat sales | 1; 2; 2; 2 | plain; boat sales on `claude-schools`, the rest on main | nothing |
| **East side** | | | |
| Filling station and garage | 1 | painted, `claude-schools` | nothing |
| Grocery; bank; garden centre | 2 each | painted, `claude-schools` | nothing |
| Post Street shops | 1 | painted, `claude-schools` | nothing |
| Tern Street church | 1 | hall painted, `claude-schools`; church, `claude-country` | nothing |
| Laundromat and bar | 2 | bar painted, `claude-schools`; laundromat, `paint-small` | nothing |
| Car dealer | 2 | plain, main | paint |
| Fire house | 1 | plain, main | paint |
| South-east School and ballfield | 5 | school painted, ballfield plain, `claude-schools` | nothing |
| City park | 6 | boathouse painted, `claude-schools` | a pond has to be dug |
| East School | 2 | a shared one fits, painted, `paint-big` | School Street |
| Pond School; clinic | 2; 2 | painted, `claude-schools` | Pond Lane; Station Street East |
| Cemetery | 3 | chapel painted, `claude-schools` | Cemetery Lane |
| East ballfield; Elevator Park; Orchard Park | 2 each | plain, `claude-schools` | their lanes |
| **South side** | | | |
| Bottom Road stores | 1 | painted, `claude-schools` | nothing |
| Fairgrounds | 13 | grandstand and two barns painted, `claude-schools` | nothing; the new shore comes 115 m away |
| Viaduct Street shops; South School; church | 2; 4; 2 | painted, `claude-schools` | Viaduct, Saddler and Chandler Streets |
| **College** (taken, not pushed) | | | |
| Second college; its shops | 15; 1 | painted, `claude-college`, with a drawing of the ground | 450 m more of Main |
| **Signed drawings** | | | |
| Downtown off Main | 32 left of 46 | shop fronts painted, `painted`; big buildings on main, a few painted | streets |
| Both works | 19 of 19 | plain, main | streets; the freight railway for the sidings |
| Big old houses | 26 of 30 | houses painted | streets |
| University | 14 of 20 | plain, main | streets |
| The flats, other half | 22 of 44 | houses painted | streets |
| **Homes**, by the plan's count | | | |
| East; north; south; college | 457; 141; 88; 11 | houses, duplexes painted; fourplex and row plain; **no twelve-flat block** | 81 new streets |
| Home plots, with Sawmill Lane; river homes | 272; 157 | painted, `claude-country` | lanes |
| **Water and lines** | | | |
| The ring and the open water | 1,127 | none needed | a bridge before each cut; see 4 below |
| Newer bridge | 615 m | five parts, plain, `river` | nothing; not placed |
| Eight more road bridges | | the game's plain decks | nothing |
| Freight railway | | engine and two cars, plain, `claude-country`; 200 m of track on Main | **a bridge over the ring** |
| Passenger railway | 10.8 km | **no train, no bridge** | the ring's bridge; walaby on where it ends |
| Students' path | 12.6 km | lamp on main | the strip redrawn |
| Theme park | about 50 | 12 pieces, plain, `models` | **walaby, for its place**; `playground` is a test yard, not on the map |

## 1. Ready today, and nobody has them

Each stands on a road that is in the game now, needs no water or railway, and has a painted model that fits its plot.

| | Places | Squares |
|---|---|---|
| **A. Main at the mile road** | filling station and garage, grocery, bank | 5 |
| **B. Main, nearer the hospital** | Post Street shops, laundromat and bar, Tern Street church | 4 |
| **C. Main, further out** | garden centre | 2 |
| **D. Mile road, south** | South-east School and its ballfield | 5 |
| **E. Bottom Road** | the stores, then the fairgrounds | 14 |

**First, merge `claude-schools`.** Almost every painted model above is only there. It is in no other branch, and it is more than 300 commits behind main. **Start with A**: a small second center, 1.2 km east of the hospital, that you can drive to now. The fairgrounds are the biggest piece, and the most to do in.

Car dealer and fire house join the list once painted. The signed districts are nobody's either, but need their streets first.

## 2. Models missing altogether

- **A block of twelve flats**, about 34 x 13 m. The plan has 69 of them. Ours are 72 m long, on lots 52 m wide.
- **A bigger bowling alley**: 50 x 40 m is drawn, ours is 15 x 19.
- **A bigger grain elevator**: 90 x 35 m of silos is drawn, ours is 23 x 19. Rows of our single silo might do.
- **A passenger train**, and **the two railway bridges** over the ring.
- **Small things the plan names**: tractors, boat trailers, a tow truck, a scale house for the elevator, and the theme park's containers.

**Made, but not painted, and used the most**: the fourplex, 176 times at 9,818 triangles and 29 surfaces, and the row of five, 79 times at 17,794 and 40. Paint these before any street of homes.

## 3. Where the plan and what is built disagree

1. **Five signed districts are in no build step.** Downtown off Main, both works, the university, the big old houses and half the flats: 113 squares. The older layout had most of them as its step 8. Neither list in use now names them.
2. **The highway has three shapes.** In the game it has two lanes. Item 776 put a design on main, for the 600 m at the crossroads, with four lanes and a raised median. The layout under the plan says five lanes and no raised median, and that is still open for walaby. All 15 highway places lie outside those 600 m, but their driveways depend on the answer: past a median, a driver can only turn right.
3. **Two highway places are already in the game.** Self-storage and the farm machinery dealer stand just north of the strip, from the only models we have for them, so the plan's would be twins. The second dealer would be 500 m from the first.
4. **Adding the ring as a river deletes roads.** The builders' own list of traps found that the map script then drops the road over Main's bridge and three more. That needs mending before any water.
5. **The freight railway passes about 6 m from that storage yard**, measured to the middle of the track. The yard was built before the line was drawn.
6. **South-east School and its ballfield are on opposite sides of the mile road**, where cars do 72 km/h. The plan says they share one car park. It draws two. A crossing is needed.
7. **The college's own drawing moves two buildings** from where the plan has them: the main hall and the library, by about 70 m each.
8. **The two build orders number things differently**, 13 steps in the brief and 14 in the plan. "Step 9" is not the same job in both.
9. **The plan's opening line is out of date.** It says nothing is dug or built.

## Not checked

- Nothing was driven, walked or looked at in the game.
- "Fits its plot" compares outside sizes only, not doors, yards or which way a building faces.
- A place on an unpushed branch counts as nowhere. College, highway and north side may be further on than this shows.
- Whether trees or fields must be cleared at each place.
- How the river homes are reached by road today.
