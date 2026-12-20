# Review 37: `tools/sweep.json` Old-Map (`base:city`) Default Audit and `hours_doors` Host/Guest Map Mismatch

**Rule 6 Notice:** Gemini did not run Godot or `git`; every runtime claim below is `[READ]` from live code/data or `[MODELED]` from command-line dispatch, with runtime confirmation marked `[UNCHECKED]`.

## The question
**Kind 4 (checks in `tools/sweep.json` marked `"core": true` that pass on `base:city` while `base:region` is broken — following Walaby's 2026-12-20 08:43 question):** Which `"core": true` gate checks and multiplayer sweep checks still run on `TEST_MAP_ID = "base:city"` instead of `MAP_ID = "base:region"`, and which real `base:region` faults do they miss?

## Read
- Commit read from `.git/refs/heads/main`: `619e056dc` (`[READ .git/refs/heads/main:1]`; file contents read at `97e6e644e`).
- `core/main.gd:61-65, 130-172, 3811-3820` (`[READ]`).
- `tools/sweep.json:1-525` (all check entries and all 39 `"core": true` definitions, `[READ]`).
- `tools/hours.gd:2117-2122, 2145-2185, 2235-2253` (`[READ]`).
- `tools/world_keeps.py:34` and `tools/world_keeps.gd:20, 99-103` (`[READ]`).

## Findings (worst first)

| ID | Severity | Finding | Evidence & `base:region` blind spot | Certainty |
| --- | --- | --- | --- | --- |
| **R37-1** | **P0** | **`hours_doors` (`tools/sweep.json:125`) launches the host on `base:region` and the guest on `base:city` (cross-map multiplayer session)** | `tools/sweep.json:125` specifies `"args": ["--host", "--hours=doors", "--map=base:region"]` and `"guest": ["--hours=doors"]` (`[READ tools/sweep.json:125]`, matching the stale header comment in `[READ tools/hours.gd:2119-2120]`). On the guest, `--hours=doors` makes `plays_only()` return `false` (`[READ core/main.gd:3815-3819]`), so `core/main.gd:130` sets `map_id = TEST_MAP_ID` (`"base:city"`), violating `core/main.gd:135` (`"every machine in a game needs the same one"`). The guest streams `base:city` terrain/buildings while receiving replicated `Npc` transforms from `base:region` coordinates. | **shown** |
| **R37-2** | **P0** | **`load` and `load_solo` (`tools/sweep.json:5-6`, both `"core": true`) test `base:city`, leaving zero `"core": true` startup/entity-count load gate on `base:region`** | `load` passes `["--host", "--dump=8"]` and `load_solo` passes `["--host", "--dump=8", "--solo"]` (`[READ tools/sweep.json:5-6]`). Because `--dump=8` is not one of `--host`, `--solo`, `--join=`, or `--name=`, `plays_only()` returns `false` (`[READ core/main.gd:3815-3819]`) and `core/main.gd:130` selects `TEST_MAP_ID` (`"base:city"`, `fixed=311`). Neither `load` nor `load_solo` opens `mods/base/maps/region.json`; a broken `region.json` spawn crowd, missing region-only block scene, or startup error at the Circle (or Walaby's under `#637`) passes both core load checks (`[MODELED]`). Adding a companion `"load_region"` `[NEW]` `"core": true` check (`["--host", "--map=base:region", "--dump=8"]`) closes the startup gate without breaking the legacy `fixed=311` assertion until `#637` settles the region spawn. | **shown** |
| **R37-3** | **P1** | **30 of 39 `"core": true` checks do not run on `base:region` (29 initialize on `base:city`, 1 on synthetic `tools/lines.gd`), hiding region-specific regressions (`#689`, district buses, baked ways)** | Exact count across `tools/sweep.json:5-524` (`[READ]`): **9** `"core": true` checks run on `base:region` (`guestsees:177`, `trainthrough:329`, `worldkeeps:369`, `deathhang:392`, `land:411`, `station:442`, `quarry_ride:452`, `models:466`, `longdrive:474`); **1** runs on synthetic `tools/lines.gd` (`trains:334`, `[READ core/main.gd:156]`); and **29** initialize `core/main.gd:130` on `base:city` (`load:5`, `load_solo:6`, `solo:7`, `parkedtheft:21`, `takecar:22`, `roll:76`, `fight:78`, `onfoot:79`, `harm:82`, `limp:83`, `police:85`, `crash:134`, `wounds:206`, `vehicles:214`, `comeback:253`, `blood:256`, `mod:265`, `broken_mods:266`, `aboard:327`, `stillguest:330`, `boarding:348`, `hands:351`, `firstminutes:352`, `world:367`, `savecompat:370`, `homedoor:380`, `keepsquares:434`, `keptback:435`, `bankwalk:511`). Notably: (a) `keptback` (`:435`, `"core": true`) runs on `base:city` while `keptback_stale` (`:436`, `--map=base:region`) is non-core; (b) `solo` (`:7`, `"core": true`) starts on `base:city` while `orbit` (`:8`, `--map=base:region`) is non-core; and (c) `comeback` (`:253`), `world` (`:367`), and `homedoor` (`:380`) run on `base:city`, which has no moving `wend_houseboat` (`#689`) and no multi-city hospital/police-station wake routing. | **shown** |

## Core-gate migration classification (safe now vs. coordinate-coupled)

| Group | Core checks | Action |
| --- | --- | --- |
| **Immediate P0 fix (cross-map bug)** | `hours_doors` (`tools/sweep.json:125`, non-core multiplayer) | Add `"--map=base:region"` to `"guest": ["--hours=doors", "--map=base:region"]` and update `tools/hours.gd:2120` comment. |
| **Add `base:region` core gates without breaking `fixed=311` / coordinate fixtures** | `load_region` `[NEW]`, `solo` (`:7`), `keptback_stale` (`:436`), `wake_places` (`:197`) | Add `load_region` `[NEW]` (`"core": true`, `--map=base:region --dump=8`), pass `"--map=base:region"` to `solo` (`:7`, matching `orbit` at `:8`), and promote `keptback_stale` (`:436`, already `--map=base:region`) and `wake_places` (`:197`, with `--map=base:region` verified) to `"core": true`. |
| **Keep isolated physics/combat arenas fast, migrate world/transit checks deliberately** | Arena checks (`roll`, `fight`, `onfoot`, `harm`, `limp`, `wounds`, `vehicles`, `crash`, `hands`) vs. map-coupled checks (`boarding`, `aboard`, `stillguest`, `police`, `comeback`, `world`, `homedoor`, `bankwalk`) | Arena checks build elevated collision boxes or flat strips independent of city layout and should explicitly declare `--map=base:city` (or a tiny `--arena` map) so `TEST_MAP_ID` is no longer an invisible fallback; map-coupled checks should migrate to `--map=base:region` one check at a time as hardcoded `base:city` coordinates are replaced. |

## Proposal (smallest immediate diff in `tools/sweep.json`)

```json
// tools/sweep.json:7 — test Single Player title flow on the real region map (as orbit at line 8 already does)
{"name": "solo", "core": true, "args": ["--title=solo", "--map=base:region"], "pass": "^TITLE: PASS", "exit0": true, "secs": 120},

// tools/sweep.json:125 — fix host/guest map mismatch in hours_doors
{"name": "hours_doors", "args": ["--host", "--hours=doors", "--map=base:region"], "guest": ["--hours=doors", "--map=base:region"], "pass": "^HOURS: PASS", "fail": "ERROR|Parse Error", "exit0": true, "secs": 300, "weight": 2, "break": ["--hours-door-random"]},
```

## What I did not check
- Did not inspect whether any individual tool among the 29 `base:city`-initialized core checks (`keepsquares`, `bankwalk`) swaps `main.map` internally inside its `tools/*.gd` `run()` method after `core/main.gd:172` prints `MAP base:city` (`[UNCHECKED]`).
- Did not run `godot --headless` on `hours_doors` or `solo --map=base:region` (`[UNCHECKED]`, Rule 6).
