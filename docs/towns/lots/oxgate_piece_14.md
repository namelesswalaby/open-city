# Piece 14, the freight row: lot sheet

Six squares, x -80 to -75, z 76. From the signed drawing (`tools/plan_oxgate_downtown.py`), the painted models on `oxgate/paint-freight` (a343f5665) and `oxgate/paint-homes2` (co-op), and Mill Street as built on `oxgate/works-north` (663762143). x and z are the model's middle in the world, in metres; turn 0 looks south.

```
square|lot|use|x|z|turn|lot size|model|painted|fits|door side|door on
-80,76|B1|flats in the old cereal warehouse|-7990.00|7618.00|0|154x77|oxgate_mill_flats_painted|yes|fills the west half|S, and a back door N|Depot
-78,76|B2|brewery and beer garden|-7846.00|7600.50|0|68x77|oxgate_brewery_painted|yes|yes, exactly|S; N to the garden|Depot
-77,76|B3|farm co-op|-7675.50|7611.00|0|95x77|oxgate_coop_store_painted|yes|yes, with a yard|S, and the barn door S|Depot
-76,76|B4|freight house|-7596.00|7570.00|0|168x77|oxgate_freight_house_painted|yes|fills a third|N to the track, S to the yard, E for people|the yard, then Depot
```

- The brewery stands across the line between two squares, x -7877.1 to -7814.9. It belongs to -78,76.
- The co-op stands 2.9 m inside its own square's east edge, and 39 m from Market Road's middle.
- The flats' front path ends at the sidewalk. Their old loading dock is on Depot too and is only a porch now.

## To decide: two models are much smaller than their lots

- **The flats.** Drawn 154 m long; the model is 72. The west half is built and x -7950 to -7885 is empty. My proposal: residents' parking there, off the back lane, 48 spaces, as two `kit_bay_rows_painted` at (-7917, 7575) and (-7917, 7593), with trees and grass along Depot. The other way is a longer building from the modellers.
- **The freight house.** Drawn 168 m long; the model is 60.5. My proposal: a paved freight yard for the rest, with trailers (`pharma_trailer`) and crates at its east end.
- Both proposals go beyond the drawing and need a yes. Standing the same model twice would be the wrong way out.

**The flats stand twice as things are.** Piece 24's table (`tools/make_oxgate_works_west.py`, line 155) puts the same model, `oxgate_mill_flats`, at (-7998, 7083), 530 m north. It is not built yet. The signed drawing has flats here and dark mills there, so this row should keep it, and piece 24 needs `kit_mill_bay` or another building.

## Streets, lanes and yards

```
way|kind|from|to|made by
Depot Street|street|-8050,7650|-7750,7650|piece 7, being built
Depot Street|street|-7750,7650|-7450,7650|piece 6, standing
Depot's north sidewalk|sidewalk 4 wide|-8043,7641|-7461,7641|this piece
Water Street|road|-8050,7550|-8050,7650|standing (col_-5_1)
Market Road|road|-7716.7,7550|-7800,7650|standing (farm_town_link)
Mill Street|street with its own sidewalks|-7450,7550|-7450,7650|works-north
back lane, west|lane 6.2 wide|-8045,7554|-7815,7554|this piece; opens on Water Street
way out, west|lane 6.2 wide|-7888,7554|-7888,7643|this piece; between the flats' parking and the brewery, to Depot
back lane, east|lane 6.2 wide|-7698,7554|-7465,7554|this piece
way out, middle|lane 6.2 wide|-7635,7554|-7635,7643|this piece; between co-op and freight house, to Depot
freight yard|concrete|-7630,7579|-7468,7637|this piece
yard's mouth|8 wide|-7584,7637|-7584,7643|this piece, on Depot
co-op's yard|gravel|-7705,7588|-7639,7637|this piece
co-op's mouth|8 wide|-7663.5,7637|-7663.5,7643|this piece, on Depot, before the barn door
```

- **The lane goes 2 m south of where it is drawn**, from z 7552 to z 7554. At 7552 its north edge is 1.1 m inside the next square, which this piece does not have, and it would run into the marker post at (-8045.5, 7550) on Water Street. The buildings start at z 7562, so there is room.
- **The two ways out are new.** The drawing has the lane stop on both sides of Market Road and at Mill Street, so as drawn the west lane has one end and the east lane has none that a truck can use. The middle one is a gap in the drawing already. The west one takes the edge of the flats' empty half. It must not go between the brewery and Market Road, because its mouth would come out in the crossing at (-7800, 7650).
- **Do not open the lane on Market Road or on Mill Street.** Market Road's crossing is 15 m away, and Mill Street will be going down under the track there.
- These squares bring a street on the south side only. -78,76 and -77,76 need `carry_ways = true` for Market Road.
- Depot's lamps at the middle of each side stand clear of all four mouths.

## Market Road

If Market Road is moved onto the street corners, as my sheet for piece 7 proposes, it crosses this piece from (-7700, 7550) to (-7750, 7650). Everything in this sheet stays clear of it: the co-op by 18 m from its middle, the co-op's yard by 12 m. Nothing here waits for that answer. On every branch I read, the road is still where it was.

## The railroad

**All four buildings, the lanes and the yards can stand now.** The track's middle is z 7540 from x -7780 east, and falls away north to z 7517 at Water Street. Every building is 20 m or more from it, and the lane is 3 m clear of the railroad's own land (z 7548).

What waits for it:
- a boxcar at the freight house's north dock (`oxgate_boxcar` is made): no track, no car
- gates at the Water Street and Market Road crossings
- Mill Street going under. It is level now, on works-north, so nothing here may count on a sidewalk running level north of z 7560 there

## Missing

- **Window lists.** The brewery, the co-op and the freight house have none on works-north or town. Run `tools/make_painted_json.py --add`, near and far. The flats have theirs on works-north.
- The co-op's painting is on another branch than the other three.

Four buildings, as the drawing. The drawing gives no count of homes or parking here.
