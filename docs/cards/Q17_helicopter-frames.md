# Q17: how smooth a helicopter flight is on the Windows PC, in numbers

**Who:** not yet given. It must be Paul: its graphics card is the point. **Model:** Sonnet, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Paul's one slot is free.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** nothing in the game. A DEVLOG entry with a table.
**Must not touch:** everything in `core/`, `mods/` and `tools/`; no setting changed for a better number; no run left out.

**What is true today** (each fact with where it was read)
- A player reported on 2026-12-07 an uneven frame rate in the air, most of all in the helicopter.
- Item 654 later cut what traffic costs under a flying player. Before it the PC's mean frame was 34.3 ms with traffic and 17.7 without (`docs/archive/now_2026-12-23.md`, item 654).
- The PC's mean after it was never measured. A Mac runs this check with no window at 60 frames a second, which hides the cost (the same item).
- The check is `heli_downtown` in `tools/sweep.json`: `HELIMEAN` wants a mean under 22 ms; `HELIFRAMES` fails on any frame over 33 ms (`tools/heli_frames.gd`).

**Do**
1. Note the commit. Import if models changed. Fly once and throw the numbers away.
2. Fly twice more, back to back, in a window at 1920x1080: `godot --path . -- --host --heliframes --heliframes-only=downtown --map=base:region --heliframes-mean=22 --heliframes-putoff=40 --heliframes-out=q17_run1`, then `q17_run2`.
3. Fly once with `--traffic-think-old` added.
4. Read each with `tools/heli_frames_read.py`. Give the mean, the 99th centile of each leg, the worst frame, how many were over 25 and over 33 ms, and the cause of the longest.

**Done when**
- The table is in the DEVLOG. If the two means differ by over 3 ms, a third run is in it too.
- **Check:** `HELIMEAN: PASS` or `FAIL` from both runs, with the number.
- **Shown to fail:** the run with `--traffic-think-old` prints `HELIMEAN: FAIL`. If it passes, the result is unknown; say so.
- **Guest:** not measured here. Say so.
- Nothing changes, so the load check is not needed and no version is taken. The DEVLOG entry says what was not verified.

**If a choice comes up:** both means under 22 ms and no frame over 33 ms: closed. Long frames left: the longest one's cause is the next job. A mean of 22 ms or over: red, and the next job (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett, with the longest frame's cause.
