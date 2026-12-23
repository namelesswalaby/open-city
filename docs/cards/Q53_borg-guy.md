# Q53: the Pickup becomes the Borg Guy, a small truck with a short bed

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Q49 is on main (it is built by the same painted method).
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** a new `art/borg_guy.py` and figure, `mods/base/vehicles/pickup.json`, `mods/base/brands/borg.json`.
**Must not touch:** the Borg 220, the Army Truck and `figures/pickup.json` (the Army Truck wears it), the blocks that park a pickup, traffic's shares, mass, engine and grip.

**What is true today** (each fact with where it was read)
- The name and a compact, short-bed shape are settled (from the manager's notes). It is a Borg, drawn by us: no real maker's badge, grille or lettering.
- Today's Pickup is 4.9 m long, 1.9 m wide, axles 3.1 m apart, 3,628 triangles in 65 surfaces (`mods/base/vehicles/pickup.json`; from the manager's notes).
- Size to build, from published sizes of a late-1990s compact pickup: 4.76 m long, 1.76 wide, 1.65 tall, axles 2.83 m apart, bed 1.82 m (from the manager's notes; from a search summary, not checked at a source).
- Many blocks and checks name the id `base:pickup`.

**Do**
1. Write the maker by the painted sedan's method: one painted sheet, the shared fittings, a far shape. Two doors. Curve the roof, bonnet, wing tops and arches. The badge comes from `art/lib/borg_badge.py`.
2. Make the seats round the seated person, as in Q49. Keep the old model's part names.
3. Add the figure. In `pickup.json` change the shown name, the figure and the measures that follow from the model.
4. Add it to `borg.json`. Leave out the year; it is not decided.

**Done when**
- The truck drives, and something put in its bed stays there. Sixteen in one view cost no more than sixteen of the old one, twice each.
- **Check:** `check_borg.py`, `--pickupcab`, `--cardamage`, `--carnight`, `--farcar`, `--spawnmenu` and `--cardrops --cardrops-only=pickup,army_truck` give the verdicts main gives; run main first.
- **Shown to fail:** `python tools/check_borg.py --break` prints FAIL.
- **Guest:** a guest sees the new truck and what is in its bed.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the old Pickup, the Borg Guy and the Borg 220 in a row, in daylight and in rain; its outline beside the old one's.

**If a choice comes up:** the id stays `base:pickup` and only the shown name changes. Two-wheel-drive height. If `--pickupcab` asks for more triangles than a painted cab needs, change that number and say the check got looser (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q56, dirt and damage by colour, if nobody has it.
