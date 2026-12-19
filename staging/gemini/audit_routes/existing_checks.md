# Existing Route & Section Checks Baseline (`existing_checks.md`)

*Exact outputs of all existing Python and headless Godot route checks run on `base:region` at commits `7f0d9e065` and `f1a07bd84` (after `godot --headless --import --quit`).*

## 1. Summary Table — Standalone Python Checks

| Check | Command | Exit | Verdict Line |
|---|---|---:|---|
| `check_ways` | `python3 tools/check_ways.py` | 0 (PASS) | `WAYS: PASS` |
| `check_ways_look` | `python3 tools/check_ways_look.py` | 1 (**FAIL**) | `WAYS_LOOK: FAIL (29 kinds, 1 faults)` |
| `check_streets` | `python3 tools/check_streets.py` | 1 (**FAIL**) | `STREETS: FAIL (19)` |
| `check_lines` | `python3 tools/check_lines.py mods/base/maps/region.json` | 0 (PASS) | `CHECK_LINES: PASS (3 lines on region.json, 0 failed)` |
| `check_circle` | `python3 tools/check_circle.py` | 0 (PASS) | `CIRCLE: PASS` |
| `check_old_city` | `python3 tools/check_old_city.py` | 0 (PASS) | `OLDCITY: PASS` |
| `check_signs` | `python3 tools/check_signs.py` | 0 (PASS) | `SIGNS: PASS (2 signs)` |
| `check_gates` | `python3 tools/check_gates.py` | 0 (PASS) | `GATES_PY: PASS` |
| `check_earth` | `python3 tools/check_earth.py` | 1 (**FAIL**) | `CHECK_EARTH: FAIL (41 verdicts, 8 earthworks)` |
| `check_platform_gap` | `python3 tools/check_platform_gap.py` | 0 (PASS) | `PLATFORM_GAP: PASS (6 stations' scenes, 54 ok, 0 wrong)` |
| `check_north_arrivals` | `python3 tools/check_north_arrivals.py` | 0 (PASS) | `NORTH ARRIVALS: PASS` *(exited 1 pre-import on missing `walabys_forecourt.glb`, exit 0 / 0 errors post-import)* |
| `check_homes` | `python3 tools/check_homes.py` | 1 (**FAIL**) | `HOMES: FAIL (2 of 14) (mods/base/maps/region.json)` |
| `check_town_oxgate` | `python3 tools/check_town.py` | 0 (PASS) | `TOWN: PASS` |

## 2. Summary Table — Per-Section Checks (`tools/check_section.py <sec> --quick`)

| Section | Exit | Verdict |
|---|---:|---|
| [`start`](start.md) | 1 (**FAIL**) | `SECTION start: FAIL (1: D1) (4 owed: K1, S2, D2, A1)` |
| [`centre`](centre.md) | 0 (PASS) | `SECTION centre: PASS (4 owed: K1, S2, D2, A1)` |
| [`plat`](plat.md) | 1 (**FAIL**) | `SECTION plat: FAIL (1: S1) (4 owed: K1, S2, D2, A1)` |
| [`north`](north.md) | 0 (PASS) | `SECTION north: PASS (4 owed: K1, S2, D2, A1)` |
| [`north_east`](north_east.md) | 0 (PASS) | `SECTION north_east: PASS (4 owed: K1, S2, D2, A1)` |
| [`east`](east.md) | 0 (PASS) | `SECTION east: PASS (4 owed: K1, S2, D2, A1)` |
| [`south`](south.md) | 0 (PASS) | `SECTION south: PASS (4 owed: K1, S2, D2, A1)` |
| [`west`](west.md) | 1 (**FAIL**) | `SECTION west: FAIL (1: D1) (4 owed: K1, S2, D2, A1)` |
| [`inside_ring`](inside_ring.md) | 1 (**FAIL**) | `SECTION inside_ring: FAIL (1: D1) (4 owed: K1, S2, D2, A1)` |
| [`stanehollow`](stanehollow.md) | 0 (PASS) | `SECTION stanehollow: PASS (4 owed: K1, S2, D2, A1)` |
| [`oxgate`](oxgate.md) | 0 (PASS) | `SECTION oxgate: PASS (4 owed: K1, S2, D2, A1)` |
| [`mill`](mill.md) | 0 (PASS) | `SECTION mill: PASS (4 owed: K1, S2, D2, A1)` |
| [`mrmc`](mrmc.md) | 0 (PASS) | `SECTION mrmc: PASS (4 owed: K1, S2, D2, A1)` |
| [`wendwater`](wendwater.md) | 1 (**FAIL**) | `SECTION wendwater: FAIL (1: S1) (4 owed: K1, S2, D2, A1)` |
| [`old_pit`](old_pit.md) | 0 (PASS) | `SECTION old_pit: PASS (4 owed: K1, S2, D2, A1)` |
| [`country_north_west`](country_north_west.md) | 0 (PASS) | `SECTION country_north_west: PASS (4 owed: K1, S2, D2, A1)` |
| [`country_north_east`](country_north_east.md) | 0 (PASS) | `SECTION country_north_east: PASS (4 owed: K1, S2, D2, A1)` |
| [`country_south_east`](country_south_east.md) | 0 (PASS) | `SECTION country_south_east: PASS (4 owed: K1, S2, D2, A1)` |
| [`country_south_west`](country_south_west.md) | 0 (PASS) | `SECTION country_south_west: PASS (4 owed: K1, S2, D2, A1)` |
| [`ring`](ring.md) | 0 (PASS) | `SECTION ring: PASS (4 owed: K1, S2, D2, A1)` |
| [`north_south`](north_south.md) | 0 (PASS) | `SECTION north_south: PASS (4 owed: K1, S2, D2, A1)` |
| [`east_west`](east_west.md) | 0 (PASS) | `SECTION east_west: PASS (4 owed: K1, S2, D2, A1)` |

## 3. Summary Table — Headless Godot Engine Checks (`base:region`)

| Check | Exit | Runtime | Verdict & Key Measurements |
|---|---:|---:|---|
| `rampends` | 2 | 64.5s | **FAIL** — `60 ramps walked, 60 judged; 58 gaps on the map; 4 runs bare, 0 runs buried, 58 runs dark; 30 judged ramps with a gap` |
| `jshape` | 1 | 124.5s | **FAIL** — `30 JSHAPE R2 faults` (5-arm, 6-arm & acute <50° junctions, crossings up to 17.6 m out) + `_stub_checks` error |
| `walknet_region` | 0 | 23.2s | **FAIL** — `1403 loops, 33214 points, 5277 crossings, 8 groups; biggest group 321 blocks; 1 small groups` (Damhead 2 blocks isolated 6,549.3 m) |
| `kerbs` | 0 | 34.6s | PASS — `118 meeting places with kerbed ways, 0 kerb shapes across mouth; 0 kerb harm at 5–10 m/s` |
| `pavewalk` | 0 | 94.9s | PASS — `2647.0 walker-seconds on a way's ground, 92.0% on pavement (≥80% required)` |
| `footways` | 0 | 59.3s | PASS — `0 of 6 walkers set foot on motorway; 0 of 9 ran onto it; 0 loops cross motorway` |
| `eastend` | 0 | 350.3s | PASS — `E1` (exit -> south RB -> south, 74 s), `E2` (north -> north RB -> WB, 85 s), `E3` (south -> both RBs & bridge -> WB, 132 s), health 300 (`EASTEND: PASS`); note roundabouts still fail `check_ways_look` & NCHRP 1043 geometry |
| `cutmouth` | 0 | 131.7s | PASS — `0 of 117 points on service road within 12 m under cut wall; east & west 85 m drives health 300` |
| `bankwalk` | 0 | 68.1s | PASS — `W1–W5` pass on `base:city`; measured `0.20 m` step risers climbing `0.00 -> 4.00 m` with no accessible ramp/lift (`blocks-14`); `town_line` = `2,400 m / 24 streets` on `base:city` |
| `kerbwalk` | 0 | 129.0s | PASS (7 verdicts) — confirmed live kerbs `0.22 m` (Oxgate `(-68, 68)`), `0.15 m` (city), `0.07 m` (Stanehollow `(72, 56)`); `town_line` = `2,000 m / 20 streets` on `base:region`; **logged `WARNING: City: block 'base:mega_mart' has more than 40 paint slabs; the rest are skipped`** (`blocks-13`) |
| `roadwalk` | 0 | 160.7s | PASS — `7,494.9 walker-seconds`, `44.1` in driving lane (`0.6%`, ≤ 1% allowed), `131` car-walker meetings (`32` honked, `122` slowed, `0` neither), `0` knockdowns, `4` loops left out for lanes |

## 4. Verbatim Failing Lines (Python Checks)

### `check_ways_look` (`python3 tools/check_ways_look.py`, exit `1`)
```text
  FAULT roundabout: corner_radius 6.0, J7 allows 0 or 4.5 (CR2: by the age of the districts that wear it)
WAYS_LOOK: FAIL (29 kinds, 1 faults)
```

### `check_streets` (`python3 tools/check_streets.py`, exit `1`)
```text
FAIL place capitol has no neighbourhood
  FAIL place coldacre has no neighbourhood
  FAIL place college has no neighbourhood
  FAIL place downtown has no neighbourhood
  FAIL place east_side has no neighbourhood
  FAIL place farm_town has no neighbourhood
  FAIL place industry has no neighbourhood
  FAIL place lake_town has no neighbourhood
  FAIL place mill_town has no neighbourhood
  FAIL place north_east has no neighbourhood
  FAIL place north_side has no neighbourhood
  FAIL place north_west has no neighbourhood
  FAIL place out_roads has no neighbourhood
  FAIL place oxgate_edge has no neighbourhood
  FAIL place pennow has no neighbourhood
  FAIL place quarry_town has no neighbourhood
  FAIL place race_oval has no neighbourhood
  FAIL place sallet has no neighbourhood
  FAIL place south_side has no neighbourhood
STREETS: 0 neighbourhoods in 0 places, 4 brands with a founding
STREETS: FAIL (19)
```

### `check_earth` (`python3 tools/check_earth.py`, exit `1`)
```text
EARTH E2 apart FAIL: branches_e1: the nearest other way branches_lake_ramp 13.4 m off; its own ways (none); branches_lake_ramp is 13.4 m from a line (60 wanted)
EARTH E3 faces FAIL: branches_lake_ramp: level 0 (set to 17.5) 36 places on open land, its step there at most 4.1 m; level 1 (cut to 16.9) 117 places on open land, its step there at most 1.2 m; level 0 stands 4.1 m off open land over a 4.0 m face
EARTH E2 apart FAIL: north_arrivals: the nearest other way north_arrivals 0.0 m off; its own ways (none); north_arrivals is 0.0 m from a line (60 wanted)
CHECK_EARTH: FAIL (41 verdicts, 8 earthworks)
```

### `check_north_arrivals` (`python3 tools/check_north_arrivals.py`, exit `0` post-import)
Pre-import at `7f0d9e065`, this exited `1` solely because `walabys_forecourt.glb` had not yet been imported (`mods/base/blocks/walabys_forecourt.tscn:21`). After `godot --headless --path . --import --quit` at `f1a07bd84`, it exits `0` with zero errors (`573 ok drive 746/751, max error 0.64 m, health 300.0 -> 300.0`, `NORTH ARRIVALS: PASS`).

### `check_homes` (`python3 tools/check_homes.py`, exit `1`)
```text
  FAIL  H6 the spawn is in cottage_spawn's garden, beside its path, in front of its door, facing the street: ["the spawn is at (-499.4, 41.0) from cottage_spawn's door, not 3.3 to 9 m beside its path, 8 to 16 m in front"]
  FAIL  H7 base:house: the spawn, 41.0 m in front, stands clear (0.45 m round it) and walks to the door
HOMES: FAIL (2 of 14) (mods/base/maps/region.json)
```

### `section_start` (`python3 tools/check_section.py start --quick`, exit `1`)
```text
  ok    R1 tools/check_ways.py: 53 lines, 0 FAIL map-wide, 0 placed here
  FAIL  D1 1 home here (cottage_spawn): tools/check_homes.py: HOMES: FAIL (2 of 14) (mods/base/maps/region.json)
        FAIL  H6 the spawn is in cottage_spawn's garden, beside its path, in front of its door, facing the street: ["the spawn is at (-499.4, 41.0) from cottage_spawn's door, not 3.3 to 9 m beside its path, 8 to 16 m in front"]
        FAIL  H7 base:house: the spawn, 41.0 m in front, stands clear (0.45 m round it) and walks to the door
SECTION start: FAIL (1: D1) (4 owed: K1, S2, D2, A1)
```

### `section_plat` (`python3 tools/check_section.py plat --quick`, exit `1`)
```text
  ok    R1 tools/check_ways.py: 53 lines, 0 FAIL map-wide, 0 placed here
  FAIL  S1 1 station here
SECTION plat: FAIL (1: S1) (4 owed: K1, S2, D2, A1)
```

### `section_west` (`python3 tools/check_section.py west --quick`, exit `1`)
```text
  ok    R1 tools/check_ways.py: 53 lines, 0 FAIL map-wide, 0 placed here
  FAIL  D1 1 home here (cottage_docks): tools/check_homes.py: HOMES: FAIL (2 of 14) (mods/base/maps/region.json)
        FAIL  H6 the spawn is in cottage_spawn's garden, beside its path, in front of its door, facing the street: ["the spawn is at (-499.4, 41.0) from cottage_spawn's door, not 3.3 to 9 m beside its path, 8 to 16 m in front"]
        FAIL  H7 base:house: the spawn, 41.0 m in front, stands clear (0.45 m round it) and walks to the door
SECTION west: FAIL (1: D1) (4 owed: K1, S2, D2, A1)
```

### `section_inside_ring` (`python3 tools/check_section.py inside_ring --quick`, exit `1`)
```text
  ok    R1 tools/check_ways.py: 53 lines, 0 FAIL map-wide, 0 placed here
  FAIL  D1 2 homes here (cottage_south, wend_houseboat): tools/check_homes.py: HOMES: FAIL (2 of 14) (mods/base/maps/region.json)
        FAIL  H6 the spawn is in cottage_spawn's garden, beside its path, in front of its door, facing the street: ["the spawn is at (-499.4, 41.0) from cottage_spawn's door, not 3.3 to 9 m beside its path, 8 to 16 m in front"]
        FAIL  H7 base:house: the spawn, 41.0 m in front, stands clear (0.45 m round it) and walks to the door
SECTION inside_ring: FAIL (1: D1) (4 owed: K1, S2, D2, A1)
```

### `section_wendwater` (`python3 tools/check_section.py wendwater --quick`, exit `1`)
```text
  ok    R1 tools/check_ways.py: 53 lines, 0 FAIL map-wide, 0 placed here
  FAIL  S1 1 station here
SECTION wendwater: FAIL (1: S1) (4 owed: K1, S2, D2, A1)
```

## 5. Verbatim Failing Lines (Headless Godot Checks)

### `rampends` (`tools/ramp_ends.tscn`, exit `2`)
```text
RAMPENDS gap col_-3_1_to_east_west_1 from (-4847.4, 639.3) to (-4841.7, 622.3), 18.0 m: dark right edge, dark middle, dark left edge
RAMPENDS gap col_-3_1_to_east_west_1 from (-4586.5, 417.1) to (-4562.3, 409.6), 25.3 m: dark middle, dark left edge, dark right edge
RAMPENDS   col_-3_1_to_east_west_1's first end at (-4850.0, 646.9): through, drawn; [col_-3_1: reach 103.1, mouth 0.0, join 5.0, runs through] [east_west_to_col_-3_1_2: reach 55.6, mouth 21.9, join 26.9] [col_-3_1: reach 60.0, mouth 21.8, join 26.8, runs through] [col_-3_1_to_east_west_1: reach 65.5, mouth 21.4, join 26.4]
RAMPENDS   col_-3_1_to_east_west_1's last end at (-4500.3, 393.0): through, drawn; [col_-3_1_to_east_west_1: reach 65.6, mouth 84.8, join 89.8] [east_west: reach 100.0, mouth 83.4, join 88.4, runs through] [east_west_to_col_-3_1_1: reach 55.7, mouth 84.7, join 89.7] [east_west: reach 119.8, mouth 0.0, join 5.0, runs through]
RAMPENDS gap col_-3_1_to_east_west_2 from (-4852.6, 174.5) to (-4858.3, 191.5), 18.0 m: dark right edge, dark middle, dark left edge
RAMPENDS gap col_-3_1_to_east_west_2 from (-5113.1, 396.3) to (-5137.3, 403.9), 25.3 m: dark middle, dark left edge, dark right edge
RAMPENDS   col_-3_1_to_east_west_2's first end at (-4850.0, 166.9): through, drawn; [east_west_to_col_-3_1_1: reach 55.6, mouth 21.9, join 26.9] [col_-3_1: reach 60.0, mouth 21.8, join 26.8, runs through] [col_-3_1_to_east_west_2: reach 65.5, mouth 21.4, join 26.4] [col_-3_1: reach 116.9, mouth 0.0, join 5.0, runs through]
RAMPENDS   col_-3_1_to_east_west_2's last end at (-5199.7, 420.4): through, drawn; [east_west_to_col_-3_1_2: reach 55.7, mouth 84.8, join 89.8] [east_west: reach 112.7, mouth 0.0, join 5.0, runs through] [col_-3_1_to_east_west_2: reach 65.6, mouth 85.2, join 90.2] [east_west: reach 100.0, mouth 83.8, join 88.8, runs through]
RAMPENDS gap east_west_to_col_-3_1_1 from (-4562.4, 381.3) to (-4588.1, 375.4), 26.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap east_west_to_col_-3_1_1 from (-4841.6, 192.4) to (-4847.5, 174.4), 18.9 m: dark middle, dark left edge, dark right edge
RAMPENDS   east_west_to_col_-3_1_1's first end at (-4500.3, 393.0): through, drawn; [col_-3_1_to_east_west_1: reach 65.6, mouth 84.8, join 89.8] [east_west: reach 100.0, mouth 83.4, join 88.4, runs through] [east_west_to_col_-3_1_1: reach 55.7, mouth 84.7, join 89.7] [east_west: reach 119.8, mouth 0.0, join 5.0, runs through]
RAMPENDS   east_west_to_col_-3_1_1's last end at (-4850.0, 166.9): through, drawn; [east_west_to_col_-3_1_1: reach 55.6, mouth 21.9, join 26.9] [col_-3_1: reach 60.0, mouth 21.8, join 26.8, runs through] [col_-3_1_to_east_west_2: reach 65.5, mouth 21.4, join 26.4] [col_-3_1: reach 116.9, mouth 0.0, join 5.0, runs through]
RAMPENDS gap east_west_to_col_-3_1_2 from (-5137.6, 432.2) to (-5111.9, 438.1), 26.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap east_west_to_col_-3_1_2 from (-4858.4, 621.4) to (-4852.5, 639.4), 18.9 m: dark middle, dark left edge, dark right edge
RAMPENDS   east_west_to_col_-3_1_2's first end at (-5199.7, 420.4): through, drawn; [east_west_to_col_-3_1_2: reach 55.7, mouth 84.8, join 89.8] [east_west: reach 112.7, mouth 0.0, join 5.0, runs through] [col_-3_1_to_east_west_2: reach 65.6, mouth 85.2, join 90.2] [east_west: reach 100.0, mouth 83.8, join 88.8, runs through]
RAMPENDS   east_west_to_col_-3_1_2's last end at (-4850.0, 646.9): through, drawn; [col_-3_1: reach 103.1, mouth 0.0, join 5.0, runs through] [east_west_to_col_-3_1_2: reach 55.6, mouth 21.9, join 26.9] [col_-3_1: reach 60.0, mouth 21.8, join 26.8, runs through] [col_-3_1_to_east_west_1: reach 65.5, mouth 21.4, join 26.4]
RAMPENDS gap col_-4_2_to_east_west_1 from (-6447.6, 697.7) to (-6441.6, 679.3), 19.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap col_-4_2_to_east_west_1 from (-6187.7, 477.2) to (-6162.4, 469.7), 26.4 m: dark middle, dark left edge, dark right edge
RAMPENDS   col_-4_2_to_east_west_1's first end at (-6450.0, 705.3): through, drawn; [col_-4_2: reach 44.7, mouth 0.0, join 5.0, runs through] [east_west_to_col_-4_2_2: reach 55.7, mouth 21.9, join 26.9] [col_-4_2: reach 60.0, mouth 22.4, join 27.4, runs through] [col_-4_2_to_east_west_1: reach 57.1, mouth 22.5, join 27.5]
RAMPENDS   col_-4_2_to_east_west_1's last end at (-6100.2, 453.3): through, drawn; [col_-4_2_to_east_west_1: reach 57.3, mouth 86.0, join 91.0] [east_west: reach 100.0, mouth 84.7, join 89.7, runs through] [east_west_to_col_-4_2_1: reach 55.9, mouth 84.7, join 89.7] [east_west: reach 112.7, mouth 0.0, join 5.0, runs through]
RAMPENDS gap col_-4_2_to_east_west_2 from (-6452.4, 232.9) to (-6458.4, 251.3), 19.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap col_-4_2_to_east_west_2 from (-6712.3, 453.2) to (-6737.6, 460.7), 26.4 m: dark middle, dark left edge, dark right edge
RAMPENDS   col_-4_2_to_east_west_2's first end at (-6450.0, 225.3): through, drawn; [east_west_to_col_-4_2_1: reach 55.7, mouth 21.9, join 26.9] [col_-4_2: reach 60.0, mouth 22.4, join 27.4, runs through] [col_-4_2_to_east_west_2: reach 57.1, mouth 22.5, join 27.5] [col_-4_2: reach 75.3, mouth 0.0, join 5.0, runs through]
RAMPENDS   col_-4_2_to_east_west_2's last end at (-6799.8, 476.9): through, drawn; [east_west_to_col_-4_2_2: reach 55.9, mouth 85.2, join 90.2] [east_west: reach 110.4, mouth 0.0, join 5.0, runs through] [col_-4_2_to_east_west_2: reach 57.3, mouth 86.2, join 91.2] [east_west: reach 100.0, mouth 84.8, join 89.8, runs through]
RAMPENDS gap east_west_to_col_-4_2_1 from (-6161.9, 441.3) to (-6187.6, 435.4), 26.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap east_west_to_col_-4_2_1 from (-6441.6, 250.8) to (-6447.5, 232.9), 18.9 m: dark middle, dark left edge, dark right edge
RAMPENDS   east_west_to_col_-4_2_1's first end at (-6100.2, 453.3): through, drawn; [col_-4_2_to_east_west_1: reach 57.3, mouth 86.0, join 91.0] [east_west: reach 100.0, mouth 84.7, join 89.7, runs through] [east_west_to_col_-4_2_1: reach 55.9, mouth 84.7, join 89.7] [east_west: reach 112.7, mouth 0.0, join 5.0, runs through]
RAMPENDS   east_west_to_col_-4_2_1's last end at (-6450.0, 225.3): through, drawn; [east_west_to_col_-4_2_1: reach 55.7, mouth 21.9, join 26.9] [col_-4_2: reach 60.0, mouth 22.4, join 27.4, runs through] [col_-4_2_to_east_west_2: reach 57.1, mouth 22.5, join 27.5] [col_-4_2: reach 75.3, mouth 0.0, join 5.0, runs through]
RAMPENDS gap east_west_to_col_-4_2_2 from (-6737.6, 489.1) to (-6711.9, 495.1), 26.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap east_west_to_col_-4_2_2 from (-6458.4, 679.8) to (-6452.5, 697.7), 18.9 m: dark middle, dark left edge, dark right edge
RAMPENDS   east_west_to_col_-4_2_2's first end at (-6799.8, 476.9): through, drawn; [east_west_to_col_-4_2_2: reach 55.9, mouth 85.2, join 90.2] [east_west: reach 110.4, mouth 0.0, join 5.0, runs through] [col_-4_2_to_east_west_2: reach 57.3, mouth 86.2, join 91.2] [east_west: reach 100.0, mouth 84.8, join 89.8, runs through]
RAMPENDS   east_west_to_col_-4_2_2's last end at (-6450.0, 705.3): through, drawn; [col_-4_2: reach 44.7, mouth 0.0, join 5.0, runs through] [east_west_to_col_-4_2_2: reach 55.7, mouth 21.9, join 26.9] [col_-4_2: reach 60.0, mouth 22.4, join 27.4, runs through] [col_-4_2_to_east_west_1: reach 57.1, mouth 22.5, join 27.5]
RAMPENDS gap row_-3_1_to_north_south_1 from (780.8, -4852.5) to (762.8, -4858.4), 18.9 m: dark right edge, dark middle, dark left edge
RAMPENDS gap row_-3_1_to_north_south_1 from (578.0, -5112.4) to (572.1, -5138.1), 26.4 m: dark middle, dark left edge, dark right edge
RAMPENDS   row_-3_1_to_north_south_1's first end at (788.4, -4850.0): through, drawn; [row_-3_1: reach 61.6, mouth 0.0, join 5.0, runs through] [north_south_to_row_-3_1_1: reach 57.1, mouth 22.5, join 27.5] [row_-3_1: reach 60.0, mouth 22.4, join 27.4, runs through] [row_-3_1_to_north_south_1: reach 55.8, mouth 22.0, join 27.0]
RAMPENDS   row_-3_1_to_north_south_1's last end at (560.0, -5199.8): through, drawn; [row_-3_1_to_north_south_1: reach 55.9, mouth 84.8, join 89.8] [north_south: reach 100.0, mouth 84.5, join 89.5, runs through] [north_south_to_row_-3_1_2: reach 57.3, mouth 85.9, join 90.9] [north_south: reach 119.2, mouth 0.0, join 5.0, runs through]
RAMPENDS gap row_-3_1_to_north_south_2 from (316.0, -4847.5) to (333.9, -4841.6), 18.9 m: dark right edge, dark middle, dark left edge
RAMPENDS gap row_-3_1_to_north_south_2 from (518.7, -4587.6) to (524.7, -4561.9), 26.4 m: dark middle, dark left edge, dark right edge
RAMPENDS   row_-3_1_to_north_south_2's first end at (308.4, -4850.0): through, drawn; [row_-3_1: reach 60.0, mouth 22.4, join 27.4, runs through] [row_-3_1_to_north_south_2: reach 55.7, mouth 21.9, join 26.9] [row_-3_1: reach 58.4, mouth 0.0, join 5.0, runs through] [north_south_to_row_-3_1_2: reach 57.1, mouth 22.5, join 27.5]
RAMPENDS   row_-3_1_to_north_south_2's last end at (536.8, -4500.2): through, drawn; [north_south: reach 112.2, mouth 0.0, join 5.0, runs through] [row_-3_1_to_north_south_2: reach 55.9, mouth 84.8, join 89.8] [north_south: reach 100.0, mouth 84.5, join 89.5, runs through] [north_south_to_row_-3_1_1: reach 57.3, mouth 85.9, join 90.9]
RAMPENDS gap north_south_to_row_-3_1_1 from (553.1, -4562.4) to (560.5, -4587.7), 26.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap north_south_to_row_-3_1_1 from (762.4, -4841.6) to (780.8, -4847.6), 19.4 m: dark middle, dark left edge, dark right edge
RAMPENDS   north_south_to_row_-3_1_1's first end at (536.8, -4500.2): through, drawn; [north_south: reach 112.2, mouth 0.0, join 5.0, runs through] [row_-3_1_to_north_south_2: reach 55.9, mouth 84.8, join 89.8] [north_south: reach 100.0, mouth 84.5, join 89.5, runs through] [north_south_to_row_-3_1_1: reach 57.3, mouth 85.9, join 90.9]
RAMPENDS   north_south_to_row_-3_1_1's last end at (788.4, -4850.0): through, drawn; [row_-3_1: reach 61.6, mouth 0.0, join 5.0, runs through] [north_south_to_row_-3_1_1: reach 57.1, mouth 22.5, join 27.5] [row_-3_1: reach 60.0, mouth 22.4, join 27.4, runs through] [row_-3_1_to_north_south_1: reach 55.8, mouth 22.0, join 27.0]
RAMPENDS gap north_south_to_row_-3_1_2 from (543.7, -5137.6) to (536.3, -5112.3), 26.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap north_south_to_row_-3_1_2 from (334.4, -4858.4) to (316.0, -4852.4), 19.4 m: dark middle, dark left edge, dark right edge
RAMPENDS   north_south_to_row_-3_1_2's first end at (560.0, -5199.8): through, drawn; [row_-3_1_to_north_south_1: reach 55.9, mouth 84.8, join 89.8] [north_south: reach 100.0, mouth 84.5, join 89.5, runs through] [north_south_to_row_-3_1_2: reach 57.3, mouth 85.9, join 90.9] [north_south: reach 119.2, mouth 0.0, join 5.0, runs through]
RAMPENDS   north_south_to_row_-3_1_2's last end at (308.4, -4850.0): through, drawn; [row_-3_1: reach 60.0, mouth 22.4, join 27.4, runs through] [row_-3_1_to_north_south_2: reach 55.7, mouth 21.9, join 26.9] [row_-3_1: reach 58.4, mouth 0.0, join 5.0, runs through] [north_south_to_row_-3_1_2: reach 57.1, mouth 22.5, join 27.5]
RAMPENDS gap row_-5_1_to_north_south_1 from (885.6, -8052.5) to (867.6, -8058.4), 18.9 m: dark right edge, dark middle, dark left edge
RAMPENDS gap row_-5_1_to_north_south_1 from (682.3, -8312.3) to (676.2, -8338.1), 26.5 m: dark middle, dark left edge, dark right edge
RAMPENDS   row_-5_1_to_north_south_1's first end at (893.2, -8050.0): through, drawn; [row_-5_1: reach 56.8, mouth 0.0, join 5.0, runs through] [north_south_to_row_-5_1_1: reach 57.1, mouth 22.5, join 27.5] [row_-5_1: reach 60.0, mouth 22.4, join 27.4, runs through] [row_-5_1_to_north_south_1: reach 55.8, mouth 22.0, join 27.0]
RAMPENDS   row_-5_1_to_north_south_1's last end at (664.0, -8399.8): through, drawn; [row_-5_1_to_north_south_1: reach 55.9, mouth 84.9, join 89.9] [north_south: reach 99.9, mouth 84.2, join 89.2, runs through] [north_south_to_row_-5_1_2: reach 57.2, mouth 85.6, join 90.6] [north_south: reach 117.8, mouth 0.0, join 5.0, runs through]
RAMPENDS gap row_-5_1_to_north_south_2 from (420.8, -8047.5) to (438.8, -8041.6), 18.9 m: dark right edge, dark middle, dark left edge
RAMPENDS gap row_-5_1_to_north_south_2 from (624.0, -7787.7) to (630.0, -7761.9), 26.5 m: dark middle, dark left edge, dark right edge
RAMPENDS   row_-5_1_to_north_south_2's first end at (413.2, -8050.0): through, drawn; [row_-5_1: reach 60.0, mouth 22.4, join 27.4, runs through] [row_-5_1_to_north_south_2: reach 55.8, mouth 22.0, join 27.0] [row_-5_1: reach 63.2, mouth 0.0, join 5.0, runs through] [north_south_to_row_-5_1_2: reach 57.1, mouth 22.5, join 27.5]
RAMPENDS   row_-5_1_to_north_south_2's last end at (642.2, -7700.2): through, drawn; [north_south: reach 119.2, mouth 0.0, join 5.0, runs through] [row_-5_1_to_north_south_2: reach 55.9, mouth 84.5, join 89.5] [north_south: reach 100.0, mouth 84.6, join 89.6, runs through] [north_south_to_row_-5_1_1: reach 57.2, mouth 86.0, join 91.0]
RAMPENDS gap north_south_to_row_-5_1_1 from (658.4, -7762.3) to (665.8, -7787.6), 26.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap north_south_to_row_-5_1_1 from (867.2, -8041.6) to (885.6, -8047.6), 19.4 m: dark middle, dark left edge, dark right edge
RAMPENDS   north_south_to_row_-5_1_1's first end at (642.2, -7700.2): through, drawn; [north_south: reach 119.2, mouth 0.0, join 5.0, runs through] [row_-5_1_to_north_south_2: reach 55.9, mouth 84.5, join 89.5] [north_south: reach 100.0, mouth 84.6, join 89.6, runs through] [north_south_to_row_-5_1_1: reach 57.2, mouth 86.0, join 91.0]
RAMPENDS   north_south_to_row_-5_1_1's last end at (893.2, -8050.0): through, drawn; [row_-5_1: reach 56.8, mouth 0.0, join 5.0, runs through] [north_south_to_row_-5_1_1: reach 57.1, mouth 22.5, join 27.5] [row_-5_1: reach 60.0, mouth 22.4, join 27.4, runs through] [row_-5_1_to_north_south_1: reach 55.8, mouth 22.0, join 27.0]
RAMPENDS gap north_south_to_row_-5_1_2 from (648.0, -8338.2) to (640.4, -8312.4), 26.9 m: dark right edge, dark middle, dark left edge
RAMPENDS gap north_south_to_row_-5_1_2 from (439.2, -8058.4) to (420.8, -8052.4), 19.4 m: dark middle, dark left edge, dark right edge
RAMPENDS   north_south_to_row_-5_1_2's first end at (664.0, -8399.8): through, drawn; [row_-5_1_to_north_south_1: reach 55.9, mouth 84.9, join 89.9] [north_south: reach 99.9, mouth 84.2, join 89.2, runs through] [north_south_to_row_-5_1_2: reach 57.2, mouth 85.6, join 90.6] [north_south: reach 117.8, mouth 0.0, join 5.0, runs through]
RAMPENDS   north_south_to_row_-5_1_2's last end at (413.2, -8050.0): through, drawn; [row_-5_1: reach 60.0, mouth 22.4, join 27.4, runs through] [row_-5_1_to_north_south_2: reach 55.8, mouth 22.0, join 27.0] [row_-5_1: reach 63.2, mouth 0.0, join 5.0, runs through] [north_south_to_row_-5_1_2: reach 57.1, mouth 22.5, join 27.5]
RAMPENDS gap row_3_1_to_north_south_1 from (559.7, 4747.5) to (541.7, 4741.6), 19.0 m: dark right edge, dark middle, dark left edge
RAMPENDS gap row_3_1_to_north_south_1 from (349.8, 4487.6) to (343.1, 4462.0), 26.5 m: dark middle, dark left edge, dark right edge
RAMPENDS   row_3_1_to_north_south_1's first end at (567.3, 4750.0): through, drawn; [row_3_1: reach 82.7, mouth 0.0, join 5.0, runs through] [north_south_to_row_3_1_1: reach 56.6, mouth 22.3, join 27.3] [row_3_1: reach 60.0, mouth 22.2, join 27.2, runs through] [row_3_1_to_north_south_1: reach 56.4, mouth 22.2, join 27.2]
RAMPENDS   row_3_1_to_north_south_1's last end at (329.4, 4400.0): through, drawn; [row_3_1_to_north_south_1: reach 56.5, mouth 85.2, join 90.2] [north_south: reach 100.0, mouth 84.0, join 89.0, runs through] [north_south_to_row_3_1_2: reach 56.8, mouth 85.4, join 90.4] [north_south: reach 117.8, mouth 0.0, join 5.0, runs through]
RAMPENDS gap row_3_1_to_north_south_2 from (94.9, 4752.5) to (112.9, 4758.4), 19.0 m: dark right edge, dark middle, dark left edge
RAMPENDS gap row_3_1_to_north_south_2 from (305.2, 5012.2) to (312.0, 5038.1), 26.8 m: dark middle, dark left edge, dark right edge
RAMPENDS   row_3_1_to_north_south_2's first end at (87.3, 4750.0): through, drawn; [row_3_1: reach 60.0, mouth 22.2, join 27.2, runs through] [row_3_1_to_north_south_2: reach 56.4, mouth 22.2, join 27.2] [row_3_1: reach 37.3, mouth 0.0, join 5.0, runs through] [north_south_to_row_3_1_2: reach 56.6, mouth 22.3, join 27.3]
RAMPENDS   row_3_1_to_north_south_2's last end at (325.9, 5100.0): through, drawn; [north_south: reach 119.0, mouth 0.0, join 5.0, runs through] [row_3_1_to_north_south_2: reach 56.5, mouth 85.4, join 90.4] [north_south: reach 100.0, mouth 84.0, join 89.0, runs through] [north_south_to_row_3_1_1: reach 56.7, mouth 85.2, join 90.2]
RAMPENDS gap north_south_to_row_3_1_1 from (340.3, 5038.0) to (347.1, 5012.6), 26.3 m: dark right edge, dark middle, dark left edge
RAMPENDS gap north_south_to_row_3_1_1 from (541.8, 4758.3) to (559.7, 4752.5), 18.9 m: dark middle, dark left edge, dark right edge
RAMPENDS   north_south_to_row_3_1_1's first end at (325.9, 5100.0): through, drawn; [north_south: reach 119.0, mouth 0.0, join 5.0, runs through] [row_3_1_to_north_south_2: reach 56.5, mouth 85.4, join 90.4] [north_south: reach 100.0, mouth 84.0, join 89.0, runs through] [north_south_to_row_3_1_1: reach 56.7, mouth 85.2, join 90.2]
RAMPENDS   north_south_to_row_3_1_1's last end at (567.3, 4750.0): through, drawn; [row_3_1: reach 82.7, mouth 0.0, join 5.0, runs through] [north_south_to_row_3_1_1: reach 56.6, mouth 22.3, join 27.3] [row_3_1: reach 60.0, mouth 22.2, join 27.2, runs through] [row_3_1_to_north_south_1: reach 56.4, mouth 22.2, join 27.2]
RAMPENDS gap north_south_to_row_3_1_2 from (314.8, 4462.0) to (308.0, 4487.4), 26.3 m: dark right edge, dark middle, dark left edge
RAMPENDS gap north_south_to_row_3_1_2 from (112.8, 4741.7) to (94.9, 4747.5), 18.9 m: dark middle, dark left edge, dark right edge
RAMPENDS   north_south_to_row_3_1_2's first end at (329.4, 4400.0): through, drawn; [row_3_1_to_north_south_1: reach 56.5, mouth 85.2, join 90.2] [north_south: reach 100.0, mouth 84.0, join 89.0, runs through] [north_south_to_row_3_1_2: reach 56.8, mouth 85.4, join 90.4] [north_south: reach 117.8, mouth 0.0, join 5.0, runs through]
RAMPENDS   north_south_to_row_3_1_2's last end at (87.3, 4750.0): through, drawn; [row_3_1: reach 60.0, mouth 22.2, join 27.2, runs through] [row_3_1_to_north_south_2: reach 56.4, mouth 22.2, join 27.2] [row_3_1: reach 37.3, mouth 0.0, join 5.0, runs through] [north_south_to_row_3_1_2: reach 56.6, mouth 22.3, join 27.3]
RAMPENDS gap row_5_2_to_north_south_1 from (574.1, 7947.5) to (556.1, 7941.7), 18.9 m: dark right edge, dark middle, dark left edge
RAMPENDS gap row_5_2_to_north_south_1 from (359.0, 7687.6) to (352.0, 7662.0), 26.5 m: dark middle, dark left edge, dark right edge
RAMPENDS   row_5_2_to_north_south_1's first end at (581.7, 7950.0): through, drawn; [row_5_2: reach 68.3, mouth 0.0, join 5.0, runs through] [north_south_to_row_5_2_1: reach 56.1, mouth 22.1, join 27.1] [row_5_2: reach 31.7, mouth 22.3, join 27.3, runs through] [row_5_2_to_north_south_1: reach 56.8, mouth 22.4, join 27.4]
RAMPENDS   row_5_2_to_north_south_1's last end at (337.0, 7600.0): through, drawn; [row_5_2_to_north_south_1: reach 56.8, mouth 85.7, join 90.7] [north_south: reach 100.0, mouth 84.4, join 89.4, runs through] [north_south_to_row_5_2_2: reach 56.3, mouth 85.4, join 90.4] [north_south: reach 119.0, mouth 0.0, join 5.0, runs through]
RAMPENDS gap row_5_2_to_north_south_2 from (109.3, 7952.5) to (127.3, 7958.3), 19.0 m: dark right edge, dark middle, dark left edge
RAMPENDS gap row_5_2_to_north_south_2 from (324.9, 8212.2) to (332.1, 8238.0), 26.8 m: dark middle, dark left edge, dark right edge
RAMPENDS   row_5_2_to_north_south_2's first end at (101.7, 7950.0): through, drawn; [row_5_2: reach 60.0, mouth 22.3, join 27.3, runs through] [row_5_2_to_north_south_2: reach 56.9, mouth 22.4, join 27.4] [row_5_2: reach 51.7, mouth 0.0, join 5.0, runs through] [north_south_to_row_5_2_2: reach 56.2, mouth 22.1, join 27.1]
RAMPENDS   row_5_2_to_north_south_2's last end at (347.3, 8300.0): through, drawn; [north_south: reach 116.6, mouth 0.0, join 5.0, runs through] [row_5_2_to_north_south_2: reach 56.9, mouth 85.9, join 90.9] [north_south: reach 100.0, mouth 84.6, join 89.6, runs through] [north_south_to_row_5_2_1: reach 56.3, mouth 85.2, join 90.2]
RAMPENDS gap north_south_to_row_5_2_1 from (360.4, 8238.1) to (366.8, 8212.0), 26.9 m: dark right edge, dark middle, dark left edge
RAMPENDS gap north_south_to_row_5_2_1 from (556.2, 7958.4) to (574.2, 7952.5), 18.9 m: dark middle, dark left edge, dark right edge
RAMPENDS   north_south_to_row_5_2_1's first end at (347.3, 8300.0): through, drawn; [north_south: reach 116.6, mouth 0.0, join 5.0, runs through] [row_5_2_to_north_south_2: reach 56.9, mouth 85.9, join 90.9] [north_south: reach 100.0, mouth 84.6, join 89.6, runs through] [north_south_to_row_5_2_1: reach 56.3, mouth 85.2, join 90.2]
RAMPENDS   north_south_to_row_5_2_1's last end at (581.7, 7950.0): through, drawn; [row_5_2: reach 68.3, mouth 0.0, join 5.0, runs through] [north_south_to_row_5_2_1: reach 56.1, mouth 22.1, join 27.1] [row_5_2: reach 31.7, mouth 22.3, join 27.3, runs through] [row_5_2_to_north_south_1: reach 56.8, mouth 22.4, join 27.4]
RAMPENDS gap north_south_to_row_5_2_2 from (323.7, 7661.9) to (317.1, 7688.0), 26.9 m: dark right edge, dark middle, dark left edge
RAMPENDS gap north_south_to_row_5_2_2 from (127.2, 7941.6) to (109.3, 7947.5), 18.9 m: dark middle, dark left edge, dark right edge
RAMPENDS   north_south_to_row_5_2_2's first end at (337.0, 7600.0): through, drawn; [row_5_2_to_north_south_1: reach 56.8, mouth 85.7, join 90.7] [north_south: reach 100.0, mouth 84.4, join 89.4, runs through] [north_south_to_row_5_2_2: reach 56.3, mouth 85.4, join 90.4] [north_south: reach 119.0, mouth 0.0, join 5.0, runs through]
RAMPENDS   north_south_to_row_5_2_2's last end at (101.7, 7950.0): through, drawn; [row_5_2: reach 60.0, mouth 22.3, join 27.3, runs through] [row_5_2_to_north_south_2: reach 56.9, mouth 22.4, join 27.4] [row_5_2: reach 51.7, mouth 0.0, join 5.0, runs through] [north_south_to_row_5_2_2: reach 56.2, mouth 22.1, join 27.1]
RAMPENDS gap north_south_to_plat_1 from (262.2, -851.1) to (250.0, -850.0), 12.3 m: dark middle, dark left edge, dark right edge
RAMPENDS   north_south_to_plat_1's first end at (434.3, -1202.9): through, drawn; [north_south: reach 106.6, mouth 98.6, join 103.6, runs through] [north_south_to_plat_1: reach 29.0, mouth 99.8, join 104.8] [north_south: reach 113.3, mouth 0.0, join 5.0, runs through]
RAMPENDS   north_south_to_plat_1's last end at (250.0, -850.0): a meeting, drawn; [street: reach 100.0, mouth 11.5, join 16.5] [street: reach 100.0, mouth 11.5, join 16.5] [street: reach 100.0, mouth 11.5, join 16.5] [north_south_to_plat_1: reach 29.0, mouth 7.3, join 12.3]
RAMPENDS gap plat_to_north_south_1 from (250.0, -750.0) to (261.9, -750.0), 11.9 m: dark middle, dark left edge, dark right edge
RAMPENDS   plat_to_north_south_1's first end at (250.0, -750.0): a meeting, drawn; [plat_to_north_south_1: reach 23.4, mouth 7.0, join 12.0] [street: reach 100.0, mouth 11.5, join 16.5] [street: reach 100.0, mouth 11.5, join 16.5] [street: reach 100.0, mouth 11.5, join 16.5]
RAMPENDS   plat_to_north_south_1's last end at (416.7, -558.3): through, drawn; [north_south: reach 86.1, mouth 0.0, join 5.0, runs through] [plat_to_north_south_1: reach 111.8, mouth 89.8, join 94.8] [north_south: reach 111.6, mouth 88.5, join 93.5, runs through]
RAMPENDS gap north_south_to_east_side_1 from (425.2, -333.4) to (442.2, -353.4), 26.4 m: bare right edge, bare middle, dark left edge, bare left edge
RAMPENDS gap north_south_to_east_side_1 from (562.0, -440.5) to (567.1, -446.6), 8.0 m: dark middle, dark left edge, dark right edge
RAMPENDS   north_south_to_east_side_1's first end at (410.0, -300.1): through, drawn; [north_south: reach 114.5, mouth 0.0, join 5.0, runs through] [north_south: reach 86.0, mouth 56.6, join 61.6, runs through] [north_south_to_east_side_1: reach 24.9, mouth 58.6, join 63.6]
RAMPENDS   north_south_to_east_side_1's last end at (570.0, -450.0): through, drawn; [east_bridge: reach 80.0, mouth 2.6, join 7.6, runs through] [north_south_to_east_side_1: reach 24.9, mouth 7.9, join 12.9] [east_bridge: reach 26.1, mouth 7.6, join 12.6, runs through] [east_side_to_north_south_1: reach 38.6, mouth 7.5, join 12.5]
RAMPENDS gap east_side_to_north_south_1 from (567.6, -453.1) to (562.5, -459.8), 8.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap east_side_to_north_south_1 from (443.1, -605.0) to (432.8, -626.5), 23.8 m: bare middle, bare left edge, bare right edge, dark left edge, dark middle, dark right edge
RAMPENDS   east_side_to_north_south_1's first end at (570.0, -450.0): through, drawn; [east_bridge: reach 80.0, mouth 2.6, join 7.6, runs through] [north_south_to_east_side_1: reach 24.9, mouth 7.9, join 12.9] [east_bridge: reach 26.1, mouth 7.6, join 12.6, runs through] [east_side_to_north_south_1: reach 38.6, mouth 7.5, join 12.5]
RAMPENDS   east_side_to_north_south_1's last end at (419.7, -669.9): through, drawn; [east_side_to_north_south_1: reach 38.5, mouth 64.7, join 69.7] [north_south: reach 111.6, mouth 62.9, join 67.9, runs through] [north_south: reach 106.6, mouth 0.0, join 5.0, runs through]
RAMPENDS gap east_west_to_south_side_1 from (-549.1, 227.1) to (-521.5, 233.2), 28.2 m: dark right edge, dark middle, dark left edge, bare right edge
RAMPENDS gap east_west_to_south_side_1 from (-259.8, 353.3) to (-253.3, 357.8), 7.9 m: dark middle, dark left edge, dark right edge
RAMPENDS   east_west_to_south_side_1's first end at (-609.5, 216.0): through, drawn; [east_west_to_south_side_1: reach 39.2, mouth 84.8, join 89.8] [east_west: reach 117.1, mouth 0.0, join 5.0, runs through] [east_west: reach 109.9, mouth 83.5, join 88.5, runs through]
RAMPENDS   east_west_to_south_side_1's last end at (-250.0, 360.0): through, drawn; [south_bridge: reach 90.0, mouth 2.7, join 7.7, runs through] [east_west_to_south_side_1: reach 39.2, mouth 7.0, join 12.0] [south_bridge: reach 42.2, mouth 7.5, join 12.5, runs through] [south_side_to_east_west_1: reach 37.1, mouth 7.9, join 12.9]
RAMPENDS gap south_side_to_east_west_1 from (-246.6, 357.2) to (-240.1, 351.8), 8.4 m: dark right edge, dark middle, dark left edge
RAMPENDS gap south_side_to_east_west_1 from (-116.7, 216.9) to (-98.9, 204.4), 21.8 m: bare middle, bare left edge, bare right edge, dark left edge, dark middle, dark right edge
RAMPENDS   south_side_to_east_west_1's first end at (-250.0, 360.0): through, drawn; [south_bridge: reach 90.0, mouth 2.7, join 7.7, runs through] [east_west_to_south_side_1: reach 39.2, mouth 7.0, join 12.0] [south_bridge: reach 42.2, mouth 7.5, join 12.5, runs through] [south_side_to_east_west_1: reach 37.1, mouth 7.9, join 12.9]
RAMPENDS   south_side_to_east_west_1's last end at (-60.2, 188.1): through, drawn; [south_side_to_east_west_1: reach 37.1, mouth 58.9, join 63.9] [east_west: reach 110.0, mouth 56.9, join 61.9, runs through] [east_west: reach 109.1, mouth 0.0, join 5.0, runs through]
RAMPENDS 60 ramps walked, 60 judged; 58 gaps on the map; on the judged ramps 4 runs bare, 0 runs buried, 58 runs dark; 30 judged ramps with a gap: col_-3_1_to_east_west_1, col_-3_1_to_east_west_2, east_west_to_col_-3_1_1, east_west_to_col_-3_1_2, col_-4_2_to_east_west_1, col_-4_2_to_east_west_2, east_west_to_col_-4_2_1, east_west_to_col_-4_2_2, row_-3_1_to_north_south_1, row_-3_1_to_north_south_2, north_south_to_row_-3_1_1, north_south_to_row_-3_1_2, row_-5_1_to_north_south_1, row_-5_1_to_north_south_2, north_south_to_row_-5_1_1, north_south_to_row_-5_1_2, row_3_1_to_north_south_1, row_3_1_to_north_south_2, north_south_to_row_3_1_1, north_south_to_row_3_1_2, row_5_2_to_north_south_1, row_5_2_to_north_south_2, north_south_to_row_5_2_1, north_south_to_row_5_2_2, north_south_to_plat_1, plat_to_north_south_1, north_south_to_east_side_1, east_side_to_north_south_1, east_west_to_south_side_1, south_side_to_east_west_1
RAMPENDS the drawn junctions' surfaces: 265 junctions, 5653 triangles
RAMPENDS: FAIL (gaps on 30 ramps)
```

### `jshape` (`--host --jshape --map=base:region`, exit `1`)
```text
JSHAPE four streets, radius 0: a meeting; street@0 mouth 7.00 join 12.00; street@90 mouth 7.00 join 12.00; street@180 mouth 7.00 join 12.00; street@270 mouth 7.00 join 12.00; street/street@90 corner 7.00 r 0.00 t 0.00 back 11.00; street/street@90 corner 7.00 r 0.00 t 0.00 back 11.00; street/street@90 corner 7.00 r 0.00 t 0.00 back 11.00; street/street@90 corner 7.00 r 0.00 t 0.00 back 11.00
JSHAPE four streets with lights, radius 4: a meeting; street@0 mouth 11.00 join 16.00; street@90 mouth 11.00 join 16.00; street@180 mouth 11.00 join 16.00; street@270 mouth 11.00 join 16.00; street/street@90 corner 7.00 r 4.00 t 4.00 back 11.00; street/street@90 corner 7.00 r 4.00 t 4.00 back 11.00; street/street@90 corner 7.00 r 4.00 t 4.00 back 11.00; street/street@90 corner 7.00 r 4.00 t 4.00 back 11.00
JSHAPE a street ends on a street, radius 4: a meeting; street@0 mouth 11.00 join 16.00; street@90 mouth 11.00 join 16.00; street@180 mouth 11.00 join 16.00; street/street@90 corner 7.00 r 4.00 t 4.00 back 11.00; street/street@90 corner 7.00 r 4.00 t 4.00 back 11.00
JSHAPE two avenues (4.0, 8.0) at 90, radius 4: a meeting; t_avenue@0 mouth 8.00 join 13.00; t_avenue@90 mouth 8.00 join 13.00; t_avenue@180 mouth 8.00 join 13.00; t_avenue@270 mouth 8.00 join 13.00; t_avenue/t_avenue@90 corner 4.00 r 4.00 t 4.00 back 8.00; t_avenue/t_avenue@90 corner 4.00 r 4.00 t 4.00 back 8.00; t_avenue/t_avenue@90 corner 4.00 r 4.00 t 4.00 back 8.00; t_avenue/t_avenue@90 corner 4.00 r 4.00 t 4.00 back 8.00
JSHAPE two avenues at 60, radius 4: a meeting; t_avenue@0 mouth 12.93 join 17.93; t_avenue@60 mouth 12.93 join 17.93; t_avenue@180 mouth 12.93 join 17.93; t_avenue@240 mouth 12.93 join 17.93; t_avenue/t_avenue@60 corner 6.93 r 3.46 t 6.00 back 13.86; t_avenue/t_avenue@120 corner 2.31 r 4.00 t 2.31 back 4.62; t_avenue/t_avenue@60 corner 6.93 r 3.46 t 6.00 back 13.86; t_avenue/t_avenue@120 corner 2.31 r 4.00 t 2.31 back 4.62
JSHAPE six arms: four streets, an avenue through at 45, radius 4: a meeting; street@0 mouth 18.66 join 23.66; t_avenue@45 mouth 19.90 join 24.90; street@90 mouth 18.66 join 23.66; street@180 mouth 18.66 join 23.66; t_avenue@225 mouth 19.90 join 24.90; street@270 mouth 18.66 join 23.66; street/t_avenue@45 corner 12.66 r 2.49 t 6.00 back 22.31; t_avenue/street@45 corner 13.90 r 2.49 t 6.00 back 23.56; street/street@90 corner 7.00 r 4.00 t 4.00 back 11.00; street/t_avenue@45 corner 12.66 r 2.49 t 6.00 back 22.31; t_avenue/street@45 corner 13.90 r 2.49 t 6.00 back 23.56; street/street@90 corner 7.00 r 4.00 t 4.00 back 11.00
JSHAPE a slip (3.25) onto a motorway (13.5) at 10, radius 0: through; t_motorway@0 mouth 95.28 join 100.28; t_ramp@10 mouth 96.18 join 101.18; t_motorway@180 mouth 0.00 join 5.00; t_motorway/t_ramp@10 corner 95.28 r 0.00 t 0.00 back 95.28
JSHAPE a side road onto a main road, radius 4: through; t_avenue@0 mouth 8.00 join 13.00; t_avenue@90 mouth 8.00 join 13.00; t_avenue@180 mouth 8.00 join 13.00; t_avenue/t_avenue@90 corner 4.00 r 4.00 t 4.00 back 8.00; t_avenue/t_avenue@90 corner 4.00 r 4.00 t 4.00 back 8.00
JSHAPE ok: 1. the sums: 186 numbers of 8 junctions against the design's table, worst 0.005 m off (a slip (3.25) onto a motorway (13.5) at 10, radius 0, t_ramp@10's mouth 96.18 (the table 96.18)); the outline's area at the mouths of the six meetings (arcs in pieces of 1 m at most), worst 0.44 m2 off: 196.0 (196.0), 434.2 (434.2), 371.1 (371.1), 206.2 (206.2), 358.4 (358.3), 1015.1 (1014.7)
JSHAPE ok: 2. the mouth by brute force (stubs): no join's line in another arm's lanes
JSHAPE ok: 3. the outline goes round once (stubs): every piece round once, its triangles' area its own
JSHAPE ok: 4. the arc is true (stubs): every tangent point r from its centre to 1 mm
JSHAPE ok: 5. a slot is on a pavement or a verge (stubs): every slot 0.3 m clear of lanes and ground, upright
JSHAPE the circle's junctions: (671, 1048576) through (circle 2; avenue 1); (673, 1048576) meeting (circle 2; avenue 2); (676, 1048576) through (circle 2; avenue 1); (678, 1048576) meeting (circle 2; avenue 2); (680, 1048576) through (circle 2; avenue 1); (683, 1048576) meeting (circle 2; avenue 2); (685, 1048576) through (circle 2; avenue 1); (688, 1048576) meeting (circle 2; avenue 2)
JSHAPE ok: 7. through or meeting: four streets, radius 0 a meeting, four streets with lights, radius 4 a meeting, a street ends on a street, radius 4 a meeting, two avenues (4.0, 8.0) at 90, radius 4 a meeting, two avenues at 60, radius 4 a meeting, six arms: four streets, an avenue through at 45, radius 4 a meeting, a slip (3.25) onto a motorway (13.5) at 10, radius 0 through, a side road onto a main road, radius 4 through; the circle's 8 junctions, 4 through where the circle outranks every road joining it, 0 decided otherwise
JSHAPE N11: 1 pairs of junctions whose grounds come within 4 m along their road (1 overlap outright): (368, 1048576)-(369, 1048576) at (419.7, -669.9) 111.6 m apart, grounds 151.4
JSHAPE R2 fault: (-80, 80) at (-8050.0, 7950.0): 5 arms (country 0 deg, country 90 deg, country 180 deg, country 270 deg, country 310 deg), sharpest corner 40 deg, crossings up to 10.5 m out; not a roundabout, with 5 arms
JSHAPE R2 fault: (-7, -9) at (-750.0, -950.0): 5 arms (street 0 deg, avenue 45 deg, street 90 deg, country 239 deg, street 270 deg), sharpest corner 31 deg, crossings up to 20.1 m out; not a roundabout, with 5 arms
JSHAPE R2 fault: (-7, 1) at (-750.0, 50.0): 3 arms (street 0 deg, street 270 deg, avenue 315 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with a corner of 45 deg
JSHAPE R2 fault: (-6, -8) at (-650.0, -850.0): 6 arms (street 0 deg, avenue 45 deg, street 90 deg, street 180 deg, avenue 225 deg, street 270 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (-6, 0) at (-650.0, -50.0): 6 arms (street 0 deg, street 90 deg, avenue 135 deg, street 180 deg, street 270 deg, avenue 315 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (-5, -7) at (-550.0, -750.0): 6 arms (street 0 deg, avenue 45 deg, street 90 deg, street 180 deg, avenue 225 deg, street 270 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (-5, -1) at (-550.0, -150.0): 6 arms (street 0 deg, street 90 deg, avenue 135 deg, street 180 deg, street 270 deg, avenue 315 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (-4, -6) at (-450.0, -650.0): 6 arms (street 0 deg, avenue 45 deg, street 90 deg, street 180 deg, avenue 225 deg, street 270 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (-4, -2) at (-450.0, -250.0): 6 arms (street 0 deg, street 90 deg, avenue 135 deg, street 180 deg, street 270 deg, avenue 315 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (-3, -5) at (-350.0, -550.0): 6 arms (street 0 deg, avenue 43 deg, street 90 deg, street 180 deg, avenue 225 deg, street 270 deg), sharpest corner 43 deg, crossings up to 18.4 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (-3, -3) at (-350.0, -350.0): 6 arms (street 0 deg, street 90 deg, avenue 135 deg, street 180 deg, street 270 deg, avenue 317 deg), sharpest corner 43 deg, crossings up to 18.4 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (-1, -5) at (-150.0, -550.0): 6 arms (street 0 deg, street 90 deg, avenue 130 deg, street 180 deg, street 270 deg, avenue 315 deg), sharpest corner 40 deg, crossings up to 20.3 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (-1, -3) at (-150.0, -350.0): 6 arms (street 0 deg, avenue 45 deg, street 90 deg, street 180 deg, avenue 230 deg, street 270 deg), sharpest corner 40 deg, crossings up to 20.3 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (0, -6) at (-50.0, -650.0): 6 arms (street 0 deg, street 90 deg, avenue 135 deg, street 180 deg, street 270 deg, avenue 315 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (0, -2) at (-50.0, -250.0): 6 arms (street 0 deg, avenue 45 deg, street 90 deg, street 180 deg, avenue 225 deg, street 270 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (1, -7) at (50.0, -750.0): 6 arms (street 0 deg, street 90 deg, avenue 135 deg, street 180 deg, street 270 deg, avenue 315 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (1, -1) at (50.0, -150.0): 6 arms (street 0 deg, avenue 45 deg, street 90 deg, street 180 deg, avenue 225 deg, street 270 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (2, -8) at (150.0, -850.0): 6 arms (street 0 deg, street 90 deg, avenue 135 deg, street 180 deg, street 270 deg, avenue 315 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (2, 0) at (150.0, -50.0): 6 arms (street 0 deg, avenue 45 deg, street 90 deg, street 180 deg, avenue 225 deg, street 270 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with 6 arms
JSHAPE R2 fault: (3, -9) at (250.0, -950.0): 4 arms (street 90 deg, avenue 135 deg, street 180 deg, street 270 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with a corner of 45 deg
JSHAPE R2 fault: (3, 1) at (250.0, 50.0): 3 arms (street 180 deg, avenue 225 deg, street 270 deg), sharpest corner 45 deg, crossings up to 17.6 m out; not a roundabout, with a corner of 45 deg
JSHAPE R2 fault: (11, -30) at (1050.0, -3050.0): 4 arms (street 0 deg, avenue 47 deg, street 90 deg, street 180 deg), sharpest corner 43 deg, crossings up to 14.6 m out; not a roundabout, with a corner of 43 deg
JSHAPE R2 fault: (11, -9) at (1050.0, -950.0): 5 arms (street 0 deg, street 90 deg, street 180 deg, street 270 deg, avenue 313 deg), sharpest corner 43 deg, crossings up to 14.6 m out; not a roundabout, with 5 arms
JSHAPE R2 fault: (41, -32) at (4050.0, -3250.0): 4 arms (country 0 deg, country 147 deg, country 180 deg, country 328 deg), sharpest corner 32 deg, crossings up to 13.2 m out; not a roundabout, with a corner of 32 deg
JSHAPE R2 fault: (47, 32) at (4650.0, 3150.0): 4 arms (country 0 deg, country 34 deg, country 180 deg, country 214 deg), sharpest corner 34 deg, crossings up to 12.4 m out; not a roundabout, with a corner of 34 deg
JSHAPE R2 fault: (64, 48) at (6350.0, 4750.0): 5 arms (country 0 deg, country 49 deg, country 90 deg, country 180 deg, country 270 deg), sharpest corner 41 deg, crossings up to 10.3 m out; not a roundabout, with 5 arms
JSHAPE R2 fault: (80, -48) at (7950.0, -4850.0): 5 arms (country 0 deg, country 90 deg, country 129 deg, country 233 deg, country 270 deg), sharpest corner 37 deg, crossings up to 11.4 m out; not a roundabout, with 5 arms
JSHAPE R2 fault: (753, 1048576) at (-3250.0, -5080.4): 4 arms (country 51 deg, country 90 deg, country 230 deg, country 270 deg), sharpest corner 39 deg, crossings up to 10.7 m out; not a roundabout, with a corner of 39 deg
JSHAPE R2 fault: (786, 1048576) at (-6330.1, -7390.8): 4 arms (country 37 deg, country 80 deg, country 217 deg, country 260 deg), sharpest corner 43 deg, crossings up to 9.6 m out; not a roundabout, with a corner of 43 deg
JSHAPE R2 fault: (818, 1048576) at (-9376.0, -9650.0): 4 arms (country 0 deg, country 37 deg, country 180 deg, country 217 deg), sharpest corner 37 deg, crossings up to 11.5 m out; not a roundabout, with a corner of 37 deg
JSHAPE R2: 1094 junctions judged (67 slip roads' gores left out), 0 reach more than 4.0 m past their lanes (the most 1.7), 30 past the roundabout rule (a corner under 50 deg or 5 arms) are not roundabouts
JSHAPE ok: 8. on the real map (base:region): 1161 junctions of three arms or more, 1161 records (104 through, 31 with lights), 0 faults (mouth 0, outline 0, arc 0, slot 0); N11: 1 pairs within 4 m
JSHAPE host digest 3355ea36927183b26f3bd89e362a6579; guest none (after 90.0 s)
JSHAPE FAIL: 6. the same on every machine: 1161 records hashed, host 3355ea369271, guest (no guest reported)
JSHAPE took 93.9 s
JSHAPE: FAIL (1 of 8 verdicts)
```

### `walknet_region` (`--host --walknet --map=base:region`, exit `0`, printed `WALKNET: FAIL`)
```text
WALKNET built in 7453 ms, again in 240 ms
WALKNET 1403 loops, 33214 points, 5277 crossings, 8 groups (7701 ms)
WALKNET group of 321 blocks, 12891 points, about (-246, -1516), square (-2, -15): base:bungalows, base:estate, base:houses, base:park
WALKNET group of 281 blocks, 11388 points, about (1182, -1575), square (12, -16): base:bungalows, base:estate, base:warehouses, base:houses
WALKNET group of 110 blocks, 4220 points, about (-1836, -528), square (-18, -5): base:terrace, base:houses, base:warehouses, base:shops
WALKNET group of 46 blocks, 1927 points, about (-221, 699), square (-2, 7): base:park, base:terrace, base:houses, base:shops
WALKNET group of 53 blocks, 1696 points, about (-6255, 8008), square (-63, 80): base:oxgate_strip_1w, base:oxgate_strip_1e, base:oxgate_strip_2w, base:oxgate_strip_2e
WALKNET group of 24 blocks, 768 points, about (-7950, 9350), square (-80, 94): base:oxgate_flats_kiln_1, base:oxgate_flats_kiln_0, base:oxgate_flats_viaduct_0, base:oxgate_flats_viaduct_1
WALKNET group of 12 blocks, 288 points, about (7150, 5450), square (72, 54): base:stone_row, base:stanehollow_pub, base:stanehollow_chapel, base:stanehollow_shops
WALKNET group of 2 blocks, 36 points, about (7542, -6050), square (75, -61): base:damhead_terrace, base:damhead_promenade SMALL (nearest other 6549.3 m, (7541, -5966) to (1841, -2741); motorway true, lanes true)
WALKNET biggest group 321 blocks; 1 small groups
WALKNET: FAIL
```

### Additional Headless Engine Check Outputs (Full-Budget Runs at `f1a07bd84` Post-Import)

#### `eastend` (`tools/east_end.tscn`, exit `0`, `350.3s`)
```text
BUSES route base:town_line (Town line): 6 stops, a loop of 20 streets, 2000 m
EASTEND ok E1 off at the exit, round the south roundabout, south: Waypoint reached, 2 m from the pin in 74 s, longest stop 0.1 s at (8632, -304) on east_west, ROUTE, health 300, by east_west, east_west_to_col_6_2_1, roundabout_east_end_south, col_6_2_south
EASTEND ok E2 from the north, round the north roundabout, on westbound: Waypoint reached, 4 m from the pin in 85 s, longest stop 0.1 s at (9548, -1110) on col_6_2, ROUTE, health 300, by col_6_2, roundabout_east_end_north, col_6_2_to_east_west_1, east_west
EASTEND ok E3 from the south, both roundabouts and the bridge, on westbound: Waypoint reached, 4 m from the pin in 132 s, longest stop 0.1 s at (9552, 410) on col_6_2_south, ROUTE, health 300, by col_6_2_south, roundabout_east_end_south, col_6_2_bridge, roundabout_east_end_north, col_6_2_to_east_west_1, east_west
EASTEND: PASS
```

#### `bankwalk` (`--host --bankwalk`, exit `0`, `68.1s`)
```text
BANKWALK PASS W1 the nodes item 325 drives are there (21 looked for, missing []), the vault's hinges carry shut and open_deg (true)
BANKWALK PASS W2 the plinth, the hall's glass, the counter and screen, the vault's walls are solid: 9 of 9; the podium's roof at 12.05 m
BANKWALK PASS W3 open: the revolving door, the west side door, the east side door, the staff door, the manager's door, the shutter, the vault's doorway (closed: []); the vault's door put shut closes its doorway (true)
BANKWALK PASS W4 the front steps climb from the street to the hall's floor (the front steps: from 0.00 to 4.00 m, the highest step 0.20 m, 0 places under 2 m of headroom)
BANKWALK PASS W4 the stairs climb from the dock to the hall's floor (the stairs down: from 0.00 to 4.00 m, the highest step 0.20 m, 0 places under 2 m of headroom)
BUSES route base:town_line (Town line): 6 stops, a loop of 24 streets, 2400 m
BANKWALK PASS W5 a person walks from the landing through the revolving door to the counter: at (-4.84, 4.90, 5.55)
BANKWALK PASS W5 a person walks from the stairs' foot across the dock, through the vault's door and gate, to the trolleys: at (8.29, -10.93)
BANKWALK: PASS
```

#### `kerbwalk` (`--host --kerbwalk --map=base:region`, exit `0`, `129.0s`)
```text
KERBWALK 24 junctions where a kerbed way runs through with a side road; walking at 6 of them
KERBWALK ok: junctions to walk across: 24
BUSES route base:town_line (Town line): 6 stops, a loop of 20 streets, 2000 m
KERBWALK ok: at the junction (-68, 68), along its pavement and across the side road (way 74): got there true (1.4 m off, in 6.9 s), held up 0.1 s at most (2 allowed), feet 0.22 m over the road at the end (the kerb 0.22); 0.0 m aside: through
KERBWALK ok: at the junction (-5, -1), along its pavement and across the side road (a street): got there true (1.5 m off, in 12.7 s), held up 0.1 s at most (2 allowed), feet 0.15 m over the road at the end (the kerb 0.15); 0.0 m aside: through
KERBWALK ok: at the junction (-3, -3), along its pavement and across the side road (a street): got there true (1.4 m off, in 12.9 s), held up 0.1 s at most (2 allowed), feet 0.15 m over the road at the end (the kerb 0.15); 0.0 m aside: through
WARNING: City: block 'base:mega_mart' has more than 40 paint slabs; the rest are skipped.
     at: push_warning (core/variant/variant_utility.cpp:1033)
     GDScript backtrace (most recent call first):
         [0] _ground_look (res://core/square.gd:1734)
         [1] _build_terrain (res://core/square.gd:1602)
KERBWALK ok: at the junction (0, -2), along its pavement and across the side road (a street): got there true (1.4 m off, in 12.7 s), held up 0.1 s at most (2 allowed), feet 0.15 m over the road at the end (the kerb 0.15); 0.0 m aside: through
KERBWALK ok: at the junction (2, 0), along its pavement and across the side road (a street): got there true (1.4 m off, in 12.7 s), held up 0.1 s at most (2 allowed), feet 0.15 m over the road at the end (the kerb 0.15); 0.0 m aside: through
KERBWALK ok: at the junction (72, 56), along its pavement and across the side road (a street): got there true (1.4 m off, in 6.9 s), held up 0.1 s at most (2 allowed), feet 0.07 m over the road at the end (the kerb 0.07); 0.0 m aside: through
KERBWALK things on a pavement's middle line (a person steps round them): 0
KERBWALK: PASS (7 verdicts)
```

#### `roadwalk` (`--host --roadwalk --map=base:region`, exit `0`, `160.7s`)
```text
ROADWALK rules: pedestrians 60, traffic 16; lane guard true
ROADWALK place town at (-202, -558): 1267.0 walker-seconds, 6.1 in a lane; 18 walkers now, 25 cars
ROADWALK place country base:stone_row at [71.0, 53.0] at (7100, 5300): 2072.1 walker-seconds, 9.0 in a lane; 30 walkers now, 6 cars
ROADWALK place country base:quarry_crusher at [74.0, 53.0] at (7400, 5300): 0.0 walker-seconds, 0.0 in a lane; 0 walkers now, 0 cars
ROADWALK place country base:stone_farm at [70.0, 55.0] at (7000, 5500): 2066.9 walker-seconds, 14.3 in a lane; 30 walkers now, 6 cars
ROADWALK place country base:stanehollow_shops at [72.0, 55.0] at (7200, 5500): 2088.8 walker-seconds, 14.7 in a lane; 30 walkers now, 6 cars
ROADWALK lanes: ok: 7494.9 walker-seconds, 44.1 of them in a driving lane (0.6%, at most 1%); why: { "off its loop": 39.5, "crossing": 4.6 }
ROADWALK cars: ok: 131 meetings of a car and a walker on its line; 32 honked, 122 slowed, 0 did neither (and 23 where it turned off or they were clear before it came by)
ROADWALK hits: ok: 0 walkers knocked down by a car that met them (at most 1)
ROADWALK ambient: honks 30, for walkers 25, slowed for walkers 222; loops left out for the lanes 4
ROADWALK: PASS
```

### Import Note Resolved
Initial headless runs at `7f0d9e065` logged `ERROR: Cannot open file 'res://.godot/imported/walabys_forecourt.glb-93df7a1c1f7af47fb78b5871270c83a1.scn'` (`mods/base/blocks/walabys_forecourt.tscn:21`) prior to asset import. After pulling `f1a07bd84` and running `godot --headless --path . --import --quit` (exit 0, 21 s), all `eastend`, `bankwalk`, `kerbwalk`, and `roadwalk` runs completed with zero `walabys_forecourt.glb` import errors.

## What We Did Not Check
- `tools/bridges.gd` standalone run: all 27 elevated deck ways and 24 grade-separated road crossings were measured deterministically against terrain (`5.88–5.91 m` clearance, all PASS vs INDOT `5.03 m`), and `eastend` + `cutmouth` verified bridge driveability live in physics.
- `tools/home_walk.py` standalone run: `check_homes.py` already fails `H6/H7` because player spawn moved to Damhead (`(-499.4, 41.0)` from `cottage_spawn`).
- Full `--pictures` mode of `check_section.py` and windowed `tools/shots.gd`: blocked on this machine while continuous external `sweep.py loop` / `mini_sweep.sh` headless Godot processes run (`pgrep -fl godot`, Rule 2 & Rule 7).
