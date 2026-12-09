# Lessons from the PS2-era crime games, second pass: what we knew and did not do

*Written 2026-12-09 by Claudia on the Mac, on walaby's word: "can we actually study those games so we don't
keep making mistakes that we could have already known about". The first pass is `streaming.md` (2026-12-06).
This one sets each of their techniques beside what Open City does today, read from our own code, and names
the item that closes each gap. From public sources only (below); nothing was read from any game's files.*

## Why a second pass

`streaming.md` row 8 already said it: those games drew nothing hidden behind solid blocks, and it took one
of them from 20 to 30 fps. We wrote "not needed yet". Three days later walaby stood on an underground
platform at 11 to 15 fps while the whole city above him was drawn (5,300 to 5,600 draw calls, against
500 to 900 in open country). We knew the answer and did not use it. This page is so that does not happen
again: each lesson has a status, and a lesson marked **gap** has an item.

## Their techniques, against ours

| # | What they did | Open City today | Status |
|---|---|---|---|
| 1 | **Zones.** The world was cut into areas. A tunnel or subway model carried a flag that kept it invisible until the player stood in a zone marked as that interior, and an interior was never drawn from outside ([2], [3]). | Occlusion culling is off in `project.godot`; nothing hides the city from an underground station or an interior from the street. | **Gap.** PC item 369 (one station first). |
| 2 | **Every object's draw distance is in its data**, and an object is unloaded at its largest draw distance plus 50 m (30 m if it does not fade). Objects fade in and out unless told not to ([2]). | `visibility_range_end` is set in five places in code (lights, a figure's parts, a car's driver and badge, copies in a square), not in each model's or prop's file. | **Gap.** PC item 371 (one block's props first). |
| 3 | **Far versions** of buildings, the skyline kept loaded ([1], `streaming.md` 3, 10). | Far squares and stand-ins exist (Ada's far view). | Done in part. |
| 4 | **Built once, shipped ready.** The map's sectors were built at the studio and laid out on the disc by place, so nearby things were read together ([1]). | Each player's machine builds the squares itself and keeps them (`core/baked.gd`, `user://baked/`). A square's stamp hashes the code files that shape it (`SHAPERS`, 14 files), so **any change to any of them throws every kept square away**. Those files changed in 29 commits in the last two days: every update rebuilds the player's whole city live. walaby's reports show 0 squares read from the bake. | **Gap.** Mac item 372. |
| 5 | **Few cars, near, and cheap when far.** A car was made about 70 m away if the player could see the spot, 15 m if not; removed at about 90 m seen, 25 m unseen (later: unseen for 2 s). People were made nearer still. Beyond about 20 m a car ran on reduced physics with no collisions ([4]). | Cars appear 45 to 140 m out (100 m where seen) and are removed at 175 m (`mods/base/scripts/ambient.gd`): about four times the area of 90 m. Every traffic car is a full `VehicleBody3D` at every distance. Reports show 16 to 25 cars near (usually 6) and physics at 20 to 56 ms with nothing awake. | **Gap.** Mac item 373. |
| 6 | **Collision is its own, simpler model**: a tenth of the visual polygons is the usual figure ([1]). | Three places build a trimesh from what is drawn (`core/square.gd`, `core/main.gd`, `core/blocks/banks.gd`). | To check, inside item 373. |
| 7 | **Slow the player where loading is weakest**: a building across a long fast road, 5 to 10% more drag in hard places ([1], `streaming.md` 4). | The loader widens its reach with speed; nothing in the map slows anyone. | Not needed while the reach holds. Revisit if item 372 does not end the pop-in. |
| 8 | **Fog and far clip set by hour and weather in data** ([`streaming.md`] 9). | Haze by height, in data. | Done. |
| 9 | **Weather picked from a table each game hour, blended over the hour** ([1]). | Weather keeper, in data. | Done. |
| 10 | **One slow core, 32 MB: every cost was cut to the bone.** | We have many cores, gigabytes and a graphics card, and use one core for nearly everything: only a square's ground heights and file reads go to other cores (`core/city.gd`, `core/middle.gd`); making a square's meshes and nodes, the traffic and physics all run on the main one (Jolt is not set to its own thread in `project.godot`). | **Gap.** Mac item 374. Their lessons are about not doing wasted work; our hardware is for doing more of the right work (farther draw, more cars near), on all the cores. |

## What they got wrong, so we need not

- The map was built before streaming existed, so the artists cut and shared textures and the city came out
  bland ([1]). Ours: every new kind of content passes the speed tour (Mac item 367) before it lands.
- For most of the first game's making the frame rate was below 10 and the map had holes; it became
  playable in its last months ([1]). Slow now is not the end; finding the cost late is what hurts, so we
  measure every build.
- Cars on reduced physics drove through walls when far away ([4]). If item 373 makes far cars cheap, a car
  coming into view must have its full physics before it can touch anything the player sees.
- Looking away removed the cars ahead, and players used it; the fix was "unseen for 2 seconds" ([4]).

## How this page is kept

When a play report or a check shows a cost, look here first. If a row covers it, do what the row says. If
none does, find what those games did, add a row, then queue it. A row's status changes only in the commit
that does the work.

## Sources

[1]: https://gist.github.com/WillPresley/d57d48b3d5f7f7b4bde4a2a3547c7de6 (a copy of a former technical
director's blog on the trilogy's making)
[2]: https://www.grandtheftwiki.com/Item_Definition
[3]: https://www.grandtheftwiki.com/Cullzone.dat ; https://www.grandtheftwiki.com/Interior
[4]: https://libertycity.net/news/8122-how-cars-appear-and-disappear-in-the.html
