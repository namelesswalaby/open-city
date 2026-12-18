# Reserve Survey — `study-damhead_bakery`

- **Work key**: `study-damhead_bakery` (Reserve index row 105)
- **Live anchor verified**: cell `78,-53` · block `base:damhead_upper` (`region.json` turn `0`) · scene [`mods/base/blocks/damhead_upper.tscn`](../../mods/base/blocks/damhead_upper.tscn) · node `Bakery/Model` (`Bakery` at `Vector3(17, 0.055, 32)`, `metadata/walk_in = true`)
- **Model & source**: `mods/base/models/damhead_bakery.glb` · [`art/damhead_bakery.py`](../../art/damhead_bakery.py) (lines 1–474) · git blob `198aebcec7702b432f86417020747621f9d9f123`
- **Mesh footprint**: `265,348 B` · `4,676` triangles (`damhead_bakery` `4,112` tris / 18 materials + `solid-colonly` `564` tris covering thick `0.36 m` rubble walls with open front & rear portals, bread counter, prep bench, and brick deck oven) · bounds `7.52 × 10.63 × 8.15 m`
- **Reuse & references**: `1` live instance (`damhead_upper.tscn`, served by stone flag steps `Flag1`/`Flag2` and three warm interior `OmniLight3D` lamps); zero GDScript node-name mutations.
- **Proofs**: [current view](study-damhead_bakery_current.jpg) · [measured drawing](study-damhead_bakery_drawing.svg)
- **Verdict**: `keep` (exemplary walkable `7.0 × 9.0 m` stone bakehouse with `1.50 m` slope skirt, `1.42 × 2.30 m` open street doorway, `1.04 m` verified working aisle past counter and brick deck oven, and clear `1.28 × 2.26 m` rear flour delivery door)

## Direct answer to the Reserve question

> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach & operating point**: On `damhead_upper.tscn`, walkers step off Upper Street across flagstone slabs `Flag1`/`Flag2` (`x = 18.55, z = 39.86..41.67`) directly to the east front customer doorway (`x = +1.55 m` local, **`1.42 m` wide × `2.30 m` high clear**, swung-open timber door flat to the east jamb, shallow slate bracketed hood overhead) beside the deep-set west shop window displaying morning loaves on stepped oak racks. Inside, the level flagstone floor (`y = 0.00 m`, `3.05 m` timber-beamed ceiling) opens onto the customer counter (`COUNTER_FRONT = (-0.55, 0, 1.95)`) and hotel order-packing end (`PACK_FRONT = (0.55, 0, 1.95)`).
- **Tightest clearance at human height**: Moving straight past the bread counter and crate bench (`study-damhead_bakery_current.jpg` right panel) into the rear bakehouse (deck oven, wire cooling racks, flour sacks, and rear `1.28 × 2.26 m` covered delivery entrance at `x = +1.75, z = -4.50`), the tightest verified working pinch is the **`1.04 m` clear working aisle** behind the counter/prep zone — comfortably clearing a `0.70 × 1.80 m` human capsule (`+0.34 m` horizontal spare, `2.26–2.30 m` clear door headroom = `+0.51..0.55 m` above a `1.75 m` head).

## One thing worth keeping

- **Complete front-to-back walkable village craft**: Combining `0.36 m`-thick stone reveals, a `-1.50 m` slope-absorbing stone skirt, level flagstone floor, stocked front display window, warm beamed ceiling, working `1.04 m` aisle, brick deck oven, and covered rear delivery porch sets the gold standard for Damhead's walkable interiors.

## Matching in-game check (Godot)

- Teleport to cell `78,-53` (`damhead_upper`), walk up `Flag1`/`Flag2` into `Bakery` `(17, 0.055, 32)` through the `1.42 × 2.30 m` open front doorway at `1.65 m` eye height, pass through the `1.04 m` working aisle beside the bread counter and brick oven, and exit via the `1.28 × 2.26 m` rear flour door to confirm zero snags.

## Missing evidence

- No live Godot in-engine screenshot of `damhead_upper` (showing the `-1.50 m` foundation skirt seated into Upper Street's steep grade) was captured in this pass; assessment is based on the headless Blender 5.3.0 EEVEE render of `mods/base/models/damhead_bakery.glb`, `art/damhead_bakery.py`, and `mods/base/blocks/damhead_upper.tscn`.
