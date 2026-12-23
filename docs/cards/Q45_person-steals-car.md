# Q45: now and then a person steals a parked car, and the police chase them

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `mods/base/people/street_errands.json`, `core/street_errand.gd`, `_hand_over()` in `mods/base/scripts/ambient.gd`, a new `tools/car_thief.gd`.
**Must not touch:** a player's own car theft and its stars, the random chases in `mods/base/police/chases.json`, taking a car with a driver in it, thefts with no player near.

**What is true today** (each fact with where it was read)
- Only players steal cars today (`request_enter()` in `core/vehicle.gd`; from the manager's notes).
- Chases of other drivers exist, with no crime behind them. `start_on()` in `mods/base/scripts/chases.gd` starts one on a given car. The car must be in the traffic's own list to flee.
- Some people have the trait `opportunist` (`mods/base/people/traits.json`). Small errands are drawn from `street_errands.json` and dropped when something frightens the person.
- `_nearest_car()` and `_go_to()` in `core/npc.gd` already walk an angry person to a parked car.

**Do**
1. Write the check, `--carthief`: one bold opportunist, a parked car 12 m off, a patrol in view of it, a player watching. Today nobody takes it, so it must fail.
2. Add the errand `take_car`: only for an opportunist with nerve 0.72 or more, an empty parked car within 25 m, share 0.01.
3. They walk to the driver's door, look round for 2 seconds so a player can notice, and get in. The same person is at the wheel.
4. The car joins the traffic and drives off. Announce `car_taken_by_person`, not `vehicle_stolen`, whose thief is a player.
5. A patrol within 40 m with a clear view gives chase. With none, they get away.

**Done when**
- The car is taken and drives 100 m by road, and the patrol follows. A player can stand in the way, pull the thief out or take the car back. Give the thefts in an hour of play.
- **Check:** `CARTHIEF: PASS`, having failed first. `tools/check.sh parkedtheft chases_car chases_runner errands` still passes.
- **Shown to fail:** `--carthief-break=honest` (the errand never drawn) prints FAIL.
- **Guest:** a guest sees the same person get in and the same car leave. No player gets a star.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.

**If a choice comes up:** never a player's car, one a player spawned or sits in, a police car, or one that belongs to a home. If the car will not join the traffic, land nothing visible: give Emmett what refused it (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett.
