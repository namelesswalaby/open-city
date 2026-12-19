# Design Sheet: `oxgate_veterinary` (1952 Oxgate County Veterinary Clinic & Large-Animal Barn)

## Already there (Oxgate)
- **Models (`art/data/oxgate_*.json`, 118 files)**: includes `oxgate_sale_ring`, `oxgate_silo`, `oxgate_coop_store`, `oxgate_implement_dealer`, `oxgate_fair_barn`, `oxgate_clinic`, `oxgate_hospital`, `oxgate_rec_hall`, `oxgate_armory`, `oxgate_market_house`, `oxgate_lumber_yard`, `oxgate_grain_elevator`, and all town civic, rail, glassworks, campus, and strip buildings.
- **Canonical lore (`mods/base/lore/city.md:675-689`, `docs/towns/oxgate.md`)**: Oxgate is an Indiana cattle-market and Sale Yard county seat ("Sales every second Thursday", Yard End co-op, fairgrounds barn, surrounding farms). While human medical care (`oxgate_clinic`, `oxgate_hospital`) exists, Oxgate has no **County Veterinary Clinic & Large-Animal Barn**.

## Why it exists
Built beside Yard End in 1952 to serve both Oxgate's Thursday livestock sales and surrounding county farms alongside town pet owners: a clean mid-century block-and-brick small-animal clinic attached directly to a bright, washable drive-through large-animal examination barn.

## Footprint, doors, bays & parts
- **Overall footprint**: `19.20 m` wide (X, `x = -9.60 .. +9.60 m`) × `12.80 m` deep (Z, `z = -5.80 .. +7.00 m` including clinic entry canopy) × `8.95 m` tall to louvered barn ventilator cupola.
- **West Clinic Wing (`x = -9.60 .. -0.60 m`, `z = -5.40 .. +5.40 m`)**:
  - 1952 Midwest cream-painted concrete block over a `1.10 m` red-brick wainscot base, low-pitched overhanging dark-shingle gable roof (`5.55 m` ridge), and a `1.60 m` projecting teal-fascia `+Z` entry canopy on steel columns.
  - Step-free open `+Z` clinic double doorway (`1.80 × 2.30 m` at `x = -5.10 m`), matching rear staff door on `-Z` (`1.20 × 2.20 m`), wide aluminum-framed waiting-room display windows, and an interior connecting doorway (`1.40 × 2.25 m`) straight into the east barn.
  - Walkable terrazzo interior with oak reception counter, two waiting benches, stainless-steel examination table, medicine cabinet, and ceiling light panels.
- **East Large-Animal Barn (`x = -0.60 .. +8.60 m`, `z = -5.40 .. +5.40 m`)**:
  - Clean white vertical timber siding over a concrete foundation curb beneath a steep galvanized standing-seam gable roof (`7.90 m` ridge) topped by a louvered white roof cupola (`8.95 m`).
  - Wide step-free drive-through stock-trailer portals on BOTH `+Z` and `-Z` (`3.80 × 3.40 m`, centered at `x = +4.00 m`, clear for Borg 220 & livestock trailers) flanked by swung-open X-braced teal barn doors.
  - Walkable concrete barn floor with galvanized steel livestock examination squeeze-chute rails & holding pen along the east wall, steel outdoor tie-rail outside the east wall (`x = +9.30 m`), and hanging high-bay barn lamps.
- **Signs (blank)**: Blank framed clinic fascia sign (`sign_panel`, `5.20 × 0.72 m`) on the `+Z` clinic canopy + blank white-framed freestanding roadside clinic sign (`sign_panel`, `2.00 × 1.00 m`) at the front-west corner (`x = -8.20, z = +6.55`).
- **Parts & collision**: 2 parts (`oxgate_veterinary` + `solid-colonly`), target `<= 4,500` triangles.

Next: `art/oxgate_veterinary.py`.
