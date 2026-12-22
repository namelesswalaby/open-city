# Piece 9, the quad: lot sheet

Six squares, x -72 to -67, z 77. From the signed drawing (`tools/plan_oxgate_university.py`, detail drawing 5), the houses on `oxgate/town` (3eed2bed6) and the two halls on `oxgate/paint-campus` (57d211fe8). x and z are the model's middle in the world, in metres; turn 0 looks south, 90 east, 180 north, 270 west.

```
square|lot|use|x|z|turn|lot size|model|painted|fits|door side|door on
-70,77|B1|library|-7000.00|7703.00|0|72.0x78.0|oxgate_campus_library_painted|yes|yes|S+W+N|Elm walk, the lawn, Station
-69,77|B1|science hall|-6900.00|7703.00|0|72.0x78.0|oxgate_science_hall_painted|yes|yes|S+N+E+W|Elm walk, Station, Ninth walk, Eighth walk
-68,77|B1|dormitory|-6800.00|7679.00|180|72.0x30.0|kit_dormitory|no|yes|N+E+W|Station
-68,77|B2|dormitory|-6800.00|7727.00|0|72.0x30.0|kit_dormitory|no|yes|S+E+W|Elm walk
-67,77|H1|student house|-6732.50|7674.02|180|13.0x35.9|kit_bungalow_painted_b|yes|yes|N|Station
-67,77|H2|student house|-6719.50|7673.89|180|13.0x35.9|kit_farmhouse_painted_b|yes|yes|N|Station
-67,77|H3|student house|-6706.50|7673.89|180|13.0x35.9|kit_farmhouse_painted|yes|yes|N|Station
-67,77|H4|student house|-6693.50|7675.52|180|13.0x35.9|kit_foursquare_painted_c|yes|yes|N|Station
-67,77|H5|student house|-6680.50|7675.52|180|13.0x35.9|kit_foursquare_painted|yes|yes|N|Station
-67,77|H6|student house|-6667.50|7674.02|180|13.0x35.9|kit_bungalow_painted|yes|yes|N|Station
-67,77|H7|student house|-6732.50|7725.98|0|13.0x35.9|kit_bungalow_painted|yes|yes|S|Elm
-67,77|H8|student house|-6719.50|7724.48|0|13.0x35.9|kit_foursquare_painted_b|yes|yes|S|Elm
-67,77|H9|student house|-6706.50|7724.48|0|13.0x35.9|kit_foursquare_painted|yes|yes|S|Elm
-67,77|H10|student house|-6693.50|7726.11|0|13.0x35.9|kit_farmhouse_painted|yes|yes|S|Elm
-67,77|H11|student house|-6680.50|7726.11|0|13.0x35.9|kit_farmhouse_painted_b|yes|yes|S|Elm
-67,77|H12|student house|-6667.50|7725.98|0|13.0x35.9|kit_bungalow_painted_c|yes|yes|S|Elm
```

The kinds of house are the drawing's, by their outlines; the paintings are my choice, so that no house matches the one beside it. The fronts stand 6 m back from the sidewalk; a builder may vary that. The library and the science hall are about half a metre larger than their lots each way, which crosses nothing. A dormitory's end canopies pass its lot by 1.8 m each side, which leaves 1.2 m to Tenth Street's sidewalk.

## The lawn

Squares -72,77 and -71,77 have no building. The lawn is x -7235 to -7065, z 7662 to 7744.

## Streets, walks and the alley

```
way|kind|from|to|made by
Station Street|street|-7250,7650|-6650,7650|this piece
Sixth Street|street|-7250,7650|-7250,7750|this piece; goes on south in piece 4
Tenth Street|street|-6750,7650|-6750,7750|this piece; goes on south in piece 4
Eleventh Street|street|-6650,7650|-6650,7750|this piece; goes on south in piece 4
Elm Street|street|-6750,7750|-6650,7750|piece 4 or this one, whichever is first
Elm walk|walk 6.2 wide|-7239,7750|-6761,7750|piece 4 or this one, whichever is first
Seventh walk|walk 6.2 wide|-7050,7661|-7050,7750|this piece; goes on south in piece 4
Eighth walk|walk 6.2 wide|-6950,7661|-6950,7750|this piece; goes on south in piece 4
Ninth walk|walk 6.2 wide|-6850,7661|-6850,7750|this piece; goes on south in piece 4
alley|alley 6.2 wide|-6739,7700|-6661,7700|this piece
```

- No car crosses the campus. So four of the six squares must not bring a street on every side: -71 to -69 have one on the north only, -72 on the north and west, -68 on the north and east. Only -67 has all four.
- The walks are fire lanes with bollards at their ends.
- The drawing runs Station Street and Elm Street 10 m past Eleventh. End them at Eleventh's corner instead, or they stop in the air.
- The game stands a street lamp at the middle of each side of a square with streets round it, where the alley's mouths are drawn on -67. Move each mouth 3.8 m aside, as in piece 1.

## In the way

- `oxgate_edge_w2` (-66,77) grows trees from x -6646 to -6618, z 7656 to 7730. Eleventh Street's east half and its sidewalk need x -6650 to -6639. Move that area's west edge from -46 to -38 in `tools/make_oxgate_edge.py`.
- `oxgate_edge_w1` (-66,76) grows trees down to z 7644, from x -6646. The corner of Station and Eleventh needs z 7639 and on, x up to -6639. Move that area's south edge from 44 to 38.

## Missing

- **The dormitory's painting.** Two are needed here and a third in piece 4. It is 11,388 triangles in 15 surfaces as it stands.
- The two halls' paintings are on `oxgate/paint-campus` only, and their window lists are not in any `painted.json` yet.
- The drawing shows no parking, garages, bicycle racks or trash here. The dormitories and the halls would need the last two.

Nothing else: 16 buildings, as the signed list says (library, science hall, two dormitories, 12 houses). The ground lies between 30.4 and 31.4 m, about 0.2 m of slope at most under any one hall, so it needs no leveling.
