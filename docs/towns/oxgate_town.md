# Oxgate, the whole town

**A drawing, in progress. Nothing here is dug or built.** It follows [walaby's brief of 2026-12-22](oxgate_brief.md), and where it differs from [the older layout](oxgate_master_plan.md), this one wins. This page has the first stage: the water and where everything goes. The streets of the districts, the home plots, the bridge, the path and the build order come next, on this page.

![The water and the layout](../../art/map/oxgate_town.png)

`python tools/plan_oxgate_town.py --draw` draws it and checks it (`PLAN_TOWN: PASS`), against today's `region.json`.

## The water

- **The ring river** leaves today's river at (-1500, 7440), goes round the north and comes down the west side at x -8300, past the riverside park and Main's bridge as they were already drawn. It is 13.5 km long and about 150 m wide, and it wanders.
- **It misses the highway's junction.** The sketch had the bend over the place where `row_3_1` meets the highway. It now passes under the highway 450 m north of there, so the junction stays dry and level, 321 m from the water.
- **The open water** runs along the south and up the south-east into today's river. The shore is uneven on purpose.
- **The town stays up where it is**, on its gorge. None of the 295 squares already in the game is wet or lowered. The nearest of the 1,515 signed buildings and lots is 116 m from water.
- **The river that ran through the middle of the older layout is gone.** The ring and the open water do its job, so the town is in one piece.

## The bridges

| Road | Where | What it crosses |
|---|---|---|
| `row_3_1`, west | (-7100, 4750) | the ring |
| `row_3_1`, east | (-4100, 4750) | the ring |
| **`row_3_1`, the newer bridge** | (-1086, 4750) | today's river. It stands 4.8 m over the water now, too low for a boat; the new one rises in the middle |
| The highway | (-6450, 4300) | the ring |
| `col_-5_1` (Water Street's road) | (-8050, 5200) | the ring |
| `col_-2_2` | (-3250, 5200) | the ring |
| `row_4_1`, twice | (-8300, 6350), (-1895, 6350) | the ring |
| Main Street | (-8300, 7950) | the ring |
| Bottom Road (`row_6_1`) | (-8300, 9550) | the ring |
| The passenger railway, on its own | (-4381, 4484) | the ring, 387 m from the nearest road bridge |

With any one of the nine new road bridges shut, every part of town still reaches the hospital, 2.6 km further at worst.

## The railways

- **Passenger**: downtown to Port Accord, 10.8 km, on the land all the way. **Proposed: it ends at Union Station**, a block north of Main, since it has no land to run south on. Its track carries on across Main as the glass works' siding, for freight, and stops short of Viaduct Street. So Viaduct Street needs no viaduct, and there is always a way past a stopped train.
- **Freight**: the second railway, east and west, where it was agreed. No passenger train goes to the college.

## What moved from the agreed layout

- **The fairgrounds** come about 390 m north, on to dry land at the shore. Their old place is under the open water.
- **The parks and schools of the east and south sides** stood in matching pairs either side of Main. They do not now.
- **The truck stop and the yards** no longer face each other across the highway like a mirror.
- **The farm at (-2800, 9550)** would be in the open water. It goes.

## Open: for walaby, nobody else

| | What is drawn meanwhile |
|---|---|
| Which street is the boulevard | nothing is marked as one |
| Five lanes on the highway | the road is shown, not its lanes |
| Where the theme park goes | the roadless gap west of the river, 393 m from the railway |
| Where the first railway ends | Union Station, as above |

## Not checked

- Nothing has been driven, walked or seen in the game.
- The students' path is a line that misses every building. Its grass, trees, lights and crossings, and the redrawn strip, are the next stages.
- Behind Gully's and by the hospital the path runs along two streets that are there now. How those are shared or closed is part of redrawing the strip.
- The railway meets the east-west motorway at (-1345, 252). The check counts it as a level crossing; it has to go over or under, as item 777 drew it.
- How boats cross from the ring to today's river, which is much narrower.
