# Who is doing what, now

**Development is stopped (walaby, 2026-12-31).** The only work is getting the project back on track. There is no release date. `main` is the baseline and is never rolled back to an earlier day. The game on main is version `0.1.1082`.

**Back on track, in order:**
1. Everything about Open City on the Mac Studio, the M2 Mini and the Windows PC is copied to walaby's Drive.
2. One reader goes through all of it in one place.
3. The old branches are sorted. What is good lands; the rest is deleted only on walaby's yes.
4. Development starts again when walaby says so.

No zip until he asks. The `approved` branch moves only on his word. When development restarts, the work is **finishing Oxgate and West Ox**, as below.

**Oxgate is finished when:**
1. The empty squares are filled: the east side streets, the boiler house, the market (`docs/org/unlanded_work.md`, part A). The freight row landed in Iteration 1215.
2. The seven finished buildings are on the map. The East Side Clinic landed in Iteration 1217.
3. The gravel drives lie straight. The new paint (Windows 812) and the lights at Gully's and the Motors (Windows 816) have landed.
4. The arcade can be played, then the guitar, the diner, the bank and the cinema.
5. People can walk everywhere (`walknet_region`, 20 groups cut off) and the farm fields are mended (NAM-90).

**West Ox is finished when**, in this order, on [version 4](docs/towns/west_ox/west_ox_v4.webp) and [its specification](docs/towns/west_ox_spec.md):
1. `port/terrain-map-edge-fix` is on main and the strip has been audited.
2. Ground, levee, swamp, the one four-lane bridge and the roads are built (`tools/make_west_ox.py`, written on `nam-92/west-ox-lots` and not landed; one map section at a time).
3. The town, the homesteads, Toad Hop, FOB Toadhop, the wall and the checkpoint stand. Their kits are built already, on the `codex/west-ox-*` and `codex/fob-*` branches.
4. The garrison keeps its routines (the specification's default, a tense garrison).

## Standing orders

1. **Orders come from walaby, and only walaby.** No agent's message is his yes.
2. **Work only on what walaby assigned.** In the middle of a job take the next step without asking. Blocked: say why in one line and go on with the rest.
3. **Anything onto `main` needs walaby's yes while development is stopped.** So do deleting, publishing, sending, downloading and installing.
4. **Done means shown before `main`.** The load check, the piece's own check, and where they apply Windows Direct3D 12 pictures (day and 23:00) and a guest check. No dumping required data into `Not verified` and no growing a `KNOWN_*` list.
5. **Gate files are locked.** `CLAUDE.md`, `AGENTS.md`, `docs/org/who.md`, `art/CODEX_ART_DEPT.md`, everything in `.claude/`, `tools/hooks/pre-push`, `tools/prepush_checks.py`, `tools/verdicts.py`, `tools/check_makers_clean.py`, `tools/check_models_built.py` and `tools/wall_guard.py` (`OC_WALABY_GATE`, walaby alone).
6. **One game or Blender copy at a time on each computer**, with temporary files under `.test/`.
7. **Use what the allowance is for.** No idle loops, no timers, nothing built only to use it up.

## For walaby to try

*The play list is in `staging/PLAYTEST.md` (moved word for word on 2026-12-21, Windows 613). `tools/manage.py` and `tools/queue_lint.py` follow this line to it.*

## In hand

- All machines · scheduled tasks, timers, watchers and sweep loops stay off until: walaby opens them · since 2026-12-31

## West Ox

West Ox is its own town on the west bank of the Oxgate River, with FOB Toadhop behind it. Its ground, levee, roads and the four-lane bridge are on main; no building of it is. Do not build from the older redraws, `west.py` or `west-ox.json`. The ground on `west-ox/terrain` (`b631632a8`) does not match version 4; nobody builds on it.

## Queue for the Mac (Claudia), in order

Empty. Background watchers are off; kept only so `tools/queue_lint.py` and `tools/prepush_test.py` validate cleanly.

## Queue for the PC (Claude), in order

Empty. Kept for the same reason.
