# Piece 12, the glass works' hot end: lot sheet

Squares x -78 to -77, z 83 to 85, and x -76, z 84 to 85, plus one more that it needs: **-76,83**. From the signed drawing (`tools/plan_oxgate_flats.py`, detail drawing 3), piece 11 as built on `oxgate/works-west` (d3f1e6adb), and the painted halls on `oxgate/paint-freight` (a139a844f). x and z are the model's middle in the world, in metres; turn 0 looks south.

```
square|lot|use|x|z|turn|lot size|model|painted|fits|door side|door on
-77,84|B1|furnace hall|-7745.00|8382.00|0|170x86|oxgate_glass_furnace_hall_painted|yes|yes|S, four, 8.4 wide|the yard between the halls
-77,85|B2|forming hall|-7745.00|8481.35|0|170x93|oxgate_glass_forming_hall_painted|yes|yes|E, three truck doors 5.5 wide; S, one for people|the works lane; the south lane
-76,85|B3|batch house with its shed|-7621.00|8461.00|0|38x62|oxgate_glass_batch_house_painted|yes|yes|W+E, the shed's open ends, 7.6 wide|the works lane; the turning loop
```

## The bridge between the halls

- **Both halls stand at turn 0.** The furnace hall's four doors then face the forming hall, and the forming hall's bridge points north at the furnace hall and its truck doors open on the works lane. Any other turn sends the bridge at the bottling hall or the street.
- **Put the forming hall at z 8481.35, not at its lot's middle, 8481.5.** At 8481.5 the bridge stops at z 8424.1 and the furnace hall's wall is at z 8424.0, so there is a 10 cm gap to see through. At 8481.35 the bridge goes 5 cm into the wall. The hall still ends inside its lot, at z 8527.0.
- The bridge is 5 m wide, at x -7747.5 to -7742.5. Its floor is 8.4 m up, so a truck passes under it. It lands on the furnace hall's middle glowing opening, which is 7.2 m wide, so about 1 m of the glow shows on each side of it. The hall's sign is above it, clear.
- The clear yard between the halls is z 8424.6 to 8440.35, 15.7 m wide.

## Where each door comes out

```
building|door|x|z|wide|high
furnace hall|S 1|-7805|8424|8.4|6.1
furnace hall|S 2|-7769|8424|8.4|6.1
furnace hall|S 3|-7721|8424|8.4|6.1
furnace hall|S 4|-7685|8424|8.4|6.1
forming hall|truck 1|-7662|8461.35|5.5|5.5
forming hall|truck 2|-7662|8481.35|5.5|5.5
forming hall|truck 3|-7662|8501.35|5.5|5.5
forming hall|people|-7685|8526.35|1.8|2.8
batch house|shed west|-7639|8479|7.6|6.8
batch house|shed east|-7603|8479|7.6|6.8
```

The batch house's own small door, on the south of its mixing house, is painted on and does not open.

## Sand trucks through the shed

- Two concrete aprons 0.8 m high run along the inside of the shed. The way between them is z 8475.3 to 8482.7, 7.4 m wide, and 6.8 m high at the ends.
- Loop: off the works lane at (-7650, 8479), east through the shed to x -7592, round to the south with a 12 m radius, and back west along z 8503 to the lane. That passes 9.8 m south of the batch house and stays more than 45 m from the railroad's middle.
- Gravel: the shed's lot, x -7640 to -7602, z 8468 to 8492, and the loop.

## Streets, lanes and fence

```
way|kind|from|to|made by
Poplar Street|street|-7850,8250|-7750,8250|piece 2, standing on works-west
Poplar Street|street|-7750,8250|-7550,8250|piece 3, on town, not on works-west
Poplar's south sidewalk|sidewalk 4 wide|-7839,8259|-7550,8259|this piece
Second Street|street|-7850,8250|-7850,8750|piece 11
Second's east sidewalk|sidewalk 4 wide|-7841,8257|-7841,8550|this piece
Third Street's stub|stub|-7750,8257|-7750,8314|this piece, as piece 11 made First's
Fourth Street's stub|stub|-7650,8257|-7650,8318|this piece; the works lane goes on from it
works lane|works 6.2 wide|-7650,8320|-7650,8550|this piece; goes on to 8645 in piece 21
south lane|works 6.2 wide|-7839,8535|-7650,8535|this piece; opens on Second Street
fence|10 m pieces|-7833,8318|-7552,8318|this piece, open for Fourth's stub
gate|opening in the fence|-7650,8318|-7650,8318|this piece
gate|opening in the fence|-7833,8535|-7833,8535|this piece
```

- **Why -76,83 is needed.** Fourth Street's stub and the works lane run down x -7650, which is the line between two squares. Their east half, z 8250 to 8350, is in -76,83, and no piece on the signed list has that square. Without it they are cut in half along their length and Poplar's sidewalk stops at Fourth. It holds no building.
- **Leave out Fifth Street's stub** (x -7550). Half of it is in -75,83, which nobody has either, and it leads nowhere.
- **Base the branch on town and works-west together.** Works-west alone does not have Poplar Street east of Third.

## The ground

Buildings longer than a square need level corners, as piece 11 did it. Set these to 29.4 m, the works' level: corners x -77, -76 and -75, each at z 84, 85 and 86. They are 29.9 to 30.3 m now. Corners x -78 at the same z are 29.4 already. Leave the corners at z 83 alone: they are Poplar Street's. The furnace hall's north 10 m then sits on ground at most 0.07 m high, under its floor.

## The railroad

**Nothing here has to wait for it.** With the siding dropped, all three buildings, the lanes and the loop can stand now. Keep these clear for the track: no building within 20 m of its middle, and grass for 8 m each side. In these squares that touches only the south-east corner of -76,85, east of the line from (-7550, 8530) to (-7558, 8550).

## In the way

The bottling hall (piece 21) starts at z 8543, 7 m inside squares -78,85 and -77,85. Leave x -7830 to -7700 bare south of z 8540.

## Missing

- **The conveyor from the batch house to the forming hall.** The batch house has its collar at (-7640, 8450), open from 5.0 to 9.3 m up, and nothing joins it. The gap is 22 m. The one conveyor bridge there is, `kit_conveyor_bridge`, is 44 m long, made for Second Street. A half-length one is needed. Until then the collar is a dark opening in the wall. The forming hall's wall is blank where it will land.
- **Window lists.** None of the three paintings is in `painted.json` on their branch. Run `tools/make_painted_json.py --add` for all three, near and far, or the furnace hall stays dark at night.
- **What the gate looks like.** The drawing has only the main gate, on Second Street, in piece 21. Two plain openings in the fence are enough here.

Three buildings, as the signed list says once the receiving shed is counted with the batch house. No homes, no parking drawn.
