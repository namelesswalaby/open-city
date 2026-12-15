# Human figures · 554

## Try it

Use third person and sit on a street bench. Watch from the side as the hips lower, the knees fold and the hands come to rest. Stand up facing away from the bench. The knees should clear the boards before the turn finishes. A passer-by on the next seat can glance at a phone while the other hand rests.

Watch a group walk away, then catch up. Check their clothes and stride through the change of detail. Try a different shirt and hair, then get into a car. The hands should follow the wheel. In first person the driver’s head should disappear.

## What changes in play

The 19 bones in `core/human_rig.gd` share one skin. Their poses are in skeleton space with +Z forward. Each vertex follows one joint. Hip, knee and ankle targets use the length of each build’s legs. The foot probes sample the local floor. The seated shape follows the seat marker and the boards support the underside of the thighs. The visible body eases out from the last seat while the player or NPC regains control. On a train that point travels with the car.

The existing pick selects a street design consistently. Height and width still come from the NPC definition. The designs also vary in shoulder span, abdominal depth, hip width, limb thickness, leg length and posture. Player choices, uniforms and prescribed headwear use the wardrobe body. Clothing colours supplied by an outfit override matching slots. Stock driver and passenger models use the same controls above the waist. The vehicle keeps its wheel and seat positions.

The simulation still owns movement, the seat table, held items and named action parts. Headless play loads no skins. Robots and custom figures without the rig setting keep their models. Physical ragdolls and damaged figures use their original part meshes, so a change of silhouette can be visible there.

A walker switches to the simpler mesh past 15 m and back inside 14.55 m. Both meshes use the same distance along the stride. Distant walkers reuse up to 48 joint poses per design. They skip foot rays and the small gesture pass. Sitting, stopping, a held item or a named action brings back full detail. The switch adds no traffic or network messages.

## Editable meshes

`mods/base/figures/person.json` declares the folder, street design count, distance in metres and base step length. In `mods/base/models/people/`, 00 is the wardrobe body, 01–23 are paired street meshes, and `pieces.json` supplies its hair, hat and beard options. The JSON files are the geometry source. Each level has a palette and one entry per joint. Each joint contains signed XYZ coordinates in tenths of a millimetre followed by a list of triangles. Each triangle is a palette index and three zero-based vertex indices. The palette combines an sRGB hex colour, a role number from the `ROLES` list in `core/human_geometry.gd` and a shade multiplier. Zero keeps the authored colour. The two meshes share proportions and joint placement.

## Repeat the rendered check

Run the standard host load first. In a checkout with imported assets run the following in a window.

```sh
godot --path . --disable-vsync --audio-driver Dummy --fixed-fps 30 res://tools/human_rig.tscn -- --solo --map=base:region --seed=17 --no-capture --record-rig
```

Expect `HUMAN_RIG: PASS`. The scene uses the real player, street bench, seat table, pedestrians and sedan. It checks entry and exit, five seated bodies, the knees during the turn, distance in both directions, the uniform and robot paths, steering, head visibility and a passenger. Pictures and the optional frame sequence go under `.test/554/`. Remove `--record-rig` and add `--rig-break=detail` to keep one walker at full detail. Expect a failure with 22 of 23 walkers reduced.

For a timing run remove both `--fixed-fps 30` and `--record-rig`, and add `--rig-cost`. This replays the same route under a fixed camera. Four passes in each mode alternate order, with 40 warm-up frames then 120 measured frames each. Divide the total measured frame count by elapsed time across those passes.

| 23 walkers at a distance | Triangles on the walkers | FPS across 480 frames |
| --- | ---: | ---: |
| Full detail forced | 173,717 | 102.4 |
| Automatic detail | 30,367 | 122.7 |

Measured on the Mac in the debug game at 3200 × 1800, clear weather, with other pedestrians and traffic disabled. These are whole-frame rates for this staged route. They do not predict a busy multiplayer street. The existing paired checks cover seat ownership and the underlying motion on host and guest. A person still needs to judge appearance and clipping in play.
