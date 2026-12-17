# Study: `kit_bandstand` — Octagonal park bandstand (`oxgate_flats_soda_0`)

- **Reserve key:** `study-kit_bandstand` (`staging/gemini/reserve.csv` row 23)
- **Site verified in `mods/base/maps/region.json`:** cell `(-80, 97)` → `base:oxgate_flats_soda_0` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/oxgate_flats_soda_0.tscn` · node `Buildings/Bandstand` · `Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, 0.0, 0, 0.0)` (rotated `180°` at the park centre so local `+Z` front steps face due North `-Z`)
- **Source blob:** `584d224c362e7824ec5d6b191e0b5e342f20fb87` (`art/kit_bandstand.py`)
- **Built asset:** `mods/base/models/kit_bandstand.glb` (`198,468 B`, `3,596` tris: `kit_bandstand` `2,962` tris / 9 surfaces, `solid-colonly` `634` tris / 1 surface; bbox `9.30 × 10.09 × 8.25 m`)
- **Reuse:** `1` live instance (`oxgate_flats_soda_0.tscn`); `0` runtime `.gd` references; `2` layout references (`tools/make_oxgate_flats.py:53,282`).
- **Status / verdict:** `survey-done`
- **Proof & drawing:** [study-kit_bandstand_current.jpg](study-kit_bandstand_current.jpg) · [study-kit_bandstand_drawing.svg](study-kit_bandstand_drawing.svg)

## Question

> Locate the public approach or operating point and measure its tightest clearance at human height.

## Measured findings

1. **Public approach on `oxgate_flats_soda_0`:**
   - The bandstand sits at the exact intersection `(0, 0, 0)` of four `2.50 m`-wide park walks (`PathN`, `PathS`, `PathW`, `PathE`, each ending `4.60 m` from origin) surrounded by a `11.0 m` tree-clear circle and 8 benches.
   - Because `Bandstand` is rotated `180°`, its sole open stair face (`local +Z = +4.00 .. +5.40 m`) faces due North (`block z = -4.00 .. -5.40 m`), docking squarely onto `PathN` (`z = -39.0 .. -4.60 m`). Pedestrians approaching along `PathS`, `PathW`, or `PathE` meet closed spindle balustrades and walk around the `9.3 m` drum onto `PathN` to ascend.

2. **Tightest clearance at human height (`1.65 m` eye / `1.75 m` tall):**
   - **Horizontal stair clearance:** five stained-oak steps (`2.86 m` wide, `0.28 m` treads × `0.18 m` risers up to `FLOOR_Y = 0.90 m`, oak deck `+0.928 m`) sit between two limestone cheek walls at `x = ±1.56 m` (`0.28 m` body / `0.34 m` cap), giving **`2.78 m` clear width** between the inner stone cap edges (`x = ±1.39 m`) and `2.91 m` clear between the two front octagon post pedestals (`x = ±1.565 m`, `0.22 m` square).
   - **Vertical headroom:** `2.80 m` clear under the perimeter frieze (`EAVE_Y - 0.22 = 3.73 m` above `+0.93 m` deck) and **`2.18 m` clear** under the central hanging brass globe lamp (`y = 3.11 m` bottom, `0.43 m` spare above a `1.75 m` person).
   - **Ground contact:** the octagonal limestone drum extends `-0.40 m` below grade (`-0.40 .. +0.90 m`), and the five solid steps + cheek walls sit flush at `y = 0.00 m`.

## One demonstrated problem

**Stair cheek walls stay flat at full stage height (`+0.94 m`), lifting the stair handrails to eye/neck height (`1.70 m` above grade) with zero spindles underneath** (`art/kit_bandstand.py:111-117`, visible in panel 2 of [study-kit_bandstand_current.jpg](study-kit_bandstand_current.jpg)):

- Both flanking limestone cheek walls are level `0.90 m`-tall boxes (`cap y = 0.94 m`) all the way out to the bottom step (`z = +5.40`), and the front turned newel posts sit on top of those full-height walls (`y = 0.94 .. 1.88 m`).
- The handrail beam (`b.beam((sx, FLOOR_Y + 0.88, 3.78), (sx, 0.94 + 0.76, 5.32), ...)`) therefore runs nearly horizontal from `y = 1.78 m` to `y = 1.70 m` — **1.52 m above the first tread** (`1.70 m` above grade, right at eye/chin level for a `1.75 m` walker instead of a grippable `~1.05 m` stair rail) — and leaves an open `1.40 m` horizontal bar with no spindles or lower rail between the newel post and the front octagon post.
- Stepping or sloping the cheek walls down along the stair pitch so the newels stand on the lower step/grade and the handrail slopes down to `~0.95–1.05 m` at the foot (matching the spindle balustrade rhythm) will fix both ergonomics and visual proportion without narrowing the `2.78 m` walk clearance.

## Matching in-game Godot check (when live verification runs)

1. Load cell `(-80, 97)` (`oxgate_flats_soda_0`) at noon and rain-21; approach along `PathN` (`0, 0, -10`), stand at the bottom step (`0, 0, -5.6`) at `1.65 m` eye height to confirm the `1.70 m` handrail visually cuts across eye level, and climb the five `0.18 m` risers onto the `+0.93 m` stage to verify smooth collider stepping.
2. Check that the `PathS`/`PathW`/`PathE` endpoints (`4.60 m` from origin) meet the closed octagonal limestone drum cleanly with no floating corners.

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or interactive walk-through check (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of `mods/base/models/kit_bandstand.glb`).
- No surrounding `oxgate_flats_soda_0` park walks (`PathN`/`S`/`E`/`W`), benches, or oak/poplar scatter rendered in the isolated Blender proof.
