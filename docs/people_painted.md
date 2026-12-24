# The painted people: where this branch stands (2026-12-24 01:32)

Branch `sherry/people`. Three new people, each with files of their own: `town_woman`, `town_man`, `town_older_woman`.
None of them walks the street, nothing of today's people changed, and nothing of this is on main.
The sheet to look at first: `pictures/people/three_people_in_game_1.png`.

## Done
- The three bodies, near and far, built by `art/town_woman.py` (also the kit the other two use), `art/town_man.py`, `art/town_older_woman.py` and `art/lib/oc_person_out.py`.
- `core/painted_rig.gd` moves them with the game's own walk, seat and fall. One hook in `core/figure.gd` lets a figure name its rig.
- The game's pictures beside one of today's people: standing, walking, sitting, knocked over.
- Sixty against sixty, in a window on the Mac: the numbers and their load are on the sheet.
- The load check was clean on d222d1758 (2026-12-23 23:30). Only a tool, a sheet and this note have changed since.

## Known limits and weak spots
- The trunk is one piece and cannot bend at the waist.
- The crease between arm and body stays in the paint when the arm swings.
- The first time the game meets one of these bodies it stops for 0.09 to 0.5 s (three runs). One of today's: 0.025 s as a rule in a settled street.
  A mend that works bodies out on another thread is being made elsewhere; `load_skin` in `core/painted_rig.gd` needs it as well as `load_design` in `core/human_geometry.gd`.
- On the bench the second woman's thighs slope down. The man's far collar is rough close up.
- The bent knees are the game's own pose, and were left alone on purpose.

## Owed
- The Windows PC's pictures and numbers.
- Not checked for the man and the second woman: cut limbs, a held weapon. Not checked for any of the three: what a guest sees, night, rain.
- walaby's verdict on the look.

## To bring it to main
Use a new branch name for the rebased copy. Keep main's `core/figure.gd` whole and put back only the two-line hook in `build()`. Send that one diff to the lead before pushing, then run the load check again.

**The hitch at a body's first fall** (told by the chat that makes the mend, 2026-12-24 01:37; not on main then, look for `core/bodies.gd`): every kind of body goes through that one file, on another thread. These people need three things for it:
1. `load_skin`'s reading (`core/painted_rig.gd`) as a function that gives arrays instead of meshes;
2. two calls, `ask` and `now`;
3. one line in `core/figure.gd`.
Its check then counts them by itself. For today's people, without a window: 26 of 41 got their shape inside a physics step before, none with it, and a body comes 3 frames later, 8 at the longest.

## To take the pictures and numbers again
`godot --path . --disable-vsync --audio-driver Dummy res://tools/person_row.tscn -- --solo --map=base:region --no-capture --look=stand,walk,sit,fall`, and `--look=crowd` in a run of its own.
