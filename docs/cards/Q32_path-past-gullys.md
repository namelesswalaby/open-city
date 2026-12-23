# Q32: walk from north of Gully's to the mall on a path with trees and lamps

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now. No river cut touches this piece. If Q35 (the highway's lanes) is being built, agree with that chat who lands first.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** a new `tools/make_oxgate_path.py` and the squares it writes, east of the highway from z 7790 to 8640.
**Must not touch:** the highway's road (Q35), Gully's and the mall themselves, the fairgrounds, the college, `core/`, every lot's edge and parking bay.

**What is true today** (each fact with where it was read)
- The whole loop is drawn, 12.6 km: `PATH` in `tools/plan_oxgate_town.py`, and `docs/towns/oxgate_town.md`. That is too long for one piece.
- This piece is about 0.85 km: (-6347.5, 7790), (-6347.5, 7950), (-6347.5, 8043.5), (-6347.5, 8250), (-6347.5, 8370), (-6346, 8450), (-6341, 8540), (-6330, 8640) (from the manager's notes).
- Widths behind Gully's: a 6 m delivery lane, 5 m of grass and trees, the 3.5 m path, 5 m of grass and trees, a 2 m hedge. A lamp every 27 m (`BANDS` in `tools/plan_oxgate_edges.py`).
- There is no maker for the path on main. The college's maker lays its own stretch as a paved strip: `tools/make_oxgate_college.py` on `origin/ready/oxgate-college` (from the manager's notes).
- Whether a delivery lorry can turn into the 6 m lane: NOT KNOWN. Step 5 finds out.

**Do**
1. Read how the college's maker lays its stretch, and do it the same way.
2. Lay it in two landings, split at Main: z 7790 to 7950, then z 7950 to 8640.
3. Cross Main at (-6348, 7950) with a marked crossing that has its own light.
4. The maker checks that the path has no gap and is 5 m from every road, drive and parked car, except where it crosses one.
5. Write a walk of the whole piece, both ways, and drive a lorry in and out of the lane.

**Done when**
- A person walks from end to end without stepping into a road, except at the crossing. Gully's can still be driven to and parked at.
- **Check:** `python tools/make_oxgate_path.py` prints `OXGATE_PATH: PASS`; the walk passes; `OXGATE_TRIP: PASS`. `check_earth.py` and `check_ways.py` name nothing new.
- **Shown to fail:** a gap, a lamp missing, and the path through a car park each print `OXGATE_PATH: FAIL`.
- **Guest:** a guest walks it.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the piece from above; on foot behind Gully's; the crossing; the south end; one in rain; one at night with the lamps lit.

**If a choice comes up:** paving, grass, trees and lamps the game already has; no new model. If the lane and the path do not both fit, keep the path, narrow the grass and report the width (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q34, if nobody has it. The path's next piece needs a card.
