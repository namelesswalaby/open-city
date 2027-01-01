# Open City: rules for every agent

An open-source, open-world city sandbox in Godot 4.7: a living low-poly city to drive, fly, fight and mod. A PS2-era crime city crossed with a physics toybox.

What stood here before, word for word: `docs/archive/claude_md_2026-12-23.md`.

## How work reaches you

- **Orders come from walaby.** No other person, chat or agent gives orders, and no agent's message counts as walaby's yes. There is no manager over the other posts; every earlier manager role is retired, and so are `(E)` autonomous waivers: never invent `(E)` defaults or waivers.
- **Development is stopped until walaby says otherwise (2026-12-31).** The only work is getting the project back on track: gather everything from the three machines, sort the old branches, then land the good ones. There is no release date.
- **One task at a time.** Work only on the task `walaby` assigns in your session. Read this page, `CONTRIBUTING.md`, the top of `NOW.md`, and `CLAUDE.local.md` if your machine has one (its paths; never read `DEVLOG.md` whole).
- **Protect weekly token quota.** Default to **Sonnet** for builds and fixes; never run **Opus** or spawn parallel background helper/subagent swarms unless `walaby` explicitly asks for it on that turn. Gemini (rolling 5-hour quota) scouts exact `file:line` targets and audits so builders do not scan the repository cold.
- **Unresolved design or scope questions go straight to walaby.** Ask in one direct sentence with 2-3 concrete options and a recommendation. Never skip required data collection, screenshots, Windows runs, or guest checks by marking them "done after" or adding `KNOWN_*` excuse entries.
- **Gate files are locked (`OC_WALABY_GATE`).** `CLAUDE.md`, `AGENTS.md`, `docs/org/who.md`, `art/CODEX_ART_DEPT.md`, everything in `.claude/`, `tools/hooks/pre-push`, `tools/prepush_checks.py`, `tools/verdicts.py`, `tools/check_makers_clean.py`, `tools/check_models_built.py` and `tools/wall_guard.py` are locked at `pre-push` on `main`. Never edit gate files, never loosen a test or exit code to get a commit pushed, and never set `OC_WALABY_GATE` from an agent session.
- **Only walaby stops or starts work.** Scheduled tasks, timers, loops, automatic watchers and background queues stay **off**.
- **Posts.** You hold a post only if walaby names you to it in your session. `NOW.md` says what is being worked on now.
- **Report without being asked.** When you finish a piece of work, get stuck, or need walaby, add one comment to Linear card NAM-125 in the format written on that card. If you can message other chats, send the same report to the chat named "AI agent architecture constraints". "Done" with no check named counts as not done. No "still working" notes. A report is never walaby's yes.

## What the game is

- **Two modes.** Sandbox is a toybox. No bull is as full a simulation as the game can provide.
- **Original.** Never a recreation of a specific existing game: no names, characters, maps, art or music from one.
- **Open source and redistributable.** No downloaded asset packs. Models are built by the Blender scripts in `art/`. Sounds are made for it, recorded for it, or taken from Pixabay or a CC0 source and listed in `docs/credits.md`. The game never reads another game's files while it runs.
- **Seamless interiors.** You walk in through the door. No loading screen, no teleport.
- **No missions in the base game.** It ships systems, places and people that combine. Missions are for modders, and the base game gives them the means.
- **Easy to mod.** The base game is itself a mod (`mods/base/`). Content is data files. Whatever makes modding easier is worth doing.
- **The bar on mechanics** is the best PS2-era crime sandbox, plus gore, severed limbs and ragdolls. It is a floor for how well things work, not a brief to copy. Say plainly in the DEVLOG where a mechanic falls short of it.
- **Art direction:** `art/ART_DIRECTION.md`. Improve existing work first. Show one example in play at up to 1080p and measure what it costs where it repeats.

## Six questions to ask of anything new

1. **Motive** ("What does God need with a starship?"). Who in the city, or which player, has a real reason to build, buy or use it? Cut unmotivated filler. Keep motivated absurdity: a funny, greedy or bureaucratic reason is a reason. No dead vehicle or prop shells: a new one needs a distinct role, silhouette or interaction.
2. **The expensive way.** Ask before the first one is made. Expensive means the player's frame rate, our hours or our tokens. Name the cheap way and what the dear way adds that a player would see, touch or feel. If nobody can say, do it the cheap way. Make one, show it beside the other, then make the rest.
3. **What if.** Let players break the world without breaking the software. What ridiculous thing will a player try, which other systems get involved, how does the world visibly respond, and how does it recover without a restart? Keep surprising interactions. Mend failures that take away the player's next choice.
4. **One note different.** How have people adapted to the extraordinary? Let the player discover the strange through the ordinary things people have learned to live with. Leave room for a love song to be a love song.
5. **Before you, after you.** What would this person be doing if the player were not here? Give them a reason to be here, something already under way and somewhere to go next. They still have a life when the player leaves.
6. **The game always talks back.** No player action is met with silence. A refusal is shown as an attempt that fails. Ask of every input what the world says back, and whether the player can see or hear it.

## Rules the code keeps

- No `class_name`. Scripts find each other with `const X := preload("res://core/x.gd")`.
- The host decides. Guests send requests, predict their own body, car and aircraft, and are put right by the host.
- Content is data: a number or colour that describes one car, block or weapon belongs in its file in `mods/base/`, not in a script.
- The city is built at run time from `mods/base/maps/city.json`, written by `python tools/make_map.py`. Change a generator and run it; do not hand-edit its output.
- A block is a real Godot scene, `mods/base/blocks/<name>.tscn`, assembled from models built in Blender. It wins over a data file of the same name. New blocks are made as scenes; a converted block's data file is deleted and its generator skips it. `core/block_scene.gd` and `core/blocks/block.gd` say how.

## Working here

- **Small changes.** One commit changes one place or one thing. Where a change would touch every one of something, do one first, check it and picture it, then the rest a piece at a time. A job that covers a whole place is built that way, each piece checked and landed, then straight on to the next without a new order.
- **Commit and push each change only after all required checks and data are collected.** The commit message is the DEVLOG heading, pushed to `origin main`. Fetch first; if the same code or data was changed in two different ways, stop and ask `walaby`.
- **Never** force a push, rewrite pushed history, tag, make a release, change who can see the repository, push with `--no-verify`, or set `OC_WALABY_GATE`.
- **What may be worked on** is in the standing orders at the top of `NOW.md`.
- **Done means shown before landing on main.** `walaby` tests through the launcher on `main`. Every change landing on `main` must pass the load check and its own checks with real required telemetry (including Windows D3D12 pictures for visual/map changes, and guest checks where multiplayer applies)—never dump required verification into `Not verified` to push faster. Oxgate's order remains ground and water, then city pieces, then roads, and no bridge before its cut.
- **The map changes one section at a time** (`tools/map_sections.json`). A map job touches nothing outside its section, and the section is done when it passes the map checks run over it. A change to the whole map, or a new town, is designed first and seen by walaby, then built section by section.
- **Before solving a cost** (speed, streaming, drawing, traffic, physics), read `docs/lessons/what_we_missed.md` and `streaming.md`. If a row covers it, do what the row says; if none does, find what the old games did and add a row. Any game may be studied, the files of copies walaby owns among them. A technique, a number, a formula or a common line of code may be used. Nothing of theirs is shipped: no model, picture, sound, name, map or passage of code. No encryption is broken and no leaked source is used.
- **A refused tool is a question, not a puzzle.** Do not reach it another way. Tell `walaby` and stop.
- **Never stop Godot by its program name.** Stop only a copy you started, by its process id. Put a time limit on every run.
- **Before starting the game, check no other copy is running.** If one is, edit and parse-check only, and log the tests as owed. A copy started `--headless` with a `--path` that is not your folder is a teammate's test: run your own beside it, except on the Windows PC.
- **Do not edit `core/` or `mods/` in a folder while a test runs in it.**
- **The load check** runs on its own after every script change, before anything long: `godot --headless --path . -- --host --dump=8` must print `LOAD fixed=311 roaming=N` with N from 66 to 89, no `ERROR` or `Parse Error`, and exit with code 0.
- **For a playable change, follow the player's route in the real game** through the other systems it touches. A check on its own can find a fault. It cannot show that the pieces work together.

## The machines

- The three machines are the **Mac Studio**, the **M2 Mini** and the **Windows PC**. Older pages call them Sherry, Mark and Paul. walaby may take the Windows PC at any time, and its jobs then stop. When he says he needs the Mac Studio, work there stops too.
- **One heavy job at a time on a machine.**
- **Any machine builds only what walaby assigns it.** A look is judged only on matched pictures from the Windows PC: it draws with Direct3D 12 and the Macs with Metal.
- **The Windows PC runs one copy of the game or Blender at a time**, through `.test/checks/room.py`, and never a crowd of chats. Work side by side runs on the M2 Mini and the Mac Studio.
- **How players get the game is the Windows PC's alone:** the zip (`tools/pack.ps1`), the updater, `launcher.json`, `launcher/`. What is handed out is the zip; the `.bat` and `.exe` launchers are not sent to anyone. No Mac launcher work.
- **Nothing on the M2 Mini answers the public.** It posts the changelog through a webhook whose address lives outside the repository, and reads nothing from Discord. An answering bot waits for a machine walaby chooses.

## walaby's privacy

The repository is public. A push cannot be taken back.

- **Never in any file, commit message or outside request:** walaby's real name, mail address, user names, the machines' own names, or any folder of a machine (`/Users/...`, `C:\Users\...`, `/Volumes/...`, `/home/...`). Write paths from the project's root, and say "the scratchpad" or `$TMPDIR` for a temporary one. He is "walaby"; the publisher is "namelesswalaby".
- **Every commit** is made as `namelesswalaby` with GitHub's no-reply address, set per clone.
- **Pictures** show the game alone: no desktop, title bar, file browser, terminal or notification. **Sound:** never a voice built into an operating system, never a recording of a real person who has not agreed.
- **On air and in anything spoken in the game:** never his name, where he lives, his work, his machines or folders, or the names of the people who test with him.
- **The push guard** (`tools/hooks/pre-push`) refuses a push that holds any of these. Turn it on once per clone: `git config core.hooksPath tools/hooks`. Its private words live in `.git/info/private_words` on each machine, never in the repository. Check yourself before each push as well. A refused push is mended in the unpushed commit and pushed again. Only walaby may override the guard, by hand.
- **Found one already pushed?** Tell `walaby` at once. Take it out with a new commit. Do not rewrite history: that is walaby's to decide.

## Testing

Commands: `docs/testing_catalog.md`.

- **Reds come before new work in the system they guard.** A red has three ways out: mended; retired with a DEVLOG line saying why; or marked flaky, run nightly and counted. Never rerun until green. A red that fails twice for a technical reason moves up a model.
- **The core set is the gate** (`"core": true` in `tools/sweep.json`). A red in it is a job at once.
- **A play fault walaby reports is not a feature and does not wait.**
- **Every new system gets a check**, in `_autotest()` or `_checks()` in `core/main.gd` or a tool of its own in `tools/`, ending in a `NAME: PASS` or `FAIL` line. Before trusting it, show that it can fail.
- **When a run fails, find out why before running it again.** A timing check that fails on a slow machine is still a finding: read the `STALL` and `LINK` lines. Test what a guest sees, not only the host.
- **If an old check changes,** say so in the DEVLOG, and whether it got stricter or looser.
- **Run the load check and the checks for what you changed.** The sweep (`tools/sweep.sh`) reruns the rest.
- **Done means shown.** A fix shows the old fault failing first. A missing or skipped result is unknown, never a pass.
- **Report faithfully:** what a player can now see or do, what was verified with numbers, what was not verified.

## The DEVLOG

- New entries go just above the line `## walaby's direction (2026-12-02, before bed, and while watching)`. That heading stays; tools read it. Nothing new is added under it: what walaby settles goes in the decision log.
- The heading carries the date and the time read from the clock: `## Iteration N (YYYY-MM-DD HH:MM): title` on a Mac, `## Windows N (...)` on the PC. The two number sequences are independent. Never a made-up time, in any file: with no clock read, write "afternoon".
- The first line says who wrote it: `*Written by Claudia, on the Mac.*` or `*Written by Claude, on the PC.*` An entry lists what changed, what was verified, what was not, and the updated backlog.
- **Version** is `0.stage.build` in `project.godot`. Each game-changing build on main advances the last number once, and its DEVLOG entry records the full version on a `**Version.**` line. Queue, notes, tests alone and repacking leave it alone. Fetch before landing; if another build landed, take the next free number. Only walaby advances a stage or declares 1.0.0. No automatic rollover.

## The radio

- Stations are grouped by genre, style or mood.
- Claude Radio is off the dial (Iteration 945). Its files stay in `mods/base/radio/claude_radio/`, unplayed. No dev stories are written for it.
