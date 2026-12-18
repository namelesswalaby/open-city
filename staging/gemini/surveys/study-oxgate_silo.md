# Reserve visual planning study: `oxgate_silo`

## Verified placement & source
- **Reserve row:** `#142` · `study-oxgate_silo`
- **Anchor:** cell `-68,69` (`mods/base/maps/region.json` → `base:oxgate_sale_yard`, `turn 3`), node `Buildings/Silo` in [oxgate_sale_yard.tscn](../../../mods/base/blocks/oxgate_sale_yard.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 24.0, 0, 18.0)` (landmark vertical anchor of Yard End, `28.15 m` tall)
- **Source script:** [art/oxgate.py](../../../art/oxgate.py#L262-L280) (blob `db6db392`)
- **Reuse:** `1` live instance (`oxgate_sale_yard.tscn`); referenced by `tools/make_oxgate.py:159,168`.
- **Measured mesh (`mods/base/models/oxgate_silo.glb`):** `1,056` triangles (`888` seen, `168` `solid-colonly`), `54,688` bytes, bounds `12.09 × 28.153 × 6.784 m` (`X × Y × Z`).

## Question answered
> *Compare the road silhouette with the path edge and measure one point of contact with the ground.*

- **Road silhouette vs path edge:** From the highway and Yard End road, the `24.0 m` slip-formed concrete drum (`6.40 m` diameter with `3.0 m` pour rings) topped by its tin headhouse (`28.15 m` peak) and diagonal west elevator leg (`-7.20..-3.40 m`) reads unmistakably from kilometres away. At ground level, the solid concrete drum (`x = -3.20..+3.20`), diagonal intake chute, and west intake hopper (`x = -8.50..-6.70`) sit squarely at `y = 0.00 m`.
- **Measured ground contact:** The 16-sided concrete cylinder (`r = 3.20 m`), tin intake hopper (`1.80 × 1.20 × 1.80 m` at `(-7.60, 0.60, 0.0)`), and both vertical ladder stiles (`x = +3.55 m`) all touch `y = 0.00 m` cleanly.

## Demonstrated problem (`survey-done`)
**The `24.0 m`-tall exterior maintenance ladder stands `31 cm` clear off the concrete silo wall with zero horizontal tie brackets** ([art/oxgate.py](../../../art/oxgate.py#L273-L276)):
- The concrete drum's outer face sits at `x = +3.20 m` (`SR = 3.2`), while both `24.0 m` ladder rails (`0.08 × 24.0 × 0.08 m`) sit at `x = SR + 0.35 = +3.55 m` (`x = +3.51..+3.59 m`, `z = 0.0` and `+0.50`) with `23` rungs between them and **zero stand-off brackets** connecting the ladder back to the concrete wall or upper cornice rim (`r = 3.39 m`).
- In [study-oxgate_silo_current.jpg](study-oxgate_silo_current.jpg) (right panel), the tall wooden ladder visibly stands free in air `31 cm` outside the drum cylinder all the way up its `24 m` height.

## Godot in-game check
Walk around the east (`+X`) side of `Silo` in cell `-68,69` (`oxgate_sale_yard`) at `1.65 m` eye height and look up along the vertical ladder: confirm the continuous `31 cm` air gap between the `24 m` ladder rails and the concrete cylinder wall with no wall ties.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-oxgate_silo_current.jpg](study-oxgate_silo_current.jpg)), measured elevation & ladder-gap detail ([study-oxgate_silo_drawing.svg](study-oxgate_silo_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime distant-silhouette check of the `28.15 m` silo from Oxgate's approach roads in cell `-68,69`.
