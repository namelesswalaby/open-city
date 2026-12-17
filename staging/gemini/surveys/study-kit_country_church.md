# Study: `kit_country_church` — White clapboard country church (`oxgate_flats_ash_1`)

- **Reserve key:** `study-kit_country_church` (`staging/gemini/reserve.csv` row 22)
- **Site verified in `mods/base/maps/region.json`:** cell `(-79, 93)` → `base:oxgate_flats_ash_1` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/oxgate_flats_ash_1.tscn` · node `Buildings/Church` · `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -29.25, 0, 23.3)` (bell tower and front steps face due South `+Z` onto Ash Street)
- **Source blob:** `1a75183e6d3b87107312b84b3b7c97b210694bec` (`art/kit_country_church.py`)
- **Built asset:** `mods/base/models/kit_country_church.glb` (`323,172 B`, `5,776` tris: `kit_country_church` `4,524` tris / 16 surfaces, `solid-colonly` `1,252` tris / 1 surface; bbox `10.96 × 21.43 × 21.04 m`)
- **Reuse:** `2` live instances across `mods/base/blocks/` (`oxgate_flats_ash_1.tscn`, `oxgate_flats_potash_0.tscn`); `0` runtime `.gd` references; `3` layout/plan references (`tools/make_oxgate_flats.py:123,279`, `tools/plan_oxgate_flats.py:172`).
- **Status / verdict:** `keep`
- **Proof & drawing:** [study-kit_country_church_current.jpg](study-kit_country_church_current.jpg) · [study-kit_country_church_drawing.svg](study-kit_country_church_drawing.svg)

## Question

> Locate the public approach or operating point and measure its tightest clearance at human height.

## Measured findings

1. **Public approach on `oxgate_flats_ash_1`:**
   - The church occupies the southwest corner lots of Ash Street at `(-29.25, 0, 23.3)`, directly facing South (`+Z`) onto the street sidewalk. Concrete `WalkChurch` (`2.40 × 5.00 m` at `(-29.25, 0, 36.5)`, spanning `z = +34.0 .. +39.0`) connects the sidewalk dead-centre to the bottom of the church's front stone steps (`local z = +12.22` → block `z = +35.52`, overlapping cleanly onto the walk with `0` gap).
   - Four `2.55 m`-wide stone steps (`0.34 m` tread run, `0.15 m` risers up to `FLOOR_Y = 0.60 m`) rise between black iron handrails at `x = ±1.18 m` (`2.31 m` clear between `0.05 m` rail posts; sloped `0.88 m` rail height above nosings).
   - The roadside church notice board (`x = +3.10, z = +11.70`, `1.42 m` wide) stands cleanly grounded on two `0.12 m` posts `1.05 m` east of the stair cheek, clear of the pedestrian path.

2. **Tightest clearance at human height (`1.65 m` eye / `1.75 m` tall):**
   - **Front bell-tower doorway (`z = +10.80`):** **`1.80 m` wide × `2.50 m` high** framed in classical pedimented white trim (open double threshold with no protruding door leaves).
   - **Vestibule-to-nave interior archway (`z = +8.00`):** `2.20 m` wide × `2.70 m` high, opening directly down the `1.75 m`-wide crimson carpet aisle (`1.84 m` clear between the `±1.00 m` oak pew end panels — note `2 × (2.55 - 1.55 - 0.04) = 1.92 m` between pew end cheeks).
   - **Tightest point along the public route:** the **`1.80 × 2.50 m` front portal**, generous for two people side-by-side with `0.75 m` vertical spare above a `1.75 m` pedestrian. (The rear west vestry door at `x = -3.30, z = -8.00` is intentionally shut and non-public.)

3. **Ground contact & visual inspection:**
   - Fieldstone foundation plinths beneath both the `10.0 × 16.0 m` nave and `3.80 × 2.80 m` bell tower extend `-0.50 m` below grade to `+0.60 m`; all 4 front steps, iron rail posts, and notice-board posts seat cleanly at `y = 0.00 m`.
   - Visual inspection of [study-kit_country_church_current.jpg](study-kit_country_church_current.jpg) confirms clean clapboard breaks at stained-glass lancets, crisp pedimented portal, visible hanging bronze bell inside the open belfry, readable pews and crimson aisle from the front steps, and zero floating geometry or clipping. (Minor non-blocking notes: the notice board face uses `dark` rather than `sign_panel`, and the open front vestibule has no swung-in door leaves.)

## One thing worth keeping

Keep `kit_country_church` as built: its `20.55 m` belfry-and-spire silhouette, grounded `-0.50 m` fieldstone plinth, `2.31 m` iron-railed stone steps meeting `WalkChurch`, and clear `1.80 × 2.50 m` sightline straight into the oak pews and crimson aisle work cleanly at both block and human scale.

## Matching in-game Godot check (when live verification runs)

1. Load cell `(-79, 93)` (`oxgate_flats_ash_1`) at noon and rain-21; walk from Ash Street up `WalkChurch` (`-29.25, 0, 36.5`), climb the 4 stone steps, pass through the `1.80 m` portal and `2.20 m` nave arch down the central aisle to the `+0.98 m` chancel platform to verify smooth stair and chancel collider climbing.
2. Check both live placements (`oxgate_flats_ash_1` and `oxgate_flats_potash_0`) at street distance to verify the `20.55 m` spire silhouette and stained-glass lancets read cleanly against neighboring shotgun houses.

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or interactive walk-through check (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of `mods/base/models/kit_country_church.glb`).
- No surrounding `oxgate_flats_ash_1` sidewalk, `WalkChurch` paint strip, or adjacent Ash Street shotgun houses rendered in the isolated Blender proof.
