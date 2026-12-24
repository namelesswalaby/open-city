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
| 4 | **Built once, shipped ready.** The map's sectors were built at the studio and laid out on the disc by place, so nearby things were read together ([1]). | Each player's machine builds the squares itself and keeps them (`core/baked.gd`, `user://baked/`). A square's stamp hashes the code files that shape it (`SHAPERS`, 14 files), so **any change to any of them throws every kept square away**. Those files changed in 29 commits in the last two days: every update rebuilds the player's whole city live. walaby's reports show 0 squares read from the bake. | **Gap, in part.** Item 372 (Iteration 531): the stamp now hashes the scripts' code, not their comments; but the last 30 updates all changed real code, so the rebuilds end only with a bake shipped in the zip (the PC's packing, then a Mac item to read it). |
| 5 | **Few cars, near, and cheap when far.** A car was made about 70 m away if the player could see the spot, 15 m if not; removed at about 90 m seen, 25 m unseen (later: unseen for 2 s). People were made nearer still. Beyond about 20 m a car ran on reduced physics with no collisions ([4]). | Cars appear 45 to 140 m out (100 m where seen) and are removed at 175 m (`mods/base/scripts/ambient.gd`): about four times the area of 90 m. Every traffic car is a full `VehicleBody3D` at every distance. Reports show 16 to 25 cars near (usually 6) and physics at 20 to 56 ms with nothing awake. | **Half.** Item 373 (Iteration 534): made 30 to 90 m, removed at 120 m unseen (`traffic/reach.json`); far cars without physics built and checked (`carsnear`) but off, because at the pickup crawl the bodies were not the cost: 20 cars are some 8 ms, 3.5 of it the driver script, and freezing 18 saved nothing. |
| 6 | **Collision is its own, simpler model**: a tenth of the visual polygons is the usual figure ([1]). | Three places build a trimesh from what is drawn (`core/square.gd`, `core/main.gd`, `core/blocks/banks.gd`). | **Checked** (item 373): two places, not three. `core/square.gd`'s ground solid is the drawn 2 m grid, about 5,000 triangles a 100 m square, every square: a `HeightMapShape3D` would be the simple one. `core/blocks/banks.gd`, one per bank. `core/main.gd` builds none. Not changed: not measured as a cost. |
| 7 | **Slow the player where loading is weakest**: a building across a long fast road, 5 to 10% more drag in hard places ([1], `streaming.md` 4). | The loader widens its reach with speed; nothing in the map slows anyone. | Not needed while the reach holds. Revisit if item 372 does not end the pop-in. |
| 8 | **Fog and far clip set by hour and weather in data** ([`streaming.md`] 9). | Haze by height, in data. | Done. |
| 9 | **Weather picked from a table each game hour, blended over the hour** ([1]). | Weather keeper, in data. | Done. |
| 10 | **One slow core, 32 MB: every cost was cut to the bone.** | We have many cores, gigabytes and a graphics card, and use one core for nearly everything: only a square's ground heights and file reads go to other cores (`core/city.gd`, `core/middle.gd`); making a square's meshes and nodes, the traffic and physics all run on the main one (Jolt is not set to its own thread in `project.godot`). | **Gap.** Mac item 374. Their lessons are about not doing wasted work; our hardware is for doing more of the right work (farther draw, more cars near), on all the cores. |
| 18 | **Every piece of background work is small, the bookkeeping too**: resources went from queued to read to loaded over several frames, and no frame was made to wait ([`streaming.md`] 7). And what the game asks often in a step it works out once in the step. | Item 464 (Iteration 623) measured each script's share of a physics step (`tools/step_systems.gd`, `tools/step_cost.gd`). The idle bake wrote its whole index (5,530 stamps) in one step of 112 ms, standing still with nothing waiting; the trains asked "where is train n now" about 160 times a step for 16 trains (1.2 of their 1.9 ms). | **Done for these two**: the index is written on the title or when the city goes, and a train's place is worked out once a step. **Gap**: the traffic (`ambient.gd`, 2.3 ms downtown), the cars (`vehicle.gd`, 1.3 ms) and the city's own step (1.3 ms) are each an item of their own. |
| 19 | **A slow moment slows the game, it does not stall it**: the old games' world moved by the frame's own time, capped, so a heavy frame made the next one a little slower, never several frames' worth of work at once. And nobody kept fighting round a player who was down: the fight stopped and the street was cleared as they came back. | Item 483 (walaby's 0.631, a shootout downtown at 6 fps for over 30 s, on while he lay dead): Godot's fixed step ran its limit of 8 catch-up steps a frame, each 15 ms of scripts, so a slow frame made the next slower (a spiral); and the police went on sending units and setting officers on him while he lay dead. | **Done**: `max_physics_steps_per_frame` 4 (a frame past 4 steps' worth runs the world slower than the clock instead of stalling it); no unit, roadblock or officer set on a dead player (`police.gd`, `_down`); the lag report says which scripts a slow step was made of. **Gap**: the pile-up itself (strays, wrecks, loose parts round one player): row 20. |
| 20 | **What a fight leaves is cleared while it goes on**: a wrecked vehicle nobody is in is taken away as soon as no player sees it; loose parts and bodies go after a few seconds; the officers left behind are few. A pile-up round one player is never allowed to grow. | Item 488 (walaby's 0.631; his words: "when the police is coming down heavy on you there's no choice but to clean up destroyed vehicles after a few minutes"): police wrecks stayed for good, loose parts kept their 25 s, and officers left behind did not count towards the headcount, so more units came on top of them. | **Done**: `police.gd` (numbers in `response.json`, `pileup`): near a wanted player, a wreck nobody is in goes out of every player's sight after 5 s, in sight after 180 s (faded); with nobody wanted it stays as before (traffic's own rule). Loose parts go after 8 s while anyone is wanted, 24 at most; strays are 8 at most and those who can fight count a crew each. **Gap**: the dead are not touched by item 488 (the check counted at most 5 bodies at once). |
| 21 | **The overnight ride.** To find the crashes that come only after hours of loading and letting go, the player was put on a train going round the city and five machines were left running overnight: the first night lasted 10 minutes, the next 20, then until morning ([9]). | `tools/soak.py` and `tools/soak.gd`: a host and two guests carried along the motorway, a line every half hour on what grows. Nothing rides the metro all night. | **Done in part.** A leg aboard a train would soak the stations' and the trains' own loading too: a small addition to `tools/soak.gd`. |
| 22 | **A budget of kinds, not only of things.** About eight vehicle models fitted in memory: the police car and a taxi always loaded, the street's traffic from the four or so kinds its zone asked for. A model could go only once every car of it had gone, so a rare car turned up in fives ([9]). | Memory is not our limit, but variety is thin: only four kinds of car roam (`no_ambient` in every other vehicle file; the fun audit, 2026-12-18). | **Gap, for fun, not memory.** The lesson worth keeping is the zone's mix: each district's traffic kinds in its own data. |
| 23 | **Taking things away was the commonest crash.** Cars and people were removed all the time, and whatever still held one crashed ([9]). | The 0.718 bus that kept its frozen riders (Windows 438) was this kind of fault. `tools/busclear.gd` checks nothing is left aboard. | **Keep checking.** A check that clears units, wrecks or walkers also says nothing still points at them. |
| 24 | **Many people made at one spot drop the frame at once** ([9]). | Not checked against our crowd and traffic makers. | **To check**, the next time a hitch is read at a crowd. |
| 25 | **A pool of fixed size for each kind of thing, and a count against it while the map was made**: when a pool was full the next thing was not there, so the map's makers watched the count [inferred]. | The engine has pools of its own. Solid bodies: `tools/bodies.gd` watches them. The values a mesh node has to itself (`instance uniform`): one place a node, 4,096 by default. Every painted building took one, tint or none; Oxgate alone needs about 7,500, and walaby's log at 0.1.899 was two errors over and over. | **Done** for this pool: 32,768 places, and `tools/shader_places.gd` fails at six tenths of them. **Left**: 97 in 100 of those nodes have no wall that takes a tint, so a shader without the value for them would need hardly any. A new `instance uniform` on something the map has thousands of is measured first. |

## The 2013 game (walaby, 2026-12-09: "look at [the 2013 game] too. we wont be able to achieve that kind of graphical fidelity but we can learn from everything else")

Its looks are out of reach; its organisation is not. From a published frame study ([5]) and the public map-making tools' documentation ([6], [7], [8]).

| # | What it does | Open City today | Status |
|---|---|---|---|
| 11 | **A yardstick: about 4,150 draw calls for a whole busy city frame**, its four shadow cascades (about 1,000) and reflections (about 700) included ([5]). | 5,300 to 5,600 standing on one underground platform, 2,500 on a usual street. | **Gap.** Mac item 375: a draw-call ceiling in the speed tour. |
| 12 | **Interiors are rooms joined by portals** (a doorway's four corners). The outside world is one more room ("limbo"). From inside a room you draw that room, and through each portal only what that portal looks onto ([7]). Box and low-poly occluders hide what is behind big solid things outside ([6]). | Nothing hides anything: occlusion culling off, no rooms. | **Gap.** Item 369 is built as rooms and portals in the station's data, one station first. |
| 13 | **A district far off is one mesh**: several square kilometres of hills in one draw of 2,500 triangles ([5]). Every detailed model has a far parent at the same place; the parent names the distance at which its children take over ([8]). | The far view draws groups of cells as one sheet and one batch of boxes (`core/far_view.gd`). | Done. |
| 14 | **What is placed is apart from what it is**: a model's definition (mesh, collision, rooms) in one file, each placed copy (where, which far parent, its distance, a priority) in another ([7], [8]). Map pieces with a big draw distance are kept in their own group. | Blocks and models in `mods/base/`, placed by the map. | Done; per-copy draw distance is row 2. |
| 15 | **Load from a priority**: a detailed copy may be marked low priority, and the game skips making it when it is behind ([8]). | The loader keeps a time ceiling a frame, and builds a square whole. | Not yet: once item 371 gives props their own data, a prop gets a priority, and the low ones wait when squares are waiting. |
| 16 | **Extra views draw less**: reflections draw scenery only, no cars or people; a mirror out of view or far away draws nothing; grass is never drawn past a distance; distant lights and far cars' lamps are flat quads ([5]). | Shadows to 80 m (`core/main.gd`), high aircraft wake no squares (`core/city.gd`); no reflection probes. | Done in part; small things are row 2. |
| 17 | **Its known limits**: a sudden camera jump (switching who you play) costs about 5 s of loading, hidden behind a camera pull-up; flying drops detail and caps the aircraft's speed on purpose ([5]). | Same idea as row 7. | Keep in mind for any fast travel. |

## What they got wrong, so we need not

- The police drove with no thought for their own safety, and a wanted player is slowed by the chase, so a chase was never the loading's worst case ([9]). Ours went the other way until item 603: police cars that could not keep up.
- How that team judged a new idea ([9]): if it sounded fun, they built it and dealt with the trouble after, betting that a game fun enough is forgiven its bugs; and the game could not be judged in five minutes, only after a long play. The fun audit of 2026-12-18 is the same test, turned on our own game.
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
[5]: https://www.adriancourreges.com/blog/2015/11/02/gta-v-graphics-study/ (and its part 2)
[6]: https://docs.sollumz.org/documentation/maps/occluders
[7]: https://docs.sollumz.org/2.8/tutorials/creating-interiors/create-ytyp ; https://docs.sollumz.org/documentation/maps
[8]: https://docs.fivem.net/docs/assets-manual/beginner-series/part-6/ ; https://docs.sollumz.org/documentation/maps/entities
[9]: an interview with a programmer of the first game in 3D (its vehicle and pedestrian code, the trains, the cars' memory budget), a transcript walaby pasted on 2026-12-18. Rows 21 to 24 and two lines under "What they got wrong" are from it; its points on streaming, slower roads and drawing nothing behind buildings were already rows (from [1]).
