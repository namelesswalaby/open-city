# Q46: a hot dog seller works by the courthouse steps at midday

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Emmett gives it. It is a new thing, and new things are allowed one at a time.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `tools/oxgate_blocks/b11.py` and the block it writes, a new `mods/base/diners/hot_dog_cart.json`, `mods/base/scripts/meals.gd`, `tools/meals.gd`.
**Must not touch:** the food truck (not decided), the shop called Hot Dogs on Court Street, pushing or stealing the cart, a home or a story for the seller.

**What is true today** (each fact with where it was read)
- The cart's model is on main and placed nowhere: `art/hot_dog_cart.py`, 2.00 by 1.05 m, 2.37 m high. There is no seller (from the manager's notes).
- Oxgate's drawing puts it by the courthouse steps on Court Street, eleven to two (`tools/plan_oxgate_slice.py`). That is about (-7588.5, 8041). Nobody has walked it.
- The square is `mods/base/blocks/oxgate_main_11s.tscn`, written by `tools/make_oxgate_main.py`. Do not edit the scene by hand.
- `meals.gd` sells food from a file in `mods/base/diners/`, and every order there needs a seat.

**Do**
1. Add the cart to `props` in `b11.py` and run the maker. Leave 1.5 m of clear pavement.
2. Write the menu file: a hot dog and a drink, 4 and 2 dollars, hours 11 to 14.
3. Let a menu file say `"standing": true`: no seat is held, and the food is eaten in the hand near the cart.
4. Let it name a seller: an ordinary person, stood behind the cart in those hours while a player is near, as `_keepers()` does in `core/hours_keeper.gd`. Outside the hours the cart says when it opens.
5. Walk it: out of the courthouse at noon, buy, eat, leave. Frighten the seller: they run, and nobody sells until they are back.

**Done when**
- At noon a player buys and eats standing up. At 15:00 nobody sells, and the cart says why.
- **Check:** `tools/meals.gd` has a standing case and prints `MEALS: PASS`, having failed before the seller was written. `OXGATE_MAIN: PASS`, `OXGATE_MAIN_WALK: PASS`.
- **Shown to fail:** `--meals-no-seller` (new) prints `MEALS: FAIL`.
- **Guest:** a guest buys, and both see it.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: noon and 15:00, from the steps and from across Court Street.

**If a choice comes up:** the prices and hours above. If the place is blocked, move the cart along the same pavement, 6 m at most (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett.
