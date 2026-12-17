# Visual Planning Study · `study-kit_road_hotel`

## Verified site & source
- **Reserve row**: `study-kit_road_hotel` (`staging/gemini/reserve.csv`)
- **Question**: *Follow luggage from the front door to the desk*
- **Verified cell & block**: `(-63, 79)` -> `base:oxgate_mainnorth_a1` (`turn = 0` in `mods/base/maps/region.json`)
- **Named instance & transform**: `Buildings/Hotel` in `mods/base/blocks/oxgate_mainnorth_a1.tscn` — `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -5.0, 0, 14.0)` (front loggia at block `z = +21.0`, opening directly onto `DragparkLot1` `2.70 m` north of `Row1`/`Row2` parking bays at `z = +23.7`)
- **Source & GLB**: `art/kit_road_hotel.py` (git blob `763a8c878cfe1ff483a8f70af0198a45ce64f3fa`) -> `mods/base/models/kit_road_hotel.glb` (`250,032` bytes, `4,404` tris = `3,948` seen across `17` surfaces + `456` `solid-colonly`, bbox `60.56 × 14.57 × 13.37 m`)
- **Reuse & script references**: **`1` live instance** (`mods/base/blocks/oxgate_mainnorth_a1.tscn`). Zero `.gd` script overrides (`tools/make_oxgate_hospital.py` places it).
- **Proof & drawing**: [study-kit_road_hotel_current.jpg](study-kit_road_hotel_current.jpg) (Blender 5.3.0 EEVEE: Main Street approach `h=1.25 m` + `1.65 m` eye view through sheltered loggia and open doorway to reception desk & West luggage bay), [study-kit_road_hotel_drawing.svg](study-kit_road_hotel_drawing.svg)

## Answer to the row's question
Arriving at the central `2.60 m` deep sheltered entrance loggia (`z = +7.00` to `ENTRY_Z = +4.40`), guests pass between the inner brick/limestone piers (`6.02 m` clear between plinths) and through the open **`2.40 × 2.50 m`** double doors (`2.24 m` clear leaf-to-leaf between swung-in bronze leaves at `x = ±1.15`). Inside, the path to the `7.60 m` wide mahogany/marble **reception desk** (`z = -2.40`, front face `-1.86`) is a completely unobstructed **`5.94 m` straight roll** across porcelain tile. Branching left (`-X`) into the dedicated West luggage zone (`x = -11.5..-5.2`), the brass bellman's cart (`-7.60, +0.40`), luggage bench (`-10.80, +0.80`), and twin shut stainless elevator doors (`-8.80/-6.60, -6.58`) sit clear of the central lobby flow with `>4.5 m` turning room.

## Demonstrated problem (staged for later — do not edit live yet)
Two luggage-route and grounding defects are directly visible in the close-up eye-height render and source code (`art/kit_road_hotel.py`, lines 77, 155–166):
1. **Abrupt `8 cm` vertical loggia curb (`10.8 cm` total rise with tile) & bare brick jambs**: The foundation concrete slab ends squarely at `z = +7.00` (`F1_Y = 0.08 m`) with no sloped luggage roll-in apron, followed by a `2.8 cm` tile lip at `z = +4.08`, and the open `2.40 × 2.50 m` doorway lacks vertical `bronze` perimeter jambs matching its flanking display windows.
2. **Floating lobby luggage furniture**: The West luggage rack bench (`y = F1_Y + 0.42`, thickness `0.16`) floats **`34 cm`** above the floor with zero legs (plainly visible through the left lobby window), the brass bellman's luggage cart deck (`y = F1_Y + 0.14`, thickness `0.16`) hovers **`6 cm`** off the tile with no wheels/casters, and the East lounge sofa floats `26 cm` with no legs.

## Matching in-game Godot check
- At `(-63, 79)` (`oxgate_mainnorth_a1`), walk north from `DragparkLot1` (`Row1`, `z = +23.7`) across the `z = +21.0` loggia edge, straight `5.94 m` to the reception desk, and left to the West luggage zone and elevators at noon and rain-21 to verify step-up feel and visibility of the West window bay.

## Missing evidence
- No live Godot 4.7.2 runtime capture (noon / rain-21), frame GPU ms, or interactive player collision walk-through (no `.godot/` import cache in this staging worktree; live files remain untouched).
