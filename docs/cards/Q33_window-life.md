# Q33: at night a light goes on or off above the hardware store (old item 821, the pilot)

**Who:** not yet given. It must be the Mac that holds slot 3's checkout; which one is NOT KNOWN. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** item 831 (painted windows keep their numbers) is on main, since both change `core/blocks/night_glass.gd`.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** one flat over the painted hardware store on Main Street; `core/blocks/night_glass.gd`; `tools/window_life.gd` and `tools/make_life_strip.py` from the pilot.
**Must not touch:** any other house, shops, offices, `core/baked.gd`, the map file.

**What is true today** (each fact with where it was read)
- The pilot is commit f3cdaa80d on the local branch `keep/821-run1`, in slot 3's checkout only. It is not on origin, so nobody else has read it (git, 2026-12-23, afternoon).
- By its own report it was built and tested: a shared clock the host sends every 10 seconds, one strip of pictures, one flat. It had no push and no DEVLOG entry (`docs/archive/now_2026-12-23.md`, item 821).
- Two rebases failed on untracked `.uid` and `.import` files that main had since added (the same item).

**Do**
1. Push `keep/821-run1` to origin as it is, first, so it cannot be lost.
2. Bring it onto main's tip. Move the untracked files that block it into `.test/`, and look at each before dropping it.
3. Take main's `mods/base/painted.json` and add only this job's lines, through `tools/make_painted_json.py`.
4. Keep to one flat. A light goes on or off, or rarely a soft dark figure crosses a lit window in two or three seconds. About one thing a minute, never in a dark window.
5. One strip of pictures, 256 by 256 at most, that a person can redraw. No new triangles, lights, nodes or people.

**Done when**
- Host and guest see the same window do the same thing at the same moment. The number of draws is the same with it on and off. It costs no more than 0.1 ms a frame with a street of such windows in view.
- **Check:** `tools/window_life.gd` ends in PASS on the host, then on a guest. Its exact line: NOT KNOWN; read it in the file.
- **Shown to fail:** with the clock held still it ends in FAIL.
- **Guest:** the guest's window matches the host's for ten minutes.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: a night film of the one window, a minute or two, and one still in rain. The PC's frame cost is owed then too.

**If a choice comes up:** over the cost limit: stop at the one flat and land nothing more. If the branch is on neither Mac, say so and start again from item 821's text (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett.
