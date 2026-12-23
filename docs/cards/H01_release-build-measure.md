# H01: we know, in numbers, what a release program of the engine would give a player (measure only)

**Who:** Paul, the PC's checker chat ("Windows checks for today's landings"). **Model:** Opus, medium effort (not stated in the order: Emmett confirms). **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Oxgate's pieces come first; this starts when a machine has room. The Windows release template must be whole on Paul (see below).
**Lands on:** main, as one DEVLOG entry. Tests only. The version is not advanced.

**Touches:** scratch folders under `.test/` and one DEVLOG entry. Nothing else.
**Must not touch:** `tools/pack.ps1`, `core/updater.gd`, `launcher.json`, `launcher/`, `export_presets.cfg`, the zip players get, anything in `core/` or `mods/`. Changing what players get is walaby's call after the numbers.

**What is true today** (each fact with where it was read)
- Players run the engine's editor program. `tools/pack.ps1` copies it in as `OpenCity.exe` beside the game's loose files (step 2), and runs `--headless --import` with it (step 4).
- The bench is `--releasebench` (`core/main.gd:1618`, `tools/release_bench.gd`): `<godot> --path . --disable-vsync -- --host --releasebench --map=base:region --port=24601`. Two places, 30 s each: the station and the hover. `--bench-all` adds the start, the pickup and the crossroads. Each line says `build=debug` or `build=release` by itself. It prints no load time.
- Its `script_ms` is two of the engine's monitors added, and comes out larger than the frame (DEVLOG, Windows 213). For the physics step's scripts use `--stepsplit` (`core/main.gd:1601`) and `--stepcost` (`core/main.gd:1603`).
- Editor program, in a window, version 0.533: station 28.9 and 33.8 fps, hover 121.1 and 111.4. The release row says "owed" (DEVLOG, Windows 213).
- One release figure is on record: headless at downtown, the step's scripts 6.91 ms against 8.23, about 16% less, "with some models missing" (`docs/perf_overnight.md:127`). The manager's notes say none is on record. No windowed release figure exists.
- A release export from 2026-12-09 lies in `.test/bench/rel/` (program, console program, its pack set aside). It is old. Do not bench it.
- The template archive is `.test/downloads/godot_templates/Godot_v4.7.2-stable_export_templates.tpz`. It is a zip. It was still growing at 15:53 on 2026-12-23 (656 MB then).
- **What differs for a release program.** By the engine's 4.7 command line page, `--path` and `--main-pack` work only in editor builds and in templates compiled with `disable_path_overrides=false`. `--import` and `--export-release` are editor only. Whether the official 4.7.2 release template takes `--path` or `--main-pack`: NOT KNOWN. Without them it finds only a pack with its own name beside it.
- The export preset leaves `mods/` out of the pack (`export_presets.cfg`, `exclude_filter`).
- The game's own code turns on the editor program: mods are looked for beside the program, not in `res://mods` (`core/mod_loader.gd:43`); a block scene's models are taken as ready in the pack (`core/block_scene.gd:112`); the menu's look (`core/menu_theme.gd:57`); the updater counts a copy as installed only under the editor program (`core/updater.gd:55`); the play log is on by default only in a debug build (`core/options.gd:131`).
- Whether the game loads all of `mods/` and `user://` under a release program without a full export: NOT KNOWN. It is the first thing to find out.
- Per-core load, and load time under either program: NOT MEASURED.

**Do**
1. Test the archive is whole (list it). If it is not, wait for it. Unpack only the Windows 64-bit release program, and its console twin if there is one, into `.test/h01/template/`.
2. Make the project copy as `tools/pack.ps1` does, by hand, into `.test/h01/copy/`: the commit's files, less `leave_out`, imported by the editor program. Do not run or edit `tools/pack.ps1`.
3. Find out first: does the release program run that copy? Try `--path` on the copy. If refused, export a pack from the copy with the editor program (a copy of the preset in the scratch folder), put the release program beside it under the pack's name, with `mods/` loose beside it. Run the load check's switches each way, 150 s at most.
4. Write down which way printed `LOAD fixed=311`, how many models were missing, and every error line.
5. If one way loads the whole city: bench the same commit and the same files with both programs, `--bench-all`, 1920 x 1080 window, `--disable-vsync`. Order: editor, release, editor, release. All through `.test/checks/room.py`, one copy at a time.
6. With each program also: `--stepsplit` beside the bench, `--stepcost` headless, and the seconds from the program's start to its first `BENCH:` line (E).
7. One DEVLOG entry with one table.

**Done when**
- The table gives, for each place, program and run: fps, mean, 99th and worst frame, the physics step's script time, and the load time. Under it: which way the release program was started, and what did not load.
- **Check:** every release row comes from a line that says `build=release`, every other from `build=debug`. The version line of each run names the same version.
- **Shown to fail:** none: it measures and judges nothing. A release row made by the editor program by mistake says `build=debug`.
- The repository's load check passes with nothing changed. The entry says what was not verified: walaby's own machine, a guest, a Mac.

**If a choice comes up:** if the release program loads the city only with models missing, do not bench: a figure with part of the city gone is not like for like. Report step 4 and stop (E). If the two runs of one program differ by more than the gain, run each a third time (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett. H04 waits on these numbers.
