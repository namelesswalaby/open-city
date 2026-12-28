# Who is doing what, now

Toward the **January 1st playable release**. The game on main is version `0.1.1064` (Windows 818); later commits change only notes and tools. The posts and the ship's rules are in `docs/org/who.md`. This page is the only handoff board between them.

**Two gates (walaby, 2026-12-27, late afternoon; this order replaces the earlier ones).**
- **Gate 1, now:** Phase 1A below, ending in a tested `0.1.x` zip, started cold, that walaby has approved. January 1st is then safe whatever comes after.
- **First in Gate 2, one landing at a time (walaby's queue, 2026-12-27):** `feat/water-2004` (`d4018c37c`); `port/terrain-map-edge-fix` (`57250773a`, West Ox needs it); `land/native-3d` (`cda329ccc`, says itself it is untested); `port/b02-b03-breakables` (`014f830ed`); `codex/audit-02` (`a3e6f55c7`, on Paul alone until it is pushed). Each is read, checked on Windows and landed by itself. A conflict in `core/` is Mr. Scott's.
- **Then Oxgate's five activities**, one at a time, the arcade first: the scripts for an arcade, a wall guitar, a diner, a bank branch and a cinema are on main and no block uses them. Written as tickets once Mr. Sulu's jobs 1 and 2 are on main, since they change the same makers.
- **Gate 2, straight after it: `0.2.0`, "West Ox & The Living World".** Four fenced jobs side by side: West Ox version 4 as a greybox, then the town and FOB Toadhop's garrison; the water; Preset Life, a first version; stone skipping and world toys. Only walaby sets `project.godot` to `0.2.0` and moves the `approved` branch, once the final zip has been played.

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
- Codex · walaby runs it since 2026-12-27, 19:56 ("ill take codex over"); its tickets and their fences are on the board, up to three at once, and it never touches `core/`, `region.json`, `mods/base/scripts/`, `DEVLOG.md`, `NOW.md`, `project.godot`, a gate file or `main` · Mr. Scott checks what it hands in

**Phase 1A is open (walaby's order, 2026-12-27 13:07).** It lifts that day's freeze for the jobs below and for nothing else. Three posts work side by side, but **only one landing goes onto main at a time**: fetch right before the push, take the next free version number, and tell Mr. Scott main's commit and version. A branch that stalls twice is parked with the reason, and the post moves to its next job. Nothing is deleted. A change to a gate file is split out for walaby.

**Mr. Sulu (Paul), in order.** No test runs while walaby is playing on that machine.
1. Done: Oxgate's paint (812 to 814) and its sightlines and drives (816 to 818). Checklist item 2 is closed.
2. Direct3D 12 pictures of `land/pens-and-silo` (`39e232f59`), day and 23:00.
3. The two-machine smoke test with Lt. Uhura, checklist item 5.
4. `mark/bridge-guest-peds`: `bridgewalk` with a guest on Windows, on the commit Lt. Uhura names. Mr. Scott lands it if that run passes.
5. `pc/sedan-painted` (`d876686c3`), its last two commits: its checks run again, since no record of them exists.
6. The launcher, on `fix/launcher-says`: an update cut off half way must not lose a player's mods, a failed one must not start a broken game, and no folder's full name is printed. The rest of Codex's nine findings after those.
7. `tools/build.ps1`, checklist item 3 below, then the Gate 1 zip: `tools/pack.ps1 -Zip`, started cold.

**Mr. Scott (Sherry), in order.**
1. `land/pens-and-silo` with the check `oxgate_north_blocks`, once Mr. Sulu's pictures are looked at. Closes checklist item 4.
2. `gate1-front-door`, on the board; it lands before the zip.
3. `mark/bridge-guest-peds`, once Mr. Sulu's Windows run passes.
4. What Codex and the side tickets hand in, each held to its fence.

**Lt. Uhura (Mark), in order.**
1. `mark/bridge-guest-peds`: Codex's five findings mended; three counted runs each on main and on the branch before it is pushed.
2. The two-machine smoke test with Mr. Sulu, checklist item 5, as soon as those counts are done.
3. `preset-life-v01`, on the board.
4. Known red on main, for Mr. Sulu after the above: `walknet_region`, 20 groups cut off, among them squares (-73, 62) and (-80, 64).

**Tickets.** Side work is on the board (`python3 tools/board.py status`), each with its own fence, and none lands before the Gate 1 zip is approved unless its ticket says so. This page does not copy them.

**Waiting on its branch for Gate 2:** `feat/water-2004` (`d4018c37c`), the water. Its checks on the Mac are done; it needs Direct3D 12 pictures and a speed measurement from Mr. Sulu after the Gate 1 zip.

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

Nobody starts these before the Gate 1 zip is approved (walaby, 2026-12-27), apart from a ticket walaby has approved on `tools/board.py`. Such a ticket is built on its own branch while a post waits, and does not land before that zip. Gate 2 above says which come first.

- **Side work:** every `save/1227/*` branch, NW and Tolvermill, the Damhead branches, and the Steam Supporter Pack (`docs/org/ideas.md`).
- **The branch sort**, a ticket for `tools/board.py`.
  - Sort every unmerged branch (`save/1227/*`, `port/*`, `agy/*`, `damhead/*`). Sorting only: a deletion needs walaby's yes.
- **A preset character with a week of their own** and **four cheap looks**, **the state highway with its festival spur**, and **world toys with fishing**: sections 2 to 5 of the same page. Saved, not to be built.

## Queue for the Mac (Claudia), in order

Empty. Background watchers are off; kept only so `tools/queue_lint.py` and `tools/prepush_test.py` validate cleanly.

## Queue for the PC (Claude), in order

Empty. Kept for the same reason.
