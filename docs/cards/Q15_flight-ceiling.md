# Q15: players cannot fly so high that others lose sight of them

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Q14 is on main, or nobody has it (both change flying in `core/vehicle.gd`).
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `_fly()` and `_hover()` in `core/vehicle.gd`, a new rule `mods/base/rules/flight_ceiling.json`, a new `tools/flight_ceiling.gd`.
**Must not touch:** a looped map, the perimeter and its beam, `core/pilot.gd` and `mods/base/traffic/air.json`, the haze, the view distance, the camera, flying below the fade.

**What is true today** (each fact with where it was read)
- A player reported on 2026-12-06 that somebody can fly so high that the others no longer see them.
- Nothing stops a player's craft climbing. The 900 m ceiling is only for the planes the game flies itself (`core/pilot.gd`; from the manager's notes).
- Vehicles are sent to every guest at any distance. So what hides a high player is the view: the haze is thickest at about 795 m from the ground (`core/haze.gd`; from the manager's notes).
- The height at which a guest loses them: NOT KNOWN. Step 1 measures it.

**Do**
1. Write the check, two copies: the host climbs over a guest on low ground, by helicopter, then by plane. Every 50 m the guest notes whether it still has the craft, whether it is nearer than the haze, and whether it is marked on the map.
2. Set the ceiling 50 m under the lowest height at which the guest lost the host, never over 900 m. Put it in the rule, 0 for none.
3. Over the last 100 m, fade the climb to nothing, the same sum on guest and host. The craft levels off; it can always dive and steer.
4. The game answers: the engine or rotor labours, with sounds that exist, and one short line says the air is too thin to climb.

**Done when**
- A craft held at full climb for 60 s stays under the ceiling, and the guest still has it in sight and on the map.
- **Check:** `FLIGHTCEILING: PASS`, having failed first with the heights. `FLIGHT`, `AIRBAR`, `PURSUIT` and `PERIMETER` pass.
- **Shown to fail:** the rule at 0 prints `FLIGHTCEILING: FAIL`.
- **Guest:** the guest as pilot, the host watching: the same, with no jump as the host puts the guest right.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the craft at the ceiling seen from the ground, and the pilot's own view there.

**If a choice comes up:** a ceiling, not a looped map. If the height comes out under 300 m, build nothing and report the heights. If the guest never loses the host, use 900 m (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett.
