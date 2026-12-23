# Q61: the big map's help line fits on the screen

**Who:** Paul, "Windows checks for today's landings". **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `core/map_view.gd` (`_draw_full`, `open`, `close`) and `tools/mapmarks.gd`.
**Must not touch:** the map's picture, its labels and symbols, the corner map, the pad's bindings, `core/help_view.gd`.

**What is true today** (each fact with where it was read)
- At 1920x1080 the line at the foot of the big map runs off the right edge, so "M or Esc: back to the game" is cut off. It is drawn as one line at size 13 (`core/map_view.gd`, lines 1034 to 1037 on main; seen in a window on 2026-12-23, from the manager's notes).
- The version and mode card, top left, shows through behind the map's title (from the manager's notes).
- A mend is written on the Windows PC and not pushed as of 2026-12-23, afternoon: the line wraps onto a second line, the card is hidden while the map is open, and `mapmarks` gains two verdicts.

**Do**
1. Finish and test that mend: the help line's end is inside the window at 1280x720 and 1920x1080, with the mouse's words and with the pad's, teleport cheat on and off.
2. The map's sheet ends above the help, one line or two.
3. Hide the card while the map is open and bring it back when it closes. The help list hides the same card, so opening one over the other must leave it right.

**Done when**
- Every word of the help can be read at both sizes. Nothing shows behind the title.
- **Check:** `-- --host --mapmarks --map=base:region` prints `MAPMARKS: PASS` with the "help" and "card" verdicts.
- **Shown to fail:** `--mapmarks-break=help` (one line, as before) and `--mapmarks-break=card` each print `MAPMARKS: FAIL`.
- **Guest:** nothing is sent; a guest draws its own map. Say it was not run.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the big map at 1280x720 and 1920x1080.

**If a choice comes up:** two lines at the same size of type, not smaller type (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q62, without asking.
