# Q18: women's arms hang clear of their bodies

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** one sum, `clearance` in `load_design()` in `core/human_geometry.gd`; a new `tools/arms_clear.gd`.
**Must not touch:** any body's shape; the men and children, who come out exactly as before; the new woman (Q38); the poses for holding, sitting and the phone; `mods/base/people/body.json` (that is health, not shape).

**What is true today** (each fact with where it was read)
- On 2026-12-21 women's arms were seen going through their bodies (from the manager's notes).
- The arms are placed out from the shoulder with room for `clearance` and for the hips' joints. `clearance` grows with a heavy or muscular build only (`core/human_rig.gd`, `core/human_geometry.gd`; from the manager's notes).
- A lead, not proven: nothing adds room for the bust and seat steps, `curves`, so fuller women may have the same room for their arms as slim ones (`mods/base/figures/person.json`).
- How deep they go in today: NOT KNOWN. Step 1 measures it.

**Do**
1. Write the check: all 24 women's designs at the smallest, standard and strongest curves, standing and through a whole stride. How deep do the elbow, wrist and hand go inside the chest, waist and hips?
2. If they clip, add room to `clearance` for the width that form and curves add.
3. Measure the fall as well. If arms go through while limp, name the joint and the depth; that is the next piece.

**Done when**
- No elbow, wrist or hand is more than 1 cm inside the body, standing or walking (E).
- **Check:** `ARMS_CLEAR: PASS`, having failed first with the worst depth. `tools/human_rig.tscn` prints no `HUMAN FAIL`.
- **Shown to fail:** `--arms-break=room` (the new room left out) prints `ARMS_CLEAR: FAIL`.
- **Guest:** the same person on a guest has the same arms.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: three designs standing, mid-stride and knocked over, before and after, front and side.

**If a choice comes up:** if the arms then stand out stiffly, halve the room. If today's women already clear, change nothing and land the check (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett.
