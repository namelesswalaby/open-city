# Q10: a boat gets into Tolvermill's pool and out over the dam (old item 761, check D4)

**Who:** Sherry, "Spare on Sherry" (the same helper as Q9). **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `tools/boat_dam.gd`; then the water's code (`core/buoyancy.gd`, `core/held_water.gd`) or the boat's numbers (`mods/base/vehicles/motorboat.json`).
**Must not touch:** `mods/base/sets/mill_falls.tscn` and the dam's and the mill's look, D7 and the inlet's shape, what D4 accepts as a pass.

**What is true today** (each fact with where it was read)
- The way in works. The inlet was mended in Windows 416 and line D7 crosses it under power (DEVLOG, Windows 416).
- The way out does not. D4 wants a boat at full throttle either to stop against the dam, or to go over and land afloat. In Windows 416 it ended with a dry hull: neither. The crest stands 0.08 m over the pool (DEVLOG, Windows 416).
- D4 has been uneven: it passed on the Windows PC on 2026-12-15 while the Mac's sweep was red (DEVLOG, Windows 335). Whether it is red today: NOT KNOWN. Step 1 finds out.

**Do**
1. Run `boatdam` three times on today's code. Keep D4's whole line each time.
2. Add a log of D4's last five seconds, ten times a second: the boat's place and height, the water's height under bow, middle and stern, what it touches.
3. Name the cause in one sentence from that log: the hull resting on the crest, the water ending short of it, the propeller dry, or something else you can show.
4. Mend it in the water's code or the boat's numbers, as small as it can be.

**Done when**
- The cause is named with the log's numbers. A boat at full throttle goes over the crest and lands afloat, five runs out of five.
- **Check:** `-- --host --boatdam --map=base:region` prints `BOATDAM: PASS` with D1 to D7 in it, D4 having failed first. `tools/check.sh boat waterbar houseboat` still passes.
- **Shown to fail:** `--boatdam-break` prints `BOATDAM: FAIL`.
- **Guest:** a guest at the wheel goes over the crest, seen the same on both machines.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.

**If a choice comes up:** the boat goes over, downstream, and lands afloat. If the cause is the dam's shape, leave the shape, leave D4 red, and give Emmett the change in metres. If D4 passes ten times out of ten, close the card and say so (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q14, the plane backing up, if nobody has it.
