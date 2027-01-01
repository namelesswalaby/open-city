# Why the countryside looks made by a ruler

![Map of the findings](rural_symmetry_map.png)

Survey of main at 7105611ec. Nothing in the game was changed. Codex measured it; Claude rechecked the top four and changed the order.

## Ranked

| # | What is wrong | Measured | Made by | Mend |
|---|---|---|---|---|
| 1 | The country road grid is exact | 13 lines north-south and 13 east-west, all 26 on one 1,600 m ruler. 52 rural four-way crossings on it, all exact squares. 88% of country road length runs exactly along an axis. No survey jog | `tools/make_region.py`, `build()` | Large |
| 2 | Most fields are one size | 2,443 of 3,286 fields (74%) are 200 m squares, 250 are 400 m squares. Rows line up over the whole county | `tools/make_region.py`, `COUNTRY_RULES`; the varied layouts already exist as `OXGATE_FIELDS`, used only round Oxgate | Medium |
| 3 | Two towns share one plan | Stanehollow (7150, 5450) and Oxgate Market (-6850, 6750): same 16 squares, same four 200 m arms, fields on all four corners. No building block is shared | `tools/make_region.py`, `TOWN_PLANS` | Medium |
| 4 | The south-east has no fields | The field rule was laid one part of the map at a time and never reached here, so the grid stands bare | `tools/make_region.py`, `LAND_SECTIONS` | Small, but it must come after 2 |
| 5 | Damhead repeats one block | `branches_w1_flank` stands 29 times, never turned. Facing walls match at 59% of squares. Chance gives 25% by Codex's shuffle and 41% by Claude's, so the mirror is weaker than Codex said | `tools/make_branches.py` and the map's cells | Medium |
| 6 | Small copies | Seven rows of 12 cottages 6 m apart at Stanehollow; four Oxgate barns at the same spot in their squares; greenhouses 22 m apart | `make_stone_farm.py`, `make_oxgate.py`, `make_sw_rural.py` | Small |

Codex put the towns first and called the road grid believable. Claude moved the grid up: a mile grid is real, a flawless one is not, and it sets the lines everything else follows.

## Believable, keep it

- Straight roads a mile apart. Survey sections in the Midwest are about 1,609 m square.
- Fields of 400 m and 800 m: quarter and quarter-quarter sections.
- Even terraces, orchard rows and greenhouse frames.
- Roads that already skip a section, such as at (-8050, -6450) and (-1650, 6350).

## What really breaks such places up, and where it would fit

- **Correction jogs.** Survey lines were reset about every 24 miles, so a road sidesteps there. One east-west line could carry a jog at some crossings.
- **Rivers.** Roads stop at the bank or bend along it. The west river and the east river both cross the grid.
- **Older diagonal roads.** Old Highway is one. Roads near it could end on it and not run through.
- **Railways.** A line cuts fields into wedges, as the quarry line could.
- **Farms split over the years.** Long lots, odd corners cut out for a house, two fields joined.

## Against real places

Separate research the same day measured ten real Midwest areas the size of this map, from federal road maps. Our rural roads, by three counts:

| | Ours, this survey | Ours, that research | Real places |
|---|---|---|---|
| Road blocks about a mile long (1,450 to 1,750 m) | 62% | 65 to 73% | 2 to 38% |
| Mile-road length dead on the compass | 98% | 96% | the flattest: 97% within 10 degrees |
| Rural junctions that are Ts | 58% | 52 to 58% | 55 to 87% |

Where the two differ: the block share, because this survey counts from junction to junction in the map data and the research reads a picture of the roads. Both are far above any real place. Its yardsticks for the mend:

- No more than 4 blocks in 10 a full mile long. Take some mile roads out, add a few half-mile ones.
- A small jog is 30 to 60 m sideways, and every road crossing that one line steps the same way. On a correction line the miss is 290 to 490 m, and roads meet it in separate Ts. Jogs scattered at random would look like mistakes.
- Farm houses bunch: half the gaps are under 117 m, a quarter over 313 m. Houses sit 25 to 100 m back.

## Order for mending

1. The grid with the hard corners, both in `build()`: remove some roads, then one survey line with jogs, then half-mile roads. Hold roads still near towns.
2. Fields: use varied layouts in the whole county.
3. Turn on the south-east, with those layouts.
4. Give one of the twin towns its own plan.
5. Damhead and the small copies.

## How it was checked

- Claude wrote separate counts for the grid lines, crossings, town plans and the Damhead block. Field sizes: the rule was read in `core/square.gd` and the county total comes from Codex's table.
- Inferred: how noticeable each is from a car. Nobody drove or flew it for this survey.
- Not checked: trees as the game really plants them, and the ground under any new road line.
- `rural_symmetry.csv` has the main rows. Hedge pieces, single ground squares and tree guesses are left out; `tools/rural_symmetry.py` makes them again.
- Sources and Codex's own wording: `rural_symmetry_codex.md`.
