# 829: the map's seams: no step, no hole, no false alarm (red, four checks)

**Who:** not yet given. **Model:** Sonnet, medium effort; Opus for `junctionsolid`. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** one check at a time, one commit each: `check_earth`, `squarejoins`, `lines`, `junctionsolid`.
**Must not touch:** anything a check does not name. No limit is loosened without a DEVLOG line that says so.

**What is true today** (each fact with where it was read)
- Five checks were on the old list. `places` passes now, so four are left (run on main, 2026-12-23).
- `check_earth` fails three verdicts: `branches_e1` with `branches_lake_ramp` 13.3 m off where 60 is wanted; that ramp's face, 5.3 m high over 4.0 m; and North Arrivals' own road (run on main, 2026-12-23). A mend for the third is on `origin/fix/check-earth-reds` (8b6bba986), not landed.
- `squarejoins` failed with 56 faults on 2026-12-22 (`staging/mark/red_20_sweeps.md`). It names steps over 0.12 m and gaps where two squares meet.
- `lines` failed on "kept; holes; mouth; unchanged above; cost" the same day. What each means to a player: NOT KNOWN.
- `junctionsolid` failed one of four: trees in a square's kept file that the live build does not make. Its live half passes, so no junction is a hole (the same file; DEVLOG, 2026-12-15). That is the keeping in `core/baked.gd`, not the map.

**Do**
1. Run each on today's main. For each fault, say first what a player would see or feel there.
2. Start with `check_earth`: bring its branch's commit over, then the lake ramp's face.
3. Then the worst steps of `squarejoins`, then `lines`, then `junctionsolid`.

**Done when**
- Each of the four is green, or retired with a DEVLOG line saying why nobody can meet the fault.
- **Check:** `CHECK_EARTH: PASS`, `SQJOINS: PASS`, `LINES: PASS`, `JSOLID: PASS`, each run on its own.
- **Shown to fail:** each check's made faults in `tools/sweep.json` still fail.
- **Guest:** a guest walks over one mended step and one mended junction.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: only where a mend changes what is seen: the place before and after.

**If a choice comes up:** a fault nobody can see or feel is retired, not mended. `core/baked.gd` has a chat in it today; if it still does, leave `junctionsolid` last (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett.
