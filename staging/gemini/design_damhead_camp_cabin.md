# Design Sheet: `damhead_camp_cabin` (1909 Works Board Numbered Camp Cabin)

## Already there (Damhead)
- **Models (`art/data/damhead_*.json`, 29 files)**: includes `damhead_canteen` (Round 17), `damhead_pay_office` (Round 18), `damhead_bait_shack`, `damhead_water_office`, `damhead_pavilion`, `damhead_boathouse`, and the modern luxury terrace homes (`damhead_penthouse_flats`, `damhead_hillside_duplex`, `damhead_terraced_villa`, `damhead_glass_courtyard_home`).
- **Canonical lore (`mods/base/lore/city.md:629-635`)**: *"The Camp (1908 to 1913; the Works Board, for the dam's builders; camp rows). Built: **board huts in ranks**, a canteen, a pay office. Survives (turned to another use): **the huts, with verandas added.** Sold off at the dam's end for the price of the boards; holiday cabins since the car line came. Odd: **Cabins in dead straight ranks with numbers, not names. They are the camp's hut numbers.**"*
- **Gap**: Both civic anchors of The Camp (`damhead_canteen`, `damhead_pay_office`) exist, but the actual repeatable 1909 numbered **Camp Cabin** (board hut with added 1920s veranda and hut-number plaque) does not exist yet.

## Why it exists
Originally erected in straight ranks in 1909 by the Works Board to house dam construction crews; bought up after 1913 and fitted with shaded front verandas, porch chairs, and fresh trim as summer lake holiday cabins along Damhead Water, still identified by their original camp hut numbers.

## Footprint, doors, stairs & parts
- **Overall footprint**: `7.40 m` wide (X, `6.60 m` cabin body `x = -3.30 .. +3.30 m` plus eaves) × `10.00 m` deep (Z, `6.20 m` 1909 hut `z = -3.80 .. +2.40 m` + `2.20 m` added `+Z` veranda `z = +2.40 .. +4.60 m` + 3-step front & rear stairs) × `5.85 m` tall to stovepipe brick chimney (`5.45 m` main gable ridge).
- **Architectural tell**: The main 1909 board-and-batten front-gable hut (`siding` / `siding_line`, `roof` verdigris tin, fieldstone piers) clearly reads as the original rectangular builder's hut, with a visibly later shallower shed-roofed `+Z` veranda (`trim` posts & spindle railings) grafted onto the front facade.
- **Game-painted roles**: Uses `siding`, `siding_line`, `roof`, `trim`, `door` (defaulting to the Camp's weathered cream, forest-green & verdigris tin palette) so repeated ranks of cabins can either match or take varied holiday-cabin colours.
- **Doors & walkable interior**: Open `+Z` front doorway (`1.15 × 2.15 m`, swung-in `door` leaf) off 3 wide veranda steps (`0.167 m` risers) and matching open `-Z` rear doorway (`1.05 × 2.10 m`, 3 rear steps) into a pine-floored lake cabin (`y = 0.50 m`) with timber double bunk bed, oak dining table & benches, kitchen counter, cast-iron woodstove venting into the east brick flue chimney, and warm hanging lamp. Two wooden lakeside veranda chairs sit on the east half of the porch.
- **Signs (blank)**: Crisp forest-green framed **blank hut-number plaque (`sign_panel`, `0.48 × 0.36 m`)** mounted prominently on the `+Z` wall beside the front doorway for the camp hut number (`1`, `2`, `3`...).
- **Parts & collision**: 2 parts (`damhead_camp_cabin` + `solid-colonly`), target `<= 3,000` triangles.

Next: `art/damhead_camp_cabin.py`.
