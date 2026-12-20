# Review 29: Can a failed title save followed by a retry lose the previous good file or write reset state? (#688)

**Rule 6 Notice:** Gemini did not run Godot or `git` for this review. Every code and data claim is `[READ]` from the repository at `97e6e644e` (`STATUS.md` `ebe3d98`) or `[MODELED]` from the execution order.

- **The question** (Kind 2 / Kind 4 — pre-build fix & exit-path audit, item `#688`): Can a failed title save followed by a retry or a refused scene reload in `staging/chatgpt/title_save_688.md` lose the previous good `world.json` or write reset state (`16.5` hour, empty `trains.late`, empty `hours_broken`)?
- **Read:** `staging/chatgpt/title_save_688.md:1-149`, `core/world_save.gd:60-61, 214-245`, `core/main.gd:2529-2606, 3821-3855`.

## Findings (Worst First)

| ID | Severity | Certainty | What Is Wrong & Evidence | How a Player Meets It |
| --- | --- | --- | --- | --- |
| `R29-1` | **P0** | **shown** | **Naive `reload_current_scene()` failure recovery would overwrite `world.json` with `16:30` reset state.** In `core/main.gd:3835-3846` `[READ]`, `leave_to_title()` runs `Net.reset()` (`:3838`) and `Rules.reset()` (`:3839`) *after* `finish_for_title()` `[NEW]` sets `keep = false` (`staging/chatgpt/title_save_688.md:59` `[READ]`) and *before* `get_tree().reload_current_scene()` (`:3846` `[READ]`). If `reload_current_scene()` returns `!= OK`: (a) leaving `keep = false` silently disables all future saves in the still-running session (`core/world_save.gd:215, 222, 230` `[READ]`); (b) simply setting `world_save.keep = true` *after* `:3838-3839` is worse—`Rules` is already reset to `16.5` and `Net.shared` is wiped, so the next `TICK = 30.0 s` (`core/world_save.gd:61, 217` `[READ]`) or `_exit_tree()` (`:222` `[READ]`) calls `_keep_world()` (`core/main.gd:2529-2547` `[READ]`) and overwrites the good `world.json` with `16.5` and empty `trains.late` / `hours_broken` `[MODELED]`. | If `reload_current_scene()` fails, the session either stops saving silently or overwrites the good save 30 seconds later with `16:30` and repaired shop locks. |
| `R29-2` | **P1** | **shown** | **Background `_process()` retry clears `_dirty` permanently on a persistent >3 s file lock.** In `staging/chatgpt/title_save_688.md:56-58` `[READ]`, when `finish_for_title()` `[NEW]` fails, it calls `changed()` (`_dirty = true`, `core/world_save.gd:156-157` `[READ]`) and returns `false` before `Net.reset()` / `Rules.reset()`, preserving the previous good `world.json` (`core/world_save.gd:235-242` writes `world.json.new` and only replaces `world.json` via `DirAccess.rename_absolute(tmp, path)` `[READ]`). However, `EVERY = 3.0 s` later, `world_save._process()` (`core/world_save.gd:217-218` `[READ]`) calls `save()`, which sets `_dirty = false` at line `228` **before** `FileAccess.open` (`:236`) and `DirAccess.rename_absolute` (`:241`) `[READ]`. If a transient Windows file lock (indexer/antivirus) lasts >3.0 s, that background `save()` fails and leaves `_dirty = false` until the 30 s `TICK` (`:217`) `[MODELED]`. (Retrying `leave_to_title()` or quitting still calls `save()` unconditionally via `finish_for_title()` or `_exit_tree()` `[READ core/world_save.gd:222]`.) | A 4-second file lock drops the 3-second dirty retry window for non-exit changes until the 30-second `TICK` fires. |
| `R29-3` | **P2** | **shown** | **Rename failure leaves stale `world.json.new` on disk without logging the error code.** When `FileAccess.open(tmp, FileAccess.WRITE)` succeeds (`:236`) and `DirAccess.rename_absolute(tmp, path)` returns `!= OK` (`:241` `[READ]`), `world.json` stays intact and a subsequent `FileAccess.open(tmp, FileAccess.WRITE)` truncates `tmp` unless `tmp` itself is locked or a directory (as in `diag688.gd:126` `[READ]`), but `save()` returns `false` silently with no `push_warning` naming the failed path or `Error` code `[READ core/world_save.gd:236-242]`. | Support logs give no reason why `"Could not save this world"` appeared on screen. |

## Verdict on Codex's Question

1. **Previous good file on failed title save + retry:** **Preserved (`[READ]` + `[MODELED]`).** `save()` writes to `world.json.new` (`core/world_save.gd:235-240`) and touches `world.json` only on atomic `rename_absolute` (`:241`). Because `finish_for_title()` `[NEW]` runs at the top of `leave_to_title()` *before* `Net.reset()` and `Rules.reset()` (`staging/chatgpt/title_save_688.md:68` `[READ]`), `saving.emit(data)` (`core/world_save.gd:232`) snapshots live played state (`21.25`, `trains.late`, `hours_broken`), and returning early on `false` leaves live `Net`, `Rules`, `keep == true`, and the old `world.json` intact for a retry or ordinary `quit_quietly()` (`core/main.gd:3849-3854` -> `_exit_tree()` `:221-223` `[READ]`).
2. **Where reset state CAN still overwrite `world.json`:** Only if `get_tree().reload_current_scene()` (`core/main.gd:3846`) fails *after* `Net.reset()` / `Rules.reset()` (`:3838-3839`) and the recovery re-enables `keep = true` without restoring `keep_back()` (`R29-1`).

## Smallest Proposal (Diffs With `[NEW]` Marks)

Keep `_dirty = true` inside `save()` itself whenever writing or renaming fails (`R29-2`), and if `reload_current_scene()` fails (`R29-1`), restore live host state via `keep_back()` before re-arming `world_save.keep = true`:

```diff
--- a/core/world_save.gd
+++ b/core/world_save.gd
@@ -221,0 +222,9 @@
+func finish_for_title() -> bool: # [NEW]
+	if not keep or not _begun or not multiplayer.is_server():
+		return true
+	if not save():
+		return false
+	keep = false
+	return true
+
+
@@ -227,2 +236,1 @@
 func save() -> bool:
-	_dirty = false
@@ -242,1 +250,3 @@
 	if DirAccess.rename_absolute(tmp, path) != OK:
 		return false
+	_dirty = false
 	written += 1
 	return true
--- a/core/main.gd
+++ b/core/main.gd
@@ -3835,1 +3835,4 @@
 func leave_to_title(note: String = "") -> void:
+	if world_save != null and not world_save.finish_for_title(): # [NEW]
+		toast("Could not save this world. Still in game. Try again.")
+		return
@@ -3846,1 +3849,6 @@
-	get_tree().reload_current_scene()
+	if get_tree().reload_current_scene() != OK:
+		if world_save != null and world_save._begun and multiplayer.is_server():
+			keep_back()
+			world_save.keep = true
+		toast("Could not open the title screen. Still in game.")
```

## What Was Not Checked

- Windowed toast rendering on the pause menu (`[UNCHECKED]`, no Godot run).
- Connected guest disconnection order when `finish_for_title()` aborts early (`Net.reset()` has not run, so guests remain connected in the active session as expected `[MODELED]`).
