# B02: a car knocks a sign, a bin or a hydrant loose, and it lies in the road as a real thing (the cheap way)

**Who:** not yet given. **Model:** Opus. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Oxgate's pieces come first; this starts when a machine has room. The picture in step 4 needs a window on the Windows PC.
**Lands on:** main, as soon as it loads and its own checks pass. The sign post first, then one kind a commit.

**Touches:** `core/square.gd` (`_stand_street_things`), `core/city.gd` (`break_thing`, `_take_out`), `core/vehicle.gd` (`_on_touched`), `core/street_piece.gd`, `core/prop.gd`, `docs/objects.md` (section 4), a new check, `tools/sweep.json`. Stand-in sounds in `mods/base/sounds/`. One reaction in `mods/base/people/reactions.json`.
**Must not touch:** joints that bend before they break: the dear way, not ordered. Buildings. The traffic lights' round and their posts (`core/city.gd:785`, `:3891`). The hydrant's jet of water: a job of its own (`docs/objects.md:562`). Mending: a knocked thing does not come back by itself.

**What is true today** (each fact with where it was read; `origin/main` 78ca6c474)
- The rule is in data and nothing uses it for a car's hit. A fixed thing of 250 kg or less is "anchored": a car knocks it loose at 3.0 m/s plus 0.04 for each kg, and under that the thing stops the car (`mods/base/kinds/anchored.json:6`, `:10` to `:14`; `core/kinds.gd:190` to `:192`).
- By that rule: sign 11 kg, hydrant 23, bin 66, post box 96, ticket machine 126, bench 150, telegraph pole 154, field gate 205 (`docs/objects.md:223`). That gives a sign 3.44 m/s, a hydrant 3.92, a bin 5.64. Worked out here, not run.
- Only a sat-on thing reads `loose_at` today (`core/seats.gd:418`, `:440`, `:455`). "A street thing stays where it is until objects job 8" (`core/seats.gd:465`).
- The design is written and not built: `docs/objects.md:278` to `:287` and job 8 (`:557`). It also says the town mends itself and caps the loose twins at 48 (`:288` to `:290`, `:501`). This card does not mend, and the cap is B01's.
- A block's street things of one kind are one batch. Their boxes sit on one still body a block, named "Street" or "WayThings" (`core/square.gd:2525` to `:2553`). A car's touch names the body, not the box (`core/vehicle.gd:957`, `:962`). So today a car cannot tell which sign it hit.
- Only a kind with `breaks` has a body of its own (`core/square.gd:2546`, `:2556` to `:2572`): the fence, the fencerow and the marker post (`mods/base/street/`).
- The fence's path: `rammed` (`core/street_piece.gd:29`), then `break_thing` (`core/city.gd:3813`), which shares the table `broken_things`. Every machine takes the thing out: its drawn copy is shrunk to nothing and its body freed (`core/city.gd:3845`).
- It stays gone this game. A block built again leaves it out (`core/square.gd:2515`). A kept square has it taken out after reading (`core/city.gd:2614`). Someone who joins late is sent the table (`core/city.gd:286`, `:357` to `:361`). The manager's notes point at line 287; it is 286.
- A broken fence makes splinters and no sound of its own, and nothing listens for `thing_broken` (`core/city.gd:3854`, `:3826`).
- Lamp posts are not street things. They are boxes 0.22 m wide on one body a block, "Lamps", with no key and a light hung from each (`core/square.gd:1930`, `:2017` to `:2022`). Their kind file is to be read "when a job gives the street lamps a key" (`mods/base/kinds/lamp_post.json`).
- A traffic light's post is a cylinder on one still body, "Posts" (`core/city.gd:3903`, `:3953`). It stops a car. Nothing comes loose and the lights keep their round.
- `core/square.gd`, `core/street_piece.gd` and `core/baked.gd` are 3 of the 14 shaping scripts, and the street files are in the stamp too (`core/baked.gd:58`, `:169`). A code change in any of them makes every kept square stale once on every player's machine.
- A kept square is not written while a thing on it is broken (`core/baked.gd:1031`).
- How many anchored things one block holds, and what the swap costs the frame it happens in: NOT MEASURED.

**Do**
1. Measure first. Headless: the anchored things in each block of `base:region`, by kind: the most, the middle, the total. Then the swap as a stand-in (one copy shrunk, one loose prop made): the frame it happens in, for 1 and for 10 at once, in a window on the Windows PC.
2. The sign post. Give each box its thing's key, the design's way: no new bodies. In the car's touch, on the host: at or over `loose_at` the thing goes the fence's way through `broken_things`, and one loose prop is made where it stood, set up from the street thing's own file, with the car's speed. The car keeps most of its speed. Under `loose_at` the car is stopped, as today.
3. What the world says back: a sound by the thing's material (a stand-in file, swappable), and people within 15 m turn to look or step back (E), from `reactions.json`.
4. The loose prop lives under B01's cap and goes by B01's rule. The sign stays gone for the session when its block is built again.
5. Write the check. Picture one sign knocked down, from the Windows PC. Change `docs/objects.md:288` to `:290` and `:501` to say what was built. Land it.
6. Then a kind a commit: bin, hydrant, post box, ticket machine, bench, field gate. Which kinds come loose is one list in a data file the stamp does not hold (not `mods/base/street/`), so these commits make no kept square stale.
7. The lamp post last: it needs a key and its light put out first.

**Done when**
- A car at 10 m/s through a row of signs scatters them and drives on. A car at 2 m/s is stopped by one. A minute later, and after leaving and coming back, the signs are still down.
- **Check:** `-- --host --knock` prints `KNOCK: PASS` (names (E)): under `loose_at` the thing stands and the car stops; over it the drawn copy is gone, one loose prop of its mass lies there, and the key is in `broken_things`; the block built again, live and from its kept file, leaves it out.
- **Shown to fail:** `--knock-break=rule`, every thing stops the car as today, prints `KNOCK: FAIL`. `--knock-break=back`, the thing stands again when its block is rebuilt, prints `KNOCK: FAIL`.
- **Guest:** a guest sees the sign go and the loose one lie where the host's lies. A guest who joins after sees the same. A guest's own car through a sign is tried, and the DEVLOG says what the guest felt.
- `-- --host --fences`, `--sit` and `--kinds` still pass. The DEVLOG names each landing that makes kept squares stale.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920 x 1080 pictures from the Windows PC, and the swap's cost measured on Mark.

**If a choice comes up:** a traffic light's post stops the car, as today; leave the signalling alone (E). A telegraph pole that carries wires stays fixed until somebody draws a fallen wire (E). If the key on each box cannot be read from the car's touch, give a body each only to things within 30 m of a moving car, and tell Emmett what it costs (E). If the lamp post's key would take over a day, stop there and report. Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** B03, if nobody has it. If not, ask Emmett.
