# Q16: find what shoots a wanted player from high above

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** a new `tools/shot_from.gd` and the line in `core/main.gd` that starts it. This card finds; it does not mend.
**Must not touch:** `core/combat.gd`, `core/npc.gd`, `mods/base/scripts/police.gd`, every number in `mods/base/police/response.json`.

**What is true today** (each fact with where it was read)
- A player reported on 2026-12-05 being shot from high in the sky while wanted. Whether it still happens: NOT KNOWN.
- It was not the police helicopter or the level-seven ship. Both were built later, and neither has a gun (from the manager's notes).
- Every bullet goes through `combat.shoot()`, which announces `weapon_fired` with who, from where and what it hit. A person's shot also announces `npc_fired` (`core/combat.gd`, `core/npc.gd`; from the manager's notes).
- So a shot from above needs a shooter who stands high or was put down in the wrong place, or it is drawn wrongly on a guest's screen.

**Do**
1. Write the tool: it holds a player at one level, 4 to 7, kept alive, for ten minutes, a guest joined. A downtown street with towers, open country with a hill, and driving.
2. For each shot at the player keep a row under `.test/shotfrom/`: level, who or what fired, its place, its height over the player and over the ground, distance, angle, what it stands on.
3. On the guest, note where each shot is drawn from. Over 1 m from where the host fired it is a finding of its own.
4. Print for each level: shots, shots from above, the steepest, and the kinds of shooter seen above.

**Done when**
- The DEVLOG names what fires from above and why, with the file and function to mend, or says that nothing did in forty minutes.
- **Check:** four runs, levels 4 to 7, each ending `SHOTFROM: PASS` (none from above) or `SHOTFROM: FAIL (n shots from above)`. A FAIL here is the answer. Under 50 shots, it prints UNKNOWN.
- **Shown to fail:** `--shotfrom-break=sky` (an officer on a slab 40 m up) prints FAIL and names that officer.
- **Guest:** the guest's half runs in all four, with its own line.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.

**If a choice comes up:** "from above" is over 30 degrees over the player's level, or a shooter more than 3 m clear of any floor. If nothing is found, say so and stop (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** the mend, as its own commit, if the cause is one function; otherwise ask Emmett.
