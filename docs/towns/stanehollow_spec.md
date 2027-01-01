# Stanehollow & The Old Pit (`stanehollow` + `old_pit` + `country_south_east`) — Wave 2 Master Spec (v3 — APPROVED)

**Status:** **APPROVED by walaby (2026-12-26)** — Codex `WAVE2_INDEPENDENT_REVIEW_20261226.md` geometry & ownership fixes verified on topographic map; cleared to launch Wave 2 build branches.
**Locked Owner Calls:** Pub name = **The Plug & Feather** (`1A`, 2026-12-26); two-station layout **SCRAPPED** (sole passenger stop = Stanehollow Station; Old Hole Halt → freight-only siding); Midwest limestone-quarry identity; strict American English & units.
**Scope:** Stanehollow planning extent (`[55, 38, 83, 64]` in `tools/map_sections.json`, `2.9 × 2.7 km`), split cleanly by actual check-section ownership: `stanehollow` (`[68..79, 49..57]`), `old_pit` (`[58..62, 44..48]`), and surrounding `country_south_east`.

---

## 1. Existing Live Content & Hard Canon

### 1.1 Existing 24 Placed Blocks (Preserve Coordinates & Checks — Upgrade in Place)
- **Historic Cross (`[70..73, 53..56]`, letter `q`):** `[71,54]` `base:stanehollow_pub` (**The Plug & Feather**), `[72,54]` `base:stanehollow_chapel`, `[71,55]` `base:stanehollow_works`, `[72,55]` `base:stanehollow_shops`, 7× `base:stone_row`, 1× `base:stone_farm`, 4× `base:walled_field`.
- **The Old Hole (`OLD_HOLE`, `x: 7455..7845, z: 5265..5760`):** `[74,53]` `quarry_crusher`, `[74,54]` `quarry_gate`, `[74,55]` `quarry_yard`, `[75,53]` `quarry_bench`, `[77,53]` `quarry_crane`, `[76,55]` `quarry_slip`, `[78,56]` `quarry_leap`.
- **The Old Pit (`OLD_PIT`, `(6000, 4565)`):** `[60,46]` `base:old_pit_track` (`carry_ways: true`), `old_pit_track` oval (`190 × 130 m`), `old_pit_lane` off `row_3_1` `(6050, 4750)`.
- **Nearby SE anchors (do NOT disturb):** `quarry_road` end `(6350, 4300)` on `col_4_3`; `base:omni_mart_quarry_road` `[22,16]`; **Walaby's Road Stop** `[6..10, 52..56]` (single Walaby's on the entire map).

### 1.2 Hard Canon & 2030 Guardrails
1. **Single passenger rail stop:** Keep **Stanehollow Station** (`(7167.6, 5008.7)`) as sole passenger stop; convert `stanehollow_quarry` ("Old Hole Halt", `(7614.9, 5293.9)`) into a **freight-only stone-loading siding**. Bundle generator + lore + ride/station check updates (`tools/make_region.py`, `tools/quarry_ride.gd`, `tools/quarry_station.gd`, `tools/try_list.gd`) together in one slice.
2. **Pub name unified:** **The Plug & Feather** — fix residual `"Feathers and Wedge"` in `mods/base/lore/streets.json:500`.
3. **Strict American English & Units:** Scrub Britishisms (`tyres`, `kerbs`, `lorries`, `metres`, `tea hut`) → `tires`, `curbs`, `trucks`, `feet/miles`, `concession stand / pit shack`.
4. **Standard 2030 Rules:** Zero cows/dairies; zero active prisons; `"the police"` only; zero real-world brands; `1-mat` painted-sheet + `_far.glb` gate; Gully's / "No Dead Interiors" benchmark.

---

## 2. Geometry Conflicts Resolved in v3 (Per Codex Review)

| # | v2 Conflict Flagged by Codex | v3 Resolution |
|---|---|---|
| 1 | **11 B1 road/track-overlap cells:** `quarry_town_link` diagonal (`[64,48]`, `[65,49]`, `[66,50]`, `[67,51]`, `[67,52]`, `[68,52]`, `[68,53]`, `[69,54]`), Quarry Rd (`[63,42]`, `[63,43]`), Old Pit track (`[61,46]`). | Diagonal cells kept as road/greenway corridor (no ordinary B1 blocks); Highway Approach Strip shifted to clear adjacent cells (`[65..66,48]`, `[66..67,49]`, `[67..68,50]`, `[68,51]`, `[64,49]`, `[65,50]`); Quarry Rd carving yard shifted to `[62,42..43]`, `[64,42]`; Old Pit paddock shifted off `[61,46]` to `[62,46]`, `[61..62,47]`. |
| 2 | **Merrock Estate & shops on open rail centerline** (`[72,51]`, `[73,51]`, `[73,52]`, `[74,52]`). | Keep `[71..72, 50]` reserved for station access and `[72..74, 51]` + `[73..74, 52]` as clean rail embankment/buffer; move **Merrock House** walled estate cleanly **north of the track** to **`[73..74, 49..50]`** overlooking the NW quarry rim. |
| 3 | **Mill lot `[75,57]` hits Old Hole 12.3 m cliff drop** (`61.6 m → 46.0 m`); `[66,57]` & `[67,57]` unassigned. | Drop `[75,57]` (fenced quarry safety rim / spoil buffer) and keep mill lots on flat `[75,58..59]` (`<= 1.9 m`); assign `[66,57]` & `[67,57]` explicitly as south-west worker bungalow lots. |
| 4 | **Two acute `<50°` west tie-ins** (`40.6°` at `(6750, 5216.7)`, `49.4°` at `(6950, 5450)`) + incomplete haul loop (`z = 5850` only). | Convert both west tie-ins to `quarry_town_link` into **compact roundabouts** (or `>= 60°` bent approaches) so `R2` passes; define closed **South Mill Haul Loop**: `(7150, 5850) → (7450, 5850) → (7450, 6050) → (7150, 6050)` meeting South Mill Rd at `90°`. |
| 5 | **Section ownership mixed across build layers** + Old Hole Halt still emitted as passenger stop. | Split into 3 section-aligned branches (`stanehollow` core, `quarry-rail` + south mills, `old_pit` + west/strip); bundle `make_region.py` + `quarry_ride.gd` + `quarry_station.gd` + `try_list.gd` + `streets.json:500` in Layer 2. |

---

## 3. Fleshed-Out v3 Districts (Conflict-Free Grid)

1. **Historic Cross (`stanehollow`, existing 16 sq `[70..73, 53..56]` → Upgrade):**
   - Upgrade **The Plug & Feather** (`[71,54]`), **Stanehollow Chapel & Merrock Graves** (`[72,54]`), **Stanehollow Stone Co. & Quarrymen's Institute** (`[71,55]`), **Co-op & Post Office** (`[72,55]`), `stone_row`, and `stone_farm` to `1-mat` painted + `_far.glb` + Gully's interiors + 23:00 night lighting.
2. **Station Street & Merrock Estate (`stanehollow`, `+9 sq`):**
   - Sole passenger station forecourt & platform (`[71..72, 50]` — preserved clear for access), **Stanehollow School (1877)** (`[71,52]`), Station St. shops (`[71,51]`, `[72,52]`), and **Merrock House** walled limestone estate (`[73..74, 49..50]`, north of rail). Rail corridor cells `[72..74, 51]` & `[73..74, 52]` stay clear of ordinary blocks.
3. **West Side Worker Neighborhoods & Quarrymen's Park (`country_south_east` + west `stanehollow`, `+21 sq`):**
   - Worker bungalows & neighborhood firehouse: `[66, 52..57]`, `[67, 53..57]`, `[68, 54]`, `[68, 57]`, `[69, 57]`, `[70, 57]` (diagonal cells `[67,52]`, `[68,52..53]`, `[69,54]` kept clear as road/greenway buffer).
   - **Quarrymen's Park & Ballfields** (`[68..69, 55..56]`): baseball diamond, limestone pavilion, playground.
   - Streets: west extension of `quarry_town_street_ew` (`x = 6550..6950, z = 5450`) and west N–S spine (`x = 6750, z = 5217..5750`), both meeting `quarry_town_link` via compact roundabouts (`>= 50°` `R2`-clean).
4. **South Limestone Cutting Mills & Borg Truck Depot (`country_south_east`, `+15 sq`):**
   - Saw-tooth limestone cutting & fabrication mills, stacked slab yards, and **Borg Stone-Haul Truck Depot**: `[71..74, 57]`, `[71..75, 58]`, `[72..75, 59]`, `[73..74, 60]` (`[75,57]` dropped to preserve Old Hole cliff rim).
   - Streets: **South Mill Rd** (`x = 7150, z = 5650..6350` to `row_4_2`) + closed **South Mill Haul Loop** (`(7150,5850) → (7450,5850) → (7450,6050) → (7150,6050)`).
5. **Highway Approach Strip (`country_south_east`, `+9 sq`, shifted off diagonal):**
   - Clear cells flanking `col_4_3 × row_3_1` and `quarry_town_link`: `[65..66, 48]`, `[66..67, 49]`, `[67..68, 50]`, `[68, 51]` (NE side) + `[64, 49]`, `[65, 50]` (SW side) — **Omni Mart (Stanehollow)**, **Quarry Diner & Motel**, **Tire/Auto Repair Shop**, masonry/lumber supply yard.
6. **The Old Hole Quarry + East Rim Overlook (`stanehollow`, existing 7 sq + `+3 sq`):**
   - Preserve `OLD_HOLE` earthwork (`58.0 / 46.0 / 38.5 / 33.0 / 26.0 m`, The Sump `37.0 m`, The Leap, 4 haul ramps); paint & floodlight all 7 `quarry_*` blocks.
   - Add **East Rim Overlook & Memorial Park** (`[79, 54..56]` off `col_5_2`).
7. **The Old Pit Raceway Complex (`old_pit`, `+10 sq` around `[60, 46]`):**
   - Upgrade `[60, 46]` (`make_old_pit.py`): enterable timing/weighbridge hut, start gantry, tire walls, night lights.
   - North rim spectator benches (`[59..61, 44]`), trailer paddock & concession shack (`[62, 46]`, `[61..62, 47]` — `[61,46]` kept clear of oval/pit face), adjacent dirt mud-bog / stunt lot (`[58, 45..46]`, `[59..60, 47]`).
8. **Rural Limestone Fringe (`country_south_east`):**
   - Quarry Road monument carving yard & haul stop shifted clear of Quarry Rd & elevated rail (`[62, 42..43]`, `[64, 42]`) + dry-stone-walled Midwest grain/orchard farmsteads (zero cows).

---

## 4. Section-Aligned Wave 2 Build Split

1. **`port/stanehollow-town-core` (`stanehollow` section):** Historic Cross upgrades, Station St., Merrock Estate (`[73..74, 49..50]`), East Rim Overlook (`[79, 54..56]`), `"The Plug & Feather"` lore fix (`streets.json:500`).
2. **`port/stanehollow-quarry-rail` (`stanehollow` + south `country_south_east`):** Freight-only Old Hole Halt conversion (`make_region.py` + `quarry_ride.gd` + `quarry_station.gd` + `try_list.gd`), 7 `quarry_*` painted/lit blocks, South Cutting Mills & Borg Truck Depot + South Mill Rd + closed haul loop.
3. **`port/stanehollow-west-and-oldpit` (`old_pit` + west/strip `country_south_east`):** West Side Worker Neighborhoods & Quarrymen's Park, eased west tie-in roundabouts, Old Pit Raceway Complex, Highway Approach Strip, Quarry Rd carving yard.

**Verification gates:** `check_section.py stanehollow`, `check_section.py old_pit`, `check_section.py country_south_east`, `check_earth.py`, `check_ways.py`, `check_lines.py`, `--waytraffic --town=stanehollow`, `--stanehollowpub`, `--oldpit --map=base:region`, `check_models_built.py`, `check_makers_clean.py`.
