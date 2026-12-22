# Far levels: buildings that have a `_far` model

Each `_far` model is drawn in place of the near one past a distance. It is plain masses with one small image,
painted from the near model by `art/lib/oc_far.py`: change the near model, then run `python3 art/build.py <name>_far` again.

Triangles are what is drawn (the near model's solid shape is not counted). "Outline" is how much of the shape the two
share, the worst of six views from 160 m at 1080 lines; "colour" is the mean difference over the same six views.

| Model | Near triangles | Near surfaces | Far triangles | Far surfaces | Image | Far file | Outline, worst view | Colour off |
|---|---|---|---|---|---|---|---|---|
| `oxgate_college_classroom_wing` | 12,330 | 23 | 132 | 1 | 512 | 24 KB | 94.4% | 2.3% |
| `oxgate_college_dorm_north` | 20,474 | 27 | 160 | 1 | 512 | 37 KB | 99.2% | 2.0% |
| `oxgate_college_dorm_west` | 24,892 | 27 | 224 | 1 | 512 | 37 KB | 98.6% | 2.9% |
| `oxgate_college_library` | 10,480 | 29 | 174 | 1 | 512 | 30 KB | 98.5% | 1.8% |
| `oxgate_college_main_hall` | 20,370 | 22 | 190 | 1 | 512 | 34 KB | 99.1% | 2.3% |
| `oxgate_college_shops` | 5,920 | 31 | 168 | 1 | 512 | 26 KB | 98.0% | 2.6% |
| `oxgate_college_workshops` | 11,454 | 29 | 184 | 1 | 512 | 30 KB | 98.3% | 1.8% |

## The change-over distance

The game has no rule that finds a `_far` model by its name. The scene says it: `mods/base/blocks/station_open.tscn`, the
only one so far, stops the near model at `visibility_range_end = 160`, starts the far one at `visibility_range_begin = 160`,
both with a margin of 10. These are made and compared for the same 160 m.

## What is owed before the game can use them

1. `core/look.gd`, `_converted()`: it makes a material from the model's one colour (`src.albedo_color`) and leaves
   `src.albedo_texture` out, so an image is not drawn (corner colours are not read either). Until that is mended these stand white.
2. The scene writers (`tools/make_oxgate_main.py` and the college's, when it has one): put in the `_far` model beside the near one, with the two ranges
   and `metadata/pad = false` (else `core/block_scene.gd`, `_piece()`, counts it as a second building).
3. Night: a lit window is marked in the image's alpha (0.6; all else is 1). `core/blocks/night_glass.gd` finds windows by a
   material called "glass" and will not find these: the shader of step 1 has to add the lamp's light where alpha is under 1,
   times `oc_night`. Which windows are lit is not the same set near and far.
