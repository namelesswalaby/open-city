# Two isolated checks while the primary checkout is held

Codex checked both failures against the completed sweep eaea97c and read the sources at 86e0f2479. Keep the existing two jobs separate. Do only the one claimed in the isolated checkout. Do not touch the primary or its unfinished edits.

- **662.** The scene mods/base/blocks/quarry_crusher.tscn instantiates LoadingBank under Siding. The expected list at tools/quarry_works.gd line 92 omits it, but P1 requires the exact building set. Confirm the two IDs against the actual scene. Preserve the P3 negative control and the level-ground requirement. See staging/gemini/red_quarry_crusher.md.
- **664.** The keycode branches at core/photo_mode.gd lines 430 and 436 and the direct entry at mods/base/controls/default.json line 99 still bypass the action map. Keep both default keys and both functions. Check remapping and the existing negative control. See staging/gemini/red_remap.md.
