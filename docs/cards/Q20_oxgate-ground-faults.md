# Q20: nobody falls through Oxgate's ground, and nothing stands in its streets (old items 826 and 827)

**Who:** Sherry, "Spare on Sherry". **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** Oxgate only. `art/kit_raised_bed.py`, `art/kit_ditch_culvert.py`, `art/kit_backyard_b.py` and their models; the makers of the squares that still fail.
**Must not touch:** `core/`, the gorge and the lake, any square outside Oxgate, `region.json` by hand.

**What is true today** (each fact with where it was read)
- The mend for the first fault exists and is not on main: commit df5174320 on `origin/claude/oxgate-ground-7b330d`. It makes the raised beds, the ditch and the pool's rim solid. By its own message, unsolid places in Oxgate went from 4 (32 m2) to none (its commit message).
- The second commit on that branch, a9abe0757, is on main already as Windows 722. Leave it out (DEVLOG, Windows 722).
- The ditch's gravel drive stands 0.74 m over the ground in the square `oxgate_edge_s5`: ditch at (-6000, 8460), field gate at about (-6005, 8465). Once solid, it may stop a car (from the manager's notes, read in the files, not driven).
- `lanes` found 236 things in roads on the whole map on 2026-12-22 (`staging/mark/red_20_sweeps.md`). Windows 722 speaks of 28 left, field gates first. How many are in Oxgate today: NOT KNOWN. Step 4 finds out.

**Do**
1. Run `landsolid` and `lanes` on today's main. Keep Oxgate's places from each, as the "before".
2. Bring df5174320 alone onto main's tip. Its models are in the commit, so Blender is not needed.
3. Drive a car from the street at z 8450 over the ditch's drive to the gate, and walk a person over it. A new check, `tools/oxgate_field_gate.gd`. If the drive stops the car, give it a gravel slope at each end, 1 in 6 at most, in `art/kit_ditch_culvert.py`. Land this piece.
4. Mend what `lanes` still finds in Oxgate, in the maker that placed it, one kind of thing a commit.

**Done when**
- No place in Oxgate where the ground is drawn and not solid. Nothing standing in an Oxgate street. The counts outside Oxgate have not grown.
- **Check:** `-- --host --landsolid --map=base:region` and `-- --host --lanes --map=base:region` name no place in Oxgate; `tools/oxgate_field_gate.gd` (new) prints `FIELD_GATE: PASS`.
- **Shown to fail:** the drive raised 0.74 m with no slope prints `FIELD_GATE: FAIL`; `--landsolid-fault` and `--lanes-fault` still fail.
- **Guest:** a guest walks the ditch and the beds and does not sink.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the ditch and gate from above, from the driver's seat at the drive, and a raised bed close up.

**If a choice comes up:** a shut gate that stops a car is a gate doing its work; leave it. If a check is wrong and not the game, retire that line with a DEVLOG line saying why (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** 829, the map's seams, without asking, if nobody has it.
