# Q13: at level seven, flying away does not end the chase (old item 599, the air half)

**Who:** Sherry, "Push Main Street (new agent)" (the same helper as Q4). **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Q4 is on main (both change the police).
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `mods/base/police/response.json` ("air"), `mods/base/scripts/police.gd` (`_air_step`, `_fly_air`), `tools/pursuit.gd`.
**Must not touch:** the androids, the mechs, the ship and `_contain()`; levels 4 to 6; the helicopter's sight; planes and the jet; any new aircraft or model.

**What is true today** (each fact with where it was read)
- A player reported on 2026-12-17 flying off in a helicopter at level seven with nothing following, still at seven.
- The police helicopter comes at `from_level` 4 to `to_level` 6. At seven `_air_step()` marks it as leaving (`mods/base/police/response.json`, `mods/base/scripts/police.gd`).
- It flies at up to 40 m/s. The player's helicopter does 50, so at 40 it is left behind (`mods/base/vehicles/helicopter.json`).
- At seven the heat never cools. The ship overhead hangs at 185 m; the police helicopter keeps 90 m over the player (from the manager's notes).

**Do**
1. In `tools/pursuit.gd`, add level seven: the player flies off at full speed for 60 s with nobody on the ground. It wants a police helicopter sent, and within 180 m for at least 45 of the last 50 s. On today's data none is sent.
2. Set `to_level` to 7. Let `speed` in "air" be one number or a list by level, as the chase's speed already is: 40 for levels 1 to 6, 55 at seven.
3. Correct the notes in `police.gd` that say levels 4 to 6.
4. See whether the helicopter meets the ship when the player climbs. Report the height; do not solve it here.

**Done when**
- A player who flies off at seven is followed. The nearest, farthest and seconds in range are printed.
- **Check:** `-- --host --pursuit` prints `PURSUIT: PASS` with the new case. `LOCKDOWN: PASS` on host and guest, `WANTED: PASS`.
- **Shown to fail:** the new case fails on today's data; `--air-break=off` prints `PURSUIT: FAIL`.
- **Guest:** a guest flown off at seven sees the police helicopter near and moving smoothly.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: from the player's helicopter by day and at night with the beam, and both craft with the ship overhead.

**If a choice comes up:** 55 m/s, no gun aboard, and everything else about it as at level six: its sight, its search, shot down as now (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q42, witnesses call in gunfire, if nobody has it.
