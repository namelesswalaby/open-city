# Q57: the lake runs west from today's river to x -6700, on main (pieces 1, 2 and 3)

**Who:** Mark. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now. All three pieces are built on branches; this card is their landing.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `tools/make_oxgate_water.py`, `tools/oxgate_water.gd`, `tools/make_region.py`'s lines that read them, `mods/base/maps/region.json` (made again, never merged by hand).
**Must not touch:** the gorge and `tools/make_oxgate_river.py`, any Oxgate square, road or model, the plan's shore points, `core/`.

**What is true today** (each fact with where it was read)
- Pieces 1 and 2 are on `origin/oxgate/open-water-2` (b97edbf74), with the end at x -4900 shaped as a cove. Piece 3, x -4900 to -6700, is on `origin/oxgate/open-water-3` (c1b6d6323), without that cove commit (git, 2026-12-23, afternoon).
- Piece 3's own entry: the tool passes and every made fault fails; the boat runs to x -6645 and back with 0 grounded steps; 15 of 15 swimmers get out; load 311/77 (Iteration 933 on that branch).
- The corner map's verdict, W4m, was still red on pieces 2 and 3. The two things that mend it are Iteration 924 (on main) and W4m's one-pixel rule, on `origin/oxgate/river-land` (d689c99de). Codex asked for W4m to be run on the joined map (from the manager's notes).
- Piece 3 lowered 95 corners behind the shore to 17 m, because a 66 m face under 26 m of land stands at 34 degrees. The west end needs the same trick again (Iteration 933).

**Do**
1. Land pieces 1 and 2 on main's tip the moment they pass. Make the map again with `python3 tools/make_region.py`.
2. Bring piece 3 onto that, open the seam at x -4900 (the cove goes), and run the whole game check once, W4m in it. Land it.
3. Give each landing its own DEVLOG entry and the next free build number.

**Done when**
- A boat goes from the launch to x -6645 and back. A swimmer walks out anywhere along the shore. The corner map shows water where the water is.
- **Check:** `python3 tools/make_oxgate_water.py` prints `OXGATE_WATER: PASS`. `-- --host --oxwater --map=base:region` passes every line, W4m too. `check_earth.py` and `check_ways.py` name nothing they do not name on main (3 and 1 today).
- **Shown to fail:** every made fault in the tool's sweep line fails, and `--oxwater-break=reef --oxwater-seam2` fails W1 in the game.
- **Guest:** a guest's ground and water at ten places along the shore are the host's. Owed after the landing; it does not hold it.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the whole water from above, the shore on foot at about (-6060, 9627), the seams at x -3400 and -4900 from a boat, the west end, one in rain.

**If a choice comes up:** how the west end looks until the next piece opens it does not hold a landing. A bank a person can walk, 27.5 degrees at most, is the only shape (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q58, without asking.
