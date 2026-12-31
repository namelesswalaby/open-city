# Who is doing what, now

**January 1st is no longer a target** (walaby, 2026-12-31: "jan 1st is no longer a target.  get the ship back underway"). The work is **finishing Oxgate and West Ox** (the same night: "youre going to tell me about how you finished oxgate and west ox"). The game on main is version `0.1.1072`. The posts and the ship's rules are in `docs/org/who.md`; each job, with its fence and its check, is in Linear.

**walaby approved this on 2026-12-31**, and it replaces the two gates, the Gate 1 zip order and the January checklist (they are in git history): proven work lands as it passes; no zip until he asks; the `approved` branch moves only on his word; the West Ox construction hold is ended.

**Oxgate is finished when:**
1. The empty squares are filled: the east side streets, the freight row, the boiler house, the market (`docs/org/unlanded_work.md`, part A).
2. The seven finished buildings are on the map.
3. The older blocks have their new paint, Gully's and the Motors are lit, the gravel drives lie straight.
4. The arcade can be played, then the guitar, the diner, the bank and the cinema.
5. People can walk everywhere (`walknet_region`, 20 groups cut off) and the farm fields are mended (NAM-90).

**West Ox is finished when**, in this order, on [version 4](docs/towns/west_ox/west_ox_v4.webp) and [its specification](docs/towns/west_ox_spec.md):
1. `port/terrain-map-edge-fix` is on main and the strip has been audited.
2. Ground, levee, swamp, the one four-lane bridge and the roads are built (`tools/make_west_ox.py`, not written yet; one map section at a time).
3. The town, the homesteads, Toad Hop, FOB Toadhop, the wall and the checkpoint stand. Their kits are built already, on the `codex/west-ox-*` and `codex/fob-*` branches.
4. The garrison keeps its routines (the specification's default, a tense garrison).

## Standing orders

1. **Orders go from walaby to Mr. Scott to the post** (`docs/org/who.md`). walaby can order any post directly, and that comes first.
2. **Each post's queue is its line under "In hand"; it takes the next job there without waiting.** Report each to Mr. Scott. Blocked: say why in one line and go on.
3. **Only Mr. Scott's folder pushes `main`.** A post pushes a branch that fast-forwards from main and hands over the commit. Runs made on its own machine go in the DEVLOG under "Run on another machine".
4. **Done means shown before `main`.** The load check, the piece's own check, and where they apply Windows Direct3D 12 pictures (day and 23:00) and a guest check. No dumping required data into `Not verified` and no growing a `KNOWN_*` list.
5. **Gate files are locked.** `CLAUDE.md`, `tools/hooks/pre-push`, `tools/prepush_checks.py`, `tools/verdicts.py`, `tools/check_makers_clean.py` and `tools/check_models_built.py` (`OC_WALABY_GATE`, walaby alone).
6. **One game or Blender copy at a time on each computer**, with temporary files under `.test/`.
7. **Use what the allowance is for.** No idle loops, no timers, nothing built only to use it up.

## For walaby to try

*The play list is in `staging/PLAYTEST.md` (moved word for word on 2026-12-21, Windows 613). `tools/manage.py` and `tools/queue_lint.py` follow this line to it.*

## In hand

- All machines · the game watchers, sweep loops and timers stay off (the read-only card readers are the one exception, walaby, 2026-12-31) until: walaby opens them · since 2026-12-24 08:15
- Mr. Sulu (PC) · NAM-45 and NAM-86, then the map-edge fix, the water, Oxgate's new paint, the arcade, and Windows pictures for every landing · since 2026-12-31 02:40
- Lt. Uhura (Mark) · NAM-90, then West Ox's ground and roads (NAM-92), traffic and people in the road (NAM-91), `walknet_region`, then the West Ox town · since 2026-12-31 02:40
- Mr. Scott (Studio) · Oxgate's unplaced work (NAM-93) and every landing · since 2026-12-31 02:40
- Codex and Gemini · reading and review cards in Linear, taken by the card readers · since 2026-12-31 02:58

## West Ox

West Ox is its own town on the west bank of the Oxgate River, with FOB Toadhop behind it. Nothing of it is on main yet. Do not build from the older redraws, `west.py` or `west-ox.json`. The ground on `west-ox/terrain` (`b631632a8`) does not match version 4; nobody builds on it.

## Queue for the Mac (Claudia), in order

Empty. Background watchers are off; kept only so `tools/queue_lint.py` and `tools/prepush_test.py` validate cleanly.

## Queue for the PC (Claude), in order

Empty. Kept for the same reason.
