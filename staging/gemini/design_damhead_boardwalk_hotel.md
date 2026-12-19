# Design Sheet: `damhead_boardwalk_hotel` (1929 Damhead Promenade White-Board Lakeside Hotel)

## Already there (Damhead)
- **Models (`art/data/damhead_*.json`, 30 files)**: includes `damhead_boutique_inn` (modern infill), `damhead_pavilion`, `damhead_boathouse`, `damhead_canteen`, `damhead_pay_office`, `damhead_camp_cabin`, `damhead_bakery`, `damhead_spa`, `damhead_fine_dining_terrace`, and terrace homes.
- **Canonical lore (`mods/base/lore/city.md:637-643`)**: *"The Promenade (1927 to 1940; hoteliers; along a road). The car line reached the lake in 1927 and the camp became a resort. **Hotels went up along the water where the contractor's yard had been, all in white boards, all with a veranda.** Built: **white-board hotels and boarding houses of one to three floors with verandas**. Survives: **the hotels. Board, verandas and all; the town's rule keeps the water front to three floors and white paint.**"*
- **Gap**: No classic 1929 three-storey white-board lakeside resort hotel with double-tier verandas exists yet.

## Why it exists
Built along Damhead's boardwalk in 1929 right after the car line reached the reservoir, following the town's three-storey white-paint waterfront ordinance: a breezy summer resort hotel with stacked lake-facing verandas, blue-shuttered guestrooms, and a rooftop widow's walk overlooking Damhead Water.

## Footprint, doors, stairs & parts
- **Overall footprint**: `18.60 m` wide (X, `16.40 m` hotel body `x = -8.20 .. +8.20 m` plus west `1:12` access ramp) × `14.60 m` deep (Z, `10.20 m` main block `z = -5.40 .. +4.80 m` + `2.60 m` double-tier `+Z` verandas `z = +4.80 .. +7.40 m` + 4-step front & rear stairs) × `12.65 m` tall to rooftop widow's-walk flagpole.
- **Three-storey white-board architecture**: Crisp white painted horizontal timber cladding (`wall`) over a fieldstone lakefront plinth (`y = 0.68 m`), slate-blue painted wooden shutters framing five bays of guestroom windows per floor, a hipped deep-slate-blue standing-seam roof (`y = 9.65 .. 11.75 m`) with three white gable dormers facing the lake and a white spindle rooftop widow's-walk railing.
- **Double-tier `+Z` lakeside verandas**: Full-width `2.60 m` shaded timber verandas on both Floor 1 (`y = 0.68 m`) and Floor 2 (`y = 3.68 m`) carried on six slender white square columns with spindle balustrades, four wooden resort chairs on the main deck, and warm porch globe lanterns.
- **Access & walkable interior**: Four broad front steps (`0.170 m` risers <= 7 in) + step-free west `1:12` timber access ramp; open `+Z` double resort lobby portal (`2.20 × 2.50 m`) and matching `-Z` rear garden doorway (`1.40 × 2.30 m`, 4 rear steps) into a walkable honey-oak lobby with mahogany reception desk, parlor seating benches, brass luggage cart, decorative interior staircase, and warm ceiling globes.
- **Signs (blank)**: Prominent navy-framed blank hotel fascia signboard (`sign_panel`, `6.80 × 0.78 m`) centered across the Floor 2 veranda header overlooking the boardwalk.
- **Parts & collision**: 2 parts (`damhead_boardwalk_hotel` + `solid-colonly`), target `<= 4,500` triangles.

Next: `art/damhead_boardwalk_hotel.py`.
