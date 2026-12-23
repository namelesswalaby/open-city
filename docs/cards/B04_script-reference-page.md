# B04: one page lists every event and call a script mod can rely on, made from the code so it cannot go stale

**Who:** not yet given. **Model:** Sonnet. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Oxgate's pieces come first; this starts when a machine has room. Steps 1 to 4 start no game.
**Lands on:** main, as soon as its own checks pass. The page and its check first, then the missing lines twenty a commit, then the small tool.

**Touches:** a new generator (name (E): `tools/script_docs.py`), the page it writes (name (E): `mods/SCRIPTING.md`), the comment block in `core/hooks.gd` (comments only), a new tool (name (E): `tools/mod_scripts.py`), `tools/sweep.json`, one line in `mods/README.md` that points at the page.
**Must not touch:** how any script behaves. No line of code changes in `core/hooks.gd`, `core/mod_loader.gd` or `mods/base/scripts/`. A restricted script language, or any fence on what a script may call: that is a design choice for walaby and is not ordered. The page is never edited by hand.

**What is true today** (each fact with where it was read; `origin/main` 78ca6c474)
- A script mod is any `.gd` file in a mod's `scripts/` folder. It extends Node and there is one of it for the whole game (`core/hooks.gd:4` to `:9`, `:84` to `:103`).
- The events are written down in one place: a comment block, `core/hooks.gd:11` to `:63`. It names 54 events. The manager's notes say 50.
- The code raises 142 different events by name in `core/` and `mods/base/` (`Hooks.emit("...")`, counted by a search). 88 of them are not in the block. One more takes its name from data (`core/staff_line.gd:187`).
- Every event in the block is raised somewhere.
- The base game has 22 scripts in `mods/base/scripts/`. They listen for 26 different events. 7 of those are not in the block: `crime_committed`, `crowd_called`, `npc_fired`, `npc_knocked`, `npc_scared`, `npc_thought`, `officer_routed`.
- There is no list of calls. `core/` holds 191 scripts with 1,883 functions whose names do not begin with an underscore; 1,391 of them have a `##` comment above (counted by a script).
- A script that does not load, or does not extend Node, is refused in one line with its reason, and the game goes on (`core/hooks.gd:95` to `:101`; `core/mod_loader.gd:119`).
- Whether a mistake in one listener stops the other listeners of that event (`core/hooks.gd:112` to `:119`): NOT KNOWN. Not run.
- `tools/mod_docs.py` already holds every data key to a README, with two made faults (`tools/sweep.json:340`). Copy its way. It does not look at events or calls.
- `tools/broken_mods.py` checks a folder of mods that are each wrong in one way. None of them is a script with a mistake in it (its header, lines 6 to 19).
- `mods/README.md` is 22 lines and names no event.
- How many of the 22 base scripts call something that has no comment: NOT MEASURED. Step 1.

**Do**
1. Measure first. A script lists every call the 22 base scripts make on the game (`main.`, `city.`, `Mods.`, `Net.`, `Rules.`, `Hooks.`, and each core script they preload) and marks each as having a `##` comment or not. The count and the list go in the DEVLOG.
2. Write the generator. It reads the comment block for the events and the `##` comments for the calls. For each event the page gives its name, what it passes, which machine raises it and a two-line example. For each call the base scripts use: its line, its comment and a two-line example. An example is made by rule from the names (E), and each is parse-checked.
3. Write the check into the generator: every event the code raises is on the page, every event on the page is raised, and the page on disk is what the generator writes now.
4. Add the 88 missing events to the comment block, each from the line that raises it: its name, what it passes, which machine. Twenty a commit. The check goes green with the last one.
5. Calls with no comment that step 1 found: list them on the page under "not promised" (E). Writing their comments is a later job.
6. The small tool: it starts one headless copy with one mod, and prints each script refused with its reason, then `MOD_SCRIPTS: PASS` or `FAIL`. It uses the loader's own refusals. On the Windows PC it runs through `.test/checks/room.py`.

**Done when**
- A modder opens one page and finds every event by name, with an example that parses. A script that will not load gets one line saying why.
- **Check:** `python3 tools/script_docs.py` prints `SCRIPT_DOCS: PASS` (names (E)). `python3 tools/mod_scripts.py mods/example` prints `MOD_SCRIPTS: PASS`.
- **Shown to fail:** `--break=event` drops one line of the block: an event in code and not on the page prints `SCRIPT_DOCS: FAIL`. `--break=ghost` adds an event nothing raises: `FAIL`. `--break=stale` changes the page on disk: `FAIL`. A scratch mod with a mistake in its script, and one whose script extends Resource, each print `MOD_SCRIPTS: FAIL` with the reason.
- **Guest:** nothing to see. The page says for each event whether the host, every machine or one machine raises it.
- `python3 tools/mod_docs.py`, `tools/mod.py` and `tools/broken_mods.py` still pass.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry gives step 1's count and says what was not verified.

**If a choice comes up:** if a raised event cannot be described from its line (what it passes is built elsewhere), write its name and "passes: NOT KNOWN" and go on (E). If two places raise one event with different things in it, list both and tell Emmett. If a call has no comment, do not invent one from its name. Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett.
