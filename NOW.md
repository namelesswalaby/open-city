# Who is doing what, now

Toward the **January 1st playable release**. The game on main is version `0.1.1058` (Windows 815); later commits change only notes. The posts and the ship's rules are in `docs/org/who.md`. This page is the only handoff board between them.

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
- Codex · offline, evacuated on 2026-12-27 on walaby's word (11:29) · nothing waits on it, and it owns nothing · its branches are Mr. Scott's

**FREEZE (walaby, 2026-12-27).** Nobody builds, merges, lands, deletes, or starts a branch. walaby lifts it one job at a time, through Mr. Scott. Reading and answering a question is fine. A fault or an idea is written down, not started.

**The six jobs for January 1, one at a time, in this order.** The next one starts only when walaby has seen the last one in the launcher.

| # | What a player notices | Branch | Post | What it still needs |
|---|---|---|---|---|
| 1 | A real Start menu | `fix/start-menu` (`ce16cd857`) | Sulu | One Windows picture |
| 2 | No false sea along the map's dry edges | `port/terrain-map-edge-fix` (`57250773a`) | Scott, then Sulu | Never tested: the load check, its own probe, Windows pictures |
| 3 | A guest no longer sees people under the west bridge | `mark/bridge-guest-peds` (`f9c72db69`) | Uhura, then Sulu | A Windows run. 3 of 3 on Mark, but the fault comes and goes |
| 4 | Oxgate's older blocks painted; Gully's and the Motors lit at night | `unpushed/paul/land/812-814` (`0c4041c9b`), then `port/oxgate-sightlines-and-drives` (`f981edf42`) | Sulu | The makers check's 9 faults explained, then checks and pictures |
| 5 | Multiplayer that holds together | `save/1227/mp-knocked-sign` (`7d88a85bd`), `land/mp-1227` (`bee938b51`), and the Gully's seat fix in `pc/save-uncommitted-20261227` | Scott, then Uhura | Mending: the two-copy test failed 3 of 3 |
| 6 | One launcher window that shows its progress | `fix/launcher-says` (`884e9ebf2`) | Sulu | A whole first run; its slower download looked at |

**Only if those six are done:** the host's world saved before leaving to the title (`codex/audit-02`, on Paul); the field wall across the pavement at Main Street's bridge (`wallpush`, on Mark); the game drawn at the window's own size (`land/native-3d`); American wording, as one job.

**Everything else is shelved until after January 1.** Shelved is not deleted. That is Oxgate's 68 unfinished squares, its seven unplaced buildings and the painted saloon; West Ox; the outer south-west, the north-west and Damhead; and every other branch in `docs/org/unlanded_work.md`, which has all three machines' counts.

## West Ox (after January 1)

**West Ox is its own town on the west bank of the Oxgate River, with FOB Toadhop behind it.** Walaby confirmed [West Ox v4](docs/towns/west_ox/west_ox_v4.webp) as the approved layout on December 27, 2026. The [written specification](docs/towns/west_ox_spec.md) covers the existing construction hold. Nothing of West Ox is built on main.

- Shelved until after January 1. The ground work Codex began is saved on `west-ox/terrain` (`b631632a8`). It does not match version 4: the town is a quarter of the size, the wetlands are two pits about 26 m deep, and the extra bridges stay. Nobody builds on it.
- The [original map gallery](docs/towns/west_ox/README.md) separates v4 from the five earlier references. Do not build from the W1 and W2 redraws, `west.py` or `west-ox.json`.
- Buildings: not started.
- It needs `port/terrain-map-edge-fix` first. The map has more than one road over the river there and the written design has one.

## January 1st Release Checklist (in order)

1. **The six jobs** above.
2. **Ground under two drives:** `mods/base/blocks/oxgate_st_33_80.tscn:17`, Drive451 and Drive452, written by `tools/make_oxgate_streets.py`. Check: `godot --headless --path . tools/oxgate_streets.tscn -- --solo --map=base:region --squares=33_80` ends `OXGATE_STREETS_WALK: PASS`.
3. **`tools/build.ps1`:** line 197 expects 3 mods where there are now 7 and the one dropped in; line 176 gives the mixed step's guest too little time; and two guest checks were shaky on the build, the carried thing and the car radio (the multiplayer branch changes both). Check: `powershell -File tools/build.ps1` ends `RESULT: PASS`.
4. **Five Oxgate checks missing from `tools/sweep.json`:** `oxgate_north_blocks`, `oxgate_north_walk`, `oxgate_bend`, `oxgate_flats_ends` and `oxgate_flats_walk`. (Build 815 adds the flats drawing and chase checks.) Done: each is listed, passes, and fails with its made fault.
5. **Two-machine multiplayer smoke test:** a host and a guest on two machines through North Arrivals, Gully's, Oxgate, Tag, the Plat Run and a four-star chase. Done: no crash and no silent failure on either screen.
6. **The final player zip and playtest:** `powershell -File tools/pack.ps1 -Zip`, started cold outside the repository, and an older copy shown updating to it. Done: walaby has played it and said yes. Only then is the `approved` branch moved to it.

## Also parked until the January 1 list is on main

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
