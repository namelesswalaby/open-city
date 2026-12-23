# Q59: the lake runs west to the map's edge (piece 5, the last)

**Who:** Mark. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Q58 is on main.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `tools/make_oxgate_water.py` and `tools/oxgate_water.gd`.
**Must not touch:** the numbers of pieces 1 to 4, the gorge, any Oxgate square, road or model, the plan's points, `core/`. No bridge, dock, ramp or prop.

**What is true today** (each fact with where it was read)
- The shore's points: (-8700, 10060), (-9150, 10020), (-9700, 10065), (-10400, 10040). Water lies south of them to z 10450 (`tools/plan_oxgate_town.py`).
- Nothing is dug here on any branch. No road or railway crosses it (from the manager's notes; line W2 is the proof).
- At the map's south edge the water runs on 180 m past the edge, `PAST_EDGE` in the tool, so a player sees water and not a wall (`tools/make_oxgate_water.py` on `origin/oxgate/open-water-3`).
- The banks need piece 3's lowered corners where the land is high (Iteration 933 on the same branch).

**Do**
1. Add piece 5 beside the others. Open the seam at x -8700. There is no closing slope.
2. Run the water past the west edge as the tool runs it past the south edge.
3. Extend the game check over the new shore, and W5 to within 55 m of the west edge and back.

**Done when**
- A boat goes from today's river to the map's west edge. A swimmer walks out anywhere.
- **Check:** `OXGATE_WATER: PASS`, and `-- --host --oxwater --map=base:region` passes every line.
- **Shown to fail:** a reef left at x -8700 and a face of 20 m each FAIL.
- **Guest:** a guest at the west edge sees water going on, as the host does.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the piece from above, the shore near x -9500 looking south, the west edge from a boat looking west, one in rain.

**If a choice comes up:** at the west edge the water runs on past the edge. If something there stops that (nobody has looked), end it in a planted slope and report it (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** R01, the big river north of the park, if the gorge is on main and nobody has it.
