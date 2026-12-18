# Reserve Survey — `study-pharma_gatehouse`

- **Work key**: `study-pharma_gatehouse` (Reserve index row 87)
- **Live anchor verified**: cell `-7,-81` · block `base:wendwater_e1` (`region.json` turn `0`) · scene [`mods/base/blocks/wendwater_e1.tscn`](../../mods/base/blocks/wendwater_e1.tscn) · node `Gatehouse1` (`transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -2.0, 0, 30.0)`)
- **Model & source**: `mods/base/models/pharma_gatehouse.glb` · [`art/pharma_works.py`](../../art/pharma_works.py) (lines 265–282) · git blob `bf1c1289768f374f97e917aae8b02a557e56bd59`
- **Mesh footprint**: `19,104 B` · `252` triangles (`pharma_gatehouse` `168` tris / 7 materials + `solid-colonly` `84` tris covering the concrete plinth, hut dado, hut glazing, and all four `0.30 × 5.00 × 0.30 m` canopy steel columns) · bounds `16.80 × 7.00 × 5.40 m`
- **Reuse & references**: `2` live instances (`wendwater_e1.tscn`, `wendwater_i1.tscn`); zero GDScript node-name references.
- **Proofs**: [current view](study-pharma_gatehouse_current.jpg) · [measured drawing](study-pharma_gatehouse_drawing.svg)
- **Verdict**: `keep` (clean `6 × 4 m` glazed gatehouse paired with a `12 × 7 m` sheltered vehicle canopy on four grounded steel columns giving `10.70 m` clear width and `4.70 m` headroom over the gate lane)

## Direct answer to the Reserve question

> *Measure the narrowest passage and trace what a traveller can see on both sides.*

- **Narrowest passage**: `pharma_gatehouse` pairs a `6.00 × 4.00 × 3.35 m` glazed gate hut (`x = -3.0..+3.0, z = -4.0..0.0`) with a `12.00 × 7.00 m` lane canopy (`x = +1.5..+13.5, y = 5.00..5.40 m`) carried on four `0.30 × 0.30 m` solid steel columns at `x = +2.0, +13.0` and `z = -5.0, +1.0`. The clear drive-through width between the inner edges of the canopy columns is **`10.70 m`** (`x = +2.15..+12.85 m`), and the narrowest pinch between the hut's east plinth (`x = +3.20 m`) and the east columns (`x = +12.85 m`) is **`9.65 m` clear** — easily fitting two passing `2.55 m` `pharma_trailer` rigs (`4.55 m` spare width) under **`4.70 m` clear vertical headroom** beneath the front teal fascia (`y = 4.70..5.00 m`, `0.70 m` clear above a `4.00 m` trailer).
- **Sightlines on both sides at `1.65 m` eye height**: On `wendwater_e1.tscn`, `Gatehouse1` stands `10.0 m` north of the `20.0 m`-wide fence gap (`Fence5` ends at `x = 0.0`, `Fence6` starts at `x = +20.0`, `z = +40.0`). Approaching from the south works road, the traveller sees clearly through the `9.65 m`-wide open canopy portal past `Barrier1` (`x = +1.6, z = +26.0`) directly into the Wendwater pharmaceutical campus, and through the hut's `1.70 m`-tall glazing (`y = 1.20..2.90 m`) across the guard station on the west flank.

## One thing worth keeping

- **Generous grounded industrial canopy architecture**: Seating the concrete hut plinth and all four `5.00 m` canopy columns flush at `y = 0.00` with clean column-to-fascia alignment and a `9.65 × 4.70 m` unobstructed vehicle portal gives both Wendwater gates a crisp, modern laboratory threshold at `252` triangles.

## Matching in-game check (Godot)

- Teleport to cell `-7,-81` (`wendwater_e1`), walk north through the `z = +40` perimeter fence opening under `Gatehouse1` `(-2, 0, 30)` at `1.65 m` eye height to confirm all four canopy columns and the hut plinth ground flush at `y = 0.00`, the teal fascia clears `4.70 m`, and sightlines open cleanly into the works.

## Missing evidence

- No live Godot in-engine screenshot of `wendwater_e1` was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/pharma_gatehouse.glb`, `art/pharma_works.py`, and `mods/base/blocks/wendwater_e1.tscn`.
