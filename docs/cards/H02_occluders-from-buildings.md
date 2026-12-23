# H02: a tall building hides what stands behind it, so downtown draws less (the cheap way)

**Who:** not yet given. **Model:** Opus. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Oxgate's pieces come first; this starts when a machine has room. Step 1 needs a window on the Windows PC.
**Lands on:** main, as soon as it loads and its own checks pass. One square first, then the rest.

**Touches:** one new script that makes a square's occluders (name (E): `core/occluders.gd`), the one line that calls it, a new check `tools/occluders.gd` with its line in `core/main.gd`, `tools/sweep.json`. Numbers go in a data file in `mods/base/`.
**Must not touch:** interiors' rooms and portals (`core/blocks/rooms.gd`, `mods/base/blocks/station_under.tscn`): that is the dear way and is not ordered. The far view's look. Any block scene.

**What is true today** (each fact with where it was read)
- Occlusion culling is on (`project.godot:44`).
- The game has one occluder: the underground station's shell, an `ArrayOccluder3D` made from script (`core/blocks/rooms.gd:91`, `mods/base/blocks/station_under.tscn:65`). That is 1 of 359 block scenes, counted at `origin/main` 1fc45669d. The manager's notes say 321.
- The far view makes one box for each building in `_box_list` (`core/far_view.gd:269`), from the square's `buildings` list (`size`, `pos`). It skips a building under 2.5 m high (`SMALLEST`, line 20) or under 3 m wide (line 276). The batch is made at line 314.
- That list is not kept. It is made, put in a batch named "Boxes" and dropped. It also holds trees and slabs of paint.
- The far box is taller than the walls: the walls plus 0.6 of the roof (`core/far_view.gd:280`). An occluder that tall would hide things seen over the eaves.
- A block scene gives the far view one box for each piece in it that counts, not one for the scene (`core/block_scene.gd:196`). A light, a dry box, a piece marked `pad = false` and a piece under 3 m with no named pad give none (`:171` to `:194`). The hospital wing is marked so (`mods/base/blocks/oxgate_hospital_c2.tscn:64`).
- A piece's listed size is the bounds of its meshes, and its height is its `height` mark when it has one (`core/block_scene.gd:178` to `:198`). Neither is the walls: a dorm says 16.7 m, the top of its roof houses (`mods/base/blocks/oxgate_quad_68_77.tscn:143` to `:155`), over a roof deck at 13.65 m (`art/kit_dormitory.py:60`).
- A square taken down and kept is its whole root taken out of the tree, and put back the same way (`core/city.gd:1889` to `:1925`).
- A kept square's file refuses a piece that holds a node of a kind it does not know (`core/baked.gd`, header). An occluder put inside a kept piece would get that square built live every time.
- 14 scripts shape a square (`core/baked.gd:58`). A code change in any of them makes every kept square stale on every player's machine.
- At the Circle, (-250, -450), 35 m up, in a 1152 x 648 window: 1,813 draw calls after that entry's change, 2,789 and 2,805 before it (DEVLOG, Windows 166). Today's count: NOT MEASURED.
- 1,434 to 2,805 draw calls a frame against a ceiling of 4,000. The card's time is 2.3 to 6.9 ms of a 16.7 ms frame (from the manager's notes).
- By the engine's own page: a thing is hidden only when its whole box is covered; moving an occluder is costly; the gain can be a net loss where little is hidden (from the manager's notes).
- `tools/zones.gd` already prints, in a window, draw calls and frame time with occlusion off and on (`--zones`). Copy its way.
- The culling's own cost, and the gain on a weak machine: NOT MEASURED.

**Do**
1. Measure first, in a window on the Windows PC, at the Circle from eye height and from 35 m: draw calls and frame time with occlusion culling off and on, as the game stands. Two runs each, back to back.
2. Count the pieces at the Circle that can take an occluder. Then make the occluders for one square there: one box for each tall building, inside its walls, never the far box's height or the piece's listed size. Leave out roof equipment, recesses, glass and every opening a player can walk or see through. Tall (E): walls 12 m or more, 10 m or more wide. Keep them out of the kept pieces and out of the 14 shaping scripts.
3. Measure again the same way. The gain is occlusion on before against occlusion on after, in draw calls and frame time. The culling's cost is already in that figure: do not take it off again. The runs with occlusion off are the control: take them in turn with the on runs, and give the spread at both heights.
4. If the frame time with occlusion on is not lower after than before by more than the spread (E), stop and report the numbers. Land nothing but the DEVLOG entry.
5. Write the check. Picture the one square from the street, from the PC. Land it.
6. Then the rest of the map, a district a commit, measured at the Circle and at one place in Oxgate each time.

**Done when**
- Standing at the Circle, the draw calls and the frame time are lower than in step 1, by numbers in the DEVLOG. Nothing in view goes missing.
- **Check:** `-- --host --occluders --map=base:region` prints `OCCLUDERS: PASS` (names (E)): every occluder lies inside its building's walls, and no line to a thing in plain view meets one: from fixed points on the street, on the approach to a corner, and from inside a walk-in building out to the street. A square freed leaves no occluder behind. A square put back from memory, or built from its kept file, has its set exactly once.
- **Shown to fail:** each of these prints `OCCLUDERS: FAIL` (names (E)): `--occluders-break=big`, an occluder 2 m larger than its building; `--occluders-break=door`, one inside the walls that closes a doorway; `--occluders-break=orphan`, occluders left when their square is freed.
- **Guest:** a guest builds its own squares. The check passes run as a guest, and a guest's picture at the Circle shows nothing missing.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920 x 1080 pictures from the Windows PC, and the same measure on Mark.

**If a choice comes up:** if a building's walls are not a plain box, give it no occluder (E). If keeping out of the 14 shaping scripts is not possible, stop and tell Emmett the cost: every kept square built again once on every player's machine. Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett.
