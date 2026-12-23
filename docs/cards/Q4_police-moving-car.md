# Q4: police on foot leave a moving car alone (old item 584)

**Who:** Sherry, "Push Main Street (new agent)" (the same helper as Q13). **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `core/npc.gd` (`_round_heavy`, `_fight`, `_gunfight`) and `tools/arrest.gd`.
**Must not touch:** `stopped_below`, `door_reach`, `arrest_time`, the wanted levels, how police cars drive, officers shooting, how people avoid buses.

**What is true today** (each fact with where it was read)
- A player reported on 2026-12-17 that officers on foot still try to seize the car while it is being driven.
- The arrest itself is already refused in a moving car: `hold_refused` answers "moving" at or above 1.0 m/s (`mods/base/scripts/police.gd`, `stopped_below` in `mods/base/police/response.json`). So the timer is not the fault.
- The likely fault is the officer's body. `_round_heavy` makes people walk round a car in their way, but skips the car of the player they are after, moving or not. So an officer walks into it and pushes (`core/npc.gd`; read, not run).
- Everybody else stands back from a passing vehicle through `_stand_for_driving`. The two chases never call it (`core/npc.gd`).

**Do**
1. In `tools/arrest.gd`, add a player at the wheel, one star, two officers on foot near the path. Four cases: driven past at 8 m/s; slowing from 8 to a stop; stopped; pulling away with an officer at the door. Log each officer's distance to the car's side, any touch, and the arrest timer. Run on today's code.
2. Make the exception in `_round_heavy` hold only while the car is slower than `stopped_below`. Above it, officers in both chases stand clear and step back.
3. Check that officers still walk up to a stopped car and arrest the driver.

**Done when**
- No officer touches a car moving at 1.0 m/s or more. A stopped driver is still arrested.
- **Check:** `tools/check.sh arrest` prints `ARREST: PASS` with the new cases, the drive-past having failed first. `tools/check.sh shove busside pursuit takecar` still passes.
- **Shown to fail:** `--arrest-break=grab` (the old exception put back) prints `ARREST: FAIL`.
- **Guest:** a guest at the wheel, the host judging: no officer touches the guest's car, on either screen.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.

**If a choice comes up:** the speed is the 1.0 m/s the police file already uses for "stopped", so there is one number. Not reproduced: log two minutes of driving at one, two and three stars, land the check, change no code (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q13, level seven in the air, without asking.
