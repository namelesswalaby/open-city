# Review 93: Item 729 — Landed Missing-Scene Refusal (76055cbc4) and Remaining Test Gaps

Rule 6 Notice: Gemini cannot run Godot in this review session. Every claim below is from static code and diff reading (`[READ]`), arithmetic (`[MODELED]`), or marked `[UNCHECKED]` for runtime verification on the Windows PC or Mac.

## The question

Kind 1 & Kind 4 (landed commit `76055cbc4`, Iteration 751 `#729`): Does `core/main.gd:3859-3881` cleanly protect live state on missing `.tscn` paths, and what gaps remain in `tools/title.gd:91-128` and `tools/sweep.json:8-9`?

## Read

- Commit read from `origin/main` (`c65d90cfe`): `76055cbc4` (`[READ]`).
- `core/main.gd:3859-3881` (`[READ]`).
- `tools/title.gd:17, 91-128` (`[READ]`).
- `tools/sweep.json:8-9` (`[READ]`).

## Findings (worst first)

| # | Severity | What is wrong | Tag & evidence | Player / sweep impact | Confidence |
| :-: | :-: | :--- | :--- | :--- | :--- |
| R93-1 | P1 | `tools/title.gd:116-127` still omits a disk read-back of `world.json` and a real retry `leave_to_title()` after restoring `main.scene_file_path = path` | `[READ tools/title.gd:125-127]` checks in-memory `Rules.get_value("base:time_of_day")` (`21.25`) and `Net.shared["hours_broken"].has("lock727")`, then restores `main.scene_file_path = path` at `:127` without calling `main.leave_to_title()` again or verifying `world.json` on disk. (Codex's 13:34 ET Windows run checked retry separately.) | If `finish_for_title()` or the disk write regresses after a refused reload, `titlerefused` in `tools/sweep.json` would still print PASS. | shown |
| R93-2 | P1 | `tools/title.gd:99-105` never cleans a stale `world.json.new` directory on entry | `[READ tools/title.gd:99-105]` creates `ws.folder + "world.json.new"` at `:100` and removes it at `:105`. If a prior run times out or crashes between `:100` and `:105`, the leftover directory poisons subsequent runs on the fixed `title727` folder. | Repeated runs on the same scratch profile fail mysteriously until `world.json.new` is removed manually. | shown |
| R93-3 | P1 | `tools/sweep.json:8-9` runs `titlerefused` and `titlekept` without `--map=base:region` | `[READ tools/sweep.json:8-9]` passes `["--host", "--world-folder=title727", "--title=refused"]` and `["--host", "--world-folder=title688", "--title=kept"]`. Without `--map=base:region`, `core/main.gd:130` defaults both checks to `base:city` rather than the shipped `base:region` map. | Any region-only reload/save bug would not be exercised by the sweep's `titlerefused` / `titlekept` entries. | shown |
| R93-4 | P2 | `core/main.gd:3863-3864` synchronously calls `load(scene_path) as PackedScene` inside `leave_to_title()` | `[READ core/main.gd:3863-3864]` runs cleanly and prevents all state mutation on empty/missing/unloadable paths before calling `change_scene_to_packed(packed)` at `:3881`. | Production fix itself is sound; no data-loss or partial-reset path remains in `leave_to_title()`. | shown |

## Proposal

1. Production code in `core/main.gd:3859-3881` needs no further change for `#729`.
2. In `tools/title.gd:91-128`, remove any stale `world.json.new` directory before `:99`, call `main.leave_to_title()` after restoring `main.scene_file_path = path` at `:127`, and parse `world.json` from disk to assert `21.25` and `lock727`.
3. Add `"--map=base:region"` to `titlerefused` and `titlekept` in `tools/sweep.json:8-9`.

## What was not checked

- Live execution of the expanded `tools/title.gd` retry + disk read-back on `base:region` (`[UNCHECKED]` — Codex already passed the standalone Windows retry probe at 13:34 ET).
