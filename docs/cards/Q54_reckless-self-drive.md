# Q54: the self-driving car has a reckless style

**Who:** not yet given. **Model:** Sonnet, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `mods/base/traffic/self_drive.json`, a new `mods/base/drivers/reckless.json`, three lines of `mods/base/controls/default.json`, `tools/self_drive_check.gd`.
**Must not touch:** the three styles there now, traffic's own drivers, `core/self_drive.gd`.

**What is true today** (each fact with where it was read)
- Self-drive has three styles: careful, steady (the default) and hurried. Each names a driver file; the J key goes round them (`mods/base/traffic/self_drive.json`; `next_drive_profile()` in `core/player.gd`).
- "In a hurry" drives at 1.15 to 1.35 of the road's speed, gap 0.8, corners 1.2, and rolls through stop signs (from the manager's notes).
- Behind a car standing still the gap never falls below 2 m, whatever the data says. Red lights are always obeyed (`step()` in `core/self_drive.gd`; from the manager's notes).
- The check wants exactly three styles (`tools/self_drive_check.gd`).

**Do**
1. Add the driver: name "Reckless", `share` 0 so no traffic car gets it, speed [1.5, 1.7], corner 1.5, stop `roll`, pause [0, 0], gap 0.5, temper [0, 0], and no slowing in the wet.
2. Add it as the fourth style, `pass_below` 0.98. Name it in the three controls lines that list the styles.
3. In the check: four styles; J goes hurried, reckless, careful, steady; reckless is at least 5 m/s faster than hurried on the ring. Print each style's speed and gap beside careful's.
4. Drive it five minutes on the ring and five in the city. Report crashes, and any place it stops for good.

**Done when**
- A player who presses J to Reckless feels it at once. The table shows careful beside reckless: mean speed, gap, stop signs rolled.
- **Check:** the self-drive check with `--profiles` ends with no FAIL line, having failed on today's three styles. With `--pass` it still passes.
- **Shown to fail:** `--selfdrive-break=profiles` fails.
- **Guest:** a guest in the driver's seat gets the fourth style with J, and the host sees the car drive so.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.

**If a choice comes up:** it is called Reckless and still stops at red lights. If the car cannot go 5 m/s faster, set the check to 2 and make the difference in corners and gap. If it leaves the road, lower `corner` first, then `speed`, a tenth at a time (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett.
