# `oxgate_roller_rink` — 1956 Oxgate Art-Moderne Roller Skating Rink

**Town**: Oxgate (Postwar highway strip / main drag)  
**Round**: Standing List Round 20 (4/4)  
**Canonical lore**: `docs/towns/oxgate.md` (items 22 & 28 — *"Postwar · The strip, on the highway through town: tall signs and uneven forecourts on both sides"* — modelled on Terre Haute, IN and Battle Creek, MI), `mods/base/lore/city.md:673-689`.

## Already there

Checked `art/data/oxgate_*.json` (120 existing Oxgate models), `docs/towns/oxgate.md`, and `mods/base/lore/city.md`:

- **Existing Oxgate entertainment / civic / recreation models**: `oxgate_arena`, `oxgate_bandshell`, `oxgate_bowling_alley`, `oxgate_drive_in`, `oxgate_exhibit_hall`, `oxgate_fieldhouse`, `oxgate_grandstand`, `oxgate_movie_palace`, `oxgate_park_shelter`, `oxgate_rec_hall`.
- **Gap filled**: No roller skating rink exists in Oxgate or anywhere in the region. Alongside `oxgate_bowling_alley` and `oxgate_drive_in`, a mid-century streamlined roller rink anchors the postwar highway strip with an unmistakable barrel-vault roof and glowing cantilevered marquee.

## Why it exists

Gives Oxgate's postwar highway strip a classic 1950s Midwest social landmark readable at highway speed (the curved galvanized bowstring-truss barrel vault, swept teal-and-coral marquee, and `10.2 m` vertical Art-Moderne pylon fin) and rewarding up close when players walk straight into the checkered terrazzo foyer and onto the varnished maple skating floor.

## Size & siting

- **Overall footprint**: ~`22.8 × 30.8 × 10.2 m` (`x = -11.40 .. +11.40 m`, `z = -15.40 .. +15.40 m`, `y = 0.00 .. 10.20 m`).
- **Orientation**: `+Z` is the highway-strip entrance front (terrazzo plaza, cantilevered trapezoidal marquee, vertical pylon fin, glass-block speed corners); `-Z` is the rear alley/parking exit.
- **Two masses**:
  - **Streamlined Headhouse (`21.6 × 5.8 × 6.8 m`)**: tan-buff Roman brick, deep teal glazed-tile bulkhead, cream terracotta horizontal speedlines, coral accents, and wrap-around corner glass-block windows.
  - **Bowstring-Truss Barrel-Vault Rink Hall (`21.6 × 22.4 × 8.8 m` crown)**: 6-segment standing-seam galvanized metal barrel vault over brick-pilastered side walls with high clerestory ribbon windows and an arched rear semicircular fanlight.

## Access, doors & interior

- **Step-free front entry (`+Z`, `z = +13.20 m`)**: Flush terrazzo entry apron beneath the cantilevered marquee leading through an open `2.80 × 2.50 m` brushed-aluminum double doorway (swung-open glass doors) into the checkered terrazzo foyer.
- **Checkered terrazzo foyer (`z = +7.40 .. +13.20 m`)**: West teal-and-cream skate-rental counter backed by skate cubby racks; east coral-and-cream snack bar counter with blank menu board; wide `6.00 × 3.40 m` central portal opening straight into the rink hall.
- **Skating rink hall (`z = -15.00 .. +7.40 m`)**: Glossy honey-maple hardwood rink floor (`16.8 × 18.2 m`) bordered by a padded teal-and-coral dasher-board rail with wide `2.60 m` skater entry gaps on `+Z` and `-Z`, perimeter spectator aisle with benches, west-side elevated DJ/organ booth, exposed overhead steel bowstring trusses, warm globe pendant lights, and a central hanging chrome mirror ball.
- **Step-free rear exit (`-Z`, `z = -15.00 m`)**: Open `2.40 × 2.40 m` rear doorway under a compact metal canopy onto a flush concrete apron.

## Signs (blank `sign_panel`)

- **Cantilevered marquee fascia**: `9.60 × 0.86 m` blank `sign_panel` on `+Z` front plus `2.00 × 0.86 m` blank side-cheek `sign_panel`s on `-X` and `+X`.
- **Vertical streamlined pylon blade**: twin `0.86 × 3.80 m` blank `sign_panel`s on `-X` and `+X` sides of the `10.2 m` pylon fin (readable up and down the highway strip).
- **Front poster cases**: two `1.10 × 1.60 m` blank `sign_panel` wall frames flanking the front lobby entrance.
- **Interior snack-bar menu board**: `2.60 × 0.64 m` blank `sign_panel` behind the east concession counter.

## Parts & materials

- **Two parts**: `oxgate_roller_rink` (visible mesh) + `solid-colonly` (perimeter walls, headhouse partition leaving `6.0 m` center portal open, counters, dasher boards leaving `+Z`/`-Z` entry gaps open, floor slab, DJ booth).
- **Role palette**: `brick_buff` (tan-buff Roman brick), `terracotta` (cream terracotta speedlines & coping), `teal` (mid-century glazed tile base, marquee fascia, skate counter, dasher panels), `coral` (coral-red streamlined trim, pylon fin, snack counter, padded rail), `chrome` (brushed aluminum mullions, speed rings, door frames, mirror ball), `roof_metal` / `roof_rib` (standing-seam galvanized barrel vault), `glass_block` (aqua glass-block corner windows & clerestories), `glass` (open doors, DJ booth), `terrazzo_a` / `terrazzo_b` (checkered foyer floor), `maple` (varnished honey-maple skating floor), `steel` (overhead bowstring trusses), `lamp` (marquee soffit light strips & interior globe lamps), `sign_panel` (blank marquee, pylon, poster & menu signs).
