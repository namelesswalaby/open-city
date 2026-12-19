# Design Sheet: `damhead_pay_office` (1909 Works Board Camp Pay Office)

## Already there (Damhead)
- **Models (`art/data/damhead_*.json`, 28 files)**: `damhead_arts_hall`, `damhead_bait_shack`, `damhead_bakery`, `damhead_boathouse`, `damhead_boutique_inn`, `damhead_brewery`, `damhead_canteen`, `damhead_church`, `damhead_city_hall`, `damhead_country_club`, `damhead_courthouse`, `damhead_fine_dining_terrace`, `damhead_gallery`, `damhead_glass_courtyard_home`, `damhead_hillside_duplex`, `damhead_ice_cream`, `damhead_library`, `damhead_marina_clubhouse`, `damhead_outlet`, `damhead_pavilion`, `damhead_penthouse_flats`, `damhead_realty_office`, `damhead_rescue_house`, `damhead_spa`, `damhead_store`, `damhead_tavern`, `damhead_terraced_villa`, `damhead_water_office`.
- **Canonical lore (`mods/base/lore/city.md:629-635`)**: *"The Camp (1908 to 1913; the Works Board, for the dam's builders; camp rows). Built: board huts in ranks, a canteen, **a pay office**. Tore down: nothing."*
- **Gap**: `damhead_canteen` (Round 17) and `damhead_bait_shack` exist, and `damhead_water_office` is the 1912 limestone dam headquarters — the 1909 timber Camp Pay Office named directly beside the canteen in the Camp lore does not exist yet.

## Why it exists
Built by the Works Board in 1909 alongside the Canteen to pay the six hundred dam builders every Friday through a barred porch teller window. After the dam finished in 1913 and the numbered huts became holiday cabins, the timber bungalow stayed standing as the Camp office for cabin keys, slip permits, and reservoir trail maps.

## Footprint, doors, stairs & parts
- **Overall footprint**: `12.60 m` wide (X, including west access ramp) × `10.00 m` deep (Z, including front veranda, front steps & rear steps) × `7.45 m` tall to brick stove chimney (`6.65 m` roof ridge).
- **Main timber body**: `10.20 m` wide (`x = -5.10 .. +5.10 m`) × `6.00 m` deep (`z = -3.40 .. +2.60 m`), floor raised to `y = 0.50 m` on coursed fieldstone piers and timber skirting.
- **Front veranda (`+Z`)**: `10.20 × 2.40 m` shaded plank porch (`z = +2.60 .. +5.00 m`) under a continuous sweeping verdigris standing-seam tin roof supported on five chamfered forest-green posts, spindle railings, a `2.40 m` wide 3-step timber front stair (`z = +5.00 .. +5.90 m`, risers `0.167 m`), and a `1:12` step-free timber access ramp along the west flank (`x = -5.10 .. -6.30 m`, rising `0.00 -> 0.50 m` over `6.00 m`).
- **Doors & exterior pay window**:
  - Open `+Z` front office doorway (`1.45 × 2.30 m`, centered at `x = -1.70 m`) and matching open `-Z` rear doorway (`1.30 × 2.25 m`, `x = -1.70 m`) down 3 rear steps (`z = -3.40 .. -4.30 m`) for straight walk-through access.
  - Signature **barred exterior paymaster's teller window** (`1.80 × 1.35 m`, centered at `x = +2.20 m` on the `+Z` veranda wall) with wrought-iron vertical security bars and a heavy oak outdoor counter ledge (`y = 1.48 m`).
- **Walkable interior**: Honey-pine plank floor (`y = 0.50 m`), L-shaped oak paymaster counter topped with a bronze-barred teller grille separating the public lobby from the east cage, heavy dark cast-iron safe (`1.1 × 0.9 × 1.5 m`) in the back-east corner, oak timekeeper's desk, cabin key-board rack on the north wall, cast-iron stove venting into the east brick chimney stack, and warm hanging tin-shaded lamps.
- **Signs (blank)**: Blank forest-green framed veranda header board (`sign_panel`, `4.40 × 0.54 m`) centered over the front porch fascia + blank framed camp-map / cabin-rates notice board (`sign_panel`, `1.20 × 0.86 m`) mounted beside the front door.
- **Parts & collision**: 2 parts (`damhead_pay_office` + `solid-colonly`), target `<= 4,500` triangles.

Next: `art/damhead_pay_office.py`.
