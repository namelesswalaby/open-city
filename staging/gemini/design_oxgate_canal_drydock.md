# `oxgate_canal_drydock` — Oxgate 1849 Canal Dry Dock & Trailhead Overlook

## Already there
Checked `mods/base/models/` (`oxgate_*`, 109 models), `docs/towns/oxgate.md`, `tools/plan_oxgate_downtown.py`, and `staging/gemini/models.md`:
- **Existing Oxgate riverside / park models:** `oxgate_bandshell`, `oxgate_boatyard_store`, `oxgate_park_shelter`, `oxgate_river_warehouse`, `kit_boat_ramp`.
- **Town plan (`docs/towns/oxgate.md:61`, item 9):** *"1849 · The canal, filled in long ago: its line along the bank is a trail from the north side into the riverside park, a dry dock's site marked."*
- **Gap:** No canal dry-dock ruin or canal-trail landmark exists anywhere in the repository.

## Why it exists
Marks the historic 1849 Oxgate canal dry dock along the filled-in canal trail entering Riverside Park (`docs/towns/oxgate.md` item 9) — giving walkers and cyclists a recognizable limestone masonry ruin, walkable keel-block basin, timber footbridge, and shaded interpretive overlook.

## Size & Footprint
- **Overall footprint:** `20.4 × 20.8 m` (`x ∈ [-10.2, +10.2]`, `z ∈ [-10.4, +10.4]`), height `3.6 m` to the trailhead shelter ridge (`+Z` riverside park front, `-Z` north canal trail approach, origin cleanly on ground `y = 0.00 m` with no terrain cut required).
- **1849 Cut-Limestone Dry-Dock Basin (`x ∈ [-4.6, +4.6]`, `z ∈ [-10.0, +10.0]`):** Parallel stepped limestone altar walls (`1.45 m` high with dressed coping & 4 cast-iron mooring bollards), north arched drainage-culvert headwall with iron grate, compacted gravel floor holding 5 weathered oak shipwright keel blocks, south angled weathered-oak lock-gate stubs with iron pintles & balance beams, and a cast-iron capstan winch on the SE quay.
- **Overlook Footbridge (`z ∈ [-1.5, +1.5]`, `x ∈ [-10.0, +10.0]`):** Walkable `2.80 m` wide cedar plank footbridge with dark-green steel truss railings (`1.05 m` high) spanning across the dry dock, climbed on both east and west banks by gentle sloped timber approach ramps (`y = 0.04 → 1.55 m`).
- **SW Interpretive Trailhead Shelter (`x ∈ [-9.6, -5.8]`, `z ∈ [+4.4, +7.2]`):** Heavy-timber gable pavilion (`3.8 × 2.6 m`, dark standing-seam roof `3.6 m` peak) sheltering a slanted historic plaque stand, grounded oak-and-iron bench, and 3-loop bike hitch rack.

## Doors, Access & Walkability
- **Open ground-level basin entry (`+Z`):** `4.2 m` clear walk between the south lock-gate stubs straight into the dry-dock basin (`FLOOR_Y = 0.04 m`) around the 5 oak keel blocks.
- **Walkable overlook bridge:** Continuous sloped west and east timber ramps connect grade cleanly over the `1.45 m` limestone dock walls across the span.

## Parts & Blank Signs
- **Parts (2):** `oxgate_canal_drydock` (visual mesh) + `solid-colonly` (limestone walls, headwall, lock-gate stubs, keel blocks, capstan, footbridge deck/ramps/railings, shelter posts, bench, bike rack & marker post; basin walkway and bridge span clear).
- **Blank `sign_panel` faces (no text):**
  1. SW shelter slanted historic canal-map plaque (`1.50 × 0.85 m`, `+Z`, tilted toward viewer).
  2. SE freestanding cast-iron riverside historic marker (`0.96 × 0.72 m`, `+Z`, at `x = +6.6, z = +8.8`).
- **Triangle budget:** `<= 5,500` total (`<= 4,200` visual).
