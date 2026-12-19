# Design Sheet — `stanehollow_institute` (Stanehollow 1873 Quarrymen's Institute & Reading Room)

## Why it exists
The canonical Stanehollow lore (`mods/base/lore/city.md:656–662`) names **the Quarrymen's Institute (1873)** built by Ancel Merrock's Stanehollow Stone Company along Station Street alongside the stone rows, company office, and school. It served as the village's stone-built reading room, evening lecture hall, and recreation institute for the quarrymen.

## Already there (Stanehollow)
- **Existing models (`art/` & `mods/base/models/`):** `stanehollow_bakehouse`, `stanehollow_borg_forge`, `stanehollow_chapel`, `stanehollow_depot`, `stanehollow_feed_mill`, `stanehollow_firehouse`, `stanehollow_garage`, `stanehollow_lime_kiln`, `stanehollow_merrock_house`, `stanehollow_post_office`, `stanehollow_pub`, `stanehollow_quarry_station`, `stanehollow_schoolhouse`, `stanehollow_station`, `stanehollow_stone_sawmill`, `stanehollow_store`, `stanehollow_tea_hut`, `stanehollow_village_hall`, `stanehollow_weighbridge`, `stanehollow_works_shops`, plus `stone_*`.
- **Lore (`mods/base/lore/city.md:656–663`):** Station Street (1856–1880), built in coursed quarry limestone with dressed stone trim and Welsh-slate roofs.
- **Gap filled:** The canonical 1873 Quarrymen's Institute has no model yet.

## Footprint & massing
- **Overall bounds:** `~16.4 × 12.6 × 12.4 m` (`+Z` Station Street front, `-Z` rear lane, origin `(0, 0, 0)` on ground at center).
- **Main two-storey stone institute (`-7.40..+7.40 m` X, `-4.80..+4.80 m` Z):** `14.8 × 9.6 m` coursed grey quarry-limestone civic building (`7.20 m` eaves, `9.95 m` ridge) with alternating pale-limestone corner quoins, dressed stringcourse belt, tall multi-pane Victorian windows on both storeys, split Welsh-slate gable roof, twin dressed stone gable chimneys (`10.9 m`), and a centered timber-and-slate octagonal ridge clock cupola (`12.4 m`).
- **Front Station Street pedimented stone porch (`-2.40..+2.40 m` X, `+4.80..+6.45 m` Z):** Projecting dressed-limestone classical porch with corner pilasters, triangular stone pediment, twin wrought-iron entry lanterns, and carved blank stone frieze plaque.

## Doors, stairs & interior
- **Front Station Street double doorway (`+Z`):** `2.00 m` wide × `2.50 m` clear high, step-free (`y = 0.04 m` floor) through the stone porch.
- **Rear lane exit (`-Z`):** `1.40 m` wide × `2.25 m` clear high, open straight through for walk-through circulation.
- **Walkable ground-floor Reading Room:** Oak-plank floor furnished with two long oak reading tables with classic green-shaded banker's lamps, tall oak bookshelves lined with books along both end walls, a green-baize billiard table in the rear-east bay, west stone fireplace hearth, and warm hanging brass lamps.

## Parts, colliders & signs
- **Parts (2):** `stanehollow_institute` (visual) + `solid-colonly` (walls, porch piers, chimneys, bookshelves, reading tables, billiard table, roof, cupola).
- **Signs (blank `sign_panel`, zero text/brands):**
  1. Carved dressed-limestone porch frieze tablet (`3.50 × 0.44 m`) proudly centered beneath the front triangular pediment.
  2. Wall-mounted bottle-green framed lecture & institute notice case (`1.34 × 0.90 m`) on the front stone wall east of the porch.
- **Target budget:** `<= 5,500` triangles; minimum thickness `>= 0.03 m`.
