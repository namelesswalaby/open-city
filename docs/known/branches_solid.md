# The Branches' not-solid places (2026-12-24)

The whole-map floor check (`--landsolid`) finds 21 places in the Branches where a person can stand on
what is drawn and the solid is not there: 45 m2 in `branches_e4` (18), `branches_w4` (16), `branches_south` (5),
`branches_e2` (4) and `branches_w2` (2). Each is 8 to 12 m2 (a patch of 2 to 3 rays by 2 m).
Source: the control run on plain main ada0a5e48, and `tools/check_branches_solid.py`, which sorts them
into the three groups below and fails until each is empty:

    godot --headless --path . -- --host --landsolid --landsolid-all --landsolid-block=base:branches_e4 --map=base:region
    (also _w4, _south, _e2, _w2; one square each, about a minute)
    python3 tools/check_branches_solid.py LOG [LOG ...]

On today's ground: terraces 8 places (72 m2), gallery 8 (64 m2), furniture and cores 5 (44 m2) (the five
blocks' counts above are m2 of the 21 places as the check measures each block alone).

## Order for the model work (R): group 1, then 2, then 3

1. **terraces, 8 places, reachable on foot (a play fault).** `branches_terraces_e.glb` / `_w.glb`,
   made by `art/branches_terraces.py` (Shell "Terraces"+bank). Mended: the three stone courses on each riser were drawn
   with no solid. They stand 0.12 to 0.36 m out past the solid riser, their tops 0.57, 1.14 and 1.71 m over the next shelf, so nothing
   could be stood on them; no terrace's floor was wrong. `branches_e4` (6809,-4771) y 12.5; (6759,-4767) y 8.0; (6837,-4785) y 18.7;
   (6817,-4776) y 13.8. `branches_w4` (6261,-4762) y 10.5; (6259,-4767) y 12.2; (6267,-4774) y 11.7; (6253,-4763) y 11.6.
   One of the eight, `branches_w4` (6253,-4763) y 11.6, is not a course: it is a willow shrub on the lowest shelf, seen only, as
   planting is, and it stays. The check counts it under terraces, so it cannot say PASS while that stands.
2. **gallery, 8 places, up in the towers (lift only). Parked.** Not the slabs: those are solid. They are the window boxes hung
   outside the gallery rails (`art/branches_rings.py`, the tile box and its brass lip, 0.66 m over the walk, over a drop of some
   40 m), drawn with no solid. `branches_e4` y 90.7 to 91.1 (four); `branches_w4` y 85.5 to 86.0 (four). Built solid on the local
   branch `sherry/h-gal` (not checked; `branches_school_r1` not rebuilt).
3. **furniture and a lift core, 5 places, inside upper floors.** `EstateFurniture` (`art/branches_estate.py`, line 522; its
   solids come from `s.hit(...)`) at `branches_south` (6577,-4899) and (6577,-4882) y 75.8; `FamilyFurniture`
   (`art/branches_family.py`) at `branches_e2` (6785,-5157) y 85.4 and (6660,-5138) y 87.2; `TwinCores` (`art/branches_rings.py`
   line 16) at `branches_w2` (6246,-5188) y 88.1, a slope. Each solid is 0.5 to 1.25 m under what is drawn.

## Rule (Emmett, 2026-12-24)

A landing that changes a model's solid rebuilds its painted versions in the same landing.

Mark has no Blender, so the models are Sherry's. Not in this list: `oxgate_park_landing`'s 17 m2 (the PC's kit boat ramp).
