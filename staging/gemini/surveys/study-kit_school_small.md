# Study: `kit_school_small` — Two-storey brick neighbourhood school (`oxgate_flats_lime_0`)

- **Reserve key:** `study-kit_school_small` (`staging/gemini/reserve.csv` row 31)
- **Site verified in `mods/base/maps/region.json`:** cell `(-80, 92)` → `base:oxgate_flats_lime_0` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/oxgate_flats_lime_0.tscn` · node `Buildings/School` · `Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, 0.0, 0, -10.5)` (rotated `180°` so local `+Z` limestone street portal faces due North `-Z` onto Lime Street, and local `-Z` rear gym door faces due South `+Z` onto the schoolyard)
- **Source blob:** `9471df2e32a40a7202225d26ec257510dbd83cef` (`art/kit_school_small.py`)
- **Built asset:** `mods/base/models/kit_school_small.glb` (`511,284 B`, `9,236` tris: `kit_school_small` `6,596` tris / 16 surfaces, `solid-colonly` `2,640` tris / 1 surface; bbox `54.54 × 37.05 × 14.75 m`)
- **Reuse:** `1` live instance (`oxgate_flats_lime_0.tscn`); `0` runtime `.gd` references; `2` layout references (`tools/make_oxgate_flats.py:37,281`).
- **Status / verdict:** `survey-done`
- **Proof & drawing:** [study-kit_school_small_current.jpg](study-kit_school_small_current.jpg) · [study-kit_school_small_drawing.svg](study-kit_school_small_drawing.svg)

## Question

> Locate the public approach or operating point and measure its tightest clearance at human height.

## Measured findings

1. **Public approach on `oxgate_flats_lime_0`:**
   - **Street front (north, block `-Z`):** `SchoolWalk` (`3.00 × 10.00 m` at `(0, 0, -34.0)`, spanning `z = -39.0 .. -29.0`) connects Lime Street's sidewalk straight through a dedicated `8.0 m` tree-clear gap (`[-4, -39, 4, -29]`) directly to the bottom of the school's four front limestone steps (`local z = +18.50` → block `z = -29.0`, `0` gap).
   - **Schoolyard rear (south, block `+Z`):** `YardPath` (`3.00 × 5.00 m` at `(0, 0, +10.5)`, spanning `z = +8.0 .. +13.0`) links the rear four concrete gym steps (`local z = -18.50` → block `z = +8.0`, `0` gap) cleanly onto the `44.0 × 18.0 m` asphalt playground `Yard` (`z = +13.0 .. +31.0`).

2. **Tightest clearance at human height (`1.65 m` eye / `1.75 m` tall):**
   - **Front limestone street portal (`local z = +16.50`):** `4.80 m`-wide 4-step stone stair (`0.30 m` treads × `0.18 m` risers up to `FLOOR_Y = 0.72 m`) rising to an open `2.80 × 2.70 m` doorway with inward-swung `0.07 m` double `door` leaves (`x = ±1.32 m`), giving **`2.57 m` clear walk-in width × `2.70 m` height**.
   - **Interior straight-through route:** `4.00 m`-wide locker-lined terrazzo classroom corridor (`z = +6.40..+10.60`), `4.00 × 2.90 m` open plaster archway into the `26.0 × 17.8 m` maple-floored gymnasium/assembly hall.
   - **Tightest public opening — Rear schoolyard exit (`local z = -17.30`):** `2.40 × 2.50 m` doorway with inward-swung `0.07 m` `door` leaves (`x = ±1.12 m`), leaving **`2.17 m` clear width × `2.50 m` height**, stepping down four `3.40 m`-wide concrete steps (`0.72 m` drop) onto `YardPath`.
   - **Ground contact:** limestone plinths beneath both the classroom bar, front porch, rear gym wing, and NW boiler chimney extend `-0.45 m` below grade (`y = -0.45 .. +0.72 m`).

## One demonstrated problem

**Both 4-step public stairs (`0.72 m` rise) lack handrails, and raw `30 cm` red-brick jamb strips sit unframed inside the front limestone portal** (`art/kit_school_small.py:131-147, 209-211`, confirmed in panel 2 of [study-kit_school_small_current.jpg](study-kit_school_small_current.jpg)):

1. **Missing stair handrails front & rear:** the `4.80 m`-wide front limestone stair (`4 × 18 cm` risers) sits between two low `1.18 m` cheek piers `4.80 m` apart with **zero handrails** (neither edge rails nor a central grip rail for schoolchildren), and the `3.40 m`-wide rear concrete schoolyard stair has neither cheek walls nor handrails at all.
2. **Unframed brick reveal inside the classical limestone portal:** the two flanking limestone pilasters (`x = ±2.25`, inner face `±1.70 m`) stop `30 cm` outboard of the `2.80 m` doorway (`±1.40 m`), leaving raw red-orange brick strips up both jambs of the doorway and transom (`y = 0.72..4.27 m`) with zero painted `trim` vertical casings — even though the horizontal transom bar (`y = 3.54 m`) is painted `trim`. Adding vertical `trim` door/transom jamb casings plus iron handrails on both 4-step flights will resolve both civic-building cues cleanly.

## Matching in-game Godot check (when live verification runs)

1. Load cell `(-80, 92)` (`oxgate_flats_lime_0`) at noon and rain-21; walk south from Lime Street up `SchoolWalk` (`0, 0, -34`), climb the 4 front stone steps, walk through the terrazzo foyer, `4.00 m` gym archway, and maple gym floor, and exit down the 4 rear concrete steps onto `YardPath` and `Yard` to confirm smooth stair collider traversal and clear sightlines.
2. Inspect the front limestone portal at `1.65 m` eye height (`0, 0, -31.5`) to confirm the exposed `30 cm` red brick jamb strips and verify game recolouring swaps `trim` and `door` cleanly.

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or interactive walk-through check (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of `mods/base/models/kit_school_small.glb`).
- No surrounding `oxgate_flats_lime_0` `SchoolWalk`, asphalt playground `Yard`, or flanking street trees rendered in the isolated Blender proof.
