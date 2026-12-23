# Q30: Oxgate Motors looks as good as Gully's across the road (old item 764)

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `art/oxgate_motors.py` and the block it stands in, `oxgate_strip_3w`, through `tools/make_oxgate_crossroads.py`.
**Must not touch:** Gully's, the other strip lots, the driveway and the lit fronts (old item 788), the highway (Q35), the cars.

**What is true today** (each fact with where it was read)
- It stands opposite Gully's at about (-6500, 7800), 1.7 km or more from any digging (from the manager's notes).
- The detail is built and its placing is checked. The day, night and access checks were never done (`docs/archive/now_2026-12-23.md`, item 764).
- The strip's squares were dressed in painted models today, so look at what is on main now, not at older pictures (DEVLOG, Windows 727 on main).
- What falls short beside Gully's: NOT KNOWN. Step 1 looks.
- `tools/oxgate_trip.gd` starts here and drives out of the lot.

**Do**
1. Look at it beside Gully's by day and night, from the pavement and from a car. Write down what falls short of `art/ART_DIRECTION.md`. Mend at most three things, those a player sees first.
2. For each, name the cheap way (paint) and what shapes would add that a player could see or touch. Paint it unless they can touch it.
3. Walk in through the front doors, round the desks and out. Mend what stops or snags a person.
4. Add the walk-in to the trip's check.

**Done when**
- It stands up beside Gully's, day and night, and can be walked into.
- **Check:** `OXGATE_TRIP: PASS` with the walk-in line. `python tools/make_oxgate_crossroads.py` passes.
- **Shown to fail:** the doors walled up prints `OXGATE_TRIP: FAIL`.
- **Guest:** a guest walks in.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the lot from above, the front by day, by night and in rain, and just inside the doors.

**If a choice comes up:** paint before shapes, three mends at most (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Walaby's shop, the second half of old item 764. It needs a card; ask Emmett.
