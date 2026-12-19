# Oxgate Rail Interlocking Signal Tower (`oxgate_signal_tower`)

## Already there
- **Existing models (`mods/base/models/oxgate_*`)**: 110 Oxgate models covering downtown civic/commercial blocks, Beepis cereal & glass works, university, fairgrounds, hospital, north door yards, `oxgate_bus_depot`, `oxgate_canal_drydock`, `oxgate_union_station`, and `oxgate_rails`. No interlocking signal or switch tower exists yet.
- **Town plan (`docs/towns/oxgate.md:66-68, 284, 288`)**: Two railroads cross on the flat at Oxgate Union Station beside the rail yards (modeled on Battle Creek / Terre Haute / Decatur). Flat diamond crossings of two mainlines require an interlocking tower controlling the switches, derails, and home signals.

## Why it exists
A 1904 two-storey brick-and-clapboard Midwest railroad interlocking switch tower standing beside Oxgate's flat diamond crossing and rail yards. Gives the union station and rail-yard district an unmistakable vertical railroad landmark with a walkable ground-floor relay room, walkable exterior steel stair, walkable upper signalman's cab overlooking the tracks, and an adjacent dual-blade semaphore mast.

## Size and layout
- **Overall bounds**: ~`8.8 × 6.9 × 11.4 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` trackside diamond elevation, `-Z` rear stair & service yard side.
- **Two-storey tower (`x = -2.60..+3.00`, `z = -2.20..+2.40`, `5.60 × 4.60 m`)**:
  - **Ground floor — Relay & Locking Room (`y = 0.04..3.50 m`)**: stepped concrete plinth, heritage dark-red brick walls (`0.34 m` thick), limestone water table & window lintels/sills, flush concrete floor (`y = 0.04 m`), open `1.10 × 2.20 m` railway-green door on `+X`, industrial sash windows on `+Z` and `-X`. Walkable interior with steel relay/battery cabinets, mechanical locking-bed linkage frame, and maintainer's workbench.
  - **Upper floor — Signalman's Observation Cab (`y = 3.50..6.75 m`)**: depot-ochre horizontal clapboard lower skirt over a forest-green belt course, iron window-washer's catwalk ledge on `+Z` and `-X`, and 360° railway-green mullioned panoramic windows (upper glazed sashes with raised open viewing casements so the interior levers are visible from outside and players get a panoramic track view). Walkable oak floor (`y = 3.54 m`) with a 12-lever color-coded mechanical Armstrong interlocking frame along `+Z`, suspended blank track-diagram board, and wooden dispatch desk with lamp.
  - **Roof (`y = 6.75..9.00 m`)**: deep bracketed overhanging hipped Welsh-slate roof (`7.0 × 6.0 m` eaves) with timber rafter brackets, metal ridge cresting with twin ball finials, and a red-brick stove chimney rising to `y = 9.85 m`.
- **Walkable rear steel stair & upper landing (`z = -3.70..-2.20`)**:
  - Open-tread dark-steel stair (`1.12 m` wide, continuous ramp collider, handrails & grounded trestle posts) ascending from ground (`x = -2.40`) to the `y = 3.54 m` steel-grating upper landing (`x = +1.35..+2.95`), opening directly into the upper cab door (`1.05 × 2.15 m` clear).
- **West trackside semaphore mast & mechanical rod-run (`x = -4.15, z = +1.10`)**:
  - Concrete pipe-carrier tray with 4 parallel steel switch-operating rods exiting the tower base, concrete relay box, and an `11.35 m` painted-steel dual-blade semaphore signal mast on a stepped concrete pedestal with rear iron maintenance ladder, service platform, upper red-and-white home blade (`45°` clear/approach) and lower horizontal diverging blade with glowing spectacle lenses.

## Signs (blank)
- `sign_panel` 1: `2.40 × 0.42 m` framed junction name board on `+Z` trackside face beneath the upper windows (`y = 3.98 m`).
- `sign_panel` 2: `1.80 × 0.40 m` framed junction name board on `-X` trackside face beneath the west upper windows (`y = 3.98 m`).
- `sign_panel` 3: `2.20 × 0.65 m` suspended blank track-diagram light-box inside the upper cab above the lever frame.

## Parts and checks
- **2 parts**: `oxgate_signal_tower` (visual mesh) + `solid-colonly` (box/prism/ramp colliders with open ground & upper doors and walkable exterior steel stair).
- **Views to check**: front (`+Z`) brick base, ochre clapboard cab, panoramic windows showing Armstrong levers inside, bracketed hipped slate roof, blank trackside junction signs, and `11.35 m` dual-blade semaphore mast; back (`-Z`) grounded open-tread steel stair, upper landing, red-brick stove chimney, and semaphore ladder.
