# Q55: a bus packed with riders is thrown by its own load and bursts, from the spawn menu (old item 600)

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Emmett gives it. It waits for a yes to building it (`docs/archive/now_2026-12-23.md`, item 600).
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** a new `mods/base/vehicles/bus_of_the_dead.json`, a new script of the same name in `mods/base/scripts/`, a new `tools/bus_of_dead.gd`.
**Must not touch:** the ordinary bus and its service, `core/npc.gd` beyond what the riders need, the physics engine's limits.

**What is true today** (each fact with where it was read)
- Version 0.718 had this as a fault. Lost riders stayed frozen aboard in the same few places, and the physics pushed them and the bus apart. About 126 died in one step and overflowed the physics engine (DEVLOG, Windows 438).
- Today `_seat()` in `mods/base/scripts/buses.gd` tells the physics to ignore a rider against the bus. Leaving that out is the whole trick (from the manager's notes).
- The spawn menu lists every vehicle file that is not `hidden`. `mods/base/vehicles/bus.json` already burns for 9 s and bursts.

**Do**
1. Add the vehicle: the bus's data, `"no_ambient": true`, and a load of 120 riders, alive.
2. Write the script, host only. It makes riders 10 a step and seats them without the exception. It keeps its own list; never the bus service's.
3. At the burst, let the riders go 10 a step, so the physics is never handed 120 at once.
4. If the bus is removed first, free every rider still aboard. One bus at a time: a second is refused, with a line on screen that says why.
5. Write the check: spawned three times, each time it is thrown at over 10 m/s with nobody driving, burns, bursts, and leaves nobody aboard.

**Done when**
- It works three times in a row with no physics warning in the log. Give the slowest frame and the mean.
- **Check:** `BUSOFDEAD: PASS` on host and guest. `BUSCLEAR: PASS`: ordinary buses still clear their riders.
- **Shown to fail:** `--busofdead-break=except` (nothing is thrown) and `--busofdead-break=leave` (riders left aboard) each print FAIL.
- **Guest:** part of the check.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the throw and the burst; the frame rate in a window, near 60 a second.

**If a choice comes up:** the menu says "Bus of the dead", 120 aboard, alive at the start. If the physics engine warns, lower the count by 20 at a time and report the number (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett.
