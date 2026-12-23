# Q3: the title screen and its menus work with a controller alone (old item 583)

**Who:** Sherry, "Push Main Street (new agent)". **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `core/title_desktop.gd`, `core/howto.gd`, the title's part of `core/main.gd`, `tools/title.gd`.
**Must not touch:** the desktop's look, layout, camera and music; the menus in play; the pad's bindings; `core/hud_focus.gd` (that is the HUD in play).

**What is true today** (each fact with where it was read)
- A player reported on 2026-12-17 that the main menu needs adapting for the controller.
- Much of it exists: first focus on the Open City shortcut, A opens, B closes the front window, the focus goes back to its shortcut (`core/title_desktop.gd`; from the manager's notes).
- One gap seen in the code: closing "How to play" gives the focus back to nothing (`hide_card` in `core/howto.gd`).
- Two likely traps, not tried: the Server Browser's address and port boxes may hold the d-pad; after a mouse click has left nothing focused, the d-pad may do nothing.
- No check covers it. `--title=desktop` uses the mouse (`tools/title.gd`).

**Do**
1. Add a mode `--title=pad` that makes pad events only. P1: something is focused at the start, and the d-pad reaches every shortcut and the taskbar. P2: A opens each window with the focus inside. P3: the d-pad reaches every button and leaves every box. P4: B closes, and the focus is back on what opened it. P5: the same for Options and How to play. P6: with nothing focused, the first d-pad press focuses something. P7: A on Single player starts the game.
2. Run it on today's code and write down which lines fail. Mend only those.
3. Add it to `tools/sweep.json` as `titlepad`.

**Done when**
- Every window of the title can be opened, used and closed with no mouse.
- **Check:** `godot --headless --path . -- --title=pad` prints `TITLE: PASS`, having failed first. `tools/check.sh desktop solo padplay padmap howto` still passes.
- **Shown to fail:** the focus not given back when a window closes prints `TITLE: FAIL`.
- **Guest:** a guest joins by the pad alone: Multiplayer, Join a game, with the address already in the box.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.

**If a choice comes up:** typing an address with a pad is not in this job; the pad passes over the box and presses Join. If every line passes on today's code, invent no fault: land the check and say it was not reproduced (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q39, the rain on the person card, if nobody has it.
