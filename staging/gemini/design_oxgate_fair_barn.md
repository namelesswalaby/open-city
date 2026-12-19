# Oxgate County Fairgrounds Livestock Barn (`oxgate_fair_barn`)

## Already there
- **Existing models (`mods/base/models/oxgate_*` — 114 total)**: includes fairgrounds landmarks `oxgate_fair_gate`, `oxgate_grandstand`, and `oxgate_exhibit_hall`, plus downtown, university, hospital, Beepis cereal/glass/grain works, rail yards, and technical college. No fairgrounds livestock show barn exists yet.
- **Town plan (`docs/towns/oxgate.md:84, 284`)**: *"32. The county fairgrounds, on the highway at the south edge: a grandstand, a dirt track, **livestock barns**."*

## Why it exists
The classic 1928 Midwest County Fairgrounds gambrel-roof livestock show barn and attached open cattle wash-rack & judging warm-up pavilion standing beside the fairgrounds track and grandstand — hosting 4-H cattle, hog, and sheep stalls along a bright walk-through center show aisle.

## Size and layout
- **Overall bounds**: ~`24.4 × 15.6 × 10.6 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` fairgrounds midway & show-aisle portal front, `-Z` livestock trailer rear.
- **White-and-Green Gambrel-Roof Livestock Pavilion (`x = -11.4..+5.4`, `z = -5.8..+5.8`, `16.8 × 11.6 m`)**:
  - Concrete stem-wall base (`y = 0.04..0.85 m`), crisp white horizontal-board timber walls (`y = 0.85..3.90 m`) with forest-green corner pilasters, continuous ribbon of upper stall ventilation windows along the west (`-X`) and east (`+X`) walls, classic two-pitch **Midwest gambrel barn roof** in standing-seam dark slate-grey metal (lower steep slope `y = 3.90..6.85 m`, upper shallow slope `y = 6.85..9.05 m`, ridge along Z!), topped by **twin gleaming galvanized steel aero-vane roof cupolas** (`y = 9.05..10.65 m`)!
  - **Straight Walk-Through Center Show Aisle (`FLOOR_Y = 0.04 m`)**: huge open `4.20 × 3.80 m` straight-through fair portals on BOTH `+Z` and `-Z` with forest-green cross-braced sliding barn doors rolled wide open on overhead black steel tracks!
  - **Walkable Interior Show Stalls**: brushed concrete center show aisle flanked on both west and east sides by **six heavy timber livestock pens** (oak stall rails, golden straw bedding, wooden feed troughs, red-and-blue hanging show-ribbon placards, and glowing overhead barn-pendant lamps)!
- **Attached East Open Cattle Wash-Rack & Warm-Up Pavilion (`x = +5.4..+11.8`, `z = -4.8..+4.8`, `6.4 × 9.6 m`)**:
  - Open-sided white timber post-and-brace lean-to roofed in matching dark standing-seam metal, sheltering twin galvanized-pipe **livestock tie & wash rails**, a stainless steel wash-hose trough, stacked golden square hay bales on timber pallets, and a freestanding blank fair-schedule & champion-ribbons board (`sign_panel` 3)!

## Signs (blank)
- `sign_panel` 1: `5.40 × 0.64 m` forest-green-framed county-fair livestock barn header signboard centered proudly on the `+Z` front gambrel gable (`y = 4.65 m`).
- `sign_panel` 2: `4.60 × 0.56 m` matching blank header signboard centered on the `-Z` rear trailer-approach gable (`y = 4.65 m`).
- `sign_panel` 3: `1.80 × 1.00 m` green-framed blank 4-H judging schedule & champion-ribbon notice board beside the east wash-rack pavilion (`+Z`).

## Parts and checks
- **2 parts**: `oxgate_fair_barn` (visual mesh) + `solid-colonly` (perimeter walls with open walk-through `+Z`/`-Z` barn portals, interior stall rail partitions, gambrel roof & cupolas, east wash-rack posts/roof & hay bales).
- **Views to check**: front (`+Z`) classic white-and-green gambrel barn silhouette, twin galvanized aero-vane cupolas, wide open sliding green barn doors revealing concrete show aisle & golden straw-bedded timber stalls inside, blank gable signboard, and east open wash-rack pavilion with hay bales & schedule board; back (`-Z`) matching rear gambrel portal, sliding doors, stall windows, and grounded concrete pad.
