# `damhead_plaza_screen` — Damhead City Centre Outdoor Screen & Fountain Plaza

**Town**: Damhead (City Centre — rail-trail fountain plaza between the arts hall and municipal offices)  
**Round**: Standing List Round 22 (2/4)  
**Canonical lore**: `docs/towns/damhead.md:48, 57` — *"a plaza with an oversized outdoor screen and lawn seating"*, *"the City Centre (the arts hall, a fountain plaza with the outdoor screen and lawn seating, flats over underground parking, the municipal offices)"*.

## Already there

Checked `art/data/damhead_*.json` (32 models), `docs/towns/damhead.md`, and `mods/base/lore/city.md`:

- **Existing Damhead City Centre / civic models**: `damhead_arts_hall`, `damhead_city_hall`, `damhead_courthouse`, `damhead_library`, `damhead_medical_office`, `damhead_pavilion`, `damhead_penthouse_flats`.
- **Gap filled**: `docs/towns/damhead.md` explicitly names a signature Carmel-style outdoor cinema screen and fountain plaza with lawn seating as a defining City Centre attraction on the 8:30 evening walk, and none of the 32 Damhead models covers it.

## Why it exists

Delivers Damhead's unmistakable municipal centerpiece: an Indiana-limestone and dark-bronze outdoor screen monolith (`9.2 × 5.2 m` blank 16:9 cinema panel), low performance stage, reflecting water-jet fountain basin, twin cedar-and-bronze shade pergolas, and manicured green turf lawn seating with colorful lounge chairs.

## Size & siting

- **Overall footprint**: ~`18.6 × 14.8 × 9.2 m` (`x = -9.30 .. +9.30 m`, `z = -4.00 .. +10.80 m`, `y = 0.00 .. 9.20 m`).
- **Orientation**: `+Z` faces the open viewing plaza and lawn; `-Z` is the dressed-limestone & bronze-louvered rear AV equipment facade with boxwood planters facing the trail/street behind.
- **Massing**: `13.2 × 2.4 × 9.2 m` limestone-and-brick screen tower (`z = -3.80 .. -1.40 m`) overlooking a `0.48 m` limestone stage, a `9.2 × 1.5 m` reflecting fountain basin, twin flanking `2.9 × 8.0 m` cedar-slat shade pergolas (`y = 3.45 m`), and a `11.2 × 5.6 m` manicured green turf seating lawn.

## Access, doors & interior

- **Step-free plaza circulation**: Flush travertine/limestone plaza paving (`y = 0.05 m`) open along the full `+Z`, `-X`, and `+X` sides, passing cleanly beneath both cedar-and-bronze shade pergolas and around the reflecting fountain and central turf lawn.
- **Accessible stage (`y = 0.48 m`)**: Served on the west side by a 3-step dressed-limestone stair (`3 × 0.16 m` risers) and on the east side by a continuous `1:12` limestone ramp (`5.76 m` run along the east stage flank) with bronze handrail.
- **Rear AV / broadcast enclosure (`-Z`)**: Closed weatherproof bronze-louvered equipment room tucked neatly behind the screen plinth (`z = -3.80 .. -2.20 m`) with bronze service door and architectural limestone pilasters.

## Signs (blank `sign_panel`)

- **Oversized outdoor cinema LED screen**: `9.20 × 5.20 m` blank `sign_panel` (16:9 aspect) recessed in an anodized dark-bronze bezel (`y = 3.25 .. 8.45 m`, `+Z` face), flanked by vertical line-array concert speaker columns.
- **Plaza event-schedule kiosk**: `0.90 × 1.35 m` double-sided blank `sign_panel` in a bronze-and-limestone totemic frame at the front-west plaza corner (`x = -8.20, z = +9.60 m`).

## Parts & materials

- **Two parts**: `damhead_plaza_screen` (visible mesh) + `solid-colonly` (screen monolith & rear AV room, stage deck/steps/ramp, fountain curb, pergola columns & benches, event kiosk, plaza slab).
- **Role palette**: `limestone` / `limestone_dark` (Indiana-limestone screen piers, stage, fountain curb, paver trim & kiosk plinth), `brick` (heritage-red brick flanking screen tower panels), `bronze` (dark-bronze screen bezel, speaker columns, pergola steel frame, fountain jets & rear AV louvers), `cedar` (warm slatted pergola rafters, stage backdrop & bench slats), `paver` (pale travertine plaza paving), `water` (translucent turquoise-blue fountain pool), `turf` (manicured green municipal seating lawn), `planter_leaf` (boxwood hedge planters), `chair_teal` / `chair_coral` / `chair_mustard` (colorful municipal lawn lounge chairs), `lamp` (pergola festoon lights & fountain uplights), `sign_panel` (blank `9.2 × 5.2 m` outdoor screen & event-kiosk panels).
