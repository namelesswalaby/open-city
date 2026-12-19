# Tolvermill Village Creamery (`mill_creamery`)

## Already there
- **Existing models (`mods/base/models/mill_*` — 29 total)**: `mill_bandstand`, `mill_barber`, `mill_boarded_house`, `mill_cafe`, `mill_church`, `mill_cider_house`, `mill_clinic`, `mill_dam`, `mill_firehouse`, `mill_frame_house`, `mill_garage`, `mill_gate`, `mill_glebe_duplex`, `mill_grain_barn`, `mill_hardware`, `mill_headgate`, `mill_laundromat`, `mill_miller_house`, `mill_pharmacy`, `mill_post_office` (HOLD), `mill_pub`, `mill_schoolroom`, `mill_shaft`, `mill_stone_bed`, `mill_stones`, `mill_store`, `mill_union_hall`, `mill_wheel`, `mill_works_shelter`.
- **Lore (`mods/base/lore/city.md:585-595`)**: Tolvermill is a historic creek-valley agricultural village built by the farms around the Wend mill. No dairy creamery or village ice-house exists yet.

## Why it exists
An 1898 rural cooperative village creamery and attached ice-house standing along Tolvermill's lane — where dairy farms drop off 10-gallon steel milk cans at the covered receiving dock and butter and farmhouse cheese are churned in the white-clapboard butter hall.

## Size and layout
- **Overall bounds**: ~`14.6 × 10.6 × 8.6 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` milk-can receiving dock & creamery front, `-Z` boiler & rear lane side.
- **Main Creamery Butter Hall (`x = -6.2..+2.6`, `z = -3.4..+2.4`, `8.8 × 5.8 m`)**:
  - Coursed warm sandstone lower base (`y = 0.04..1.15 m`) topped by crisp white-painted horizontal clapboard walls (`y = 1.15..3.65 m`) with forest-green corner trim and tall multi-pane dairy windows, pitched dark-slate gable roof (ridge along X at `y = 5.95 m`) topped by a shiny galvanized turbine roof ventilator, and a tapered red-brick steam-boiler chimney rising on the rear-west corner to `y = 8.60 m`.
  - **Covered Front Milk-Can Receiving Dock (`x = -6.2..+0.0`, `z = +2.4..+4.8`)**: raised heavy-timber truck/wagon receiving platform (`y = 0.72 m`) with gentle west ramp, covered by a Welsh-slate lean-to canopy on forest-green timber posts carrying a blank fascia `sign_panel`, stocked with gleaming galvanized 10-gallon steel milk cans and wooden butter crates!
  - **Walkable Creamery Interior (`FLOOR_Y = 0.04 m`)**: step-free open `1.40 × 2.30 m` forest-green retail & staff doorway on `+Z` (`x = +0.6..+2.0`) right beside the receiving dock (plus open rear boiler-side door on `-Z`), flagged pale-tile floor, massive horizontal oak **barrel butter churn** mounted on cast-iron A-frame stands, two stainless steel cream-separating vats, and a marble-topped butter-packing counter!
- **Attached East Cedar Ice-House Wing (`x = +2.6..+6.8`, `z = -2.8..+2.2`, `4.2 × 5.0 m`)**:
  - Windowless insulated vertical-board cedar cold-storage wing with steep pitched slate roof (ridge along X at `y = 4.95 m`), heavy iron-hinged thick cold-storage door on `+Z` (`x = +4.1..+5.5`), and a small upper gable ice-hoist beam & iron pulley for lifting winter pond ice blocks!

## Signs (blank)
- `sign_panel` 1: `3.60 × 0.44 m` forest-green-framed fascia signboard centered on the `+Z` milk-can receiving canopy eave (`y = 3.22 m`).
- `sign_panel` 2: `1.30 × 0.40 m` framed blank dairy-hours board mounted beside the `+Z` creamery retail doorway (`x = +1.30, y = 2.75 m`).

## Parts and checks
- **2 parts**: `mill_creamery` (visual mesh) + `solid-colonly` (sandstone/clapboard walls with open front & rear doorways, raised receiving dock & ramp, interior butter churn & counter, east ice-house wing, and roofs).
- **Views to check**: front (`+Z`) white clapboard over sandstone base, covered timber milk-can dock with gleaming steel milk cans & blank fascia signboard, open retail doorway revealing oak barrel churn inside, east cedar ice-house with hoist beam, and rear-west brick boiler chimney; back (`-Z`) dairy windows, rear door, brick boiler chimney taper, and grounded structure.
