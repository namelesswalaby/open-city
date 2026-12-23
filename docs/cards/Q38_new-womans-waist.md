# Q38: the new woman has a smooth waist, and she is on main

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now, on Paul: her branch is on that machine only. Push it first, then any machine may go on.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `art/town_woman.py` (the tables `JACKET` and `JEANS`), her model and image, `core/figure.gd` (a figure may name its own rig script), a new `tools/person_shape.py`.
**Must not touch:** the shared fall (`core/limp.gd`, `core/human_rig.gd`, `core/npc.gd`); her face, hair, colours and walk; any other person. She stays out of the street crowd (`no_ambient`).

**What is true today** (each fact with where it was read)
- On 2026-12-22 a person's waist was judged odd and boxy. The notes disagree on whether that was the old woman or this new one, so the present shape is kept beside the new (from the manager's notes).
- The branch is `claude/one-person-de9760` (e91b46a9d), local to Paul. Its worktree also holds uncommitted work in seven files: her maker, two data files, two model files, `tools/person_look.gd` and `core/figure.gd` (git, 2026-12-23, afternoon).
- Without that `core/figure.gd` change she cannot be shown in a window (from the manager's notes).
- No check of her outline exists. `tools/person_look.gd` on the branch makes pictures only.

**Do**
1. Commit exactly those seven files, no caches, and push the branch.
2. Write `tools/person_shape.py`: it reads the built model and measures the outline, front and side, from hip to chest, and finds the sharpest corner.
3. Mend the sharpest places in the two tables: one long curve from ribs to waist to hip. Rebuild, import, then look.
4. Bring main in and land her.

**Done when**
- Her outline is one smooth curve at the front, side and back. She has no more triangles than before (3,780).
- **Check:** `python tools/person_shape.py` prints `PERSON_SHAPE: PASS`: no corner sharper than 12 degrees from hip to chest (E). The present shape is measured first.
- **Shown to fail:** `--break=box` (the waist as wide as the hips) prints `PERSON_SHAPE: FAIL`.
- **Guest:** a guest sees the same shape.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: one sheet: today's street woman, the present shape, the new waist; standing, walking, sitting and knocked over, at 3 and 10 m.

**If a choice comes up:** if the present shape passes, change nothing and land her as she is. If the smoother one looks worse in the sheet, land the present one (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q18, women's arms, if nobody has it.
