# Design Sheet — `stanehollow_weighbridge` (Stanehollow 1879 Quarry Weighbridge & Scale House)

## Why it exists
Stanehollow is a working limestone quarry village run by the Stanehollow Stone Company (`mods/base/lore/city.md:645–664`). Every outbound stone wagon and Borg quarry lorry passes over a permanent quarry-gate weighbridge to log stone tonnage before climbing to the station siding or heading down Quarry Road.

## Already there (Stanehollow)
- **Existing models (`art/` & `mods/base/models/`):** `stanehollow_bakehouse`, `stanehollow_borg_forge`, `stanehollow_depot`, `stanehollow_feed_mill`, `stanehollow_firehouse`, `stanehollow_garage`, `stanehollow_lime_kiln`, `stanehollow_merrock_house`, `stanehollow_post_office`, `stanehollow_pub`, `stanehollow_quarry_station`, `stanehollow_schoolhouse`, `stanehollow_station`, `stanehollow_stone_sawmill`, `stanehollow_store`, `stanehollow_tea_hut`, `stanehollow_village_hall`, `stanehollow_works_shops`, plus `stone_*` (`stone_barn`, `stone_chapel`, `stone_coop`, `stone_cottage`, `stone_cottage_open`, `stone_farmhouse`, `stone_hall`, `stone_manse`, `stone_office`, `stone_post_office`, `stone_privy`, `stone_pub`, `stone_wagon`).
- **Lore (`mods/base/lore/city.md:645–672`):** Coursed grey quarry-limestone buildings with Welsh-slate roofs along Quarry Road, Station Street, and the working quarry pit.
- **Gap filled:** No drive-through quarry weighbridge and scale clerk's house exists yet.

## Footprint & massing
- **Overall bounds:** `~15.2 × 10.6 × 7.6 m` (`+Z` Quarry Road arrival front, `-Z` quarry pit approach rear, origin `(0, 0, 0)` on ground at center).
- **West coursed quarry-stone scale house (`-6.80..-1.20 m` X, `-3.20..+3.20 m` Z):** `5.6 × 6.4 m` rough grey quarry-limestone office with dressed alternating corner quoins, split Welsh-slate gable roof (`3.60 m` eaves, `5.45 m` ridge), stepped west stone-and-brick coal-stove chimney (`7.50 m`), and projecting east glazed clerk's bay window overlooking the scale platform.
- **East drive-through weighbridge & canopy (`-1.20..+6.80 m` X, `-4.80..+4.80 m` Z):** Flush `4.20 × 9.20 m` heavy ribbed steel-and-oak scale deck (`y = 0.04 m`, `4.80 m` clear vertical headroom under canopy beam, `5.60 m` clear drive lane width between curb bollards and east piers) sheltered by a heavy-timber & Welsh-slate weigh canopy on three dressed stone-and-timber east piers, with an overhead red/green scale-ready signal lamp box.

## Doors, stairs & interior
- **Front office door (`+Z`):** `1.20 m` wide × `2.20 m` clear high, step-free (`y = 0.04 m` floor), open outward-swung bottle-green door leaf.
- **Rear pit-side office door (`-Z`):** `1.15 m` wide × `2.15 m` clear high, open straight through for clerk yard checks.
- **Walkable interior:** Flagstone floor, timber ticket counter beneath the east bay window, upright brass-and-iron steelyard balance beam & circular dial stand, cast-iron coal stove with stovepipe into the west chimney, stone-sample shelf, and warm hanging shop lamp.

## Parts, colliders & signs
- **Parts (2):** `stanehollow_weighbridge` (visual) + `solid-colonly` (office walls, chimney, east canopy piers, crash bollards, counter, scale stand, roofs — drive-through lane and weigh deck completely clear).
- **Signs (blank `sign_panel`, zero text/brands):**
  1. Wide green-framed canopy fascia signboard (`4.60 × 0.54 m`) mounted proudly on the outer `+Z` weigh-canopy eave.
  2. Dressed-frame quarry rate & tare notice board (`1.30 × 0.84 m`) mounted cleanly on the `+Z` scale-house front wall beside the door.
- **Target budget:** `<= 4,500` triangles; minimum thickness `>= 0.03 m`.
