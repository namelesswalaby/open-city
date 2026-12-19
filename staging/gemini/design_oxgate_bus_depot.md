# `oxgate_bus_depot` — Oxgate City & Intercity Bus Depot (1954)

## Already there
Checked `mods/base/models/` (`oxgate_*`, 108 models; `bus.glb` = `2.94 × 11.45 × 3.31 m`), `docs/towns/oxgate.md`, `tools/plan_oxgate_downtown.py`, and `staging/gemini/models.md`:
- **Existing Oxgate transit & service models:** `oxgate_union_station`, `oxgate_freight_house`, `oxgate_parking_garage`, `oxgate_truck_stop`, `bus.glb`, `bus_shelter.glb`, `kit_bus_stop_post.glb`, plus downtown civic/commercial/university/fairgrounds/Beepis buildings.
- **Town plan (`docs/towns/oxgate.md:280`):** *"Getting about without a car: bus routes and stops (the game has a bus), a bus depot."*
- **Gap:** No city or intercity bus depot exists anywhere in the repository.

## Why it exists
Gives Oxgate a dedicated 1954 Streamline-Moderne passenger terminal and covered pull-through coach concourse scaled explicitly to the game's `bus.glb` (`2.94 × 11.45 × 3.31 m`), fitting cleanly on a standard `30 × 38 m` downtown half-block lot near Depot Street / Union Station or along the highway crossroads strip.

## Size & Footprint
- **Overall footprint:** `24.5 × 21.6 m` (`x ∈ [-12.2, +12.3]`, `z ∈ [-10.7, +10.9]`), height `9.92 m` to the centered Streamline blade fin tower (`+Z` passenger street front, `-Z` covered pull-through coach concourse, origin on ground at middle `y = 0.00 m`).
- **Passenger Terminal (`+Z`):** `20.0 × 10.0 m` (`x ∈ [-11.5, +8.5]`, `z ∈ [-1.5, +8.5]`), cream porcelain-enamel & tan-brick walls with cobalt-blue parapet fascia stripe, chrome speed-ribs, `2.3 m` cantilevered front entrance marquee, and a `9.92 m` centered vertical Streamline blade tower rising above the marquee.
- **Covered Coach Concourse & 3 Bays (`-Z`):** `23.0 × 2.7 m` boarding platform (`z ∈ [-4.2, -1.5]`) with yellow safety kerb and step-free ends; cantilevered steel coach canopy (`23.6 × 8.2 m`, **`4.65 m` clear underside height** — `1.34 m` above `bus.glb`) supported on 4 slim platform-edge steel H-columns, sheltering 3 painted coach lanes (`x = -7.20, 0.00, +7.20`) with wheel stops.

## Doors, Access & Interior
- **Completely step-free** (`FLOOR_Y = 0.04 m` flush terrazzo interior & sidewalk apron; no stairs).
- **Front street entrance (`+Z`):** Open `2.20 × 2.40 m` brushed-aluminum double doorway (`x = -1.50, z = +8.50`) beneath the cantilevered marquee.
- **Rear boarding doors (`-Z`):** Two open `1.80 × 2.35 m` aluminum double doorways (`x = -6.20` and `x = +3.20`, `z = -1.50`) opening directly onto the covered bus platform.
- **Walkable concourse interior:** West cobalt-and-chrome ticket & parcel-express counter with luggage scale & blank departures board; central waiting area with 3 rows of chrome-and-teal waiting benches and a 2030 tap-to-ride transit-card & live bus-ETA kiosk; east corner depot lunch counter with 4 coral stools, vending machines & baggage locker bank.

## Parts & Blank Signs
- **Parts (2):** `oxgate_bus_depot` (visual mesh) + `solid-colonly` (walls, roof, canopy & platform columns, bollards, ticket/lunch counters, benches, lockers & wheel stops; doorways, aisles and all 3 bus lanes completely clear).
- **Blank `sign_panel` faces (no text):**
  1. Front marquee fascia board (`6.60 × 0.84 m`, `+Z`).
  2. Centered vertical blade fin panels (`0.96 × 3.60 m`, `+Z` and `-Z` faces).
  3. Three hanging coach-bay gate signs (`1.20 × 0.36 m` each, `-Z` under canopy at `x = -7.20, 0.00, +7.20`).
  4. Interior departures board above ticket counter (`3.20 × 0.88 m`, `+X` facing concourse) and exterior street route-map post (`1.00 × 0.72 m`, `+Z`).
- **Triangle budget:** `<= 7,500` total (`<= 6,000` visual).
