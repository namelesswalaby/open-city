# Q12: traffic goes round the east end's south roundabout without stopping up

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Q1 is on main, or nobody has it (both write `tools/make_region.py` and the map).
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** one ring, `roundabout_east_end_south` at about (9550, -307), in `tools/make_region.py`.
**Must not touch:** the north ring, the two rings by the lakes, the city's Circle, how traffic steers (`mods/base/scripts/ambient.gd`), the limits in `tools/roundabout_traffic.gd`.

**What is true today** (each fact with where it was read)
- A player reported on 2026-12-20 that some roundabouts are too small for the traffic to get round. They named the west end; the only small ones there are in the east (`staging/claude_pc/spec_west_roundabouts.md`).
- Both east-end rings come from one number, `ROUNDABOUT_ICD`, 40 m across (`tools/make_region.py`).
- The steering was worked on after that. The north ring passes. The south ring still failed in some runs, with cars held at the give-way line up to 26.1 s, and its check is switched off (from the manager's notes, item 774).
- The map check allows a ring 32.0 to 45.7 m across (`tools/check_ways.py`).

**Do**
1. Run the south ring's check three times on today's map and keep each trace. All three green: stop, land the check switched on, and say there was nothing to mend.
2. Give each east-end ring its own width: north 40, south 45. Pass the south ring's radius to every use of the old number, so the north ring comes out as it is.
3. Keep the centres 130 m apart. The road between the ring and the bridge shortens to about 18 m; see that no bridge rail reaches the ring.
4. Make the map. Only the south ring, the roads that meet it and its earth may differ. Run the check three times again.

**Done when**
- Cars go round and out in all three runs.
- **Check:** `godot --headless --path . tools/roundabout_traffic.tscn -- --solo --map=base:region --no-capture --weather=clear --rbt=roundabout_east_end_south` prints `RBTRAFFIC: PASS` three times out of three. The north ring's run and `EASTEND` pass too.
- **Shown to fail:** `--rbt-break=aim` prints `RBTRAFFIC: FAIL`.
- **Guest:** a guest standing at the ring has the new road under them and sees a car go round.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the ring from above before and after, from the wheel coming onto it, and the road between ring and bridge.

**If a choice comes up:** 45 m, the south ring only. If it is still red only at the give-way line, a wider ring is not the cure: keep the old map, and give Emmett both sets of numbers (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q17, if nobody has it.
