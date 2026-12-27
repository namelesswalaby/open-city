# Who is doing what, now

Toward the **January 1st playable release**. The game on main is version `0.1.1061` (Iteration 1197); later commits change only notes. The posts and the ship's rules are in `docs/org/who.md`. This page is the only handoff board between them.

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
- Codex · offline, evacuated on 2026-12-27 on walaby's word (11:29) · nothing waits on it, and it owns nothing; from that afternoon Mr. Scott may ask it to review a pushed side branch, reading only (walaby) · its branches are Mr. Scott's

**Phase 1A is open (walaby's order, 2026-12-27 13:07).** It lifts that day's freeze for the jobs below and for nothing else. Three posts work side by side, but **only one landing goes onto main at a time**: fetch right before the push, take the next free version number, and tell Mr. Scott main's commit and version. A branch that stalls twice is parked with the reason, and the post moves to its next job. Nothing is deleted. A change to a gate file is split out for walaby.

**Mr. Sulu (Paul), in order.** No test runs while walaby is playing on that machine.
1. `unpushed/paul/land/812-814` (`0c4041c9b`): the makers check's 9 faults mended, the load check, each build's checks, Direct3D 12 pictures. Done: on main, or parked after two stalls.
2. `port/oxgate-sightlines-and-drives` (`f981edf42`): it clashes with job 1 in `oxgate_strip_3w` only. Checks: load, `oxgate_streets`, `oxgate_sightlines`, pictures at 23:00.
3. The Start menu: on main (Iteration 1194). Next in its place, on walaby's yes (2026-12-27): `mark/bridge-guest-peds` (`f9c72db69`) put on main, and `bridgewalk` with a guest on Windows. Mr. Scott lands it if that run passes.
4. `pc/sedan-painted` (`d876686c3`), its last two commits: its checks run again, since no record of them exists.
5. `tools/build.ps1`, checklist item 3 below. Once multiplayer is on main: `tools/build.ps1` whole, then `tools/pack.ps1 -Zip` started cold.

**Mr. Scott (Sherry), in order.**
1. Multiplayer with the knocked sign: on main (Iteration 1195, `land/mp-1227` and `save/1227/mp-knocked-sign`). The Gully's seat fix is not in it: no check with a guest covers it yet.
2. `mark/bridge-guest-peds`, once Mr. Sulu's Windows run passes.
3. Checklist item 4 below: four of the five Oxgate checks are on main (Iteration 1196). The fifth, `oxgate_north_blocks`, goes in once Mr. Sulu's dumpster pens and silo are on. (Item 2 needs nothing of its own: the ground under both drives is there, the check looked before the next square was built, and Mr. Sulu's job 2 mends it.)

**Lt. Uhura (Mark), in order.** The branch count is done.
1. `bridgewalk` on `mark/bridge-guest-peds`: done, five of five.
2. On main as of Iteration 1197 (the walk before it left squares out without a word): all 370 squares of `tools/oxgate_guest_walk.gd`, and the older made faults of `tools/rejoin.gd`. A red is reported with its line, not rerun until green.
3. Once multiplayer is on main: the two-machine smoke test with Mr. Sulu, checklist item 5.

**Side branches for a post with nothing to do (walaby, 2026-12-27, afternoon).** One job a post at a time, parked at two stalls. Neither goes to main before Phase 1A is done, and neither touches `mods/base/maps/region.json`.
- `feat/board-v1`, `tools/board.py`: done and reviewed (`48e2a892e`). It waits there for Phase 1A; its first live use, on Windows and the private board, comes after.
- `feat/water-2004`, the water shader: Mr. Scott, in progress. It waits on its branch for Direct3D 12 pictures from Mr. Sulu after the January 1 zip.

**Phase 1B, only after all of 1A is on main, and never delaying January 1:** `port/terrain-map-edge-fix` (`57250773a`: the false sea along the map's dry edges); `port/sw-boat-launches` (`d9cb9c5ac`), with its gate file split out; Oxgate's empty squares and seven unplaced buildings, made again on today's main.

**Finished or begun, but not in this order; they wait for walaby's word:** `fix/launcher-says` (`884e9ebf2`; `tools/build_launcher.ps1` has to be run too, since the `.exe` still holds the old script); `land/native-3d`; `codex/audit-02` (on Paul alone).

**Everything else is shelved until after January 1.** Shelved is not deleted. `docs/org/unlanded_work.md` has all three machines' counts.

## West Ox (after January 1)

**West Ox is its own town on the west bank of the Oxgate River, with FOB Toadhop behind it.** Walaby confirmed [West Ox v4](docs/towns/west_ox/west_ox_v4.webp) as the approved layout on December 27, 2026. The [written specification](docs/towns/west_ox_spec.md) covers the existing construction hold. Nothing of West Ox is built on main.

- Shelved until after January 1. The ground work Codex began is saved on `west-ox/terrain` (`b631632a8`). It does not match version 4: the town is a quarter of the size, the wetlands are two pits about 26 m deep, and the extra bridges stay. Nobody builds on it.
- The [original map gallery](docs/towns/west_ox/README.md) separates v4 from the five earlier references. Do not build from the W1 and W2 redraws, `west.py` or `west-ox.json`.
- Buildings: not started.
- It needs `port/terrain-map-edge-fix` first. The map has more than one road over the river there and the written design has one.

## January 1st Release Checklist (in order)

1. **Phase 1A** above.
2. **Ground under two drives:** `mods/base/blocks/oxgate_st_33_80.tscn:17`, Drive451 and Drive452, written by `tools/make_oxgate_streets.py`. Check: `godot --headless --path . tools/oxgate_streets.tscn -- --solo --map=base:region --squares=33_80` ends `OXGATE_STREETS_WALK: PASS`.
3. **`tools/build.ps1`:** line 197 expects 3 mods where there are now 7 and the one dropped in; line 176 gives the mixed step's guest too little time; and two guest checks were shaky on the build, the carried thing and the car radio (the multiplayer branch changes both). Check: `powershell -File tools/build.ps1` ends `RESULT: PASS`.
4. **Five Oxgate checks missing from `tools/sweep.json`:** `oxgate_north_blocks`, `oxgate_north_walk`, `oxgate_bend`, `oxgate_flats_ends` and `oxgate_flats_walk`. (Build 815 adds the flats drawing and chase checks.) Done: each is listed, passes, and fails with its made fault.
5. **Two-machine multiplayer smoke test:** a host and a guest on two machines through North Arrivals, Gully's, Oxgate, Tag, the Plat Run and a four-star chase. Done: no crash and no silent failure on either screen.
6. **The final player zip and playtest:** `powershell -File tools/pack.ps1 -Zip`, started cold outside the repository, and an older copy shown updating to it. Done: walaby has played it and said yes. Only then is the `approved` branch moved to it.

## Also parked until the January 1 list is on main

Nobody starts these early (walaby's brief, 2026-12-27), apart from the two side branches named above.

- **Side work:** every `save/1227/*` branch, NW and Tolvermill, the Damhead branches, and the Steam Supporter Pack (`docs/org/ideas.md`).
- **`tools/board.py`** (Sonnet, medium), about 180 lines: job tickets in a private repository, `open-city-board`, so handoffs make no commits on main and wake no model. The spec is `docs/ideas/post_jan1_specs.md`, section 1. It is being built on a branch (above); the repository is an empty shell and no post is wired to it.
  - Its first job: sort every unmerged branch (`save/1227/*`, `port/*`, `agy/*`, `damhead/*`). Sorting only: a deletion needs walaby's yes.
- **A preset character with a week of their own** and **four cheap looks**, **the state highway with its festival spur**, and **world toys with fishing**: sections 2 to 5 of the same page. Saved, not to be built.

## Queue for the Mac (Claudia), in order

Empty. Background watchers are off; kept only so `tools/queue_lint.py` and `tools/prepush_test.py` validate cleanly.

## Queue for the PC (Claude), in order

Empty. Kept for the same reason.
