# Oxgate Beepis Grain Elevator (`oxgate_grain_elevator`)

## Already there
- **Existing models (`mods/base/models/oxgate_*` — 112 total)**: includes `oxgate_silo` (Yard End 1924 co-op single concrete silo), `oxgate_beepis_boiler_house`, `oxgate_beepis_head_office`, `oxgate_beepis_ovens`, `oxgate_beepis_packaging`, `oxgate_beepis_warehouse`, `oxgate_engine_house`, `oxgate_signal_tower`, `oxgate_union_station`, `oxgate_freight_house`, plus downtown, university, hospital, fairgrounds, and north door yards. No full multi-bin Beepis grain elevator complex with covered drive-through truck dump shed and sampling booth exists yet.
- **Town plan (`docs/towns/oxgate.md:70, 284, 288`)**: *"18. The Beepis grain elevator, on the highway and the railroad at the north of the east side: trucks turn in off the highway, stop at a small sampling booth, then the scale, unload under cover and leave by their own way; the staff walk in from the street behind."* Listed explicitly among missing districts in line 284.

## Why it exists
The monumental Midwest slip-formed concrete grain elevator receiving corn, wheat, and oats off the county highway for Oxgate's Beepis cereal works: a soaring twin-row bank of concrete storage silos topped by a tall galvanized headhouse, paired with a drive-through covered truck dump & scale shed, a freestanding grain-probe sampling booth, and a railcar loading spout on the track side.

## Size and layout
- **Overall bounds**: ~`24.8 × 19.6 × 26.8 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` highway truck-approach & sampling booth front, `-Z` railroad siding & railcar loadout spout side.
- **Monumental Six-Bin Concrete Silo Bank & Headhouse (`x = -9.6..+4.4`, `z = -5.4..+3.2`)**:
  - Six towering 12-sided slip-formed pale-concrete cylindrical grain bins (`R = 2.25 m`, `y = 0.00..21.40 m`) arranged in two tight 3-bin rows (`cx = -7.2, -2.6, +2.0`; `cz = -3.1, +1.0`), joined by interstitial concrete pocket walls so the whole battery reads as one massive continuous Midwest elevator wall!
  - Continuous concrete gallery deck & parapet (`y = 21.40..23.60 m`) spanning all 6 bins with steel safety railings, crowned at the east end (`x = +2.0`) by a tall corrugated-galvanized **Elevator Leg Headhouse Tower** rising to `y = 26.80 m` with steel gravity grain-distributor spouts feeding into the bin gallery and down to the trackside railcar loading chute (`-Z`), plus an exterior caged steel inspection ladder!
  - Bold blank horizontal concrete signboard (`sign_panel` 1, `11.6 × 1.80 m`) mounted high on the `+Z` upper gallery parapet so it reads from the highway miles away!
- **Covered Drive-Through Grain Truck Dump & Scale Shed (`x = +4.4..+10.6`, `z = -6.8..+6.8`, `6.2 × 13.6 m`)**:
  - Full semi-capable **straight drive-through bay** (`4.80 m` clear width × `4.90 m` clear headroom under steel-trussed corrugated-galvanized gable roof) running straight through along Z (`+Z` entry -> `-Z` exit) so grain semis and Borg trucks drive straight onto the recessed iron-grate **dump pit** (`z = -1.2..+2.8`) and weigh scale, unload under cover, and exit cleanly!
  - Attached concrete-and-steel scale house control alcove along the west pier (`x = +4.4..+5.4`) with glass weighmaster's window overlooking the dump grate and a blank overhead clearance/name board (`sign_panel` 2) on the `+Z` truck portal.
- **Walkable Highway Grain-Sampling Booth (`x = +6.4..+9.4`, `z = +7.4..+9.6`)**:
  - Small brick-and-corrugated-steel truck-intake sampling booth standing right beside the `+Z` highway truck lane (per `docs/towns/oxgate.md:70`), with a flush open staff side door, glass probe-operator window facing the truck lane, yellow overhead mechanical **pneumatic grain-probe arm** extending out over the lane, safety bollards, and a blank lane-instruction `sign_panel` 3!
- **Trackside Railcar Loadout Canopy & Telescoping Spout (`-Z`, `z = -8.6..-5.4`)**:
  - Steel-framed weather canopy projecting from the north/rail face (`-Z`) with a long angled steel telescoping grain-loading spout (`y = 11.8 m` down to `4.8 m`) poised above the railroad siding, plus a flush rear staff office entrance door (`-Z` base of west bin) with concrete steps.

## Signs (blank)
- `sign_panel` 1: `11.60 × 1.80 m` monumental highway-facing concrete elevator head-gallery signboard (`+Z`, `y = 22.45 m`).
- `sign_panel` 2: `4.40 × 0.54 m` truck-dump shed portal clearance/receiving signboard (`+Z`, `y = 5.38 m`).
- `sign_panel` 3: `1.40 × 0.44 m` sampling-booth lane signboard mounted on the front of the sampling booth (`+Z`, `y = 2.75 m`).

## Parts and checks
- **2 parts**: `oxgate_grain_elevator` (visual mesh) + `solid-colonly` (six-bin concrete silo battery & headhouse, clear drive-through dump shed walls/roof, walkable sampling booth, bollards, and rear staff office vestibule).
- **Views to check**: front (`+Z`) soaring 6-bin slip-formed concrete silos, galvanized headhouse & gravity spouts, high highway `sign_panel`, wide semi-capable drive-through covered truck dump shed, and foreground sampling booth with yellow pneumatic probe arm; back (`-Z`) railcar loadout spout & canopy, dump-shed exit portal, rear staff entrance, and exterior steel ladder.
