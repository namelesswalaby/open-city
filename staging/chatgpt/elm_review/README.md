# A truck path through the showroom lot

**[Open the comparison](index.html)** locally. Drag the divider to move the cars. Select **Showroom** to hold the lot still and change only the model. Each full-size view is available separately. [Scaled lot study](forecourt.svg) · [Editable source](forecourt.py) · [Future assignments](assignments.md).

At b3f1426b the site is Oxgate strip 3w, square (−65, 78), on the west side of Elm Street Center. Godot placed the dealer at (−6506, 31.542, 7800) and Gully’s opposite at (−6415.8, 31.6, 7788). One existing patch was tested in memory. No game placement, assets or world saves changed.

| Current stock, trial trim | Four moves, same trim |
|---|---|
| ![The bay behind a pickup](views/day-bay-trial.jpg) | ![Same view with a clear path](views/day-clear-trial.jpg) |
| ![The lot at 21:00 in rain](views/rain-forecourt-trial.jpg) | ![Same wet lot with the moves](views/rain-open-trial.jpg) |

## What to keep

The customer doorway gains depth and the truck opening has a visible frame up close. The road view changes little. **Hold the wider rollout.** The bigger problem is legibility at night. [The dealer](views/rain-street-trial.jpg) loses its entrance against the glass while [Gully’s](views/rain-across-current.jpg) still shows where to go. The two can coexist without looking alike.

The patch adds five soffit faces using the existing pale `lamp_show` finish. The ordinary conversion in [look.gd](../../../core/look.gd) uses paint and roughness. Gully’s applies its own [window and surface treatment](../../../mods/base/scripts/gullys_finish.gd). Try a local warm reveal under the dealer canopy and a lighter glass response on one opening before adding more edges. Leave Gully’s, the world shader and the population pass alone.

## What actually blocked the route

- The game spawned twelve vehicles. Projecting the Borg’s 2.73 m mirror span along the bay axis intersects the footprints of pickups 1 and 5 and sedan 8. Sedan 11 occupies the centre walk. The straight outbound walk stopped at local depth 23.13 m, short of the 30 m target. Players can walk around it.
- In memory, keep the same cars and rows. In **block** coordinates move the near row at x 7.2, cars 1 and 5, from z 10.8 and 13.5 to −13.5 and −8.1. On x 19.6 move cars 8 and 11 from z 10.8 and 0 to −13.5 and 5.4. The four moved cars were frozen in place for the test. The original stripes remain in the captures.
- With the patch and moves, the player walked from depth 31 to 6.39 and back to 29.68 in **building** coordinates. The Borg drove from 30.97 to 3.50 and reversed to 30.95, centred at local x −11.50, 440/440 health. Straight route only. The turn from Elm, dynamic settling after a reload, seated contact, and wider driver error are untested. The door is 4.20 m wide, leaving 0.735 m on each side when centred.

## Render cost

Godot 4.7.2, Forward+ Metal, M1 Max, 1920 × 1080, seed 402, 60° vertical lens, clear 12:00 and rain 21:00. Swapped only the visible mesh on the streamed block and remapped all 17 material overrides by name. Direct comparison of all 756 collision triangles and their node transforms matched. GLB grew from 125,272 to 185,436 bytes, with no new textures. The 1,344 visible triangles became 2,460. Both the road and near views submitted 1,116 additional primitives, with zero extra visible draw calls in the matched samples.

[Paused samples](paused.csv) use current, trial, trial, current, each with 16 warmup frames then the median of 36. Street draw counts were 1,163 by day and 1,081 at night. The separate live street test alternated the same way with 18 warmup and 90 timed frames per pass. Average of the two median frame intervals, current to trial, was 16.45 to 16.39 ms by day and 16.61 to 16.68 ms in rain. Vsync masks small differences. Metal reported zero GPU timing throughout. GPU cost remains unknown. Both visual runs exited with an ObjectDB leak warning of one instance, origin undetermined.

[Camera and route script](dealer.gd) uses the [staged camera sheet](../../gemini/elm/01-kit_showroom.md) plus a 40 m approach along Elm. The moving pass was sampled at three positions. Continuous flicker and distant transitions still need a driving verdict.

## Proposed job for the Windows map lane · 3w only

After owner review, reserve the two paths in the `bays` output of [the generator](../../../tools/make_oxgate_crossroads.py) for row 7750 west only. Clear the painted divider down the truck path. Check the generated scene against the scaled plan. Pass when all twelve cars persist after reload, a player walks from the outer row to the reception desk and back, and a Borg turns in from Elm, crosses the sill and reverses out at 440 health without touching mirrors. Keep the finish decision separate. No claim has been opened.

## Repeating the comparison

For the existing review, open the HTML locally or run `node check.cjs` from this folder to check all 22 selections, slider behaviour and 44 image paths. Rebuild the sketch with `python3 forecourt.py`.

To reproduce the captures on macOS, start at the game root with Blender on the path, an empty scratch directory and the original Elm patch. Keep the generated GLB and import in the scratch project. The [camera script](dealer.gd) expects the resulting PackedScene there. The [runner](../driving/later.py) checks for a free game window before each session and uses disposable profiles. Check the two logs for the actual positions and health in addition to the completion markers.

```sh
set -e
work=.test/dec17
mkdir -p "$work/trial/art/lib" "$work/trial/art/data" "$work/trial/mods/base/models"
cp art/lib/*.py "$work/trial/art/lib/"
cp art/kit_showroom.py "$work/trial/art/"
git apply --directory="$work/trial" staging/gemini/elm/01-kit_showroom.patch
(
  cd "$work/trial"
  blender --background --factory-startup --threads 2 --python-exit-code 2 --python-expr "import sys; sys.path.insert(0,'art'); import kit_showroom as kit; kit.oc.preview=lambda *a,**kw:None; kit.build()"
  printf 'config_version=5\n[application]\nconfig/name="Elm trial"\n' >project.godot
)
python3 staging/chatgpt/elm_review/geometry.py
python3 tools/godot_running.py gate
godot --headless --path "$work/trial" --import
cp "$work"/trial/.godot/imported/kit_showroom*.scn "$work/trial.scn"
cp staging/chatgpt/elm_review/dealer.gd staging/chatgpt/elm_review/dealer.tscn "$work/"
python3 staging/chatgpt/driving/later.py day rain
```
