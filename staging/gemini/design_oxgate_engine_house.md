# Oxgate Rail Locomotive Engine House (`oxgate_engine_house`)

## Already there
- **Existing models (`mods/base/models/oxgate_*` — 111 total)**: includes `oxgate_union_station`, `oxgate_freight_house`, `oxgate_rails`, `oxgate_signal_tower`, `oxgate_bus_depot`, `oxgate_canal_drydock`, plus downtown civic/commercial, Beepis cereal & glass works, university, hospital, fairgrounds, and north door yards. No locomotive engine house or roundhouse shop exists yet.
- **Town plan (`docs/towns/oxgate.md:66-68, 284`)**: Two railroads cross at Oxgate Union Station beside *"the rail yards"* (listed among undrawn districts in line 284). Pairing a 3-stall brick locomotive engine house and sand tower with `oxgate_signal_tower` and `oxgate_freight_house` completes the yard's operational railroad skyline.

## Why it exists
A 1912 three-stall red-brick railroad locomotive engine house and attached east sand-drying tower standing in Oxgate's rail yards for servicing steam and diesel yard switchers. Instant silhouette from across the tracks thanks to its three soaring rooftop smoke jacks, tall clerestory monitor, arched locomotive doors, and steel sanding tower.

## Size and layout
- **Overall bounds**: ~`22.8 × 16.4 × 10.6 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` three-track yard lead front, `-Z` rear shop wall.
- **Three-stall red-brick engine hall (`x = -10.8..+7.2`, `z = -7.2..+6.8`, `18.0 × 14.0 m`, parapet `y = 7.45 m`)**:
  - Concrete foundation plinth (`y = 0.00..0.45 m`), thick dark-red brick walls (`0.42 m`) articulated with projecting brick pilasters, limestone coping, stepped center parapet carrying a blank `sign_panel`, and tall multi-pane black-steel industrial windows along the west (`-X`) and rear (`-Z`) elevations.
  - **Three Locomotive Stalls (`cx = -7.8, -1.8, +4.2`, each `4.20 m` wide × `5.25 m` tall clear)**:
    - Stalls 1 & 2 (`-7.8` and `-1.8`): heavy double-leaf timber-and-glass locomotive doors pinned wide open outward, revealing standard-gauge (`1.435 m`) steel rails running inside over concrete shop aprons with safety-yellow bordered inspection trenches, yellow steel overhead I-beam hoist gantry, warm glowing industrial pendant shades, oil drum rack, and machinist's workbenches!
    - Stall 3 (`+4.2`): closed multi-pane arched-lintel timber locomotive doors for silhouette contrast, with a small flush side crew door on `-Z`.
  - **Clerestory Monitor Roof & Three Rooftop Smoke Jacks (`y = 7.35..10.60 m`)**:
    - Raised glazed steel clerestory monitor (`14.4 × 4.6 m`, `y = 7.35..8.75 m`) flooding the shop floor with daylight.
    - Three iconic tapered black-iron rooftop **locomotive smoke jacks** (`y = 7.35..10.55 m`, one aligned over each stall track) with flared rainwater hoods!
- **Attached East Sand House & Elevated Steel Sand Tower (`x = +7.2..+11.2`, `z = -5.6..+4.2`)**:
  - Single-storey brick sand-drying boiler shed (`4.0 × 6.2 m`, eaves `y = 3.85 m`) with small stove stack and covered timber sand bin along its rear.
  - Elevated cylindrical/octagonal steel **locomotive sanding hopper tank** on 4 X-braced steel legs (`x = +9.2, z = +1.8`, rising to `y = 9.85 m`) with steel access ladder and angled counterweighted delivery spout projecting over the yard lead!

## Signs (blank)
- `sign_panel` 1: `5.40 × 0.62 m` limestone-framed engine-house name tablet centered in the stepped front brick parapet (`+Z`, `y = 7.55 m`).
- `sign_panel` 2: `1.60 × 0.42 m` framed yard safety / shop notice board mounted on the front brick pier beside the east sand house (`+Z`, `y = 2.65 m`).

## Parts and checks
- **2 parts**: `oxgate_engine_house` (visual mesh) + `solid-colonly` (brick hall walls with open Stall 1 & 2 doorways & rear crew door, interior floor/columns/benches, clerestory roof, smoke jacks, sand house & tower legs).
- **Views to check**: front (`+Z`) three locomotive stall bays (two open showing steel rails, inspection trenches, yellow hoist beam & benches; one closed), stepped brick parapet with blank `sign_panel`, clerestory monitor, three flared iron smoke jacks, and east steel sanding tower; back (`-Z`) tall multi-pane shop windows, brick pilasters, rear crew door, sand-drying shed & bin, and grounded structure.
