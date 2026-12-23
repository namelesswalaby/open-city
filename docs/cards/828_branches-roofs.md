# 828: a helicopter can land on The Branches' roofs (red)

**Who:** not yet given. **Model:** Sonnet, medium effort; Opus if it fails twice. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** The Branches only: `tools/make_branches.py` and the scenes and models it writes.
**Must not touch:** the towers' shape and look, the lifts, the people inside, other towns' roofs, the helicopter.

**What is true today** (each fact with where it was read)
- `helland` failed with 32 faults on 2026-12-22, all roofs at The Branches that are drawn with nothing solid under them: `branches_w1`, `branches_w1_flank`, `branches_w2` and more; the list was cut short (`staging/mark/red_20_sweeps.md`). So a helicopter that sets down there sinks in.
- The old city's roofs had the same fault. It was mended by making the drawn roof itself solid, with nothing drawn differently (DEVLOG, the entries on `HELLAND` of December 2026).
- Whether each fault is one roof or one model used many times: NOT KNOWN. Step 1 finds out.

**Do**
1. Run the check on today's main and keep all its fault lines. Group them by model.
2. Mend one model: a solid at the top of the drawn roof, made by its script. Run the check for it. Land it.
3. Then the rest, a model at a time.

**Done when**
- Every flat roof at The Branches holds a helicopter within 5 cm of where it is drawn.
- **Check:** `godot --headless --fixed-fps 60 --path . -- --host --map=base:region --helland` prints `HELLAND: PASS`.
- **Shown to fail:** `--helland-break=lid` and `--helland-break=engine` each print FAIL.
- **Guest:** a guest lands on one of the mended roofs and stands on it.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: a helicopter standing on one roof, from the side.

**If a choice comes up:** a roof no helicopter could reach or see is left out of the check with a reason, not given a solid (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** 829, if nobody has it.
