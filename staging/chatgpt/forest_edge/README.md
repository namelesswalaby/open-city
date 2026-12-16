# Port Accord · The forest perimeter

[Region](region.svg) · [A05 west study](west_forest.svg) · [Existing drive and walk](../west_cut.md) · [Editable drawing](plan.py)

**Owner direction, 16 December 2026.** Walaby wants forest all the way round, playing the part an ocean plays on an island map. Leave the interstate anywhere and head out across the fields. You should still run into woods. From the top of a ramp or out of an aircraft window, the crowns keep going past the playable ground. The three closed roads disappear into that same forest. Keep the north human arrivals route.

**What is there.** At ee9e72df the region measures 20 by 20.8 km between the outside faces of its 100 m squares. The boundary is 81.6 km. Item 557 grows trees in a strip about 38 m across the former west carriageways. Country woods occur in patches, with three of four country sections enabled in `lands_within`. The 2 km northern `treeline` entry in the perimeter rule controls events. It does not plant a forest. Leave that rule, ground extent, spawn and travel limits alone.

**Drawing assumptions.** Green shows the proposed edge forest only. Vary its depth around fields, merge it with the high woods and let it reach in along both banks of the Wend and Sedge. Keep water open. The bends outside the dashed line suggest scenery only. Preserve existing buildings, town plans, working land, bridges and access. Use the existing oak, poplar and pine family at the front, with the younger growth at the broken road. Put distant crowns behind them without adding playable squares or distant collision bodies. The inner edge, density and distance are for review. Avoid a straight last row, a bare horizon, a visible corner and a sudden change when the perimeter rule is toggled.

## Full perimeter · 566–569 · 16 December 2026

After the west pass walaby asked Codex to finish the same A05 forest all the way around. The [survey](plan.py) gives the exact candidate squares in each country section. It samples the perimeter drawing every 25 m. A square up to 340 m inland of the contour is examined for narrow bends. Each tree is tested against the local contour with up to 16 m of variation. The first 96 squares keep their own planting and clearances.

| Item | Section and inclusive bounds | Test route |
| --- | --- | --- |
| 566 | country_south_west, X −100..4 Z 0..103, excluding 563 | Southwest corner to Wend outlet and back after unload |
| 567 | country_north_west, X −100..4 Z −104..−1 | Northwest corner to upper Wend |
| 568 | country_north_east, X 5..99 Z −104..−1 | North arrivals, northeast corner, Sedge and east motorway |
| 569 | country_south_east, X 5..99 Z 0..103 | Southeast corner and south motorway |

[EdgeForest](../../../mods/base/ways/edge_forest.gd) loads 200 m tiles near the players. On playable land the close trees use the existing solid trunks. Successive distances keep alternate trees and then alternate rows without changing their positions. Listed sites, bare earthworks and authored farms are excluded. Road edges, river channels and rail alignments have clearance. The two entirely open boundary squares are at the river inlets. The treeline rule and the road closures still operate independently of the woods.

Outside the map there is no new playable ground or collision. The trees carry on for 400 m and farther along the three channels. The distance uses the shared oak and pine meshes from 564, rotated and bent over common corner heights. The bends outside the water boundary are scenery. The map, junctions and spawn remain unchanged.

Run the west drive check below and the [regional check](../../../tools/forest_edge.gd) in separate sessions. The latter inspects all 812 unique edge squares, visits the ten stops, checks nearby trunks and distant meshes, returns to the city to verify unloading and revisits the southwest with the perimeter rule off. The [regional cameras](ring_views.json) cover the four highway approaches, the corners and the river mouths.

```sh
godot --headless --path . --fixed-fps 60 --quit-after 7000 -- --host --port=27564 --map=base:region --west-cut-check --whole-forest
godot --path . --quit-after 30000 -- --host --port=27563 --map=base:region --shots --views=res://staging/chatgpt/forest_edge/ring_views.json --out=forest_ring --reach=25
```

## Original west study · 563

**Original scope, country_south_west.** Only squares X −100 through −95, Z 0 through 15 inclusive. The proposed woods reach roughly 250–480 m inland here. The 96 squares extend from the row at Z −50 m to the row at Z 1550 m. Existing ground corners range from 16.7 to 25.9 m. Preserve the two-lane north–south country road at X −9650 m, both end junctions and the entire A04 motorway crossing. Keep the foot at (−9930, 696), the 12 m decks, the signs and the 40 m median patch clear. No additional turnout, trail or road. No changes to the east_west section. The full perimeter shares its distant scenery with this reach.

**One acceptance trip.** Start the west drive, turn across the patch, walk up the lower deck and look west, then south along the country road. Repeat after the squares unload and return. Pass only if the sign, turn and climb still work and matching driver, deck and elevated side views show continuous crowns beyond the ground limit, including the reach away from the road, without trunks on the access route. Keep before and after captures. Require the existing west check and section check, a DEVLOG entry, push and independent sweep. Walaby judges the sightline on the completed circuit.

Run `python3 staging/chatgpt/forest_edge/plan.py` to check the drawing against the current region and regenerate both sheets. It checks the proposed footprint before site clearances and verifies the western site against the section register. Only a game trip can test the actual trees.

## First reach in game · 16 December 2026

Walaby approved A05 and assigned this reach to Codex on Studio. The build covers the 96 squares above. Start with `godot --path . -- --solo --map=base:region --west-cut`. Drive west under the stack, check when you can read TURN AROUND, cross the paved median, then try the lower deck on foot. Look west from the top. The forest now continues on both sides of the interchange.

[WestForest](../../../mods/base/ways/west_forest.gd) plants the game's oaks, pines and poplars on the existing ground. The forest streams near players separately from the barricades. The two flyovers, foot, country road, junctions and carriageways have clear corridors. Past the western ground limit there are individual crowns blending into a rolling mesh. All of that distant scenery is visual only.

From the repository root, use the normal window gate before each game run. Run one at a time.

```sh
godot --headless --path . --fixed-fps 60 --quit-after 32000 -- --host --port=27557 --map=base:region --west-cut-check
python3 tools/check_section.py country_south_west --port=27559
python3 tools/check_section.py east_west --port=27559
godot --path . --quit-after 16000 -- --host --port=27563 --map=base:region --shots --views=res://staging/chatgpt/forest_edge/views.json --out=west_forest --reach=25
```

The route check compares the positions of the solid trunks before and after leaving the area, repeats the van turn and both legs of the walk, and checks the bus yield on return. The [14 cameras](views.json) reproduce the views for comparison with the pre-forest build at `6ea15ad5`.
