# Q5: the helicopter turns on its own axis (old item 585)

**Who:** Sherry, "Push Main Street (new agent)". **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `core/vehicle.gd` (`_hover`, `drive`, `drive_input`), `core/player.gd`, `core/radio.gd`, `mods/base/controls/default.json`, `tools/heli_keys.gd`.
**Must not touch:** climb, sink, tilt, bank and the engine switch; aeroplanes; the police helicopter's own flying.

**What is true today** (each fact with where it was read)
- A player reported on 2026-12-17 that the helicopter has no yaw.
- One control does two things. A and D, or the left stick, both turn the nose and bank. They turn it less the faster it flies. There is no control for yaw alone (`_hover` in `core/vehicle.gd`; from the manager's notes).
- The turning strength is data: `flight.rotor.yaw`, `[2.4, 2.6]` (`mods/base/vehicles/helicopter.json`).
- On the pad, LB and RB are the radio dial in any vehicle. The Left and Right arrow keys are bound to nothing (`mods/base/controls/default.json`, `core/radio.gd`).

**Do**
1. In `tools/heli_keys.gd`, add K13: in a hover, yaw held 3 s turns the heading at least 60 degrees with under 5 degrees of bank and under 3 m of drift. K14: in forward flight it turns the nose at least 15 degrees. Test by key and by pad button.
2. Add `heli_yaw_left` and `heli_yaw_right` to the controls file, the helicopter's list and the how-to-play card.
3. Carry a yaw value beside `steer` and `pitch`, from the player to the host, and into the guest's own copy. In `_hover` it adds to the turn only, never to the bank, and does not fade with speed.
4. In a helicopter the bumpers no longer change the station. The comma and full stop keys and the wheel still do.

**Done when**
- A and D do what they do today. The new control turns the nose and nothing else.
- **Check:** `tools/check.sh helikeys` prints `HELIKEYS: PASS` with K13 and K14, both having failed first. `tools/check.sh padmap padplay helistill helland howto` gives what it gave before (`helland` is red today, card 828).
- **Shown to fail:** `--helikeys-break` prints `HELIKEYS: FAIL`.
- **Guest:** the guest's yaw turns the helicopter on the host by the same angle to within 5 degrees, and the guest's view does not jump back.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.

**If a choice comes up:** the Left and Right arrow keys, and LB and RB on the pad. The pad then has no station button in a helicopter; say so in the controls file's `pad_gap` (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q54, the reckless self-driving style, if nobody has it.
