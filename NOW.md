# Who is doing what, now

Toward the **January 1st playable release**. Main is at `13c18b0f6`, version `0.1.1057` (Windows 811). The posts and the ship's rules are in `docs/org/who.md`. This page is the only handoff board between them.

## Standing orders (January 1st Release Sprint)

1. **Orders go from walaby to Mr. Scott to the post** (`docs/org/who.md`). A post does its one entry under "In hand", reports, and stops. walaby can order any post directly, and that comes first.
2. **Quota discipline.** No parallel subagent swarms ("helpers side by side") and no multi-machine idle loops. Use Gemini's rolling 5-hour quota for repo scouting, specs (`file:line`), and audits; use Sonnet for focused implementation; never run Opus without `walaby`'s explicit instruction.
3. **Release scope only (through January 1st):** Bug fixes, Oxgate playability/assembly polish, NPC/vehicle polish that players feel in multiplayer, and the Windows release package (`tools/pack.ps1 -Zip`). Nothing outside release scope starts without `walaby`'s yes.
4. **Done means shown before `main`.** Load check (`--host --dump=8`) + piece check + required telemetry (Windows Direct3D 12 screenshots for visual/map work, guest check where multiplayer applies) must be collected before pushing to `main`. No dumping required data into `Not verified` and no expanding `KNOWN_*` allowlists.
5. **Gate files are locked.** `CLAUDE.md`, `tools/hooks/pre-push`, `tools/prepush_checks.py`, `tools/verdicts.py`, `tools/check_makers_clean.py`, and `tools/check_models_built.py` are locked on `main` (`OC_WALABY_GATE`, human-only).
6. **One game or Blender copy at a time on the Windows PC**, with temporary files and test user data kept under `.test/` in the repository root (never on the system drive).

## For walaby to try

*The play list is in `staging/PLAYTEST.md` (moved word for word on 2026-12-21, Windows 613). `tools/manage.py` and `tools/queue_lint.py` follow this line to it.*

## In hand

- All machines · the automatic watchers and queues stay paused until: walaby opens them · since 2026-12-24 08:15
- Codex · paused until: about January 2, when its weekly quota resets (walaby, 2026-12-27), and Mr. Scott writes it an entry here · then one bounded task at a time, one instance, no loops (`docs/org/who.md`)

**Mr. Scott (Sherry): the multiplayer fixes**
- Target: branch `land/mp-1227` (`bee938b51`): `core/vehicle.gd:3648` (a guest's controls), `core/prop.gd:466` (a carried thing let go).
- Check: `tools/check.sh load knock twocopy worldkeeps takecar`, and the core set on main.
- Done: `knock` and `twocopy` are explained against main and mended, every check passes, and it lands on main.

**Mr. Sulu (Paul): one folder on the fast drive, then builds 812 to 815.** Never while walaby is playing.
- Target: branch `pc/save-windows-812-815` (`e2d31c374`), one build at a time. Then the two Oxgate buildings too dark at night, the car dealer and Gully's. Then `land/native-3d` (`core/options.gd:525`).
- Check: the load check, each build's own checks, `tools/check.sh oxgate_sightlines`, and Direct3D 12 pictures.
- Done: each one is on main with its checks passing, or is on its branch with the reason written down.

**Lt. Uhura (Mark): people under a bridge on a guest's screen**
- Target: `tools/bridge_walk.gd:257` shows the fault. It comes and goes: it failed on December 24 and 25 and passed on the 26th.
- Check: `tools/check.sh bridgewalk`, five runs in a row, every result kept.
- Done: the cause is named, five of five pass, and a run with the mend taken out fails. The branch waits for Mark's GitHub sign-in.
- Next: on `land/mp-1227`, the rows for `tools/rejoin.gd` and `tools/oxgate_guest_walk.gd` in `docs/testing_catalog.md`, each with its made faults. Done: every deciding line is reported; nothing is rerun until green.

## January 1st Release Checklist (in order)

1. **Land what is in hand** above.
2. **Ground under two drives:** `mods/base/blocks/oxgate_st_33_80.tscn:17`, Drive451 and Drive452, written by `tools/make_oxgate_streets.py`. Check: `godot --headless --path . tools/oxgate_streets.tscn -- --solo --map=base:region --squares=33_80` ends `OXGATE_STREETS_WALK: PASS`.
3. **`tools/build.ps1`:** line 197 expects 3 mods where there are now 7 and the one dropped in; line 176 gives the mixed step's guest too little time; and two guest checks were shaky on the build, the carried thing and the car radio (the multiplayer branch changes both). Check: `powershell -File tools/build.ps1` ends `RESULT: PASS`.
4. **Five Oxgate checks missing from `tools/sweep.json`:** `oxgate_north_blocks`, `oxgate_north_walk`, `oxgate_bend`, `oxgate_flats_ends` and `oxgate_flats_walk`. (Build 815 adds the flats drawing and chase checks.) Done: each is listed, passes, and fails with its made fault.
5. **Two-machine multiplayer smoke test:** a host and a guest on two machines through North Arrivals, Gully's, Oxgate, Tag, the Plat Run and a four-star chase. Done: no crash and no silent failure on either screen.
6. **The final player zip and playtest:** `powershell -File tools/pack.ps1 -Zip`, started cold outside the repository, and an older copy shown updating to it. Done: walaby has played it and said yes. Only then is the `approved` branch moved to it.

## Queue for the Mac (Claudia), in order

Empty. Background watchers are off; kept only so `tools/queue_lint.py` and `tools/prepush_test.py` validate cleanly.

## Queue for the PC (Claude), in order

Empty. Kept for the same reason.
