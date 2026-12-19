# `stanehollow_tea_hut` — The Old Hole Race-Day Tea Hut & Timing Box (Stanehollow, 1962)

## Already there
Checked `mods/base/models/` (`stone_*`, 13; `stanehollow_*`, 8; `quarry_*`, 11), `mods/base/lore/city.md` ("Stanehollow — The Old Hole", lines 665–671), and `staging/gemini/models.md`:
- **Existing Stanehollow / Quarry models:** `stone_barn`, `stone_chapel`, `stone_coop`, `stone_cottage`, `stone_cottage_open`, `stone_farmhouse`, `stone_hall`, `stone_manse`, `stone_office`, `stone_post_office`, `stone_privy`, `stone_pub`, `stone_wagon`, `stanehollow_feed_mill`, `stanehollow_firehouse`, `stanehollow_garage`, `stanehollow_merrock_house`, `stanehollow_post_office`, `stanehollow_schoolhouse`, `stanehollow_store` (HOLD), `stanehollow_village_hall`, plus `quarry_crusher`, `quarry_fence`, `quarry_gates`, `quarry_lorry`, `quarry_magazine`, `quarry_platform`, `quarry_shed`, `quarry_shelter`, `quarry_sign`, `quarry_slip`, `quarry_workshop`.
- **Lore (`mods/base/lore/city.md:665-671`):** *"The Old Hole (1961 to 1968; a motor club; left-over ground). The first pit was worked out by 1950. A motor club took a lease on the floor of it for almost nothing and graded a track... Shops: A tea hut on race days."*
- **Gap:** No Old Hole race-day tea hut or trackside timing box exists.

## Why it exists
The motor club's 1962 corrugated-tin and quarry-stone race-day tea hut and raised track-control timing box on the floor of the Old Hole dirt track — serving hot tea and pies to drivers and pit-bench spectators while marshals call laps from the glass crow's nest above.

## Size & Footprint
- **Overall footprint:** `12.6 × 8.2 m` (`x ∈ [-5.9, +6.7]`, `z ∈ [-3.2, +5.0]`), height `6.6 m` to the PA horn mast (`+Z` dirt-track paddock front, `-Z` rear quarry bench, origin on ground at middle `y = 0.00 m`).
- **Tea Hut (`x ∈ [-5.2, +2.4]`, `z ∈ [-2.6, +2.6]`):** Quarry-stone lower plinth (`0.48 m`), weathered galvanized & olive-drab corrugated-tin walls, mono-pitch corrugated roof extending forward to `z = +4.45 m` as a covered serving veranda on 3 timber posts, checkered black-and-white fascia trim, and wide `3.20 × 1.15 m` open serving hatch with propped-open shutter awning & stainless counter ledge.
- **East Raised Timing Crow's Nest (`x ∈ [+2.4, +5.4]`, `z ∈ [-2.4, +0.8]`):** Elevated wooden-and-glass race-control booth (`y = 2.75..5.25 m`) on 4 braced steel/timber stilts (sheltering an open tyre & drum bay below), wide 3-sided track observation windows, overhanging shed roof, and rooftop mast with twin PA horn speakers (`6.6 m`).

## Doors, Access, Stairs & Interior
- **Step-free tea hut entry (`FLOOR_Y = 0.04 m`):** Open `1.20 × 2.15 m` front paddock door (`x = +1.10, z = +2.60`) and open `1.10 × 2.10 m` rear stock door (`x = -1.40, z = -2.60`).
- **Exterior stair:** Walkable 11-step steel-and-timber stair (`x = +5.4..+6.5`, rising from `z = +2.6` to `-1.8, y = 2.75 m`) with continuous `0.92 m` iron handrails reaching the rear timing-box landing.
- **Walkable interior & paddock props:** Front stainless serving counter with twin chrome tea urns and glass pie warmer, rear mug & trophy shelf; paddock veranda holds two painted oil-drum stand-up tables, a grounded timber bench, and a stack of black racing tyres beside the west plinth.

## Parts & Blank Signs
- **Parts (2):** `stanehollow_tea_hut` (visual mesh) + `solid-colonly` (walls, roofs, stilts, stair, veranda posts, counters, oil-drum tables, bench & tyre stack; doorways, veranda walk and stair clear).
- **Blank `sign_panel` faces (no text):**
  1. Veranda front fascia tea-hut name board (`4.20 × 0.56 m`, `+Z`, framed by checkered trim).
  2. Elevated timing-box balcony lap-times leaderboard (`2.20 × 1.10 m`, `+Z`, at `x = +3.90, y = 3.25`).
  3. Interior rear chalkboard specials board (`1.80 × 0.85 m`, `+Z`).
- **Triangle budget:** `<= 5,500` total (`<= 4,200` visual).
