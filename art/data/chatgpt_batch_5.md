# Painted people, batch 5

The proposed `tall` multiplier is relative to the old model. Height is measured from the ground to the crown of the skull at that scale.

| Design | Script | Multiplier | Height | Shut to the neck | Who |
| --- | --- | ---: | ---: | --- | --- |
| 10 | `art/town_rose.py` | 0.921 | 164.4 cm | No | A young woman with a blonde bob and a rose-trimmed grey tee, going to pick up a record. |
| 18 | `art/town_sage.py` | 0.960 | 171.4 cm | No | A tall woman in her forties with dark auburn hair, a sage tee and dark jeans, walking home from the garden center. |
| 26 | `art/town_willow.py` | 0.873 | 155.8 cm | Yes | A woman in her eighties with a silver knot, reading glasses and a sage windbreaker, out for the morning paper. |
| 35 | `art/town_stock.py` | 0.987 | 176.2 cm | No | A stocker in his twenties with a blue polo and khaki cargo trousers, heading in for the early delivery. |
| 37 | `art/town_assembly.py` | 1.012 | 180.6 cm | No | A factory assembler in his fifties with greying temples, wide glasses and steel-toe boots, leaving the second shift. |
| 38 | `art/town_signal.py` | 1.035 | 184.7 cm | No | A broad road worker in his thirties with a yellow cap and a reflective vest, on his way to set out cones. |

## Wardrobe limits

The bob takes one highlight colour across the hair. I used pink highlights and a rose collar and heel patch for 10 in place of dyed tips and a tattoo. For 18 a short cap sleeve and gold studs stand in for the tank and bracelets.

The kit has no cane or quilting. The closed track jacket gives 26 a windbreaker with a ribbed collar and a light band across the chest. For 35 the cargo pockets and a red heel patch take the place of the tape gun and badge.

For 37 I used short sleeves ending near the elbow, a chest pocket and wide painted frames in place of rolled sleeves, a belt, safety glasses and ear defenders. For 38 the yellow mesh cap carries the hard hat colour. The cap and painted frames are everyday clothing.

## Builds and measurements

Python 3 parsed all six scripts. I checked the option names against `dress()` and each `READS` value against the old design. Blender built one person at a time under `.test` through the shared wrapper and `art/build.py`. Each build produced a 1,024 × 1,024 sheet, near and far skins, an eleven-part GLB and a count record.

I ran `python3 tools/body_sizes.py` in the scratch copy. The default multiplier of 1.0 gave all six a height of 178.5 cm, above the 174.0 cm limit for the three women. With the proposed multipliers supplied in memory, all six passed height and all 16 other measurements. The table gives final measurements in centimetres and triangle counts.

| Design | Shoulder points | With arms | Head width | Chest width | Chest depth | Near | Far | Parts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 36.8 | 42.0 | 14.6 | 29.2 | 22.2 | 7,518 | 1,296 | 4,139 |
| 18 | 40.1 | 46.3 | 15.4 | 29.9 | 27.2 | 7,056 | 1,256 | 4,085 |
| 26 | 35.5 | 41.7 | 14.3 | 30.6 | 22.8 | 7,696 | 1,302 | 4,195 |
| 35 | 42.5 | 50.3 | 15.8 | 35.4 | 23.7 | 7,688 | 1,312 | 4,208 |
| 37 | 45.0 | 54.2 | 16.5 | 36.9 | 25.7 | 7,464 | 1,292 | 4,152 |
| 38 | 46.6 | 56.5 | 17.0 | 38.5 | 26.6 | 7,864 | 1,326 | 4,318 |

I rebuilt 37 after the first head width of 16.9 cm exceeded the 16.8 cm limit. I also reduced the chest width from 37.5 cm. For 26 I used the 80+ means of 155.9 cm for height and 93.5 cm for waist circumference. The other dimensions use the adult survey range. I filled out the waist and rebuilt her. The clothed mesh at 60% of height measured 85.6 cm around before the change and 95.2 cm after.

I inspected the six painted sheets and sampled the front collar on 26. The green paint reaches the seam. The fit of the collar over the neck, hairlines, cap edge, movement and daylight appearance at 4K still need a look in play. Godot was not run.
