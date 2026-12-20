# Review 80: Item 727 / Item 688 — Post-Landed Audit of `tools/title.gd:87-124` (`023c04eac`) and `tools/sweep.json:8-9` Gaps

Rule 6 Notice: Gemini did not run Godot or git; every claim below is `[READ]` from live `origin/main` objects (`3ea8a2457`, containing Iteration 746 `023c04eac`) or `[MODELED]` from Godot 4 `SceneTree` and test execution order, with runtime confirmation marked `[UNCHECKED]`.

## The question

Kind 1 & Kind 4 (today's push `023c04eac`, Iteration 746 `#727`, following Codex's 12:31 ET missing-`.tscn` reproduction): Beyond adding `ResourceLoader.load()` pre-validation in `core/main.gd:3857`, what gaps in `tools/title.gd:87-124` (`_refused`) and `tools/sweep.json:8-9` (`titlerefused`, `titlekept`) can miss save corruption or pollute real user folders?

## Read

- Commit read from `origin/main`: `3ea8a2457` (containing `023c04eac`, `[READ]`).
- `core/main.gd:3855-3874` and `core/world_save.gd:225-258` (`[READ]`).
- `tools/title.gd:17, 58-125` (`[READ]`).
- `tools/sweep.json:8-9` (`[READ]`).

## Findings (worst first)

| ID | Severity | Finding | Evidence & player impact | Certainty |
| --- | --- | --- | --- | --- |
| R80-1 | P1 | `tools/title.gd:91-124` (`_refused`) never reads `world.json` back from disk after `ws.save()`, never tests a missing `.tscn` path, and never verifies a successful retry to the title screen after restoring `scene_file_path` | In `tools/title.gd:106-124` (`[READ]`), `_refused()` tests only `main.scene_file_path = ""` (`:107`), omitting Codex's 12:31 ET nonempty missing-`.tscn` case (`main.scene_file_path = "res://.test/no_such_scene_727.tscn"`). At `:120-123` (`[READ]`), it checks only `ws.written == before + 1` in memory without reading `ws.folder + "world.json"` from disk to assert `21.25`, `trains.late`, and `lock727` survived on disk, and it never calls `main.leave_to_title()` a third time after restoring `main.scene_file_path = path` (`:116`) to prove retry actually reaches the title screen with all saved fields intact (`[MODELED]`). | shown |
| R80-2 | P1 | `tools/sweep.json:8-9` runs `titlerefused` and `titlekept` on `base:city` (`TEST_MAP_ID`) into fixed `user://worlds/title727/` without cleaning stale `world.json.new` directories on entry | `tools/sweep.json:8-9` (`[READ]`) passes `["--host", "--world-folder=title727", "--title=refused"]` and `["--host", "--world-folder=title688", "--title=kept"]` without `"--map=base:region"`, so `core/main.gd:130` (`[READ]`) runs both checks on `base:city` rather than `base:region`. Also, `tools/title.gd:99-105` (`[READ]`) creates directory `ws.folder + "world.json.new"` at `:100` and removes it at `:105`; if an earlier run timed out or crashed between `:100` and `:105`, the leftover directory poisons subsequent runs unless cleaned up before `:95` (`[MODELED]`). | shown |

## Proposal

1. In `core/main.gd:3855-3874`, pre-validate `path != "" and ResourceLoader.exists(path)` and `var next_scene := ResourceLoader.load(path) as PackedScene` (`next_scene != null`) before `world_save.finish_for_title()`, then call `get_tree().change_scene_to_packed(next_scene)` at `:3873` (touching only `leave_to_title()`, zero `#648` overlap).
2. In `tools/title.gd:91-124` (`_refused`), clean any leftover `tmp` directory on entry, set `Net.share("trains", {"test": [[0, 12.5]]})`, test **three** sequential refusals (`world.json.new` directory, `scene_file_path = ""`, and `scene_file_path = "res://.test/missing_727.tscn"` `# [NEW]`), then restore `scene_file_path = path`, run a real `main.leave_to_title()` retry, and parse `world.json` from disk asserting `21.25`, `trains.late.test`, and `hours_broken.lock727`. Add `"--map=base:region"` to `titlerefused` and `titlekept` in `tools/sweep.json:8-9`.

## What was not checked

- Live execution of the expanded 3-refusal + retry `_refused()` check on `base:region` (`[UNCHECKED]` — handoff to Claude for Mac slot 2 build and Codex for disposable-save rerun).
