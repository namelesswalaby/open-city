# Row 01 · `kit_showroom` (CarDealer · `oxgate_strip_3w`)

- **Cell · scene · child**: `-65,78` · `mods/base/blocks/oxgate_strip_3w.tscn` · `Buildings/CarDealer` (opposite unchanged Gully's reference on `oxgate_strip_3e`)
- **Scene transform**: `Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, -6.0, 0, 0.0)` (local `+Z` front faces world `+X` east toward Elm Street; local `+X` faces world `-Z` north; building origin at world `(-6506.0, 0, 7800.0)`, front glass at world `x = -6496.0`, `46 m` west of Elm Street centerline `x = -6450`)
- **Source**: `art/kit_showroom.py` (git blob `292756bb5c9a8bdf2f3900603ca166db51f813bb`)
- **Reuse count & every use**: **1 live instance** across `mods/` and `tools/`:
  - `mods/base/blocks/oxgate_strip_3w.tscn` (`Buildings/CarDealer`)
  - `tools/make_oxgate_crossroads.py:30` (`"car dealer": ("kit_showroom", 34.0, 20.0, 8.7)`)
  - `art/data/kit_showroom.json`, `mods/base/models/kit_showroom.glb`
- **Live claims / owners**: None conflicting in `NOW.md` (checked before start; `3e` Gully's left untouched).
- **Status**: `staged-trial` (measured plan + minimal finish-only patch verified with `git apply --check`; live `art/kit_showroom.py` and `mods/base/models/kit_showroom.glb` untouched).

## Evidence & Staged Files

- Measured plan & threshold sections: [01-kit_showroom_plan.svg](01-kit_showroom_plan.svg)
- Staged finish-only diff: [01-kit_showroom.patch](01-kit_showroom.patch) (`git apply --check staging/gemini/elm/01-kit_showroom.patch` exits `0` against clean `art/kit_showroom.py`)
- Before / after comparison renders (Blender 5.3.0 EEVEE, `60°` vertical FOV, `1280 × 720` per tile):
  - Road approach & abreast (clear noon + wet night 21:00): [01-kit_showroom_road.jpg](01-kit_showroom_road.jpg)
  - Customer door (`6 m` out & `1 m` inside facing reception, eye `1.65 m`): [01-kit_showroom_door.jpg](01-kit_showroom_door.jpg)
  - Vehicle bay (`(-11.50, 1.25, 18)` -> `-Z`) with Borg 220 centred in portal: [01-kit_showroom_bay.jpg](01-kit_showroom_bay.jpg)

## One Thing to Prove — Verdict & Findings

> *See the vehicle entrance separately from the customer door through the glass. Keep the full Borg route below.*

1. **Before (live `292756bb`)**:
   - The `4.20 × 3.40 m` vehicle bay at `x = -11.50` was marked only by a single flat `0.14 m` cobalt header bar (`z = +10.02`); its jambs used the same `0.10 × 0.14 m` charcoal mullions as every window bay, the stowed sectional overhead door at `y = 4.65` floated with no side guide tracks, and the floor transition across `z = 9.70..10.00` had no steel sill plate or guide markings.
   - Curtain-wall mullions sat `3.5 cm` proud of the glass with no lower window sills or intermediate transom bars; the `2.40 × 2.55 m` customer door leaves lacked pull/push hardware, frame return depth, walk-off mat, or eyebrow soffit lights.
   - Inside at human scale (`1.65 m` eye), the 4 customer chairs (`z = -5.45`) were floating seat cushions with no legs or backrests, and the reception podium (`x = +3.20, z = +4.20`) was a bare walnut box.
   - **Forecourt survey note (`oxgate_strip_3w.tscn`, left untouched)**: `Car1` (`(7.2, 10.8)`, `local x = -10.8`) and `Car5` (`(7.2, 13.5)`, `local x = -13.5`) currently spawn `3.2 m` directly ahead of the `x = -11.50` vehicle bay mouth in the front stock row. Moving/clearing those two forecourt bays (`Bay10`–`Bay11`) is a separate map-layout decision for walaby/Claude; this trial preserves the live `.tscn` and keeps the showroom's own `4.20 × 3.40 m` portal and `33.3 × 13.5 m` open terrazzo route completely clear.
2. **After (`01-kit_showroom.patch` — finish only)**:
   - **Vehicle bay (`x = -11.50`) reads unmistakably from Elm Street and through the glass**: full 3-sided cobalt-steel portal surround strictly outside the `4.20 × 3.40 m` clear opening (inner jamb clearance `4.30 m >= 4.20 m`), twin low charcoal/cobalt bumper bollards outside the jambs (`4.83 m` clear between bollard edges, `1.05 m` spare each side of Borg mirrors), flush brushed-steel sill plate + tapered entry apron (zero wheel catch at `FLOOR_Y = 0.04`), twin flush cobalt wheel-guide stripes on the terrazzo leading to Pad 1, and steel overhead door tracks + ribs tying the stowed `y = 4.65` sectional door down to the lintel.
   - **Customer entrance (`x = 0.0`) reads as a distinct human-scale threshold**: full-depth charcoal door frame return (`2.40 × 2.55 m` preserved), brushed-steel vertical pull handles & `y = 1.05 m` interior push bars, flush aluminum threshold strip + dark walk-off mat, and 5 recessed warm soffit downlights under the `6.40 × 0.72 m` eyebrow canopy.
   - **Curtain-wall depth & roof silhouette**: `0.24 m` deep mullions solidly engaging the `z = 9.85` glass on front and both glazed flanks, continuous `y = 0.30` sills and `y = 3.55` mid-transoms aligned to the bay portal (never crossing either open door), plus flush charcoal parapet and portal-arch coping within the exact `8.65 m` height envelope.
   - **Human contact at counter & desks (`1.65 m` eye / `1.75 m` suit)**: grounded leg frames + upholstered backrests on all 4 sales-desk chairs (preserving exact chair collider positions), desk monitors on all 4 sales desks, and reception podium monitor + brochure rack + warm desk lamp.

## Reproducible Camera & Render Log

- **Renderer**: Blender 5.3.0 `BLENDER_EEVEE` (staged offline proxy; live `mods/base/models/kit_showroom.glb` untouched).
- **Lens & resolution**: `60°` vertical FOV (`sensor_fit = VERTICAL`), `1280 × 720` per comparison tile (`1920 × 1080` Godot pass pending).
- **Context loaded**: `kit_showroom.glb` (before/after), `oxgate_pylon_3w.glb` at local `(-30.0, 0.0, 32.8)` (`+90°` Y), `borg_220.glb` centred at local `(-11.50, 0.04, 10.60)` facing `-Z` in Bay shot.
- **Exact camera coordinates** (local `kit_showroom` game metres `(lx, ly, lz)` -> world `(-6506 + lz, ly, 7800 - lx)`):
  - `road40_noon`: local `(32.0, 1.25, 42.0)` -> look `(-3.0, 3.2, 8.0)` | world `(-6464.0, 1.25, 7768.0)` -> `(-6498.0, 3.2, 7803.0)` (clear noon)
  - `road_abreast_noon` & `road_abreast_rain21`: local `(-4.0, 1.25, 36.0)` -> look `(-4.0, 3.2, 8.0)` | world `(-6470.0, 1.25, 7804.0)` -> `(-6498.0, 3.2, 7804.0)` (clear noon & wet night 21:00)
  - `door_out_noon`: local `(0.0, 1.65, 16.0)` -> look `(0.0, 1.55, 4.0)` | world `(-6490.0, 1.65, 7800.0)` -> `(-6502.0, 1.55, 7800.0)`
  - `door_in_noon`: local `(0.0, 1.65, 9.0)` -> look `(2.2, 1.20, 3.8)` | world `(-6497.0, 1.65, 7800.0)` -> `(-6502.2, 1.20, 7797.8)`
  - `bay_borg_noon`: local `(-11.50, 1.25, 18.0)` -> look `(-11.50, 1.30, 2.0)` | world `(-6488.0, 1.25, 7811.5)` -> `(-6504.0, 1.30, 7811.5)`

## Cost & Metrics Comparison

| Metric | Before (live `292756bb`) | After (`01-kit_showroom.patch`) | Delta |
|---|---:|---:|---:|
| Seen triangles (`kit_showroom`) | 1,344 | 2,460 | +1,116 |
| Collider triangles (`solid-colonly`) | 756 | 756 | 0 |
| Total triangles | 2,100 | 3,216 | +1,116 |
| Far / LOD triangles | Single mesh (no far LOD) | Single mesh (no far LOD) | Unchanged |
| Surfaces / materials (`kit_showroom`) | 17 | 17 | **0** |
| GLB mesh storage (bytes) | 125,272 | 185,436 | +60,164 (+58.8 KB) |
| New texture storage (bytes) | 0 | 0 | **0** |
| Bounding box `size_m` (X × Z × Y) | `34.16 × 20.72 × 8.65 m` | `34.08 × 20.75 × 8.65 m` | Height & footprint preserved |
| Godot draw calls (paused view / street) | *Missing* | *Missing* | Needs Godot capture |
| Godot GPU ms (paused view / street) | *Missing* | *Missing* | Needs Godot capture |
| Godot live frame time | *Missing* | *Missing* | Needs Godot capture |

## Missing Checks (Explicitly Reported)

- **Live Godot 4.7.2 before/after captures (`1920 × 1080`, seed `402`, clear noon & rainy `21:00`, plus turning toward `oxgate_strip_3e` Gully's reference)**: Not run in this staging worktree (no `.godot/` import cache in this worktree, and live `art/kit_showroom.py` + `mods/base/models/kit_showroom.glb` must stay untouched).
- **Godot runtime metrics**: Draw calls, paused GPU ms, repeated-street GPU ms, live frame time, LOD/flicker check in motion.
- **Interactive play check**: Driving Borg 220 across the sill and back out (after clearing forecourt `Car1`/`Car5` if testing straight approach), walking customer threshold, and testing seat contact on the 4 sales-desk chairs against the `human_rig` (`Windows 407`).

## Next Action

Claude verifies source blob `292756bb`, applies `staging/gemini/elm/01-kit_showroom.patch` once in an integration checkout, rebuilds `kit_showroom.glb`, captures the matching Godot before/after noon + rainy 21:00 views (with `3e` reference, draw calls, GPU ms, and Borg drive-in check), and presents to walaby for verdict before propagating any detail to Rows 02–14.
