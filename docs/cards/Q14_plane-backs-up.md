# Q14: the plane can back up on the ground

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `core/vehicle.gd` (the aircraft's brake line), `mods/base/vehicles/plane.json`, two lines of the controls' words, `tools/flight.gd`.
**Must not touch:** how it flies, climbs and lands; the helicopters; the jet and the airliner; cars' `_pedals()`; any key or button.

**What is true today** (each fact with where it was read)
- A player reported on 2026-12-05 that the plane cannot reverse on the ground.
- For anything that flies, the engine never drives the wheels and throttle back is the wheel brakes. So it can only stand still (`core/vehicle.gd`; from the manager's notes).
- The plane's two rear wheels are marked as driven, so the engine can push it (from the manager's notes).
- `tools/flight.gd` has no reversing step.

**Do**
1. Add the step before the take-off: throttle back held 6 s on the runway. It wants the plane at least 4 m further back, never faster than the limit plus 0.3 m/s, nose level.
2. Add `"reverse": 1.5` (metres a second) to the plane's flight numbers, and to the note that lists the keys for modders.
3. With throttle back, a wheel on the ground and `reverse` in the file: brakes while it still rolls forward over 1.0 m/s, then the engine backwards, easing off at the limit. In the air, wrecked or flooded, nothing changes.
4. Change the controls' words to "wheel brakes, back up on the ground".

**Done when**
- The plane rolls back at a walk and steers while it does. It still stops on the runway when it lands.
- **Check:** `tools/check.sh flight` prints `FLIGHT: PASS` with the step, having failed first with 0.0 m moved. `VEHICLES: PASS` and `AIRBAR: PASS`.
- **Shown to fail:** `--flight-break=reverse` (the push left out) prints `FLIGHT: FAIL`.
- **Guest:** a guest in the plane backs up, and the host agrees; give the worst disagreement in metres.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.

**If a choice comes up:** walking pace, 1.5 m/s, for the plane alone. If it tips or hops, lower the push and not the limit (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q15, without asking.
