# Q11: the pistol hits what the crosshair is on

**Who:** Sherry, "Spare on Sherry". **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** aiming on foot. A new check, `tools/pistol_aim.gd`; then only if it finds a miss, `core/player.gd` (`_fire`, `_fire_here`) or `core/combat.gd` (`aim_along`, `fire`).
**Must not touch:** the grenade launcher (`_launch_way`, `mods/base/weapons/grenade_launcher.json`: the second piece), other weapons, recoil, zoom, the crosshair's look. No aim assist.

**What is true today** (each fact with where it was read)
- A player reported on 2026-12-12 that aiming the pistol and the grenade launcher both have issues. What the issues are: NOT KNOWN. This card measures the plainest one.
- The aim is found from the camera. The shot leaves the body at 1.4 m up, and the camera sits 0.5 m to the side. So a wall's edge near the player can stop a shot whose crosshair is clear (`core/player.gd`, `core/combat.gd`; from the manager's notes).
- The pistol's spread is 0.5 degrees, times 0.4 down the sights: up to 0.44 m off at 50 m from the hip, 0.17 m aimed, by arithmetic (`mods/base/weapons/pistol.json`).
- `tools/sights.gd` tests a wall 20 m off. It does not test 5 or 50 m against the crosshair (from the manager's notes).

**Do**
1. Write the check, started by `--pistolaim`. Marks at 5, 20 and 50 m, on a floor of its own high over the map, fired through the player's own `_fire()`. Thirty shots each: from the hip, down the sights, crouched, first person. Print the mean and worst miss.
2. Add a line with no verdict: a wall's edge 1 m ahead that the body's line meets and the camera's does not. Print where the shot lands.
3. If a line fails, mend it where it is made, the same on host and guest. Change no number in `pistol.json` to pass.
4. If every line passes, change nothing in the game. Land the check and report "no miss found" with the wall's-edge numbers.
5. Add it to `tools/sweep.json` and `docs/testing_catalog.md`.

**Done when**
- The worst miss is inside the weapon's own cone plus 0.05 m, and the mean of 30 is within 0.10 m of the crosshair or a quarter of the cone, whichever is more (E).
- **Check:** `godot --headless --path . -- --host --pistolaim` prints `PISTOLAIM: PASS`. `SIGHTS: PASS` still, host and guest.
- **Shown to fail:** `--pistolaim-break=side` (the shot leaves 0.5 m to the side, parallel to the view) prints `PISTOLAIM: FAIL`.
- **Guest:** the guest's own picture of each shot and the host's hit end at the same place.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: one down the sights at 20 m, only if what is seen changed.

**If a choice comes up:** if the wall's edge is the only fault, change nothing and give Emmett its numbers (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** the grenade launcher's aim, the second piece, by the same method. Then Q16, if nobody has it.
