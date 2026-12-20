# `stanehollow_signal_box` — 1872 Stanehollow Quarry Branch Railway Signal Box

**Town**: Stanehollow (Branch-line junction where the Old Hole quarry siding splits from Station Street's line)  
**Round**: Standing List Round 23 (3/4)  
**Canonical lore**: `mods/base/lore/city.md:656-668` — companion railway operations building between `stanehollow_depot` (1868 station at the top of Station Street) and `stanehollow_old_hole_halt` (converted pit-level stone-loading siding).

## Already there

Checked `art/data/stanehollow_*.json` (22 models) and `art/data/stone_*.json` (13 models), plus `mods/base/lore/city.md`:

- **Existing Stanehollow rail models**: `stanehollow_depot`, `stanehollow_old_hole_halt`.
- **Gap filled**: Stanehollow has its 1868 hillside depot and its pit-level Old Hole Halt, but no Victorian stone-and-timber railway signal box controlling the branch points and quarry-siding turnout (`oxgate_signal_tower` is Oxgate's urban brick tower).

## Why it exists

Provides an iconic two-storey Victorian stone-and-timber railway signal box with wrap-around panoramic cabin glazing, a visible interior bank of color-coded mechanical signal levers, trackside iron point-rodding channels, and a walkable rear exterior stair climbing up into the open signalman's operating room.

## Size & siting

- **Overall footprint**: ~`9.6 × 6.4 × 8.8 m` (`x = -5.10 .. +4.50 m`, `z = -3.60 .. +2.80 m`, `y = 0.00 .. 8.80 m`).
- **Orientation**: `+Z` is the trackside front (panoramic glazing, blank railway-standard box nameboard on the cream timber waist, iron point-rodding exit channels at ground level); `-Z` carries the walkable rear timber stair climbing west to the covered upper cabin porch.
- **Two stacked storeys**:
  - Lower locking room (`7.20 × 4.60 m`, `y = 0.00 .. 3.06 m`) in coursed grey quarry limestone with alternating dressed-limestone quoins.
  - Upper overhanging signal cabin (`7.44 × 4.84 m`, `y = 3.06 .. 5.85 m`) in cream clapboard & railway-green trim with continuous multipane wrap-around glazing beneath a pitched Welsh-slate roof (`y = 7.85 m` ridge, `8.55 m` timber finials, `8.75 m` brick stove chimney).

## Access, doors & interior

- **Walkable rear exterior timber stair (`-Z`, `x = +1.44` to `-3.60 m`)**: 18 timber steps (`0.170 m` rise × `0.28 m` tread = `3.06 m` exact rise over `5.04 m` run, `1.10 m` wide) with bilateral handrails (`0.90 m` above nosings), reaching a `1.30 × 1.60 m` covered upper timber porch (`-X` west end) and an open `0.96 × 2.08 m` cabin doorway.
- **Walkable signalman's cabin (`y = 3.06 m`)**: Warm plank floor, 10-lever color-coded mechanical interlocking lever frame (red, yellow, black & blue levers in a dark-iron quadrant rack along `+Z`), oak block-instrument desk, cast-iron potbelly stove tucked by the east brick flue, and warm hanging cabin lamp.
- **Ground locking room (`-Z`)**: Closed railway-green plank maintenance door and barred stone windows; trackside `+Z` steel point-rodding cranks & channels.

## Signs (blank `sign_panel`)

- **Trackside railway box nameboard**: `3.60 × 0.48 m` blank `sign_panel` in a railway-green & cream frame centered on the `+Z` cabin waist panel (`y = 3.36 .. 3.84 m`).
- **East gable end small nameboard**: `1.80 × 0.40 m` blank `sign_panel` on the `+X` waist facing approaching trains.

## Parts & materials

- **Two parts**: `stanehollow_signal_box` (visible mesh) + `solid-colonly` (stone locking room, walkable 18-step stair & upper landing, cabin floor & walls leaving open doorway clear, lever frame & desk).
- **Role palette**: `stone` / `stone_dark` (coursed Stanehollow quarry limestone base), `stone_dressed` (alternating quoins, lintels & sills), `cream` (Victorian railway cream cabin siding, window mullions & scalloped bargeboards), `rail_green` (heritage railway-green trim, fascia, posts & locking-room door), `slate` (Welsh-slate gable roof & porch hood), `brick` (rear-east cabin stove chimney), `timber` / `timber_dark` (exterior stair, porch deck, cabin floorboards & block desk), `iron` (point rodding, lever rack, potbelly stove & handrails), `lever_red` / `lever_yellow` / `lever_blue` (authentic color-coded mechanical signal levers), `glass` (panoramic wrap-around cabin windows), `lamp` (cabin ceiling lamp & porch lantern), `sign_panel` (blank trackside & east-end box nameboards).
