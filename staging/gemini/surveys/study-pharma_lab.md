# Reserve visual planning study: `pharma_lab`

## Verified placement & source
- **Reserve row:** `#143` · `study-pharma_lab`
- **Anchor:** cell `-8,-81` (`mods/base/maps/region.json` → `base:wendwater_d1`, `turn 0`), node `Lab1` in [wendwater_d1.tscn](../../../mods/base/blocks/wendwater_d1.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.0, 0, 28.0)` (local `+Z` canopy & WENDWATER fascia face south toward the campus spine)
- **Source script:** [art/pharma_works.py](../../../art/pharma_works.py#L186-L212) (blob `bf1c1289`)
- **Reuse:** `1` live instance (`wendwater_d1.tscn`); `0` script/tool refs.
- **Measured mesh (`mods/base/models/pharma_lab.glb`):** `1,452` triangles (`1,440` seen, `12` `solid-colonly`), `86,160` bytes, bounds `50.20 × 16.20 × 24.89 m` (`X × Y × Z`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** Visitors approach the centered `+Z` white entry canopy (`10.00 m` wide × `4.80 m` deep, soffit at `y = 3.45 m`) supported by two `0.25 m` steel columns at `x = ±4.60, z = +4.40` (`8.95 m` clear between columns, `3.45 m` clear headroom — well above the `0.70 × 1.80 m` player).
- **Tightest clearance at human height (`1.75 m`):** Closed exterior lab building (`solid-colonly` is one `50 × 13.4 × 20 m` box behind `z = 0.00`). Under the canopy, players walk straight up to the `8.0 × 3.2 m` glass sheet at `z = +0.40`.

## Demonstrated problem (`survey-done`)
**The `8.0 × 3.2 m` glazed entrance sheet stands `0.40 m` detached in front of the solid white wall with open side ends and a `25 cm` air gap below the canopy soffit** ([art/pharma_works.py](../../../art/pharma_works.py#L192), [L202-L205](../../../art/pharma_works.py#L202-L205)):
- Matching `mrmc_office` (`#124`), line 202 places `b.box((0, 1.6, 0.4), (8.0, 3.2, 0.1), m["glass"])` (`z = +0.35..+0.45 m, y = 0.00..3.20 m`) freestanding `35 cm` clear in front of the `z = 0.00` white wall, with **no side returns** closing `x = ±4.0 m` and a **`25 cm` open air gap** between its top (`y = 3.20 m`) and the canopy soffit (`y = 3.45 m`), visible in [study-pharma_lab_current.jpg](study-pharma_lab_current.jpg) (right panel).

## Godot in-game check
Walk under `Lab1`'s south canopy in cell `-8,-81` (`wendwater_d1`) at `1.65 m` eye height: inspect the open `35 cm` side gaps behind the `8.0 m` entrance glass plane and the `25 cm` gap beneath the white canopy soffit.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-pharma_lab_current.jpg](study-pharma_lab_current.jpg)), measured footprint plan & entrance section ([study-pharma_lab_drawing.svg](study-pharma_lab_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime capture of `Lab1` in cell `-8,-81`.
