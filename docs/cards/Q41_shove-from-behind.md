# Q41: a person shoved from behind steps and keeps their feet, in the test scene

**Who:** not yet given. A machine that can open a window: the bench fails without one. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `tools/active_ragdoll.json`, and `tools/active_ragdoll.gd` only for a number the file cannot say.
**Must not touch:** `core/`, `mods/` and the rule that keeps this out of play; the bench's verdicts and its shoves. The person must pass, not a softer test.

**What is true today** (each fact with where it was read)
- The new balancing fall is a test scene, `tools/active_ragdoll.tscn`. A copy in the game sits behind a rule that is off (`mods/base/rules/active_ragdoll.json`).
- The step that landed short was a dragging toe, mended in Windows 616.
- Shoved from behind, a person survives 110 N s and falls at 160. From the front and sides they survive 160. The bench ends FAIL on A6 for that; one side also fails A3 (DEVLOG, Windows 618 and 619, on the PC).
- Lifting the swinging foot higher saved the shove from behind, and then the front fell at 160. It was taken out (the same entries).

**Do**
1. Run the bench on this machine before changing anything: `python3 tools/active_ragdoll_bench.py --runs=5`. Its numbers are the "before"; the PC's may not repeat here.
2. Film the shove that fells them, from the side, with `--ar-shots --ar-follow`. Say what fails first: the foot is late, lands short, or the knee gives.
3. Change one thing at a time. Start with the lifted foot only when the push comes from behind.
4. After each change run all four directions.

**Done when**
- A person survives 160 N s from behind, the front and both sides. Give what one person costs, before and after (verdict A4).
- **Check:** the bench prints `ACTIVE_RAGDOLL: PASS` five times out of five, having failed first on the same machine.
- **Shown to fail:** `--ar-break=springs`, `--ar-break=steps` and `--ar-break=toes` each end FAIL.
- **Guest:** nothing is in play, so a guest sees nothing new. Say so.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the two films, before and after, from the same side.

**If a choice comes up:** if behind is saved only by losing the front or a side, change nothing but the DEVLOG and give Emmett both sets of numbers. If the bench disagrees with itself, the spread is the finding (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q42, if nobody has it.
