# `mill_schoolroom` — Tolvermill Village Schoolroom (1852 / 2008)

## Already there
Checked `mods/base/models/` (`mill_*`, 24 models), `mods/base/lore/city.md` ("Tolvermill", lines 583–616), and `staging/gemini/models.md`:
- **Existing `mill_*` models:** `mill_barber`, `mill_boarded_house`, `mill_cafe`, `mill_church`, `mill_clinic`, `mill_dam`, `mill_firehouse`, `mill_frame_house`, `mill_garage`, `mill_gate`, `mill_glebe_duplex`, `mill_hardware`, `mill_headgate`, `mill_laundromat`, `mill_pharmacy`, `mill_post_office` (HOLD), `mill_pub`, `mill_shaft`, `mill_stone_bed`, `mill_stones`, `mill_store`, `mill_union_hall`, `mill_wheel`, `mill_works_shelter`.
- **Lore (`mods/base/lore/city.md`):** *"Civic: Tolvermill Church (1834); the Schoolroom (1852): One room behind the church. Twelve children. Shut in 1983; open again since 2008, with forty."*
- **Gap:** No schoolroom exists for Tolvermill.

## Why it exists
The village's historic 1852 one-room clapboard schoolhouse standing behind Tolvermill Church, reopened in 2008 for the children of Tolvermill and Wendwater families with a modest timber-and-glass east classroom wing so forty pupils fit without tearing down the old room.

## Size & Footprint
- **Overall lot footprint:** `13.8 × 11.4 m` (`x ∈ [-6.9, +6.9]`, `z ∈ [-5.1, +6.3]`), height `8.1 m` to the bell cupola finial (`+Z` front to the church lane, origin on ground at middle `y = 0.00 m`).
- **1852 Historic Schoolroom (west block):** `7.2 × 9.0 m` (`x ∈ [-6.8, +0.4]`, `z ∈ [-4.8, +4.2]`), eave `3.80 m`, gable ridge `6.10 m`, projecting front cloakroom porch (`3.6 × 1.6 m`, `z = +4.2..+5.8 m`), open louvered ridge bellcote (`y = 5.9..8.1 m`) with bronze school bell, and NW brick stove chimney.
- **2008 Classroom Wing (east block):** `6.2 × 7.2 m` (`x ∈ [+0.4, +6.6]`, `z ∈ [-4.6, +2.6]`), set back `1.6 m` from the historic front facade, low standing-seam shed roof (`y = 4.25 m` west down to `3.30 m` east), wide daylight windows.

## Doors, Access & Interior
- **Completely step-free** (`FLOOR_Y = 0.04 m` continuous across both rooms and aprons; no stairs).
- **Front door (`+Z`):** Open `1.35 × 2.25 m` doorway into the 1852 cloakroom porch (`x = -3.20, z = +5.80`) leading straight through an open `1.50 × 2.30 m` inner portal into the historic schoolroom.
- **Interior passage:** Open `2.40 × 2.50 m` arched-lintel opening in the shared `x = +0.40 m` wall (`z = -1.60..+0.80`) joining the 1852 room and 2008 wing.
- **Rear yard door (`-Z`):** Open `1.20 × 2.20 m` step-free playground door in the 2008 wing's north wall (`x = +3.50, z = -4.60`) beneath a dark-steel rain hood.
- **Walkable interior:** 1852 room has north chalkboard & teacher's oak desk, 6 paired pupil desks with benches, coat-hook bench, and tall pale-lit windows; 2008 wing has 2 group work tables with stools, stocked birch bookcases, blank wall pinboard, and rear cubbies.
- **Exterior fixtures:** Grounded timber school notice kiosk beside the setback front walk, 4-loop children's bike rack on concrete strip, and grounded oak waiting bench with iron backrest stanchions.

## Parts & Blank Signs
- **Parts (2):** `mill_schoolroom` (visual mesh) + `solid-colonly` (walls, roofs, chimney, exterior bench/notice posts/bike rack, interior desks/tables/bookcases; doorways and aisles open).
- **Blank `sign_panel` faces (no text):**
  1. Porch gable carved name/date tablet (`1.60 × 0.42 m`, `+Z`, centered on the 1852 porch gable).
  2. Freestanding covered front-east school notice board (`1.16 × 0.68 m`, `+Z`, at `x = +2.60, z = +4.65`).
  3. 2008 wing east-front glass-framed school sign plaque (`1.20 × 0.34 m`, `+Z`).
- **Triangle budget:** `<= 6,500` total (`<= 5,000` visual).
