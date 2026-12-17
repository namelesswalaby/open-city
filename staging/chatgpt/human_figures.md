# Human figures · 554

## Try it

Use third person and sit on a street bench. Watch from the side as the hips lower, the knees fold and the hands come to rest. Stand up facing away from the bench. The knees should clear the boards before the turn finishes. A passer-by on the next seat can glance at a phone while the other hand rests.

Watch a group walk away, then catch up. Check their clothes and stride through the change of detail. Try a different shirt and hair, then get into a car. The hands should follow the wheel. In first person the driver’s head should disappear.

Watch a pedestrian fall, settle on the road and stand. Check the shoulders, sleeves and shoes throughout, especially if the fall starts beyond 15 m. The character should gather their feet underneath them before getting up.

## What changes in play

The 19 bones in `core/human_rig.gd` share one skin. Their poses are in skeleton space with +Z forward. Each vertex follows one joint. Hip, knee and ankle targets use the length of each build’s legs. The foot probes sample the local floor. The seated shape follows the seat marker and the boards support the underside of the thighs. The visible body eases out from the last seat while the player or NPC regains control. On a train that point travels with the car.

The existing pick selects a street design consistently. Height and width still come from the NPC definition. The designs also vary in shoulder span, abdominal depth, hip width, limb thickness, leg length and posture. Player choices, uniforms and prescribed headwear use the wardrobe body. Clothing colours supplied by an outfit override matching slots. Stock driver and passenger models use the same controls above the waist. The vehicle keeps its wheel and seat positions.

The simulation still owns movement, the seat table, held items and named action parts. Headless play loads no skins. Robots and custom figures without the rig setting keep their models. The nine local physics bodies in `core/limp.gd` drive the same 19 bones on the player and pedestrians. Each design sets the joints and limb collision boxes. The head retains its standard collision box so a hat or hair cannot prop the body up. The palms follow the forearms and the shoes follow the shins. Only the existing body and limp state are shared.

On a fall the skin takes 0.1 s to pass from the last stride to the solver. When a prone character gets up, a 0.64 s visual transition starts at the previous world pose. Large teleports skip it. Loose pieces, bodies without a trunk and some damaged upright actions still need the separate meshes.

A walker switches to the simpler mesh past 15 m and back inside 14.55 m. Both meshes use the same distance along the stride. Distant walkers reuse up to 48 joint poses per design. They skip foot rays and the small gesture pass. Sitting, stopping, a held item or a named action brings back full detail. The switch adds no traffic or network messages.

## Editable meshes

`mods/base/figures/person.json` declares the folder, street design count, distance in metres and base step length. In `mods/base/models/people/`, 00 is the wardrobe body, 01–23 are paired street meshes, and `pieces.json` supplies its hair, hat and beard options. The JSON files are the geometry source. Each level has a palette and one entry per joint. Each joint contains signed XYZ coordinates in tenths of a millimetre followed by a list of triangles. Each triangle is a palette index and three zero-based vertex indices. The palette combines an sRGB hex colour, a role number from the `ROLES` list in `core/human_geometry.gd` and a shade multiplier. Zero keeps the authored colour. The two meshes share proportions and joint placement.

The optional `human_rig.shoulder_fit` entry for a design is a pair of numbers. The first sets shoulder spacing as a fraction of the standard span. The second scales upper arm thickness, tapering toward the wrist. Fitted collars slope down about eight degrees. The loader shapes the upper chest, sleeves and arms once for both meshes and retains the design’s original waist, hips, legs and height. Style 09 on the left of the test bench has 27.8 cm between joint centres before character scaling.

## The navy suit and the neck joint

The [street art reference](../../art/ART_DIRECTION.md) starts with what is already in the game. Compare the suit [from the front](../../pictures/windows407/suit.jpg), [from the side](../../pictures/windows407/profile.jpg), [close up](../../pictures/windows407/portrait.jpg), [on a turn](../../pictures/windows407/turn.jpg) and [at walking distance](../../pictures/windows407/far.jpg).

The 23 street designs each use four pairs in `human_rig.builds` in `mods/base/figures/person.json`. The first value controls fat and the second muscle, from 0 to 1. A separate “street build” draw keeps the person in the same outfit. The player, the uniform wardrobe and all 19 joint positions along the height axis stay separate from the choice.

For a new outfit, record the pair it was drawn on in its top-level `cut` field and include that pair in the presets. For example, the green hoodie has `"cut": [0.25, 0.21]`. The loader scales width and depth relative to that cut in both meshes. This preserves the original silhouette on its matching preset. The navy suit uses the original full-size pattern without a `cut`. The loader computes normals and bounds after fitting. Each distinct pair used on a design keeps two meshes and its own cached walk poses.

The player and uniforms still use 00. There is no food, exercise, fitness effect or new saved or networked value. To use this for changes over time, a future system would supply the selected pair and refit the visual body when it changes.

The shared 19-joint skin includes a short inner ring at the neck, with the bottom on the neck and the top inside the head. The original outer neck, jaw and shirt collar stay in place. The rendered check looks for a closed ring of triangles crossing the two joints in all 23 street looks, near and far. For a visual check, watch the back of the jaw as someone looks down or leans to sit.

## Repeat the rendered check

Run the standard host load first. In a checkout with imported assets run the following in a window.

```sh
godot --path . --disable-vsync --audio-driver Dummy --fixed-fps 30 res://tools/human_rig.tscn -- --solo --map=base:region --seed=17 --no-capture --record-rig
```

Expect `HUMAN_RIG: PASS`. The scene uses the real player, street bench, seat table, pedestrians and sedan. It checks entry and exit, five seated bodies, the knees during the turn, distance in both directions, the uniform and robot paths, steering, head visibility and a passenger. Pictures and the optional frame sequence go under `.test/554/`. Remove `--record-rig` and add `--rig-break=detail` to keep one walker at full detail. Expect a failure with 22 of 23 walkers reduced.

The check also hands every distant walker to physics, checks the nine bodies and releases them. Three builds fall and recover on the street. The test checks rotations against the solver and inspects the player separately. The recorded run also checks the step between head positions at 30 fps. To test failure detection replace `--record-rig` with `--rig-break=limp`. The check must fail when one fallen character switches to the old mesh.

For a timing run remove both `--fixed-fps 30` and `--record-rig`, and add `--rig-cost`. This replays the same route under a fixed camera. Four passes in each mode alternate order, with 40 warm-up frames then 120 measured frames each. Divide the total measured frame count by elapsed time across those passes.

| 23 walkers at a distance | Triangles on the walkers | FPS across 480 frames |
| --- | ---: | ---: |
| Full detail forced | 173,717 | 102.4 |
| Automatic detail | 30,367 | 122.7 |

Measured on the Mac in the debug game at 3200 × 1800, clear weather, with other pedestrians and traffic disabled. These are whole-frame rates for this staged route. They do not predict a busy multiplayer street. The existing paired checks cover seat ownership and the underlying motion on host and guest. A person still needs to judge appearance and clipping in play.


## Old models at longer distances

Use `--rig-blocks` in place of `--rig-cost` for the longer view. This runs the original animation and separate meshes against the current distant rig at roughly 45 m. The same 23 walkers retrace the same route. Counts include the whole scene and its render passes.

| Model | Mean draw calls per frame | FPS across 480 frames |
| --- | ---: | ---: |
| Original separate parts | 2,158 | 107.6 |
| Current distant skin | 1,274 | 122.4 |

The original GLB has 660 triangles even with all hair and hat choices included. Only a subset is worn, but separate parts cost more draw calls. The current distant skin uses one surface per person. Keep the 15 m switch. A merged version of the original meshes would need its own timing run.
