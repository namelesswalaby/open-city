# Pieces 19 and 20, the cereal mills and their Mill Street side: lot sheet

Piece 19: x -78 to -76, z 73, and x -78 to -77, z 74 (5 squares). Piece 20: x -74 to -73, z 71 to 74 (8 squares). From the signed drawing (`tools/plan_oxgate_works.py`, detail drawing 2), the works as built on `oxgate/works-north` (663762143), and the paintings on `oxgate/gemini-train` (6957d74d3) and `oxgate/paint-freight` (68aac907b). x and z are the model's middle in the world, in metres; turn 0 looks south, 90 east, 180 north, 270 west.

## Piece 19: the mills and the ovens

```
square|lot|use|x|z|turn|lot size|model|painted|fits|door side|door on
-78,73|M1-M4|mill, north range|-7820,-7800,-7780,-7760|7270|180|290x142|kit_mill_bay_painted|yes|yes|N and S|the yard road; the court
-77,73|M5-M9|mill, north range|-7740,-7720,-7700,-7680,-7660|7270|180|same lot|kit_mill_bay_painted|yes|yes|N and S|the yard road; the court
-76,73|M10-M14|mill, north range|-7640,-7620,-7600,-7580,-7560|7270|180|same lot|kit_mill_bay_painted|yes|yes|N and S|the yard road; the court
-77,73|M15-M17|mill, cross wing|-7720|7300,7320,7340|90|same lot|kit_mill_bay_painted|yes|yes|E and W|the two courts
-78,74|M18-M21|mill, south range|-7820,-7800,-7780,-7760|7370|0|same lot|kit_mill_bay_painted|yes|yes|S and N|the cross road; the court
-77,74|M22-M26|mill, south range|-7740,-7720,-7700,-7680,-7660|7370|0|same lot|kit_mill_bay_painted|yes|yes|S and N|the cross road; the court
-76,74|M27-M28|mill, south range|-7640,-7620|7370|0|same lot|kit_mill_bay_painted|yes|yes|S and N|the cross road; the court
-77,74|O1|ovens' hall|-7709.30|7418.90|0|212x41|oxgate_beepis_ovens_painted|yes|yes|S, eight loading doors, painted on|the ovens' lane
```

- **The mill is drawn as one block, 290 by 142 m. The only mill model is a bay 20 by 40 m.** The table makes an H of 28 bays, wall to wall: two long ranges and a cross wing, with two courts 60 m deep. It keeps the drawn outside walls. This shape is my proposal and needs a yes. It costs about 4,200 triangles near.
- No bay crosses from one square to the next.
- The cross wing covers the court doors of four bays: M5, M6, M22 and M23. The walk must not ask for a back door there.
- **Two bays, the ovens' east end and the last 54 m of the cross road stand in square -76,74, which piece 15 has already built.** That ground is empty grass now, so nothing is in the way. It is the same tool and the same builder: they go into that square's table.

```
way|kind|from|to|made by
yard road|lane 6.2 wide|-8039,7240|-7467,7240|piece 22; its whole width is in that piece's squares
east lane|lane 10.5 wide|-7855,7250|-7855,7395|piece 16, laid west of x -7850; nothing to add here
cross road|lane 6.2 wide|-7850,7395|-7596,7395|this piece; piece 16 lays it west of -7850
ovens' lane|lane 6.2 wide|-7832,7398|-7832,7446|this piece, new
ovens' lane|lane 6.2 wide|-7832,7443.5|-7645,7443.5|this piece, new
gate|barrier or fence gap|-7596,7395|-7596,7395|this piece, at Market Road
```

- **The yard road is not there until piece 22 is built**, and piece 22 comes later in the order. Until then the north range's front doors open on bare ground, and people come in by the courts. Better: move the yard road into this piece or bring 22 forward.
- The ovens' eight loading doors have no way to them in the drawing. The new lane gives them one. If it is not wanted, they wait for the siding.
- The ground is level already, 29.2 m, from piece 15.

**The bridge to the packing hall cannot go where it is drawn.** The drawing has it run due west along z 7320. The packing hall's opening faces square across Market Road instead. A `kit_conveyor_bridge` there has its middle at (-7529.78, 7305.24), turn 320.2, and is 5 m clear over the road. Its far end comes out at (-7546.8, 7291.1), beside the corner of the last mill bay, 3 m short of its wall and at 40 degrees to it. It needs a small tower to turn in, about 8 by 8 m and 12 m high, at (-7550, 7288). Nobody has made one. Leave the bridge out until it is made. The packing hall's opening is dark until then.

## Piece 20: the Mill Street side

```
square|lot|use|x|z|turn|lot size|model|painted|fits|door side|door on
-74,71|G1|works gate and time office|-7430.00|7085.00|270|59x49|oxgate_works_gate_painted|yes|yes|W|Mill Street
-74,73|C1|the church that would not sell|-7423.60|7270.50|270|31x43|oxgate_church_clapboard_painted|yes|yes|W|Mill Street
-74,73|U1|used car lot|-7399.50|7332.00|270|47x65|kit_used_car_office_painted|yes|yes|W|Mill Street, over the lot
-74,74|H1|boiler house|-7389.50|7400.75|0|99x38|oxgate_beepis_boiler_house_painted|yes|yes|W, painted on|Mill Street
-73,74|H2|smokestack|-7335.90|7401.50|90|10x10|kit_smokestack|NO|yes, moved 16 m west|none|none
-74,74|T1|water tower|-7420.00|7443.50|0|14x14|kit_water_tower_painted|yes|yes, moved 1.5 m north|none|none
-74,73|P1|staff parking, 120|-7366.50|7258,7276,7294,7312,7330|0|80x116|kit_bay_rows_painted|yes|yes|S|the boiler lane
-73,73|P2|staff parking, 120|-7333.00|7258,7276,7294,7312,7330|0|same lot|kit_bay_rows_painted|yes|yes|S|the boiler lane
-74,72|P3|staff parking, 72|-7367.00|7186,7204,7222|0|110x169, a triangle|kit_bay_rows_painted|yes|yes|N|Oat Street
-73,72|P4|staff parking, 72|-7333.00|7186,7204,7222|0|same lot|kit_bay_rows_painted|yes|yes|N|Oat Street
```

- **The smokestack** goes to x -7335.9 so that the boiler house's flue runs into it. Where it is drawn, the flue stops 15 m short. Turn 90 puts the stack's own flue opening on that side.
- **The water tower** as drawn is 0.9 m over the edge of its square.
- **The church** is the clapboard one because it stands nowhere on town, downtown-homes or works-north. The stone, brick and portico churches all do.
- The drawing gives no number of parking spaces. 384 is what fits the way I laid it.

```
way|kind|from|to|made by
Mill Street, north|street with its own sidewalks|-7450,7050|-7450,7230|this piece or 24, whichever is first
Mill Street|street with its own sidewalks|-7450,7230|-7450,7450|piece 15, standing on works-north
Oat Street|street, as a way|-7450,7050|-7250,7050|this piece
Market Road|road|-7300,7050|-7450,7230|standing (farm_town_link)
boiler lane|lane 6.2 wide|-7443,7375|-7300,7375|this piece; opens on Mill Street
staff aisle, west|7 wide|-7386.5,7252|-7386.5,7337|this piece
staff aisle, east|7 wide|-7312.5,7252|-7312.5,7372|this piece; down to the boiler lane
triangle's way in|7 wide|-7280,7057|-7280,7228|this piece; from Oat Street
car lot's mouth|8 wide|-7443,7332|-7437,7332|this piece, on Mill Street
gate's lane|6.2 wide|-7443,7092.6|-7400,7092.6|this piece, on Mill Street, under the barrier arm
```

- **Mill Street north of Market Road is needed here first.** `make_oxgate_works_west.py` gives it to piece 24, which comes four pieces later. In `ways()`, make it when 20 or 24 is on.
- **Oat Street has to be a way, not a street of the squares.** Market Road crosses it at (-7300, 7050), halfway along a square, and streets of the squares meet a road only at a corner. Market Road already has a place at that point.
- The triangle's way in is 20 m east of that crossing, not at it.
- Squares -74,71, -74,72 and -73,71 need `carry_ways = true` for Market Road.
- **Level ground**: set corners (-73, 74) and (-73, 75) to 29.2 m. They are 29.8 and 30.0 now, and the boiler house is 98 m long.

**To decide: what the gate is a gate to.** As drawn it stands east of Mill Street, and its lane leads into a lot 59 m long that ends at Market Road. The works are on the other side. The model has a barrier arm made for a works road 6.2 m wide, and the yard road is one: its end, at (-7467, 7240), is where Mill Street and Market Road meet. I would put the gate there, in piece 22's square -75,72, and leave this lot as grass with a bus stop. That changes the signed drawing. Default: as drawn.

## The railroad

**Every building in both pieces can stand now.** The nearest is the smokestack, 83 m from the first railroad.

What waits for it:
- a grain siding past the ovens. It runs through squares -79,75 and -78,75, which are in no piece on the signed list. Leave them bare.
- Mill Street going under the second railroad, south of both pieces

## Missing

- the turning tower for the conveyor over Market Road
- the steam pipe over Mill Street: from the boiler house's pipe end at (-7438.7, 7400), 7 m up, to the packing hall's wall at x -7461. That is 22 m, and no model is made.
- the smokestack's painting
- window lists for the mill bay, ovens, boiler house, gate and church: `tools/make_painted_json.py --add`, near and far

Piece 19: 2 buildings, the mill of 28 bays and the ovens. Piece 20: 6 things standing and 384 spaces. No homes. Nothing was run in the game.
