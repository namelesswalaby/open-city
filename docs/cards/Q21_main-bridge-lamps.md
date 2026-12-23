# Q21: the lamps on Main Street's bridge are lit at night

**Who:** Paul, "Oxgate gorge: line B". **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Q27 is on main.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `bridge_scene()` in `tools/make_oxgate_river.py` and the block it writes; the `plan_ground` line in `tools/sweep.json`.
**Must not touch:** the bridge's shape, the gorge, the lift and its gate, Bottom Road, `core/`.

**What is true today** (each fact with where it was read)
- The bridge's lamps are dark at night. The model already has a second surface for them, named `lamp` (`art/oxgate_gorge_bridge.py` on the gorge's branch).
- `core/blocks/night_glass.gd` lights a named surface at night. The strip's signs use it: `NIGHT_LIT` in `tools/make_oxgate_crossroads.py`.
- `PLAN_GROUND` passes on main and fails on the gorge's branch. It is a drawing's check from 2026-12-21 for an older river held up by dams, and it reads the new gorge as a broken bank (run on main 2026-12-23; Windows 728; from the manager's notes).

**Do**
1. Add a `night_glass.gd` node aimed at the bridge's model: role `lamp`, all of them lit, colour and power as the strip's signs. Write the block with the tool, never by hand.
2. Add a verdict to the tool: the bridge's block lights its lamps.
3. Retire `plan_ground` in `tools/sweep.json` with its reason, and one DEVLOG line.
4. Measure the frame time on the bridge with the lamps on and off, twice each, back to back.

**Done when**
- At night the bridge's lamps glow, and by day they do not.
- **Check:** `OXGATE_RIVER: PASS` with the new verdict; `GORGE: PASS` on the host.
- **Shown to fail:** `--break=lampsdark` prints `OXGATE_RIVER: FAIL`.
- **Guest:** a guest on the bridge at night sees the lamps lit.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the bridge at night lit, beside the same view with them dark; the south walk on foot at night; one in rain.

**If a choice comes up:** the lamps glow and no light is added, so the cost stays near nothing (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q23, without asking.
