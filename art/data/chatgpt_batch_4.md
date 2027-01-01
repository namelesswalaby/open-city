# Painted people, batch 4

The height multiplier is the proposed `tall` value relative to the old model. The height in centimetres is measured to the crown of the skull at that scale.

| Design | Script | Height multiplier | Height | Shut to the neck | Who |
| --- | --- | ---: | ---: | --- | --- |
| 04 | `art/town_honey.py` | 0.936 | 167.1 cm | No | A woman in her twenties with long honey-blonde hair, a black V-neck and faded jeans, on her way to the laundromat. |
| 09 | `art/town_ivory.py` | 0.892 | 159.2 cm | No | A broad woman in her forties with brass glasses, a tied ponytail and an ivory tee, out for coffee. |
| 15 | `art/town_copper.py` | 0.958 | 171.0 cm | No | A tall woman in her thirties with copper hair, a plum blouse and a dark jacket, headed to an evening show. |
| 29 | `art/town_chestnut.py` | 0.970 | 173.1 cm | No | A retired man in his seventies with a white beard and a red zip cardigan, walking to the hardware store. |
| 31 | `art/town_ledger.py` | 1.025 | 183.0 cm | Yes | A broad-shouldered office worker in his fifties with a teal tie and navy short sleeves, out on his lunch break. |
| 33 | `art/town_counter.py` | 0.949 | 169.4 cm | No | A lean young man in a red mesh cap and polo, heading to his afternoon shift at the counter. |

## Wardrobe limits

The kit has no tank cut, tattoos, bracelets or chains. The two V-neck tees have short sleeves. Gold studs on 04 and brass frames and a teal hair tie on 09 pick up the accessory colours. The ponytail has copper highlights in place of a separate second hair colour.

The jacket on 15 opens over a plain plum neckline in place of lacing. The cardigan on 29 zips up to the chest over a checked shirt. His beard uses the white strand paint. The kit has no hanging ID card or separate name patch for 31 and 33. The teal tie and the matching red cap and polo identify their work clothes.

## Builds and measurements

Python 3 parsed all six scripts. Blender built each person separately under `.test` with `art/build.py`. Each build produced a 1,024 × 1,024 painted sheet, a near and far skin, an eleven-part GLB and a count record. The table gives triangle counts for the final builds.

| Design | Near | Far | Parts |
| --- | ---: | ---: | ---: |
| 04 | 7,056 | 1,256 | 4,070 |
| 09 | 7,704 | 1,310 | 4,285 |
| 15 | 7,032 | 1,248 | 4,069 |
| 29 | 7,428 | 1,278 | 4,145 |
| 31 | 7,474 | 1,294 | 4,167 |
| 33 | 7,864 | 1,326 | 4,312 |

The first measurements caught narrow shoulders and heads on 04 and 15 and a wide chest on 29. I adjusted those shapes and rebuilt all three. The size checker defaults to full height for unregistered designs. I ran `tools/body_sizes.py` in the scratch folder and repeated its checks with the six proposed multipliers supplied in memory. At full height the three women each measured 178.5 cm, above the 174.0 cm upper limit. At the proposed heights all six passed every check, including height and 16 other measurements each.

For 29, the 70–79 reference gives a mean height of 173.2 cm and a waist circumference of 106.8 cm. The clothed mesh measures 104.6 cm around at 60% of height. The other proportions use the adult survey range.

I inspected the painted sheets and sampled the front collar on 31. The shirt and tie paint reaches the seam. The game still needs a daylight close-up at 4K, including the collar, hairlines, cap edge and movement. Godot was not run.
