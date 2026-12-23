# Q19: the rain looks like falling water

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `mods/base/looks/rain.json`, three numbers. One look at a camera cut.
**Must not touch:** `core/rain.gd` unless the data cannot reach a number you need; wet ground and walls, splashes, beads on cars, fog, thunder, the rain's sound, how people behave in rain.

**What is true today** (each fact with where it was read)
- A player reported on 2026-12-19 that the rain looks cheap and starts again when the camera cuts.
- The restart was worked on the same day: the box of rain is filled again at once after a camera jump of more than 8 m (`core/rain.gd`; DEVLOG, Windows 531). Whether it looks right in play: not checked.
- Each streak is two crossed flat strips, 0.55 m long and 0.012 m wide, 32% solid at the head. 9,000 of them fall at 11 m/s in a box 22 m round the camera (`mods/base/looks/rain.json`; from the manager's notes).
- `tools/rain_look.gd` checks wet walls and gutters, not the falling rain. Its PASS says nothing about this.

**Do**
1. Take the "before" at three views from `tools/rain_look_views.json`: `r01_city_start`, `r06_motorway`, `r13_city_kerb`; and `r01` again at 22:00.
2. Make the streak longer, thinner and fainter by data alone: length 0.9, width 0.007, alpha 0.22. Keep the count, the speed and the radius, so one thing has changed.
3. Take the same four again and lay each pair side by side. If the streak vanishes against the sky, raise alpha by 0.05 at a time, to 0.32 at most. If it shimmers, widen it by 0.001 at a time.
4. Record ten frames across a 40 m camera jump. If there is a gap, give its length in frames; mending it is the next piece.

**Done when**
- In the pairs the rain reads as water and not as white sticks. The mean frame time at `r01` is no worse, twice each, back to back.
- **Check:** `WEATHERLOOK: PASS` with R5 in it, and `RAINLOOK: PASS`. These guard what works now.
- **Shown to fail:** `--weatherlook-break` and `--rainlook-break=walls` each print FAIL.
- **Guest:** each machine draws its own rain from the file. A guest in the rain reads the same three numbers.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the four pairs, before on the left. A Mac may build this; these pictures are the proof of the look.

**If a choice comes up:** the three numbers above. They are easy to turn back, so they land and are judged from the pairs (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q48, if nobody has it.
