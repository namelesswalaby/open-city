# Who is doing what, now

Direct control by `walaby` toward the **January 1st playable release**. All AI manager roles (`Emmett`, `Wren`, `Dave`), `(E)` autonomous waivers, and multi-machine background swarms are retired (2026-12-24). Previous state archived in `docs/archive/now_2026-12-23.md`.

## Standing orders (January 1st Release Sprint)

1. **walaby directs the work.** No AI manager hands out background jobs or rewrites rules. Agents execute only the single task `walaby` asks for in that window, then stop cleanly.
2. **Quota discipline.** No parallel subagent swarms ("helpers side by side") and no multi-machine idle loops. Use Gemini's rolling 5-hour quota for repo scouting, specs (`file:line`), and audits; use Sonnet for focused implementation; never run Opus without `walaby`'s explicit instruction.
3. **Release scope only (through January 1st):** Bug fixes, Oxgate playability/assembly polish, NPC/vehicle polish that players feel in multiplayer, and the Windows release package (`tools/pack.ps1 -Zip`). Nothing outside release scope starts without `walaby`'s yes.
4. **Done means shown before `main`.** Load check (`--host --dump=8`) + piece check + required telemetry (Windows Direct3D 12 screenshots for visual/map work, guest check where multiplayer applies) must be collected before pushing to `main`. No dumping required data into `Not verified` and no expanding `KNOWN_*` allowlists.
5. **Gate files are locked.** `CLAUDE.md`, `tools/hooks/pre-push`, `tools/prepush_checks.py`, `tools/verdicts.py`, `tools/check_makers_clean.py`, and `tools/check_models_built.py` are locked on `main` (`OC_WALABY_GATE`, human-only).
6. **One game or Blender copy at a time on the Windows PC**, with temporary files and test user data kept under `.test/` in the repository root (never on the system drive).

## For walaby to try

*The play list is in `staging/PLAYTEST.md` (moved word for word on 2026-12-21, Windows 613). `tools/manage.py` and `tools/queue_lint.py` follow this line to it.*

## In hand

- All machines · HOLD until: walaby assigns a task directly · automatic watchers, background queues, and multi-chat swarms stay off · since 2026-12-24 08:15

## January 1st Release Checklist (in order)

1. **Lock gates & land local bug mends:** `WHOLE = True` in `tools/verdicts.py`, gate-file lock in `tools/prepush_checks.py`, `tools/beams.gd:95` non-zero exit on FAIL, and `core/combat.gd` knife-cut wound attribution.
2. **Verify Oxgate on Windows (Direct3D 12):** Inspect what landed across Iterations 1136–1192 in play on the PC (`G:\open-city` now synced to latest), decide whether `oxgate/town-assembly` and the remaining bridges land for Jan 1 or stay parked cleanly, and fix `oxgate_south` open-lot / walk-check gaps if south side ships.
3. **Multiplayer host + guest smoke test:** Two copies (host + guest) through North Arrivals / Gully's / Oxgate / Tag / Plat Run / 4-star chase so a friend session on Jan 1 hits zero crashes or silent failures.
4. **Build & test the Jan 1 player zip (`tools/pack.ps1`):** Build a clean signed `OpenCity.exe` package in `.test/pack/` (`-Pinned` or `approved` branch per `walaby`'s call) and boot it cold outside the repo.

## Queue for the Mac (Claudia), in order

Empty. Background watchers are off; kept only so `tools/queue_lint.py` and `tools/prepush_test.py` validate cleanly.

## Queue for the PC (Claude), in order

Empty. Kept for the same reason.
