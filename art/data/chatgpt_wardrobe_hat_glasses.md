# NAM-127, hard hat and glasses

| Design | Script | Height beside old model | Skull height | Shirt shut to neck | Who |
| --- | --- | ---: | ---: | --- | --- |
| 38 | `art/town_signal.py` | 1.035 | 184.7 cm | No | A road worker setting out cones in a yellow hard hat and reflective vest. |
| 37 | `art/town_assembly.py` | 1.012 | 180.6 cm | No | A second-shift assembler with dark blue frames, a blue work shirt and steel-toe boots. |

## Wardrobe

`dress()` accepts two optional colours. `hard_hat="#f2c431"` adds a separate shell with a short peak, a rolled edge and a dark suspension band. The short cut stays close to the skull. `frames="#203347"` adds rims, a bridge and arms that hook behind the ears. It takes precedence over painted `face.glasses`.

The kit uses one opaque material. I left the lens openings empty to keep the same sheet and draw call. The new pieces use spare space beside the ears and the cut patch. The existing far simplifier retains the hat's outline with 86 triangles.

For a shirt with `foot`, the V and collar edge now supply the shading. The two dark patches below the collar disappeared. The assembly shirt changed by 4,049 pixels on the sheet, confined to the area below the collar.

## Builds and measurements

Python 3 parsed the wardrobe and all 33 town scripts. Blender 5.3.0 built each person individually through the shared wrapper and `art/build.py` under `.test/wardrobe/`. Both sheets are 1,024 × 1,024. Each GLB carries one material and one embedded copy of the sheet.

| Design | Near triangles before → after | Far triangles before → after | Accessory triangles near / far | Rigid parts triangles | Head-only corners near / far |
| --- | ---: | ---: | ---: | ---: | ---: |
| 38 | 7,864 → 7,736 | 1,326 → 1,382 | 272 / 86 | 4,490 | 169 / 64 |
| 37 | 7,464 → 7,812 | 1,292 → 1,408 | 348 / 74 | 4,500 | 259 / 70 |

The GLB contains eleven rigid parts. The skin JSON holds the nineteen-bone weights. I read the GLB positions and UVs, found all 145 distinct hat points and 180 distinct glasses points in the `head` part, and matched them to the near skin within 0.1 mm. Every accessory corner in both skins had weight 1.0 on `head` and zero elsewhere. Moving a single hat corner to `neck` in a copy failed the check at near index 4348 and, in a separate copy, far index 944.

The shell top sits 33.5 mm above the highest hair point near and 33.2 mm far. Vertical rays from all 682 near and 47 far head corners above 170 mm relative to the head joint hit the shell overhead. The smallest vertical clearances were 32.02 and 31.38 mm.

I ran `python3 tools/body_sizes.py town_signal town_assembly` in the temporary copy with the multipliers from batch 5. Both passed height and all 16 other measures. The test measures to the skull. In centimetres, 38 measured 46.6 across the shoulder points, 56.5 with arms, 38.5 × 26.6 at the chest and 17.0 × 21.1 at the head. For 37 the same figures were 45.0, 54.2, 36.9 × 25.7 and 16.5 × 20.7.

## Repeat builds and daylight views

I built `town_college`, `town_ivory`, `town_bank` and `town_ledger` twice before editing and once afterwards. All 16 SHA-256 comparisons matched across all three builds, covering the count JSON, sheet, skin JSON and GLB for each. The near and far points, normals, UVs, triangles, bones and weights also compared equal. The builds and hashes are in `.test/wardrobe/` under `before`, `repeat`, `after` and `final.sha256`.

I inspected the matched Blender daylight views in `.test/wardrobe_pictures/`. The comparison sheets put the originals above the changed heads, front, side and back, with a collar close-up on assembly. The rigid parts show their cut edges at the shoulders. The far signal skin retains the short brim and solid crown from the front and side.

[Signal](../../.test/wardrobe_pictures/signal_comparison.png) · [Assembly and collar](../../.test/wardrobe_pictures/assembly_comparison.png) · [Far front](../../.test/wardrobe_pictures/town_signal_after_far_front.png) · [Far side](../../.test/wardrobe_pictures/town_signal_after_far_side.png)

The checks cover these two builds in the rest pose. Other hair volumes, movement, in-game lighting, 4K play and GPU timing remain untested. Godot was not run.
