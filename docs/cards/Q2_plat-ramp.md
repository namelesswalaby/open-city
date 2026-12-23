# Q2: the ramp from the Plat joins North-South like a real motorway entrance (old item 638, first ramp)

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Q1 is on main, or nobody has it (both write `tools/make_region.py` and the map).
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** one ramp, `plat_to_north_south_1`, in `tools/make_region.py`; a new `tools/plat_ramp.gd`.
**Must not touch:** the way off beside it (`north_south_to_plat_1`), any other ramp, North-South's own places, the bridge `east_bridge` at z -450, `core/`.

**What is true today** (each fact with where it was read)
- Players reported ramps that end in the grass, last on 2026-12-18. This one's 24.7 m gap was closed in Windows 519, 520 and 522. Nobody has driven or pictured the mend (from the manager's notes).
- The join itself is still wrong. `check_ramps.py` on main: it meets the motorway at the middle line, at 12.0 degrees where 2.5 is the most, and runs 0 m beside it where 183 m is the least (run on main, 2026-12-23).
- The pattern to copy is `col_6_2_to_east_west_1`, which passes all three lines (DEVLOG, Windows 596).
- The full-length entrance, 558 m, does not fit: the next exit leaves the same side at (407.1, -185.6) (`docs/ramps.md`; from the manager's notes).
- Whether a pier of `east_bridge` stands in the new lane: NOT KNOWN. Look before building; it does not hold the start.

**Do**
1. Remake the ramp: from the corner (250, -750), one curve, then a lane beside the southbound side, 14.25 m off the middle line, ending beside the motorway's place at (410.0, -300.1), joined to it by name.
2. Grade the land under it: 5% up and 6% down at most, level at both ends.
3. Make the map. Compare it with the one before: no other road moves.
4. Write the drive: R1 the road's slope every 0.5 m; R2 a car on self-drive goes from the Plat down the ramp and on south past z 0, never standing over 8 s. Put it in the sweep as `platramp`.

**Done when**
- A car drives from the Plat onto the motorway without a stop, a bump or grass.
- **Check:** `python tools/check_ramps.py` says ok for this ramp on T1, T2 and T3 (the others still fail). `PLATRAMP: PASS`. `check_ways.py` names nothing new (it has one fail today, at the corners by [4, -6]).
- **Shown to fail:** one place of the ramp lifted 3 m prints `PLATRAMP: FAIL`.
- **Guest:** a guest rides down it as a passenger.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: from above and from the wheel where it meets the motorway, before and after.

**If a choice comes up:** about 330 m of lane beside the motorway, not the full length. If a pier is in the way, leave the ramp and give Emmett its place (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** the ramps at (417, 467) and (674, 173), then The Branches' lake-side ramp at (6790, -5273), one at a time by the same method.
