# Painted people, batch 7

The proposed `tall` multiplier sets each person's height beside the old model. Height is from the ground to the crown of the skull.

| Design | Script | Multiplier | Height | Shut to the neck | Who |
| --- | --- | ---: | ---: | --- | --- |
| 21 | `art/town_graphite.py` | 0.943 | 168.3 cm | No | A student in her twenties with plum-black hair, dark frames and a grey tee, headed to the campus print shop. |
| 36 | `art/town_mill.py` | 0.917 | 163.7 cm | Yes | A cereal works line hand in her forties in a white coat and blue mesh cap, going in to check the packing line. |
| 40 | `art/town_clover.py` | 0.890 | 158.9 cm | No | An office worker in her seventies with a silver-streaked ponytail and a mauve cardigan, taking the deposit to the bank. |
| 42 | `art/town_orchid.py` | 0.966 | 172.4 cm | No | A tall home health aide in her thirties in orchid scrubs, walking to her first visit of the day. |
| 44 | `art/town_chalk.py` | 0.927 | 165.5 cm | No | A teacher in her fifties with a chestnut bob and an amber crewneck, heading to school to set up the science fair. |
| 45 | `art/town_orchard.py` | 0.980 | 174.9 cm | No | An orchard hand in his sixties in a green cap and denim bib, on his way to pick up empty crates. |

## Wardrobe limits

For 21 the kit has no shorts or braces. I used close-cut charcoal trousers with a pale turned cuff and picked up the brace colour in the neckband. For 36 a pale mesh cap stands in for a hairnet. The dark blue frames suggest safety glasses and the white utility coat has a zip, three pockets and buttoned cuffs.

For 40 the checked blouse shows above the cardigan zip. The kit has no handbag or lanyard. For 42 the kit has no patterned scrubs or fleece vest. I used a dark neckband on the orchid top, with a pen in the pocket and a clipped card.

For 44 the long-sleeved tee has a cream crew neck in place of the blouse collar and warm stripes across the body. The kit has no tote. For 45 the kit has no overalls. I matched a painted bib apron to the jeans. The bib has a neck strap, waist ties and a pocket cloth in place of the braces and clips.

## Builds and measurements

Python 3 parsed all six scripts. I checked the wardrobe keys against `dress()` and the sex of each design against the rig's `reads` table.

I ran each Blender build separately under `.test` with the shared wrapper and `art/build.py`. Each person has a 1,024 × 1,024 painted sheet, near and far skins on 19 bones, an 11-part GLB and a count record.

I ran `python3 tools/body_sizes.py` in the scratch copy. The default multiplier of 1.0 gave all six a height of 178.5 cm, so the five women exceeded the 174.0 cm limit. I repeated the checks with the proposed multipliers supplied in memory. All six passed height and all 16 other measurements on their first builds and in the final check. The table gives final dimensions in centimetres and triangle counts.

| Design | Shoulder points | With arms | Head width | Chest width | Chest depth | Near | Far | Parts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 21 | 38.2 | 43.3 | 14.8 | 29.9 | 27.0 | 7,056 | 1,258 | 4,030 |
| 36 | 38.0 | 44.7 | 14.7 | 30.5 | 23.0 | 7,828 | 1,314 | 4,226 |
| 40 | 35.0 | 41.2 | 14.4 | 30.2 | 22.9 | 7,502 | 1,288 | 4,158 |
| 42 | 40.7 | 47.3 | 15.0 | 30.5 | 23.1 | 7,376 | 1,284 | 4,150 |
| 44 | 36.4 | 42.4 | 14.7 | 30.4 | 23.0 | 7,486 | 1,288 | 4,138 |
| 45 | 43.3 | 52.2 | 16.0 | 36.3 | 25.5 | 7,828 | 1,314 | 4,242 |

For 40 and 45 I used the older age groups' mean heights and waist circumferences. The remaining proportions use the adult survey range. I measured the clothed waist around the torso at 60% of height.

- For 40 the 70–79 means are 159.1 cm tall and 99.8 cm around the waist. I widened the cardigan at the waist and rebuilt her. The circumference went from 94.5 to 100.2 cm.
- For 45 the 60–69 means are 174.9 cm tall and 106.2 cm around the waist. His waist measured 106.8 cm.

I inspected the painted sheets. On 36 the white coat and blue zip paint reach the front seam. At the center of the throat the inner edge sits about 4 mm inside the neck at rest. Godot was not run. The collar in motion, hairlines, cap edges and daylight appearance at 4K still need a look in play.
