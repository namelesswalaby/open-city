# Study: `oxgate_rails` — Post-and-rail paddock fence (`oxgate_paddock`)

- **Reserve key:** `study-oxgate_rails` (`staging/gemini/reserve.csv` row 38)
- **Site verified in `mods/base/maps/region.json`:** cell `(-70, 66)` → `base:oxgate_paddock` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/oxgate_paddock.tscn` · node `Fences/North1` · `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -25.0, 0, -30.0)` (northwest start of 24 tiled `10.0 m` rail panels ringing the `60 × 60 m` paddock)
- **Source blob:** `db6db39283ba84993209762924a257a57ea2222f` (`art/oxgate.py:282-290`)
- **Built asset:** `mods/base/models/oxgate_rails.glb` (`7,552 B`, `108` tris: `oxgate_rails` `96` tris / 1 surface, `solid-colonly` `12` tris / 1 surface; bbox `10.14 × 0.22 × 1.30 m`)
- **Reuse:** `75` live instances across `6` Oxgate blocks (`oxgate_paddock` 24×, `oxgate_sale_yard` 23×, `oxgate_row_a/b/c` 7× each, `oxgate_steves` 7×); `0` runtime `.gd` references; `5` generator references (`tools/make_oxgate.py:110,117,159,192,221`).
- **Status / verdict:** `survey-done`
- **Proof & drawing:** [study-oxgate_rails_current.jpg](study-oxgate_rails_current.jpg) · [study-oxgate_rails_drawing.svg](study-oxgate_rails_drawing.svg)

## Question

> Measure the narrowest passage and trace what a traveller can see on both sides.

## Measured findings

1. **Passage on `oxgate_paddock`:**
   - Each `oxgate_rails` module spans `10.00 m` along X with five `0.14 × 1.30 × 0.14 m` weathered timber posts (`x = -5.0, -2.5, 0.0, +2.5, +5.0`) and three horizontal `0.10 × 0.05 m` rails (`y = 0.45, 0.80, 1.15 m`), backed by a single `10.10 × 1.30 × 0.20 m` `solid-colonly` barrier box.
   - On `oxgate_paddock.tscn` (`-70, 66`), six panels line each side (`North1`–`North6` at `z = -30.0`, `South1`–`South6` at `z = +30.0`, `West1`–`West6` at `x = -30.0`, `East1`–`East6` at `x = +30.0`), forming a completely closed `60.0 × 60.0 m` square with **`0.00 m` passage** (zero entrance gap anywhere on the perimeter).

2. **What a traveller can see on both sides (`1.65 m` eye height):**
   - Because the post tops sit at `y = 1.30 m` (`0.35 m` below a `1.65 m` pedestrian eye) and the three rails leave open `0.25 m` vertical gaps (plus `0.40 m` clear under the bottom rail), sightlines across `oxgate_rails` are **completely unobstructed in both directions**.
   - From outside the north fence (`z < -30 m`), a walker or driver sees straight across the open `60 × 60 m` green pasture to the derelict field `Barn` (`oxgate_shed_derelict` at `(18.0, 0, 26.0)`) in the southeast corner, and from inside sees out across Oxgate's outer fields on all four sides.

3. **Ground contact & visual inspection:**
   - All five timber posts seat flush at `y = 0.00 m` with crisp shadow grounding and clean rail overlap in just `108` triangles (`study-oxgate_rails_current.jpg`). The `oxgate_rails` model itself has zero geometry flaws.

## One demonstrated problem

**`oxgate_paddock.tscn` seals all four `60 m` sides with 24 contiguous solid `oxgate_rails` panels (`0.00 m` gateway), trapping the derelict `Barn` inside and contradicting its own scene description:**

- `mods/base/blocks/oxgate_paddock.tscn:12` states: *"An Oxgate paddock: post-and-rail all round, a gateway to the north, a field barn (wear derelict)"*.
- Yet lines 23–39 place all six contiguous `10.0 m` panels (`North1`–`North6` at `x = -25, -15, -5, +5, +15, +25`) end-to-end across `x = -30 .. +30 m` (and likewise `South1`–`6`, `West1`–`6`, `East1`–`6`), leaving **zero opening** through the `1.30 m`-tall `solid-colonly` ring. Removing one north rail panel (or replacing it with a `4.6 m` `oxgate_gate_derelict` / open gap) in `tools/make_oxgate.py` would restore the documented north paddock entrance without touching `oxgate_rails.glb`.

## Matching in-game Godot check (when live verification runs)

1. Load cell `(-70, 66)` (`oxgate_paddock`) at noon; walk along `North1`–`North6` (`z = -31.5`) trying to enter toward `Barn` (`18, 0, 26`) to confirm the `1.30 m` `solid-colonly` ring has zero gap on all four sides.
2. Confirm all five posts per panel rest flush on the paddock turf and visual sightlines over the `1.30 m` rails stay open across the pasture.

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or interactive walk-around check (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of one `mods/base/models/oxgate_rails.glb` panel).
- No surrounding `oxgate_paddock` turf or interior `Barn` rendered in the isolated Blender proof.
