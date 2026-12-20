# `mill_sawmill` — 1842 Tolvermill Creek-Side Timber Sawmill

**Town**: Tolvermill (Creek bank / lower millrace downstream of the grist mill dam)  
**Round**: Standing List Round 23 (1/4)  
**Canonical lore**: `mods/base/lore/city.md:585-604` — Tolvermill's frame-house village (*"a dozen frame houses of one and two floors... new boards where the old had rotted"*) supplied by creek-powered milling below the Wend falls.

## Already there

Checked `art/data/mill_*.json` (39 models), `mods/base/blocks/mill*.tscn`, and `mods/base/lore/city.md`:

- **Existing Tolvermill mill/craft models**: `mill_cider_house`, `mill_cooperage`, `mill_covered_bridge`, `mill_creamery`, `mill_dam`, `mill_festival_pavilion`, `mill_grain_barn`, `mill_headgate`, `mill_livery_stable`, `mill_shaft`, `mill_smithy`, `mill_stone_bed`, `mill_stones`, `mill_wheel`.
- **Gap filled**: Tolvermill has its grist mill parts (`mill.tscn`), cooperage, smithy, and cider house, but no creek-side water-powered lumber sawmill (`stanehollow_stone_sawmill` is a limestone-block saw in Stanehollow).

## Why it exists

Gives Tolvermill's creek valley an evocative 19th-century heavy-timber lumber sawmill with unmistakable industrial storytelling: open timber-frame saw deck on stone piers, west log-skid rollway stacked with freshly felled pine logs, rail-mounted saw carriage with a `1.35 m` circular steel head-saw blade, rear tally office cubby, east stickered lumber stacks, and a raised ridge sawdust monitor.

## Size & siting

- **Overall footprint**: ~`18.6 × 11.4 × 7.25 m` (`x = -9.30 .. +9.30 m`, `z = -5.70 .. +5.70 m`, `y = 0.00 .. 7.25 m`).
- **Orientation**: `+Z` faces the village lane & mill yard (open saw-carriage bay, front 4-step access stair, prominent outer-eave blank signboard); `-Z` faces the millrace / rear ramp & sawdust bin; `-X` receives raw logs on the skid rollway; `+X` stacks finished pine lumber.
- **Main shed**: `12.40 × 8.40 m` (`x = -6.80 .. +5.60 m`, `z = -4.20 .. +4.20 m`), heavy-plank saw deck at `y = 0.68 m` on creek-limestone piers, eaves `y = 4.10 m`, weathered-tin gable ridge `y = 6.35 m`, raised ridge monitor `y = 7.25 m`.

## Access, doors & interior

- **Front 4-step timber stair (`+Z`, `x = +2.60 .. +4.10 m`)**: `4 × 0.170 m` risers (`0.30 m` treads) with dark-iron/timber handrails rising from ground to the `y = 0.68 m` plank saw deck.
- **Rear `1:12` lumber-cart ramp (`-Z`, `x = -2.96 .. +5.20 m`)**: `8.16 m` continuous `1:12` timber plank ramp (`1.40 m` clear width) with timber guardrails rising smoothly from ground (`y = 0.04 m`) up to the `y = 0.68 m` saw deck.
- **Walkable saw deck**: Rail-mounted steel-and-oak log carriage holding a squared pine cant beside the `1.35 m` circular steel head-saw blade & overhead drive-pulley frame, open rear-east board-and-batten tally office cubby (`2.60 × 2.40 m`) with lookout window & desk, and warm enamel shop lamps.

## Signs (blank `sign_panel`)

- **Outer-eave mill signboard**: `4.20 × 0.56 m` blank `sign_panel` in a dark-timber frame mounted cleanly on the outer `+Z` roof fascia edge with iron stay struts (`y = 3.92 .. 4.48 m`).

## Parts & materials

- **Two parts**: `mill_sawmill` (visible mesh) + `solid-colonly` (stone piers, saw deck, front stair, rear `1:12` ramp, log rollway, saw carriage/husk, tally office walls leaving door open, lumber stacks).
- **Role palette**: `stone` / `stone_cap` (coursed creek-limestone piers & lumber sleepers), `timber` / `timber_dark` (heavy chamfered posts, knee braces, king-post trusses, plank deck & tally office), `pine_fresh` (sawn golden-pine lumber stacks & squared cant on carriage), `log_bark` (debarked/rough pine logs on west rollway), `roof_tin` / `roof_rib` (weathered galvanized standing-seam roof & monitor), `steel` (carriage rails, saw-husk frame, overhead drive wheel & stay struts), `steel_blade` (bright gleaming circular head-saw blade), `green` (mill-green sign frame & tally office trim), `glass` (tally office lookout window), `lamp` (enamel hanging shop lamps), `sign_panel` (blank outer-eave mill signboard).
