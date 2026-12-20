# `mill_toll_house` — 1828 Tolvermill Covered-Bridge Tollhouse & Gate

**Town**: Tolvermill (Bridge approach beside `mill_covered_bridge` on the Wend crossing)  
**Round**: Standing List Round 24 (1/4)  
**Canonical lore**: `mods/base/lore/city.md:585-590` — *"A miller dammed the Wend at its falls and built his mill into the dam's end. The farms brought their grain, and the road was bent to cross where he had put the bridge... Built: the grist mill on its stone base at the dam's end, the miller's house, the covered bridge."*

## Already there

Checked `art/data/mill_*.json` (40 models) and `mods/base/lore/city.md`:

- **Existing Tolvermill bridge/mill/creek models**: `mill_covered_bridge`, `mill_dam`, `mill_gate`, `mill_headgate`, `mill_miller_house`, `mill_sawmill`, `mill_boathouse`.
- **Gap filled**: Tolvermill has its 1825 covered bridge (`mill_covered_bridge`) and creek dam, but no historic bridge-end tollhouse & watchman's gate cottage controlling the Wend road crossing.

## Why it exists

Provides an immediately recognizable 1828 stone-and-clapboard bridge tollhouse pairing right beside `mill_covered_bridge`: projecting road-watch bay window, raised red-and-white counterweighted timber toll-gate boom on a limestone pivot pier, hanging blank toll-tariff board, and a cozy walkable stone-floored toll office inside.

## Size & siting

- **Overall footprint**: ~`10.4 × 7.6 × 6.8 m` (`x = -4.90 .. +5.50 m` including east stone gate pier & raised boom arm, `z = -3.80 .. +3.80 m`, `y = 0.00 .. 6.80 m`).
- **Orientation**: `+Z` faces the village approach road (open front door under bracketed slate hood, blank toll-tariff board, low stone garden wall); `+X` faces the bridge carriageway (projecting 3-window toll-collector's bay & raised counterweighted timber toll-gate arm); `-Z` opens to the creekside garden.
- **Main cottage**: `6.80 × 6.40 m` (`x = -4.60 .. +2.20 m`, `z = -3.20 .. +3.20 m`), coursed creek-limestone lower walls (`y = 0..2.85 m`), white-clapboard gable attic (`y = 2.85..5.65 m` ridge), Welsh-slate roof & central stone chimney (`6.65 m`).

## Access, doors & interior

- **Step-free walk-through toll cottage (`+Z` / `-Z`)**: Flush `0.06 m` flagstone porch apron and interior floor; open `1.04 × 2.14 m` `+Z` front doorway (swung-open bottle-green plank door) and open `1.00 × 2.10 m` `-Z` rear garden doorway.
- **Walkable toll office**: Oak tollkeeper's desk nestled inside the projecting `+X` road-watch bay window with a brass cash box, cast-iron corner stove with stovepipe rising into the central chimney, oak bench, and warm hanging lantern.
- **Raised toll-gate boom (`+X`, `x = +3.35 m`)**: Dressed-limestone pivot pier with dark-iron yoke holding a red-and-white striped wooden toll-gate boom arm raised cleanly upward at `55°` (leaving the adjacent lane clear) with a counterweight timber box.

## Signs (blank `sign_panel`)

- **Bridge toll-tariff notice board**: `1.20 × 0.88 m` blank `sign_panel` in a dark bottle-green timber frame mounted prominently on the `+Z` front limestone wall beside the doorway.
- **East bay fascia plaque**: `1.60 × 0.36 m` blank `sign_panel` mounted cleanly on the projecting `+X` watch-bay eave facing approaching wagons.

## Parts & materials

- **Two parts**: `mill_toll_house` (visible mesh) + `solid-colonly` (cottage walls leaving `+Z`/`-Z` doors open, projecting bay, limestone gate pier, desk & stove, floor slab).
- **Role palette**: `stone` / `stone_dressed` (coursed creek limestone walls, corner quoins, lintels, central chimney & gate pier), `flags` (worn flagstone interior floor & front/rear aprons), `clapboard` (warm off-white gable attic siding & trim), `green` (heritage bottle-green open doors, bay trim & sign frames), `slate` (Welsh-slate main gable, bay & entry hood roofs), `oak` / `oak_dark` (tollkeeper's desk, bench, counterweight box & roof brackets), `gate_red` / `gate_white` (alternating red-and-white striped timber toll-gate boom arm), `iron` (gate pivot yoke, cast-iron stove & hardware), `brass` (toll cash box), `glass` (projecting road-watch bay windows & cottage sashes), `lamp` (entry lantern & interior hanging lamp), `sign_panel` (blank toll-tariff board & bay fascia plaque).
