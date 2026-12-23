# Q48: the Borg 220 has its rounder new body in the game

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now, on Paul: the remodel's branch is on that machine only. Push it first, then any machine may go on.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `art/borg220.py`, the `borg_220` figure and vehicle files, `core/look.gd` and `core/far_car.gd` (the branch changes both), the fit of `county_cruiser.json` and `spi_car.json`.
**Must not touch:** the truck's size, stance, wheels, colour and handling; any other vehicle; no variants.

**What is true today** (each fact with where it was read)
- The front of the Borg 220 was judged too boxy on 2026-12-22, and a freer, smoother shape was asked for (from the manager's notes).
- The remodel is five commits on the local branch `claude/borg-220-remodel-d69457` (ca70110e0). It builds two noses: `OC_NOSE=A`, the gatehouse, and `OC_NOSE=B`, the slot. The committed model is A in plain colours. Nothing was run in the game (its commit messages).
- Main's truck is 9,588 triangles in 124 surfaces. The branch's is 8,946 in 28, with a far shape of 196 in 1 (from the manager's notes, counted from the files).
- The sheriff's truck and the SPI car wear the same body. The branch did not refit their cab or driver (from the manager's notes).

**Do**
1. Push the branch as it is. Bring main in on a new one.
2. Build A in its real paint: `python art/build.py borg220`, then import, or the old model loads. Keep a picture of B for comparison.
3. Look at the outline, black on white. A straight edge where the bonnet, wing or bumper should curve is mended.
4. Refit the cab, the solid and the driver's seat in the sheriff's truck and the SPI car. Nothing else in them.
5. Land it.

**Done when**
- The truck drives, dents, lights up and is seen far off as before. Sixteen of them in one view cost no more than today's sixteen, measured twice each.
- **Check:** `python tools/check_borg.py` prints `BORG: PASS`. `--paintedcar`, `--cardamage`, `--carnight` and `--farcar` each PASS.
- **Shown to fail:** `python tools/check_borg.py --break` prints FAIL.
- **Guest:** a guest sees the new truck near and far (`--farcar=host`, then `--join=127.0.0.1 --farcar`).
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: today's truck, nose A and nose B from the same camera: front, three-quarters, side; A in rain; the sheriff's truck; the outlines.

**If a choice comes up:** nose A goes in. B stays buildable by its switch, so changing over later is one build (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q49, if nobody has it.
