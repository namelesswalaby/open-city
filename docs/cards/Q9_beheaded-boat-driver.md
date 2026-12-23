# Q9: a guest driving a boat keeps their head

**Who:** Sherry, "Spare on Sherry" (the same helper as Q10). **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** a new check, `tools/boat_head.gd`; then the one line that takes the head, in `core/vehicle.gd` or `core/figure.gd`.
**Must not touch:** the dam, the inlet and the water (Q10), how much harm a crash does, driving views in cars unless it is the same line of code.

**What is true today** (each fact with where it was read)
- A player reported on 2026-12-16 that the second player was seen without a head while driving a boat. Where it happened: NOT KNOWN.
- There are two ways it can happen. Not drawn: `core/vehicle.gd` hides the driver's head when that player looks through their own eyes, and may not put it back. Really cut: `sever()` in `core/figure.gd`, and losing the head kills (`mods/base/figures/person.json`; from the manager's notes).
- Windows 418 (2026-12-17) changed the hiding code the morning after the report. No record that anybody tried it afterwards was found (DEVLOG, Windows 418).
- `tools/boat_dam.gd` line D7 drives the inlet with the host alone. No guest has driven it.

**Do**
1. Write the check: `--host --boathead --map=base:region`, a guest beside it. The guest drives a motorboat from 40 m above the dam's inlet, through it, then at the dam at full throttle, cycling every camera view. Ten times a second, on both machines, log the lost parts, health, whether the head is drawn, and the view.
2. H1: the head is never lost. H2: it is drawn on the host's screen all the way. H3: on the guest's screen it is hidden only in the driver's-eyes view, and drawn again after.
3. Run it three times on today's code, then once on the code before Windows 418 (`f4c1a312d~1`) in a checkout of its own.
4. Mend what takes the head, and nothing else.

**Done when**
- Either the head is shown lost on today's code and then kept, or three clean runs and one DEVLOG line saying it was not reproduced and what the older code did.
- **Check:** `BOATHEAD: PASS` and `BOATHEAD guest: PASS`, in `tools/sweep.json` as `boathead`. `tools/check.sh boat cinecam` still passes.
- **Shown to fail:** `--boathead-break=hide` (the head left hidden) prints `BOATHEAD: FAIL`.
- **Guest:** it is the guest's fault, so the run counts only with a guest.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.

**If a choice comes up:** the dam's inlet is the place. Not reproduced after three runs: stop, land the check, do not search elsewhere on the map (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q10, the boat at the dam, without asking.
