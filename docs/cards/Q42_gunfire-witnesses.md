# Q42: people who hear a burst of gunfire ring the police

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `hear_shot()` in `core/npc.gd`, the `crowd` numbers in `mods/base/npcs/pedestrian.json`, a new `tools/gunfire_witness.gd`.
**Must not touch:** `mods/base/crimes/gunfire.json`, the 40 m rule for police nearby, the stars, how the police arrive, hearing indoors, explosions (the next piece).

**What is true today** (each fact with where it was read)
- Half exists. People run or watch, and some of the calm ones ring the police after 4 or 8 seconds. But only for a shot that passed within 2.5 m of somebody (`core/npc.gd`; `shot_at_within` in `pedestrian.json`; from the manager's notes).
- That limit was put in after police answered a shot fire hydrant. `tools/scenery_shots.gd` guards it. This card keeps both.
- A `heard` key in `gunfire.json` does nothing, because the police script looks at `police_within` first. So the numbers go in `crowd` (`mods/base/scripts/police.gd`; from the manager's notes).

**Do**
1. Write the check, `--gunfirewitness`, on an empty stage: people 25 m off and a burst fired at nobody; nobody in hearing; a patrol 25 m off and no people. The first case must fail today.
2. Add to `crowd`: `burst_shots` 2, `burst_secs` 8, `caller_share` 0.25. One shot at nobody frightens and brings no call. A second within 8 seconds is gunfire, and one hearer in four rings.
3. Pick callers by each person's own number, so the same person always would. A shot near a person works as today.
4. Show the call: the caller stands with the phone and their card says "On a call". Knock them down first and no call is made.
5. Play it: fire twice on a Main Street, see somebody ring, see the police come to where the shots were.

**Done when**
- With witnesses, no star at once, then one after the call. With nobody, none. Give the seconds from shot to star.
- **Check:** `GUNFIREWITNESS: PASS`, having failed first. `tools/check.sh policeguns crowd_fight scenery_shots` still passes.
- **Shown to fail:** `--gunfire-witness-break=deaf` (the burst never counted) prints FAIL.
- **Guest:** a guest who fires gets the star, not the host, and sees the caller on the phone.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the shots, the caller, the police arriving.

**If a choice comes up:** the four numbers above. If one shot and a burst cannot both hold, leave the hydrant quiet and report it. If `scenery_shots` fires twice within 8 seconds, clear the count between shots there and say the check got looser (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q43, if nobody has it.
