# Oxgate Technical College Hall (`oxgate_tech_college`)

## Already there
- **Existing models (`mods/base/models/oxgate_*` — 113 total)**: includes university buildings (`oxgate_old_main`, `oxgate_science_hall`, `oxgate_campus_library`, `oxgate_campus_chapel`, `oxgate_dining_hall`, `oxgate_student_union`, `oxgate_fieldhouse`, `oxgate_president_house`), small storefront `oxgate_tech_shop`, plus downtown, Beepis cereal & glass works, fairgrounds, hospital, and rail yards. No second technical college campus building exists yet.
- **Town plan (`docs/towns/oxgate.md:85, 284`)**: *"33. The second college, small and technical, out the national road past the last houses"* (explicitly listed among missing districts on line 284).

## Why it exists
The 1962 Mid-Century Modern trades, drafting, and engineering main hall of Oxgate's second technical college out on the national road — unmistakable from the highway for its buff-brick and vertical Indiana-limestone brise-soleil fins, blue-tinted glass curtain wall, cantilevered concrete entrance canopy, and attached east sawtooth-skylight machine-shop wing.

## Size and layout
- **Overall bounds**: ~`25.2 × 16.4 × 9.6 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` national-road plaza & cantilevered entrance front, `-Z` rear campus courtyard & loading dock.
- **Two-Storey Mid-Century Academic Wing (west/center, `x = -12.0..+2.8`, `z = -5.6..+4.2`, `14.8 × 9.8 m`, parapet `y = 8.40 m`)**:
  - Exposed concrete plinth (`y = 0.04..0.55 m`), warm Midwest buff-brick end walls (`0.40 m`), sweeping two-storey blue-tinted anodized-aluminum curtain-wall glazing along both `+Z` and `-Z` articulated by nine vertical projecting **limestone brise-soleil solar fins** (`y = 0.55..8.10 m`), crisp projecting concrete roof fascia, and a louvered rooftop mechanical penthouse (`y = 8.40..9.60 m`).
  - **Cantilevered Concrete Entrance Canopy (`+Z`, `x = -1.8..+2.8`, `z = +4.2..+7.4`)**: bold tapered concrete wing canopy supported on twin slim steel columns, sheltering open `2.20 × 2.55 m` aluminum-and-glass double doors into the walkable Student Commons lobby, plus a landscaped buff-brick entrance monument sign (`sign_panel` 2) on the front-west plaza, grounded 5-loop steel bike rack, and two teak-and-steel campus benches!
  - **Walkable Entry Commons & Drafting Lobby (`FLOOR_Y = 0.04 m`)**: pale terrazzo floor, open aluminum double doors on both `+Z` and `-Z` (walk-through campus link!), cantilevered walnut reception desk, glass-and-aluminum student engineering display vitrine, two angled drafting tables, and blank campus directory board (`sign_panel` 3).
- **Attached East Sawtooth-Skylight Machine & Trades Shop Wing (`x = +2.8..+12.2`, `z = -5.6..+3.8`, `9.4 × 9.4 m`, parapet `y = 5.95 m`)**:
  - Buff-brick industrial trades hall crowned by **three north-light sawtooth skylight monitors** (`y = 5.95..7.55 m`) with angled blue industrial glazing!
  - Wide open `3.80 × 3.40 m` overhead roll-up trades-bay doorway on `+Z` (`x = +5.6..+9.4`, door rolled up inside header) revealing a walkable concrete shop floor with a teal industrial lathe & milling machine, red rolling tool chest, and heavy steel welding/fabrication workbench!

## Signs (blank)
- `sign_panel` 1: `5.80 × 0.62 m` anodized-bronze-framed institute signboard mounted proudly on the `+Z` cantilevered entrance canopy fascia (`y = 3.68 m`).
- `sign_panel` 2: `3.20 × 0.86 m` Mid-Century buff-brick & concrete campus entrance monument sign on the front-west plaza (`x = -8.6, z = +6.8`).
- `sign_panel` 3: `1.50 × 1.00 m` framed blank campus directory board inside the terrazzo student commons.

## Parts and checks
- **2 parts**: `oxgate_tech_college` (visual mesh) + `solid-colonly` (buff-brick walls with open commons & trades-bay doors, limestone fins, canopy columns, terrazzo/shop floors, interior counter & shop machines, monument sign, and roofs).
- **Views to check**: front (`+Z`) buff-brick academic hall with vertical limestone brise-soleil fins & curtain wall, cantilevered concrete canopy & blank fascia sign, front-west brick monument sign, bike rack & benches, and east sawtooth-skylight trades shop with open roll-up bay revealing teal lathe & red tool chest; back (`-Z`) rear curtain-wall fins, open rear campus exit door, sawtooth skylight north glazing, rooftop penthouse, and grounded apron.
