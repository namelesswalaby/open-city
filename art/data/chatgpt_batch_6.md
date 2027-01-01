# Painted people, batch 6

The proposed `tall` multiplier sets the height beside the old model. Height is from the ground to the crown of the skull.

| Design | Script | Multiplier | Height | Shut to the neck | Who |
| --- | --- | ---: | ---: | --- | --- |
| 19 | `art/town_marigold.py` | 0.905 | 161.5 cm | No | A woman in her sixties with a sandy-blonde crop, amber visor and wide berry-red trousers, on her way to the flower stalls. |
| 20 | `art/town_seaglass.py` | 0.953 | 170.1 cm | No | A lean woman in her twenties with long black hair and a striped sea-green tee, walking to the pool. |
| 34 | `art/town_produce.py` | 0.887 | 158.3 cm | No | A produce clerk in her forties with a bun and a green bib apron, heading in to set out the fruit. |
| 39 | `art/town_garage.py` | 1.029 | 183.7 cm | No | A broad mechanic in his forties with close-cut brown hair and navy coveralls, stepping out to check a flat tire. |
| 41 | `art/town_dispatch.py` | 0.972 | 173.5 cm | Yes | A dispatcher in his late fifties with silver temples, dark frames and a burgundy tie, walking back to the office. |
| 43 | `art/town_freight.py` | 0.994 | 177.4 cm | Yes | A truck driver in his thirties with a mesh cap, olive jacket and worn jeans, on his way to the loading dock. |

## Wardrobe limits

For 19 the visor gives shade in place of the banded hat. The kit has no floral print, so the wide trousers take their red from the flowers on the old pair. Coral studs stand in for bracelets. For 20 a short sleeve and a dark round neck finish the striped top. The kit has no tank cut, necklace or bracelets.

For 34 the apron has a pocket cloth and ties, with no name badge. The polo has a round neckline. For 39 the sleeves end just above the elbows in place of rolled cuffs. The coverall has grease marks and chest pockets, with no rag hanging from the back.

For 41 a striped tie takes the place of the lanyard over the button-down. For 43 the only vest paint includes reflective bands. A closed utility jacket gives him the olive layer and pockets over his jeans. The cap has a level band and a mesh back.

## Builds and measurements

Python 3 parsed all six scripts. I checked the options against `dress()` and the sex of each design against the rig's `reads` table.

I built each person separately under `.test` with the shared wrapper and `art/build.py`. Each final build produced a 1,024 × 1,024 painted sheet, near and far skins, an eleven-part GLB and a count record.

I ran `python3 tools/body_sizes.py` in the scratch copy. At the default multiplier of 1.0, all six measured 178.5 cm. The three women exceeded the 174.0 cm limit. With the proposed multipliers supplied in memory, all six passed height and all 16 other measurements. The table gives final dimensions in centimetres and triangle counts.

| Design | Shoulder points | With arms | Head width | Chest width | Chest depth | Near | Far | Parts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 19 | 36.2 | 42.5 | 14.7 | 31.0 | 23.8 | 7,896 | 1,326 | 4,266 |
| 20 | 39.0 | 44.2 | 14.8 | 29.5 | 26.8 | 7,056 | 1,258 | 4,051 |
| 34 | 34.8 | 40.7 | 14.4 | 28.9 | 22.1 | 7,732 | 1,314 | 4,225 |
| 39 | 46.2 | 55.9 | 16.4 | 38.2 | 26.6 | 7,464 | 1,290 | 4,135 |
| 41 | 40.9 | 48.0 | 15.6 | 34.7 | 24.1 | 7,662 | 1,300 | 4,160 |
| 43 | 43.4 | 51.8 | 16.2 | 36.3 | 25.5 | 7,828 | 1,314 | 4,223 |

I rebuilt 20 with a wider head and fuller hips. Head width went from 14.5 to 14.8 cm and hip depth from 20.4 to 21.0 cm. I narrowed the torso on 43 and rebuilt him. His chest width went from 37.6 to 36.3 cm.

For 19 the 60–69 reference gives a mean height of 161.6 cm and a mean waist circumference of 99.9 cm. The clothed mesh measured 96.7 cm around at 60% of height. The other dimensions use the adult survey range.

I inspected the six painted sheets and sampled the front neck seams on 41 and 43. The tie and jacket paint reach the seams. Collar fit, hairlines, the cap edge and movement still need a daylight check in play at 4K. Godot was not run.
