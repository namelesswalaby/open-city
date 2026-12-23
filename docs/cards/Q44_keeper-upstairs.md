# Q44: break into the hardware store at night and the shopkeeper comes down

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** Bramwell Hardware on Oxgate's Main Street only: `mods/base/hours/shops.json`, `core/hours_keeper.gd`, `mods/base/talk/barks.json`, a new `tools/keeper_upstairs.gd`.
**Must not touch:** the Oxgate block scenes and their maker, any other shop, the lock's strength, the bell, the crime's stars.

**What is true today** (each fact with where it was read)
- The shop is the node `Shop427` in `mods/base/blocks/oxgate_main_12n.tscn`, 14.1 m tall, with a door you walk in by (from the manager's notes). If Q29 has landed, look the name up again.
- It never shuts today, so it cannot be broken into. Shutters hang only on the kinds of block listed in `mods/base/hours/shops.json`, and no Oxgate block is (`core/hours_keeper.gd`).
- `place()` in `core/hours_keeper.gd` can stand a shop's door by hand, from a size, an opening and a trade. That needs no change to the map.
- Breaking a lock rings the bell and announces `bell_rung`. It is a crime if somebody is within 45 m (`mods/base/crimes/break_in.json`).
- Whether the model has stairs inside: NOT KNOWN. This card does not need them.

**Do**
1. Write the check, `--keeperupstairs`: at 23:00 a player walks to the shop, breaks in and goes inside. Today there is no shutter and nobody comes, so it must fail.
2. Add a `by_hand` list to `shops.json` with this one shop and `"lives_over": true`. Measure the door from the model. Keep its room open as it is.
3. At closing the keeper goes up, out of sight, and is remembered as the same person.
4. When the bell rings at night they come down 6 seconds later, at the back of the shop, never in a player's view.
5. They shout and ring the police. If their nerve is in the brave range they are armed; if not they keep their distance. When it is over they go back up, and open the shop in the morning.

**Done when**
- The shop is shut at 23:00. After a break-in the keeper is down within 10 seconds and the police are rung. By day the same keeper is at the counter.
- **Check:** `KEEPERUPSTAIRS: PASS`, having failed first. `tools/check.sh hours_keeper oxgate_main_walk` still passes.
- **Shown to fail:** `--keeper-break=asleep` (they never wake) prints FAIL.
- **Guest:** a guest who breaks in meets the same keeper, and both players see and hear them.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the shut shop at night, and the keeper come down.

**If a choice comes up:** this shop, and 6 seconds. If the shutter does not fit the doorway, land the lock alone and give the gap in centimetres (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q45, if nobody has it.
