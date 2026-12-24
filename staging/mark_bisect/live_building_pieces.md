# The dearest pieces of building a square live (measured on Mark, 0.1.961 at 5bd3f6b21, headless)

For reading, not a landing. Written 2026-12-23 evening. Nothing in `core/` was changed to make it: the numbers
come from a print in `_piece_took` (`core/city.gd`) and a walk (`tools/piece_walk.gd`), both kept in a worktree
only. Emmett's ruling: no live-building mends yet. The stored city covers every kind of piece at once; the cuts
below come after it is on main and timed on the PC, in the order at the end.

## How it was measured
- 16 stands over the region (Oxgate: Main, mall, hospital, college, flats, highway, east town; Branches;
  Stanehollow quarry; Wendwater; MRMC; Yards; Walaby's; the spawn). Each: teleport, wait until squares waiting
  had been 0 for 3 s. All reached 0 (12 to 62 s each). 2,933 squares seen, all built live (a cold cache of its
  own, `--bake-dir=`), 11,763 pieces of 1 ms or more logged.
- Load on Mark was 19 to 53 on 8 cores through both runs, so every ms is inflated by an unknown amount. Read it
  as order and kind, not as absolute. The decomposition run and the clean rerun are owed on a quiet machine.

## Which kinds are dear (pieces over the 12 ms ceiling; ms summed in brackets)
| kind | over 12 ms | over 30 ms | over 60 ms |
|---|---|---|---|
| buildings | 222 (8,698) | 96 (6,385) | 33 (3,840) |
| solid | 462 (10,760) | 85 (3,977) | 10 (973) |
| trees | 308 (6,892) | 55 (2,394) | 8 (576) |
| street | 226 (5,427) | 34 (1,916) | 9 (918) |
| heights | 103 (2,061) | 10 (407) | 1 (69) |

Buildings are 56% of the time in pieces of 60 ms or more. Slicing one kind does not suffice: solid, trees and
street are the other 30 to 40% of the big ones.

## The ten dearest pieces
branches_e1 (67,-53) buildings **716.5 ms** (99 buildings; its first slice was 97 ms, this second one 716);
oxgate_campus_71_78 buildings 242.9; oxgate_highway_65_71 solid 182.4; branches_w2 (62,-51) buildings 156.9;
oxgate_st_59_70 solid 152.8; offices (-3,-8) street 152.5; oxgate_hall_75_77 buildings 145.0; oxgate_main_7s
buildings 141.8; branches_w1_flank (62,-52) street 134.0; oxgate_court_80_82 buildings 133.0.
Six of ten are the buildings piece. Seven of ten were the first piece of their frame, which `_fits` cannot
refuse (`_work_one` passes `left = 0`, `core/city.gd:2042`).

## What is already sliced, and what is not (a reading of the code)
- Buildings: sliced per building to `buildings_slice_ms` (4 ms), `core/city.gd:2276-2300`; the log shows 4 to
  18 ms slices after the big first one. But `MapBuilder.build_more` always does at least one unit per call
  (`core/map_builder.gd:46-60`): one `_building`, or the last unit, `BuildingDetail.finish` (merging all the
  buildings into meshes). And `BlockScene.pieces_more` (`core/block_scene.gd`) does one unit per loop: the
  scene's `load(path)` plus `instantiate()`, or one piece. campus_71_78 (2 buildings, 7 scene pieces): 242.9 ms
  then slices of 6, 6, 10, 5 ms. branches_e1 (99 buildings): the 716 ms is probably the join; not confirmed.
- Solid: `_build_ground_solid` (`core/square.gd:1698`): `_ground_faces` then one `set_faces`; one unit.
- Trees: `_scatter` (`core/square.gd:1058`): the whole square in one call.
- Street: sliced (`street_slice_ms`), but the first call, `ways.build_begin`, is not. Not read.

## The cuts, in order (each its own item, after the stored city is timed)
1. The scene's first load (`_packed[path] = load(path)`) on a thread, as models are (`Mods.models_pump`).
   Same result. Takes the 145 to 243 ms first slices of the scene blocks.
2. The solid's faces made on a thread (as `_heights_start` does); only `set_faces` and `add_child` on main.
   Same shape. Not tile-splitting, which would change the collision shape.
3. Decide by the decomposition run (below) what the join and the trees are.

## The decomposition run (prepared, not run)
The print adds, for a buildings piece, the job's next/total, done, the longest unit's name and ms, and the scene
job's state, so each big piece says which unit it was (a building's id, "joining", the scene load). Walk list:
S6, S0, MALL, HOSP, COLL, BRANCH, `PIECE_LOG=1`, one copy, port 24688, `alarm 900`.
