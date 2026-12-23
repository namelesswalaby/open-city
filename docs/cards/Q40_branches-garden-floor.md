# Q40: The Branches' garden floor has people on it

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** West 1's garden floor: `mods/base/blocks/branches_w1.tscn`, a new `mods/base/people/branches_floors.json`, `tools/branches_crowd.gd`.
**Must not touch:** the Grand Hall's people, the lifts, the signs, the building's shape, any other floor, the game's limit on people.

**What is true today** (each fact with where it was read)
- A player reported on 2026-12-16 that The Branches has far too few people and feels empty.
- One floor is done. The Grand Hall gathers 32 people near a player (`mods/base/sets/branches_hall.gd`; its check is `tools/branches_crowd.gd`).
- The garden floor has two residents and two robots, each run by `mods/base/sets/branches_resident.gd` (from the manager's notes).
- The hall's numbers are in its script, not in a data file.

**Do**
1. Ride the north-west lift to the garden floor, step out and count the people in view. That is the "before".
2. Write the data file: how many people, where they stand or stroll, in what company, and what each is doing there (the pond, a bench, waiting for the lift, passing through).
3. Give the floor a gathering node that reads it. Reuse the hall's way of bringing people near a player and putting them away, by the host only. Do not copy the script.
4. Keep a clear lane, 2 m wide, from both lift doors along the main path.
5. Leave and come back: they are there again. The hall still has its 32.

**Done when**
- At least five people are in view from the lift door. In ten lift rides nobody stands in the doorway over 3 seconds. The frame is no more than 1 ms worse, measured twice each (E).
- **Check:** `tools/branches_crowd.gd` takes this floor too and prints `BRANCHESCROWD: PASS`, having failed first with today's count.
- **Shown to fail:** the floor's row left empty, and one person stood in a lift doorway, each print FAIL.
- **Guest:** host and guest arrive together, split up, meet again and count the same people in the same places. Owed to a Mac if built on Paul; it does not hold the landing.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: from the lift door and from the pond, before and after.

**If a choice comes up:** five in view. If they cost over 1 ms, land three and give both numbers. If walkers get stuck on the garden, use standing and seated people only (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett for the next floor.
