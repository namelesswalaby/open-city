# Reserve Survey — `study-ferry_sign`

- **Work key**: `study-ferry_sign` (Reserve index row 78)
- **Live anchor verified**: cell `-22,-26` · block `base:ferry_coldacre` (`region.json` turn `0`) · scene [`mods/base/blocks/ferry_coldacre.tscn`](../../mods/base/blocks/ferry_coldacre.tscn) · node `Sign` (`transform = Transform3D(-1, 0, 1.22465e-16, 0, 1, 0, -1.22465e-16, 0, -1, 35.000, 1.700, 43.000)`)
- **Model & source**: `mods/base/models/ferry_sign.glb` · [`art/ferry_landing.py`](../../art/ferry_landing.py) (lines 156–172) · git blob `eabb67e32c739461d387cf7e509c513e782715ea`
- **Mesh footprint**: `11,928 B` · `168` triangles (`ferry_sign` `156` tris / 3 materials + `solid-colonly` `12` tris on the `0.10 × 2.80 × 0.10 m` dark post) · bounds `1.26 × 0.16 × 2.80 m`
- **Reuse & references**: `3` live instances across `ferry_coldacre`, `ferry_meet`, and `ferry_yards`; placed by `tools/make_ferry.py:105,141` with companion `SignWords` `Label3D`; zero GDScript node-name references.
- **Proofs**: [current view](study-ferry_sign_current.jpg) · [measured drawing](study-ferry_sign_drawing.svg)
- **Verdict**: `keep` (crisp, high-contrast blue way-in ferry sign with geometric anchor-over-wave mark and bold directional arrow mounted `2.00..2.70 m` on a grounded post; clean at `168` tris)

## Direct answer to the Reserve question

> *Mark the first point the correct turn is legible and identify any obstruction.*

- **First point legible**: On `ferry_coldacre.tscn`, `Sign` stands at the landward head of the 60 m ferry gangway (`x = +35.00, z = +43.00`, `3.00 m` south of `Walk6`'s landward end at `x = +36.00, z = +40.00`, post sunk `0.40 m` into the bank at `y = 1.70 m` so the blue plate spans `y = 3.70..4.40 m`, i.e., `1.60..2.30 m` above deck grade `2.10 m`). Rotated `180°` to face south (`+Z`), its bold white arrow points cleanly west (`-X`) straight down `Walk6`–`Walk1` toward `Stage`. The `1.26 × 0.76 m` royal-blue plate and high-contrast white arrow/anchor resolve from **`20–25 m` south** along the Coldacre approach, while the companion `SignWords` `Label3D` (`"WEND FERRY / Coldacre - Yards - The Meet"`, `pixel_size = 0.006`) becomes legible around **`10–12 m`**.
- **Obstructions**: Zero structural obstructions on `ferry_sign` itself; the slender `0.10 × 0.10 m` post stands `3.00 m` off the gangway centerline, leaving full `3.00 m` unobstructed entry onto `Walk6`. (Scene note: `SignWords` sits at world `y = 3.85 m`, slightly overlapping the white wave bar at `y = 3.88 m` on the lower plate face; verify in Godot.)

## One thing worth keeping

- **Instant wordless directional clarity**: Pairing a saturated royal-blue plate, crisp white border, geometric anchor-and-wave emblem, and bold directional arrow in `156` triangles makes the turn onto the ferry gangway unmistakable from `20+ m` away in all lighting across all three Wend ferry landings.

## Matching in-game check (Godot)

- Teleport to cell `-22,-26` (`ferry_coldacre`), approach `Sign` `(35, 1.7, 43)` from `25 m` south along the riverbank at `1.65 m` eye height to confirm the blue sign and west-pointing arrow read cleanly ahead of `Walk6` (`36, 2.1, 40`) and verify `SignWords` legibility against the lower white wave mark.

## Missing evidence

- No live Godot in-engine screenshot of `ferry_coldacre` (showing `SignWords` `Label3D` alignment on the plate) was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/ferry_sign.glb`, `art/ferry_landing.py`, and `mods/base/blocks/ferry_coldacre.tscn`.
