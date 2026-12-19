# `stanehollow_merrock_house` — Merrock House (Stanehollow, 1858)

## Already there
Checked `mods/base/models/` (`stone_*`, 13 models; `stanehollow_*`, 7 models), `mods/base/lore/city.md` ("Stanehollow", lines 167 and 645–671), `art/stanehollow_works_shops.py`, and `staging/gemini/models.md`:
- **Existing `stone_*` / `stanehollow_*` models:** `stone_barn`, `stone_chapel`, `stone_coop`, `stone_cottage`, `stone_cottage_open`, `stone_farmhouse`, `stone_hall` (the Quarrymen's Institute), `stone_manse`, `stone_office` (the quarry company office), `stone_post_office`, `stone_privy`, `stone_pub`, `stone_wagon`, `stanehollow_feed_mill`, `stanehollow_firehouse`, `stanehollow_garage`, `stanehollow_post_office`, `stanehollow_schoolhouse`, `stanehollow_store` (HOLD), `stanehollow_village_hall`.
- **Lore (`mods/base/lore/city.md:167, 658-660`):** *"Built: two stone rows up the north street to the station, the company's office, an institute, and Merrock House, the works' house over the pit."* · *"Wyn's family is still in Stanehollow, in Merrock House, and still works the quarry: old stone money, which has never moved."*
- **Gap:** No model exists for Merrock House.

## Why it exists
The 1858 dressed quarry-limestone manor built by the Merrock family overlooking the Stanehollow pit — visibly grander and finer-dressed than the rough rubble cottages and larger than `stone_manse` (`9 × 8 m`), anchoring the town's "old stone money" lore.

## Size & Footprint
- **Overall footprint:** `16.9 × 16.4 m` (`x ∈ [-7.5, +9.4]`, `z ∈ [-8.1, +8.3]`), height `11.7 m` to the roof belvedere finial (`+Z` driveway/gate front, `-Z` rear overlook terrace facing the quarry pit, origin on ground at middle `y = 0.00 m`).
- **Main Block:** `14.4 × 10.6 m` (`x ∈ [-7.2, +7.2]`, `z ∈ [-5.3, +5.3]`), two storeys (`eaves = 7.05 m`), smooth hipped Welsh-slate roof (`ridge = 9.85 m`) with paired dressed-stone gable chimneys (3 terracotta clay pots each) and a centered slate-roofed quarry-overlook belvedere cupola (`11.7 m`).
- **East Bay Wing:** `2.2 × 5.2 m` (`x ∈ [+7.2, +9.4]`, `z ∈ [-2.6, +2.6]`), tall ground-floor stone bay with wide pit-overlook windows and stone-baluster balcony above.
- **Front Portico (`+Z`):** `4.6 × 2.2 m` (`x ∈ [-2.3, +2.3]`, `z ∈ [+5.3, +7.5]`), four dressed-limestone Tuscan columns supporting a stone entablature and roof parapet balustrade.
- **Rear Overlook Terrace (`-Z`):** `10.0 × 2.6 m` flagged terrace (`z ∈ [-7.9, -5.3]`) edged by a low dressed-stone parapet wall.

## Doors, Access, Stairs & Interior
- **Step-free front entry (`+Z`):** Flush flagged walk between twin stone gate piers straight under the front portico through open `1.50 × 2.45 m` bottle-green double doors into the central entrance hall (`FLOOR_Y = 0.04 m`).
- **Step-free rear terrace door (`-Z`):** Open `1.25 × 2.25 m` garden door (`x = 0.0, z = -5.30`) directly onto the rear overlook terrace.
- **Interior stair:** Straight-flight oak hall staircase rising along the west central hall edge toward the closed upper floor (`FLOOR2_Y = 3.60 m`, decorative upper landing closed off cleanly).
- **Walkable ground floor:** Central flagged hall with open `2.00 × 2.60 m` archways west and east; west drawing room with carved quarry-stone hearth, sofa, armchairs & hearth table; east quarry-ledger study & bay with oak drafting desk, stocked bookcases, east hearth, and limestone sample-block plinth table.

## Parts & Blank Signs
- **Parts (2):** `stanehollow_merrock_house` (visual mesh) + `solid-colonly` (walls, portico columns, hipped roof, chimneys, gate piers/walls, terrace parapet, interior partitions, stair & main furniture; doorways and passages open).
- **Blank `sign_panel` faces (no text):**
  1. Front portico entablature carved stone house tablet (`1.60 × 0.36 m`, `+Z`, centered over columns).
  2. Front-west gatehouse wall limestone name plaque (`1.20 × 0.36 m`, `+Z`, at `x = -5.95, z = +7.90`).
- **Triangle budget:** `<= 7,800` total (`<= 6,200` visual).
