# Port Accord · The forest perimeter

[Region](region.svg) · [A05 west study](west_forest.svg) · [Existing drive and walk](../west_cut.md) · [Editable drawing](plan.py)

**Owner direction, 16 December 2026.** Walaby wants forest all the way round, playing the part an ocean plays on an island map. Leave the interstate anywhere and head out across the fields. You should still run into woods. From the top of a ramp or out of an aircraft window, the crowns keep going past the playable ground. The three closed roads disappear into that same forest. Keep the north human arrivals route.

**What is there.** At ee9e72df the region measures 20 by 20.8 km between the outside faces of its 100 m squares. The boundary is 81.6 km. Item 557 grows trees in a strip about 38 m across the former west carriageways. Country woods occur in patches, with three of four country sections enabled in `lands_within`. The 2 km northern `treeline` entry in the perimeter rule controls events. It does not plant a forest. Leave that rule, ground extent, spawn and travel limits alone.

**Drawing assumptions.** Green shows the proposed edge forest only. Vary its depth around fields, merge it with the high woods and let it reach in along both banks of the Wend and Sedge. Keep water open. The bends outside the dashed line suggest scenery only. Preserve existing buildings, town plans, working land, bridges and access. Use the existing oak, poplar and pine family at the front, with the younger growth at the broken road. Put distant crowns behind them without adding playable squares or distant collision bodies. The inner edge, density and distance are for review. Avoid a straight last row, a bare horizon, a visible corner and a sudden change when the perimeter rule is toggled.

## First section for review · 563

**PC map lane, country_south_west.** Only squares X −100 through −95, Z 0 through 15 inclusive. The proposed woods reach roughly 250–480 m inland here. The 96 squares extend from the row at Z −50 m to the row at Z 1550 m. Existing ground corners range from 16.7 to 25.9 m. Preserve the two-lane north–south country road at X −9650 m, both end junctions and the entire A04 motorway crossing. Keep the foot at (−9930, 696), the 12 m decks, the signs and the 40 m median patch clear. No additional turnout, trail or road. No changes to the east_west section. Coordinate any need for new distant rendering with the Mac separately.

**One acceptance trip.** Start the west drive, turn across the patch, walk up the lower deck and look west, then south along the country road. Repeat after the squares unload and return. Pass only if the sign, turn and climb still work and matching driver, deck and elevated side views show continuous crowns beyond the ground limit, including the reach away from the road, without trunks on the access route. Keep before and after captures. Require the existing west check and section check, a DEVLOG entry, push and independent sweep. Walaby judges the sightline before a second section.

Run `python3 staging/chatgpt/forest_edge/plan.py` to check the drawing against the current region and regenerate both sheets. It checks the proposed footprint before site clearances and verifies the western site against the section register. Only a game trip can test the actual trees.
