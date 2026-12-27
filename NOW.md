# Who is doing what, now

Toward the **January 1st playable release**. Main is at `fe908aaa7`, version `0.1.1058` (Windows 813). The posts and the ship's rules are in `docs/org/who.md`. This page is the only handoff board between them.

## Standing orders (January 1st Release Sprint)

1. **Orders go from walaby to Mr. Scott to the post** (`docs/org/who.md`). A post does its one entry under "In hand", reports, and stops. walaby can order any post directly, and that comes first.
2. **Quota discipline.** No parallel subagent swarms ("helpers side by side") and no multi-machine idle loops. Use Gemini's rolling 5-hour quota for repo scouting, specs (`file:line`), and audits; use Sonnet for focused implementation; never run Opus without `walaby`'s explicit instruction.
3. **Release scope only (through January 1st):** Bug fixes, Oxgate playability/assembly polish, NPC/vehicle polish that players feel in multiplayer, and the Windows release package (`tools/pack.ps1 -Zip`). Nothing outside release scope starts without `walaby`'s yes.
4. **Done means shown before `main`.** Load check (`--host --dump=8`) + piece check + required telemetry (Windows Direct3D 12 screenshots for visual/map work, guest check where multiplayer applies) must be collected before pushing to `main`. No dumping required data into `Not verified` and no expanding `KNOWN_*` allowlists.
5. **Gate files are locked.** `CLAUDE.md`, `tools/hooks/pre-push`, `tools/prepush_checks.py`, `tools/verdicts.py`, `tools/check_makers_clean.py`, and `tools/check_models_built.py` are locked on `main` (`OC_WALABY_GATE`, human-only).
6. **One game or Blender copy at a time on the Windows PC**, with temporary files and test user data kept under `.test/` in the repository root (never on the system drive).

7. **Oxgate first** (walaby, 2026-12-27 10:56: "make sure they finish the oxgate quadrant first before we go mkaing sweeping changes"). No build is called ready to play unless that exact commit is on `origin/main`. Every report gives main's commit and version apart from what is still on branches.

## For walaby to try

*The play list is in `staging/PLAYTEST.md` (moved word for word on 2026-12-21, Windows 613). `tools/manage.py` and `tools/queue_lint.py` follow this line to it.*

## In hand

- All machines · the automatic watchers and queues stay paused until: walaby opens them · since 2026-12-24 08:15
- Codex · offline, evacuated on 2026-12-27 on walaby's word (11:29) · nothing waits on it, and it owns nothing · its branches are Mr. Scott's, listed under "Codex's branches" below

**Mr. Scott (Sherry): Oxgate's small pieces, then the multiplayer fixes**
- First: Windows 815's checks, then items 2 and 4 of the checklist below.
- Then: branch `land/mp-1227` (`bee938b51`): `core/vehicle.gd:3648` (a guest's controls), `core/prop.gd:466` (a carried thing let go).
- Check: `tools/check.sh load knock twocopy worldkeeps takecar`, and the core set on main.
- Done: `knock` and `twocopy` are explained against main and mended, every check passes, and it lands on main.

**Mr. Sulu (Paul): the rest of Oxgate, one landing at a time**
- Order: Windows 812 with 814 (`pc/save-windows-812-815`, `e2d31c374`; pictures of the repainted courthouse, office block, garden flats and mill house are still missing); `pc/sedan-painted` (`d876686c3`); the car dealer and Gully's, dark at night; then `land/native-3d` (`cda329ccc`, `core/options.gd:525`).
- Check: the load check, each build's own checks, `tools/check.sh oxgate_sightlines`, and Direct3D 12 pictures.
- Done: each one is on main with its checks passing, or is on its branch with the reason written down. If walaby wants to play on that machine, stop and clear it first.

**Lt. Uhura (Mark): people under a bridge on a guest's screen**
- Target: `tools/bridge_walk.gd:257` shows the fault. It comes and goes: it failed on December 24 and 25 and passed on the 26th.
- Check: `tools/check.sh bridgewalk`, five runs in a row, every result kept.
- Done: the cause is named, five of five pass, and a run with the mend taken out fails. The branch waits for Mark's GitHub sign-in.
- Next: on `land/mp-1227`, the rows for `tools/rejoin.gd` and `tools/oxgate_guest_walk.gd` in `docs/testing_catalog.md`, each with its made faults. Done: every deciding line is reported; nothing is rerun until green.

**What is built and not on main:** `docs/org/unlanded_work.md`, for walaby's order of 2026-12-27 12:03. Nothing on it is landed or deleted until walaby says go. Mark is still to be counted.

## West Ox (part of "Oxgate first")

**West Ox is its own town on the west bank of the Oxgate River, with FOB Toadhop behind it.** Walaby confirmed [West Ox v4](docs/towns/west_ox/west_ox_v4.webp) as the approved layout on December 27, 2026. The [written specification](docs/towns/west_ox_spec.md) covers the existing construction hold. Nothing of West Ox is built on main.

- Ground, levee, wetlands, streets and the bridgehead: begun on Mark, never committed. First job there: commit it as it is and push it.
- The [original map gallery](docs/towns/west_ox/README.md) separates v4 from the five earlier references. Do not build from the W1 and W2 redraws, `west.py` or `west-ox.json`.
- Buildings: not started.
- It needs `port/terrain-map-edge-fix` first. The map has more than one road over the river there and the written design has one.

## Codex's branches, now Mr. Scott's (walaby, 2026-12-27 11:29)

All on `origin`, none on main. Each lands by the rules above, one at a time.

- **Oxgate and the south-west, first:** `port/oxgate-sightlines-and-drives` (`f981edf42`; it holds `0c9ab8e4f`, Gully's and the Motors lit at night, and `26ec0bdd4`, the streets walk), `port/sw-site1-prison-housing` (`4747202f8`), `port/sw-site2-theme-park` (`c3c28c290`), `port/sw-old-wyrlstone-rural` (`6f7a86d10`), `port/sw-boat-launches` (`d9cb9c5ac`).
- **Multiplayer, for January 1:** `port/mp-reliability` (`38a505a76`), `port/mp-rejoin-cleanup` (`cf57b07d2`), `port/mp-oxgate-guest-nav` (`03c08caf0`).
- **Play and world mends, sorted after Oxgate:** `port/h04-busier-streets` (`d7a503445`), `port/terrain-map-edge-fix` (`57250773a`; West Ox needs it, so it goes first), `port/b02-b03-breakables` (`014f830ed`), `port/q10-boatdam` (`956711377`), `port/b01-wreckage` (`446b9a195`).
- **The north-west, parked until after Oxgate:** `port/nw-tolvermill` (`75895a693`), `port/nw-outcroppings` (`49c43386c`), `port/nw-river-and-rural` (`9e30735d7`), `codex/nw-r2-junctions` (`4d5c7db19`), `port/nw-lore-cast-festival` (`2131d7dc7`: `3ee741f69` and the credit line for its tune).

## January 1st Release Checklist (in order)

1. **Land what is in hand** above.
2. **Ground under two drives:** `mods/base/blocks/oxgate_st_33_80.tscn:17`, Drive451 and Drive452, written by `tools/make_oxgate_streets.py`. Check: `godot --headless --path . tools/oxgate_streets.tscn -- --solo --map=base:region --squares=33_80` ends `OXGATE_STREETS_WALK: PASS`.
3. **`tools/build.ps1`:** line 197 expects 3 mods where there are now 7 and the one dropped in; line 176 gives the mixed step's guest too little time; and two guest checks were shaky on the build, the carried thing and the car radio (the multiplayer branch changes both). Check: `powershell -File tools/build.ps1` ends `RESULT: PASS`.
4. **Five Oxgate checks missing from `tools/sweep.json`:** `oxgate_north_blocks`, `oxgate_north_walk`, `oxgate_bend`, `oxgate_flats_ends` and `oxgate_flats_walk`. (Build 815 adds the flats drawing and chase checks.) Done: each is listed, passes, and fails with its made fault.
5. **Two-machine multiplayer smoke test:** a host and a guest on two machines through North Arrivals, Gully's, Oxgate, Tag, the Plat Run and a four-star chase. Done: no crash and no silent failure on either screen.
6. **The final player zip and playtest:** `powershell -File tools/pack.ps1 -Zip`, started cold outside the repository, and an older copy shown updating to it. Done: walaby has played it and said yes. Only then is the `approved` branch moved to it.

## Parked until Oxgate and the January 1 list are on main

Nobody starts these early (walaby's brief, 2026-12-27).

- **Side work:** every `save/1227/*` branch, NW and Tolvermill, the Damhead branches, and the Steam Supporter Pack (`docs/org/ideas.md`).
- **`tools/board.py`** (Sonnet, medium), about 150 lines: job tickets as six lines of JSON (`id`, `post`, `branch`, `depends_on`, `check_cmd`, `done`) on an orphan branch, `board`, so handoffs make no commits on main and wake no model.
  - Posts: Claude on Sherry, Paul and Mark; Codex (offline since 2026-12-27); Gemini (reads only); Antigravity.
  - A ticket stays locked until its `depends_on` commit is an ancestor of `origin/main`. A builder cannot mark its own ticket `verified`. `board.py status` shows what is on `origin/main` apart from branches in flight.
  - Done: its self-test ends `BOARD: PASS`, and `FAIL` with a made fault.
  - Its first job: sort every unmerged branch (`save/1227/*`, `port/*`, `agy/*`, `damhead/*`). Sorting only: a deletion needs walaby's yes.

## Queue for the Mac (Claudia), in order

Empty. Background watchers are off; kept only so `tools/queue_lint.py` and `tools/prepush_test.py` validate cleanly.

## Queue for the PC (Claude), in order

Empty. Kept for the same reason.
