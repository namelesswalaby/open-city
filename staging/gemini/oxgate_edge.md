# Oxgate's Ragged Edge: Thinning Out on All Four Sides

Design plan for item 553 (point 1, accompanying [oxgate_edge.svg](oxgate_edge.svg)). Instead of a ruler's rectangle ending at fields against the kerb, Oxgate's Crossroads rectangle (`cols -65..-60, rows 76..84`; Old Oxgate stands ~1 km NW at `cols -70..-67, rows 66..69`) thins unevenly into the prairie — **no side like another, no two neighbours the same depth** (`0`, `1`, or `2` squares out), with gravel yards, angled buildings, woodlots, and half-built lots breaking every straight line.

## 1. North Edge (Row 75, facing the Second Railroad & Old Oxgate) — Rail & Utility Fringe
- **`(-66, 75)`** *(depth 0)*: Drainage ditch and cottonwood tree line along the second railroad (`RAIL2`); unbuilt buffer.
- **`(-65, 75)`** *(depth 1)*: **`oxgate_implement_dealer`** turned **`-12°`** on a wide crushed-gravel apron off the highway. First landmark for farmers driving south from Old Oxgate (`-70..-67, 66..69`).
- **`(-64, 75)`** *(depth 1)*: **`oxgate_self_storage`** (three `60 × 9 m` rows inside chain-link fence) angled **`-5°`** parallel to `RAIL2`. Cheapest trackside land in town earning rent.
- **`(-63, 75)`** *(depth 1)*: Holdout `kit_farmhouse` (`0°`) + `kit_shed` (`+4°`) in an orchard corner whose owner never sold to the medical office park.
- **`(-62, 75)` & `(-61, 75)`** *(depth 0)*: Open pasture and fencerow trees behind Medical Offices 2–3, pulling the town edge abruptly back in.
- **`(-60, 76)` & `(-60, 75)`** *(natural corner)*: Preserved oak-and-maple woodlot crowding right into the NE corner of the Hospital/Clinic block.

## 2. East Edge (Col −59 & fingers into −58) — Active Suburban Frontier & Main St Ribbon
- **`(-59, 76)` & `(-59, 77)`** *(depth 0)*: Deep oak woodlot continuing behind the Outpatient Clinic and Nursing Home, erasing Seventeenth Street's hard eastern line.
- **`(-59, 78)`** *(depth 1)*: Half-built suburban cul-de-sac — two finished `kit_ranch` houses turned **`+15°`** and **`-8°`** beside **`kit_house_frame`** (`+6°`, stud walls, lumber stack, portable toilet) marking where the edge of town is actively moving.
- **`(-59, 79)` & `(-58, 79)`** *(depth 2 — Main St ribbon)*: Outbound rural strip toward the capital. `(-59, 79)` holds a gravel-lot `kit_roadside_diner` (`+6°`) and `kit_bungalow` (`-5°`); `(-58, 79)` steps a full square deeper for **`oxgate_drive_in`** (screen tower angled **`+32°` NE** away from Main Street headlights, fan-shaped gravel ramps).
- **`(-59, 80)`** *(depth 0)*: Deliberate unbuilt hayfield gap south of Main Street.
- **`(-59, 81)` & `(-59, 82)`** *(depth 1)*: **Sycamore Trailer Court** — 11 **`kit_mobile_home`** units (`4.3 × 20 m`, mixed vertex colours) along a curved gravel loop at varied angles (**`-14°` to `+18°`**, none square to its neighbour), screened from the mall's east lot by cottonwoods.
- **`(-59, 83)` & `(-59, 84)`** *(depth 0)*: Open cornfield so the mall's water tower `(-5985, 8415)` stands clean against open sky.

## 3. South Edge (Row 85 & finger into 86) — Highway Commercial Tail & Open Prairie
- **`(-65, 85)` & `(-65, 86)`** *(depth 2 — Highway tail)*: `(-65, 85)` holds a gravel truck pull-off with `kit_used_car_office` (`-10°`) and `kit_garage_clear` (`+4°`); `(-65, 86)` tapers down to a single `kit_ranch` (`+8°`) behind a pine windbreak.
- **`(-64, 85)`** *(depth 1)*: Rough gravel pad with **`kit_house_frame`** / unfinished commercial build (`+12°`) and weeds along the fence.
- **`(-63, 85)` & `(-62, 85)`** *(depth 0)*: Mowed meadow and wire fencerow directly south of Maple Street, leaving the mall's far carnival lot open to the prairie.
- **`(-61, 85)`** *(depth 1)*: Pre-mall `kit_farmhouse` (`+4°`) sheltered by an L-shaped pine windbreak — a 1920s farmstead now staring across the fence at the mall's south lot.
- **`(-60, 85)`** *(depth 0)*: Brushy drainage ditch below the water tower.

## 4. West Edge (Col −66 & finger into −67) — Residential Fringe Toward Flats & Old Town
- **`(-66, 76)` & `(-66, 77)`** *(depth 1)*: Three staggered **`kit_mobile_home`** lots (`+8°`, `-6°`, `+14°`) on loose gravel lanes backed by scrub trees toward Old Oxgate.
- **`(-66, 78)`** *(depth 0)*: Informal neighbourhood grass kick-field cut by a worn diagonal dirt path from Twelfth Street to the strip.
- **`(-66, 79)` & `(-67, 79)`** *(depth 2 — Main St step-out)*: Three `kit_bungalow` / `kit_cape_cod` houses fronting Main (`-4°` to `+3°`) with deep lawns in `(-66, 79)`, stepping west into `(-67, 79)` with an active **`kit_house_frame`** (`-5°`) infill build.
- **`(-66, 80)` & `(-66, 81)`** *(depth 1)*: Uneven kit houses (`kit_ranch`, `kit_bungalow`, `kit_cottage`) on staggered `10–22 m` setbacks (`±6°`), backyard sheds, and a thick west hedgerow.
- **`(-66, 82)`** *(depth 0)*: Brushy wooded drainage pocket breaking the west residential row.
- **`(-66, 83)` & `(-66, 84)`** *(depth 1 → 0)*: Corner `kit_farmhouse` on a wide lawn (`-66, 83`, `-3°`) tapering into open soybeans (`-66, 84`) toward the River Flats.

Next: `art/kit_mobile_home.py`.
