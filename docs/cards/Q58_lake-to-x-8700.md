# Q58: the lake runs west to x -8700 and opens into the gorge (piece 4)

**Who:** Mark. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Q57 is on main. If the gorge (Q27) is not on main yet, start anyway; see the default below.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `tools/make_oxgate_water.py`, `tools/oxgate_water.gd`, and the slope that closes the gorge's south end in `tools/make_oxgate_river.py`.
**Must not touch:** the numbers of pieces 1 to 3, the gorge north of its closing slope, any Oxgate square, road or model, the plan's points, `core/`. No bridge, dock, ramp or prop.

**What is true today** (each fact with where it was read)
- West of x -6700 nothing is dug on any branch. The bed is -4 m, the water 0. The land at the shore stands 16 to 27 m over the water (from the manager's notes).
- The shore's points, smoothed as the plan smooths them: (-6700, 10060), (-7300, 10090), (-7950, 10055), (-8700, 10060). Water lies south of them to z 10450 (`tools/plan_oxgate_town.py`).
- The gorge comes in at (-8240, 10120), 190 m wide, closed by a slope until this piece opens it (Windows 727 on `origin/oxgate/gorge-line-b`).
- The 66 m face stands too steep where the land is over about 18 m. Piece 3 mended that by setting the corners behind the shore down to 17 m, then up 0.05 a metre (Iteration 933 on `origin/oxgate/open-water-3`).
- No road or railway crosses the shore from x -3400 to x -10400 (from the manager's notes; line W2 is the proof).

**Do**
1. Add piece 4 beside the others in the tool. Open the seam at x -6700. Close the end at x -8700 with the same slope.
2. Open the gorge's mouth. Where the walkable shore meets the gorge's banks, the gorge's shape wins and the shore stops at its edge.
3. Extend the game check: W1, W2, W4, W6, W7 and W9 over the new shore. W5: a motorboat from the launch runs west, then north up the gorge to the park and back.

**Done when**
- One water, no reef, from today's river to the park under Main Street's bridge.
- **Check:** `OXGATE_WATER: PASS`, `OXGATE_RIVER: PASS`, `-- --host --oxwater --map=base:region` and `-- --host --gorge --map=base:region` pass with the new route.
- **Shown to fail:** a reef left at x -6700, a face of 20 m, and the gorge's mouth left closed each FAIL.
- **Guest:** a guest rides the boat from the launch into the gorge.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the whole piece from above, the mouth from a boat looking north, the mouth from the bank by the park, one in rain.

**If a choice comes up:** if the gorge is not on main, land the shore with the mouth still closed, and open the mouth in a second commit when it is. If the shore would wet a built square or a road, leave that part and give Emmett the place and height (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q59, without asking.
