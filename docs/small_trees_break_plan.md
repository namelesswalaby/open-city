# NAM-160 | A young tree gives way

Drive a sedan into a young pine. Hear the crack, see the top tip forward and keep driving. A full-grown pine still stops the car. Start with one kind of tree and one car.

I read commit `3bfd6f2b3`. I ran no game or checks. The first section describes the files. The size table applies a proposed rule to those measurements. The cutoff, costs and timings are guesses for a first try.

## What happens today

A scattered tree stands in a shared static body named `Trees`, `Trees2` and so on. The trunk has a box. The crown has no solid of its own (`core/square.gd:1309–1357`). These are the paths for a hit on that box.

| Hit | What the code does |
| --- | --- |
| Car | The host watches contacts. A body with a successful `rammed` call can let the car through. A tree has no such method. The ordinary bump can stop the car and cause crash damage from the change in speed along the side of the hit. The default threshold is 3.5 m/s. See `core/vehicle.gd:370–371,984–1013,1831–1860` and `core/knock.gd:99–111`. |
| Truck | The army truck takes the same bump. Its 2,600 kg can change the result of the collision. The trunk stays up. See `mods/base/vehicles/army_truck.json:3–9` and `core/vehicle.gd:995–1013`. |
| Tank | Even the 30,000 kg tank meets the same solid. Its crash armor lets 5% of crash harm through. Its gun can hit the trunk and set off a blast just short of it. See `mods/base/vehicles/tank.json:2–17` and `core/vehicle.gd:995–1013,1487,3003–3014`. |
| Bullet | A direct shot stops at the trunk. The pass-through test here is for people. The tree has no `hurt` method. A shot can leave a mark if the window check misses and the mark system is present. See `core/combat.gd:317–327,1550–1559,1573–1578`. |
| Blast | The search skips static bodies without `hurt`. A trunk can still block the ray to someone behind it. See `core/combat.gd:2036–2043,2060–2063,2114–2126`. |

The loose list covers signs, bins, hydrants, mailboxes, ticket machines and benches (`mods/base/knocked/loose.json:2–10`). Both the host and the guest driver look for `Street` bodies (`core/knock.gd:81–91,99–102`). The tree entry calls the trunk static wood and leaves its key for a later job (`mods/base/kinds/tree.json:1–5`).

## Which trees count

Use both the planted height and the width of the wood. **Small means at most 4 m tall and at most 0.21 m across** (about 13 feet and 8 inches). Call the rest big. The height keeps the falling top short. The width keeps a thick, short oak solid. Try the cutoff from the driver’s seat to see if the difference is clear.

All three scattered kinds have a box 0.40 m wide and 0.42 times the tree height plus 0.60 m tall. It starts 0.60 m underground. Even the plain fallback has that box, though its drawn trunk is 0.34 m wide (`core/square.gd:1324–1357,1368–1376`). Use the box to find the hit. Judge thickness from the model.

The table gives the diameter at the first ring above ground and the height from ground to tip in the model. The last column gives the rule for a planted copy. These are the three kinds in `mods/base/models/tree_*.glb` and `art/street.py:36–66`.

| Kind | Model trunk width | Model height | Small or big in a square |
| --- | ---: | ---: | --- |
| Oak | 0.54 m at 0.50 m | 8 m | Small up to about 2.73–3.62 m at ordinary widths, depending on the copy. Big above its own limit. |
| Pine | 0.34 m at 0.60 m | 10 m | Small through 4 m at the crags and on the moor. Big above 4 m or over the width limit. |
| Poplar | 0.30 m at 0.50 m | 11 m | Small through 4 m at ordinary widths. Big above 4 m. |

Multiply the model diameter by planted height divided by model height, then by the kind's width and the copy's width factor of 0.86 to 1.14. Use the actual horizontal scale of the copy. The height defaults to 5–9 m. A stand can change it and blend at the edges (`core/square.gd:721–741,1091–1093,1123–1135,1276–1289,1333–1336`).

I found oak and poplar ranges spanning 2.2–16.4 m in block scatters. See `mods/base/blocks/oxgate_boilers_73_72.tscn:13` for a young pair and `mods/base/blocks/oxgate_quad_72_77.tscn:20` for tall poplars. Pines run from 3–4.5 m in `mods/base/blocks/crags.json:71` and 3–5.5 m in `mods/base/blocks/moor.json:53` to 9–15 m in `mods/base/blocks/forestry.json:30–31`. The regional stand reaches 22 m (`mods/base/maps/region.json:11`). At 4 m the crags pine is about 0.15–0.20 m across with its 1.3 width setting.

Other planting uses the same trees or builds them into a place. Keep these fixed in the first piece.

| Place or kind | Width and height | Call |
| --- | --- | --- |
| West and edge woods | Same three model widths. West uses width factors 1.03 or 1.12 for oak, 1.45 for pine and 1.62 for poplar. Heights use 11–19 m plus noise, with shelter and a chance of scaling down to 45%. The edge starts at 11–20 m with noise and shelter. See `mods/base/ways/west_forest.gd:7–12,91–103` and `mods/base/ways/edge_forest.gd:242,261–286`. | Both sizes possible. Separate grove roots. Distant copies have no collision. |
| Mill Falls oak and poplar | Same model widths scaled to height. The bank has 9–16 and 10–18 m trees. Placed trees span 5.6–14 m. Both use the 0.40 m box. See `mods/base/blocks/mill_falls.tscn:73,82`, `core/blocks/dress.gd:206–237` and `core/blocks/village.gd:296–310`. | Big. |
| Damhead oak and pine | The scene examples use the model sizes above. See `mods/base/blocks/damhead_promenade.tscn:210–218` and `mods/base/blocks/damhead_terrace.tscn:217–225`. | Big. |
| The Branches | Hall and walk trees have 0.33 m trunks at the upper ring and reach about 3.6 m. The hall box is 0.33 m wide and the walk box is 0.44 m. Lounge trees have 0.24 m bases and tops at 2.46–3.59 m. Small planters have 0.14 m bases and stand about 2.5 m tall. See `art/branches_canopy.py:31–36,51,66–68`, `art/branches_paths.py:65–67`, `art/branches_lounge.py:60–65`, `art/lib/branches_fit.py:172–175` and `mods/base/sets/branches_signage.gd:35–50`. | Big by width except the small planters. Those are small decorations. |
| The Branches terraces and beds | Oak and pine have 0.54 m solids and a 7–9.5 m height setting. Multi-stem beds have 0.42 m solids and tallest stems of 5.59 m times 0.82–1.12. West garden trees have 0.52 m solids and reach about 8.5–9.9 m above the bed. See `art/branches_terraces.py:64–80,100–103`, `art/branches_masonry.py:87–94,130–135` and `art/branches_w1.py:343–358,365–368`. | Big. |

The garden center has little trees on tables. The leaves rise 0.83 m above the pot with no separate trunk (`art/oxgate_garden_centre.py:343–347`). Treat them as small scenery. I found model files for jack pine, young growth and two overgrown fence rows without finding a placement by those names. The jack pine is about 6 m tall with a 0.29 m ring above its base. The young growth patch includes 2.5–5 m saplings. The fence rows have 0.24 m trunks and tops at 4.45–8.9 m. See `art/kit_jack_pine.py:62–68`, `art/kit_young_growth.py:118,126–135` and `art/kit_fencerow_grown_a.py:43–44,89–99` and `art/kit_fencerow_grown_b.py:41–42,86–95`. The pine and fence trees are big. The patch has mixed heights.

## First piece

Use just `tree_pine` in ordinary square scatters and `base:sedan`. Put the proposed rule in `mods/base/knocked/small_trees.json` under a new `trees` list. Keep it out of `kinds`, which makes street props (`core/knock.gd:118–144,165–171`).

```json
{
  "trees": [{
    "model": "base:models/tree_pine.glb",
    "vehicle": "base:sedan",
    "max_height_m": 4.0,
    "max_width_m": 0.21,
    "ring_width_m": 0.34,
    "cut_height_m": 0.60,
    "loose_at": 6.0,
    "mass": 20.0,
    "fall_s": 0.7,
    "life_s": 3.0,
    "max_falling": 8,
    "sound": "sounds/impacts/impact_wood_1.wav"
  }]
}
```

Speeds are in meters per second and mass is in kilograms. The wood file names a missing break sound. Try the existing wood impact and listen for a convincing snap (`mods/base/materials/wood.json:6–10`, `mods/base/sounds/foley.json:21`).

Touch three core files.

1. **`core/square.gd`** keeps one draw per kind in each scatter. Give each eligible trunk a link to its `KindN` batch and slot. Use the square, scatter entry and original spot number as its key. The slot counts only copies of that kind. Keep the original transform and tint. Skip missing models. Build the body before adding it to the world. The old trunk-by-trunk order cost 60 ms per tile against 10 ms together (`core/square.gd:1059–1069,1312–1346`).
2. **`core/knock.gd`** uses the existing shape contact and the speed just before impact. Look up the exact shape owner. Below 6 m/s the tree stands. At or above it, the host marks the key once, disables that box safely after the callback and hides just that slot with a zero-size transform. Use the street speed rule and clear the false crash as for a sign. The 1,100 kg sedan keeps 1,100 / 1,120 of its speed, about 9.82 m/s from 10. See `mods/base/vehicles/sedan.json:8` and `core/knock.gd:30–45,94–111,215–231,351–354`.
3. **`core/city.gd`** listens for a separate `broken_trees` table through the existing shared-state hook. Send one entry with the key and fall direction using `Net.share_add`. A late joiner gets the table. Apply it quietly on entry, after live planting or reading the kept trees, and when a square comes back from memory. See `core/net.gd:179–202` and `core/city.gd:362–365,373–381,2005–2008,2360–2375,2785–2790`.

The guest driver predicts the same speed and lets only that box through. Use the existing 1.5-second wait. Restore the box on a timeout unless the host confirmed the hit. Play the fall once on confirmation. A late joiner sees the stump. A guest who was away when the hit happened gets the same result on return. See `core/knock.gd:48–91`.

### Two pieces

Each model is one part. There are no loose branches to call up. Split the existing pine mesh once at its 0.60 m bark ring. Cache the two halves and close the cut with a flat face. At 4 m the stump is 0.24 m high. Keep it visible and low enough to drive over, with no solid. Reuse the original scale, turn and leaf tint. No new model files.

Tip the top away from the bumper along the car's travel, as the loose prop does in `core/knock.gd:248–259`. Start at the cut, turn it onto its side in 0.7 seconds and fade it out by 3 seconds. Use a short animation with no loose physics body. The driver can pass through it. The stump stays until the game ends.

The kept file holds the original trees. Keep the original slot numbers even after a break. A disabled box can stay in place for the existing tree count check in `core/main.gd:5092,5911–5929`. On a file read, rebuild the links from the saved boxes and batch places. Match the foot and kind once, then keep the slot. Leave ambiguous matches standing. Never use a changing physics shape number as the shared key. Headless runs need the saved `places` data or the planting records when baking is off. See `core/batch.gd:175–205` and `core/baked.gd:1042–1044,1183–1195,1857–1871`.

Keep the far view cheap. It draws a box of leaves from the map, so a felled tree may still show at a distance. Check the handoff on the way back. The near tree must stay down. See `core/far_view.gd:299–310`, `core/middle.gd:16` and `docs/lessons/streaming.md:13,16,22`.

Street breaks already save the kind and day. The loader checks the numbered street list. A tree needs its own place check before it can survive a restart. For now use the shared table until it clears at the title. See `core/world_save.gd:36–37`, `core/main.gd:2911–2918,2969–2976,2987–3017` and `core/net.gd:249–256`.

## Fifty trees at full speed

Line up 50 four-meter pines along a straight shoulder, 10 feet apart. Drive the sedan down the line at full throttle from a flying start. Record entry speed, each hit, exit speed and any stop. Repeat on the same route with the rule off, driving just clear of the trunks. Compare the same camera and traffic settings. Also time a full-speed pass just clear of the trees with the rule on to find the standing cost.

Count the worst frame gap, physics step, time per swap, draws, live tops, stumps, bodies and bytes sent. Check the frame with the most hits and the return trip. Record what remains after three seconds and after unloading the square. Use the windowed timing idea in `tools/knock.gd:3–5,78–80`. The lesson on pileups gives loose parts a time and count limit. A slow frame can also pile up physics steps (`docs/lessons/what_we_missed.md:30–32`).

Try **eight falling tops at once** across the game. Settle the oldest early when the ninth falls. All 50 must give way. Batch the stumps by square and drop them with the square. Aim for no new physics bodies, at most one extra stump draw per affected square and under 1 ms of extra work on the busiest hit frame. These are targets to measure.

## One headless check

Add a branch in `tools/knock.gd` before the street check at lines 70–74. Use the existing `--knock` entry in `core/main.gd:1523–1526`. The current sign checks and fault switches are in `docs/testing_catalog.md:780`. The following switch and result are proposed.

```sh
godot --headless --path . -- --host --knock --knock-alone --knock-trees --map=base:region
```

Use a flat test strip with two nearby pines in one batch. Drive the sedan into a 4 m pine at 10 m/s. Require one break, a disabled box, one hidden slot, one stump and a forward fall. Check the neighbor's transform, tint and solid. Require the car to cross the foot at over 9 m/s without crash damage. At three seconds count zero falling tops. Bring the square back from memory and from its kept file. Check the stump and drive through again.

Reset the strip. At 2 m/s the small tree must stop the sedan. At 10 m/s a 10 m pine must stop it with its box and drawing intact. Check the car stays on the approach side. Count a missing case as failure.

End with `KNOCK TREES: PASS` and exit 0. Add `--knock-break=tree-box` to leave the hit box enabled. Require `KNOCK TREES: FAIL` and a nonzero exit even if the speed correction carries the car through. The solo run leaves the guest check open (`tools/knock.gd:164–165`). Before landing, check a guest driving, a late joiner and matched pictures of the break in play.

## Two questions for walaby

1. Should a tree stay down until the game ends or across saves until somebody replants it? I pick the game session first.
2. Should the fallen top block the next car or lie clear of traffic? I pick a clear road for the first try.

## What I looked for and did not find

I checked the existing work index, plans, decisions, game code, base data and model names for an earlier tree break or NAM-160 plan. I found street furniture and fence breaks, but no tree break, tree save entry, separate pine branches or wood break recording. The index lists older work on breakable things. I could only check the pinned commit and its account of other branches. I could not settle actual hit speeds, the look of the cut or the cost of fifty falls.
