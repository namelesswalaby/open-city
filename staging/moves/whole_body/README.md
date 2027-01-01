# Whole-body moves, and faces

- `body.py`: key poses to points files. Weight goes before the limb that needs it, overshoots and is caught; no one stands balanced.
- `feel.py OUTDIR [names]`: the moves themselves: laugh, argue, hands on hips, five ways to sit, sitting down and getting up, and the
  six action moves with a body under them. `author.py` holds the first version of the action moves. Needs numpy and scipy.
- Then `tools/move_from_video.py stills --points OUTDIR/X_points.json ...`, with `--once --stands` for all but the seats (`sit_*`, not `sit_down`), which go round.
- `faces_shader.patch`: for `core/painted_rig.gd` (PR 75). Four numbers a person (smile, mouth open, brows, eyes narrowed) bend the painted face in
  its image; at rest they cost one comparison. Every painted face is laid out alike in its image, so it works on all of them. The numbers for each
  move are `"face"` in its points file: time and the four, 15 a second. Nothing in the game reads them yet.
