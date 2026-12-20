# Two isolated checks while the primary checkout is held

Codex checked both failures against the completed sweep eaea97c and read the sources at 86e0f2479. Keep the existing two jobs separate. Do only the one claimed in the isolated checkout. Do not touch the primary or its unfinished edits.

- **662.** The scene mods/base/blocks/quarry_crusher.tscn instantiates LoadingBank under Siding. The expected list at tools/quarry_works.gd line 92 omits it, but P1 requires the exact building set. Confirm the two IDs against the actual scene. Preserve the P3 negative control and the level-ground requirement. See staging/gemini/red_quarry_crusher.md.
- **664.** The keycode branches at core/photo_mode.gd lines 430 and 436 and the direct entry at mods/base/controls/default.json line 99 still bypass the action map. Keep both default keys and both functions. Check remapping and the existing negative control. See staging/gemini/red_remap.md.

## 662 after the missing Mac application report

The built-in one-check sweep imports the models for the candidate commit and uses the installed engine. Keep this local to the isolated checkout. It does not replace the independent sweep.

1. Check for a game window and existing edits. Verify that the project runner resolves an installed Godot 4.7 with the existing permissions. Respect any refusal. No new installation, wrapper, permission or watcher. Stop if the engine is missing, untrusted or unusable.
2. The ordinary linked worktree shares a sweep folder with the main checkout. Do **not** run a sweep in it. Use a new private local test clone entirely under the isolated checkout's ignored .test folder, from the isolated HEAD. Keep the source untouched. No network clone. Confirm the test clone has its own Git common directory and its sweep root is inside that private folder. If that is not possible, stop.
3. Put only the proposed quarry change in that test clone with a provisional DEVLOG line and local commit. Confirm the candidate matches the isolated change. Use the test clone's own tools/sweep.py. Run once each, with separate local result directories.
   - python3 tools/sweep.py run HEAD --only=quarry_crusher --no-rerun --cores=1 --out=.test/normal
   - python3 tools/sweep.py run HEAD --only=quarry_crusher --break=quarry_crusher --no-rerun --cores=1 --out=.test/fat
4. Inspect the two check logs. Require the normal pass and the P3 failure on the fat control with no import or engine errors. Never push the scratch commit. Only after both outcomes, record the evidence in the isolated checkout, commit the identical quarry change and DEVLOG there and push from that checkout. Leave the primary alone. If blocked, return the specific stage without machine details.
