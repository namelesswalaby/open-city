# B01: what comes off in a crash or a fight lies where it fell while a player is near (the cheap way)

**Who:** not yet given. **Model:** Opus. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Oxgate's pieces come first; this starts when a machine has room. Step 1 needs a window on the Windows PC.
**Lands on:** main, as soon as it loads and its own checks pass. Loose parts first, then traffic wrecks, then the dead, a commit each.

**Touches:** one new script that counts and takes away (name (E): `core/wreckage.gd`); the lines that set a clock today (`core/figure.gd:918`, `:1012`, `core/wound_look.gd:414`, `core/npc.gd:3639` to `:3648`, `mods/base/scripts/ambient.gd:296` to `:318`); one new data file in `mods/base/` for the caps and distances (name (E)); `mods/base/traffic/reach.json`; a new check; `tools/sweep.json`; row 20 of `docs/lessons/what_we_missed.md`.
**Must not touch:** anything while anyone is wanted. The `pileup` numbers in `mods/base/police/response.json` and their code in `mods/base/scripts/police.gd` stay exactly as they are: walaby settled them. Turning settled pieces into drawn things with no body: the dear way, not ordered. The 400-object limit on what a player spawns (`core/main.gd:67`, `:2572`). The blood and bullet-mark limits (`mods/base/gore/`).

**What is true today** (each fact with where it was read; `origin/main` 78ca6c474)
- A part off a car or a person is a loose body in the group "debris". It goes on a clock: `debris_time`, 25 s if its figure's file does not say (`core/figure.gd:918`, `:1012`). 18 vehicle figures say 40, the person and the Branches resident 25, the steward mech 9 (`mods/base/figures/`).
- A third place makes such pieces on the same clock: the bits of a body blown apart (`core/wound_look.gd:413`, `:414`). The manager's notes name two places.
- With nobody wanted, nothing counts these pieces. There is no cap.
- Each machine makes its own pieces and throws them by its own dice. They are not sent: "seen on this machine only" (`core/figure.gd:954`). A guest's pieces do not lie where the host's lie.
- While anyone is wanted, every machine takes a part 8 s after it came off and keeps 24 at most (`mods/base/police/response.json:28`; `police.gd:1848`, `:1939` to `:1960`). `fight_on` says when (`police.gd:175`).
- A police wreck near a wanted player goes unseen after 5 s, in sight after 180 s (`response.json:28`; `police.gd:1884` to `:1917`).
- A dead body goes after `corpse_time`: 20 s unless its file says (`core/npc.gd:89`, `:455`, `:3639`). The pedestrian's file says 90, officers 30 to 45, the steward mech 16 (`mods/base/npcs/`). People standing round it keep it longer (`core/npc.gd:255`, `:3643`). The manager's notes say 20 for everyone.
- A traffic wreck, once burnt out, goes 60 s after it was wrecked when no player sees it (`reach.json:34`; `ambient.gd:308` to `:313`). Over 8 wrecks the oldest unseen one goes at once (`reach.json:36`; `ambient.gd:307`).
- A wreck in view is never taken: the fade needs `fade_out` over 0 and it is 0 (`reach.json:30`; `ambient.gd:314`). The manager's notes say it is faded. Read, not run.
- A wreck a player gets into is theirs and stays (`ambient.gd:148`).
- A block's things are put away when every player is over 160 m off (`core/city.gd:102`).
- Row 20 (`docs/lessons/what_we_missed.md:32`) says loose parts and bodies go after a few seconds. This card changes that for the quiet case only.
- On record: 4,638 solid bodies at the most, 7.1% of the engine's 65,536, with 20 vehicles shedding 189 parts (DEVLOG, Iteration 195, the Mac). 38 resting cars put to sleep moved a physics step from 11.4 to 11.3 ms (Iteration 561, the Mac).
- What resting parts cost in a window on the Windows PC, in frame time, draw calls and a guest's kB/s: NOT MEASURED.

**Do**
1. Measure first, in a window on the Windows PC, on one downtown street, a guest joined, nobody wanted: frame time, draw calls and the guest's kB/s with 0, 100, 200 and 400 parts at rest. Put them down the way `tools/shootout.gd` does (`_inject`, line 41). Two runs each, back to back. Then the same with 10 and 20 dead people lying, for step 6.
2. Set the cap from step 1: the largest of the three that costs under 1.0 ms a frame over none (E). If 100 costs more than that, stop and report. Land only the DEVLOG entry.
3. Loose parts. Each clock of today becomes "at least this long". After it, a part stays while any player is within the far distance (E: 160 m) or can see it. Seen is told as traffic tells it (`ambient.gd:3393`, `core/view_cone.gd`). Over the cap, parts go one look every half second: the farthest first, then the unseen, then the oldest. The numbers are in the data file.
4. Write the check. Show it failing. Land it. Change row 20 in the same commit, with step 1's numbers as the reason.
5. Traffic wrecks the same way, on the host. `wreck_secs` becomes "at least". `wrecks_most` is the cap, set from a measure at 8, 16 and 32 wrecks (E).
6. The dead the same way, last. `corpse_time` becomes "at least", with a cap of their own (E). If step 1 shows one body costing more than ten parts, report before landing this piece.

**Done when**
- With nobody wanted, a player who stands among the pieces for five minutes still sees them. They are gone when the player has been far and looking away, and their number never passes the cap. The numbers are in the DEVLOG.
- With anyone wanted, nothing has changed: `-- --host --shootout --shootout-steps=10` prints `SHOOTOUT: PASS` and its made faults still fail.
- **Check:** `-- --host --wreckage` prints `WRECKAGE: PASS` (names (E)): a part older than its clock with a player 10 m off is still there; past the cap the count holds and the ones taken were the farthest, unseen, oldest; a part far and unseen goes.
- **Shown to fail:** `--wreckage-break=clock` puts today's clocks back and prints `WRECKAGE: FAIL`. `--wreckage-break=cap` ignores the cap and prints `WRECKAGE: FAIL`.
- **Guest:** a guest's machine keeps its own pieces by the same rule and numbers, and the check passes run as a guest. A wreck or a body is the host's: the guest sees it stay and go when the host's does.
- `tools/blaze.gd` B3 guards the wreck rule today. If it changes, the DEVLOG says so, and whether it got stricter or looser.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920 x 1080 pictures from the Windows PC of a crash's leavings at one and at five minutes, and step 1's measure again on Mark.

**If a choice comes up:** if a piece lies inside a block that is put away, it goes with the block (E). A wreck a player sat in stays theirs, as today. If the quiet rule and the wanted rule meet (somebody becomes wanted with 200 parts out), the wanted rule wins at once, as today. Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** B02, if nobody has it. If not, ask Emmett.
