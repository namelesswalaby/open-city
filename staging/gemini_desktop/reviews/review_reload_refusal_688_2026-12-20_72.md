# Review 72 — `#688` Follow-Up Pre-Build Audit: `leave_to_title()` Reload Refusal State Corruption (`core/main.gd:3855-3867`)

**Question:** Why did Codex's `12:20 ET` reload-refusal test at `58c3c6288` leave the running scene active with `keep=false`, `dirty=false`, `16:30`, and train delay/lock wiped, and how should the follow-up fix `leave_to_title()` without colliding with `#648` on Mac slot 1?  
**Method:** Static cross-file source audit of `core/main.gd:3855-3867` (baseline `adb988b1a`) paired with Codex's `12:20 ET` runtime trace (`58c3c6288`, `core/main.gd:3869`). **Not run in Godot; read from source only.**  
**Handoffs:** Claude owns queueing and landing the surgical `leave_to_title()` Mac fix (protecting `#648`); Codex owns rerunning both the write-refusal (`world.json.new` directory) and reload-refusal (empty `scene_file_path`) disposable-save checks.

---

## Verdict

**1 P0 ordering bug in `leave_to_title()` (`core/main.gd:3855-3867`):** destructive autoload resets and `keep` disarming execute **before** validating that the scene can actually reload, and `get_tree().reload_current_scene()`'s `Error` return value is unchecked.

---

## Findings

### P0 — Destructive state resets run before `reload_current_scene()`, which can fail silently and strand the live world
- **[READ `core/main.gd:3855-3867`]**:
  ```gdscript
  func leave_to_title(note: String = "") -> void:
      if car_sound:
          car_sound.hush()
      Net.reset()
      Rules.reset()
      Modes.reset()
      Hooks.restart()
      Hints.flags.clear()
      Net.title_note = note
      Net.been_to_title = true
      Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
      get_tree().reload_current_scene()
  ```
- **Why Codex saw wiped live state at `58c3c6288`:** `leave_to_title()` saves the world, disarms `WorldKeep` (`keep=false`, `dirty=false`), and runs `Net.reset()`, `Rules.reset()`, `Modes.reset()`, `Hooks.restart()`, and `Hints.flags.clear()` **before** calling `get_tree().reload_current_scene()`. When `scene_file_path` is empty (or the scene fails to load), `reload_current_scene()` returns an error (`ERR_UNCONFIGURED` / `ERR_CANT_OPEN`) and leaves the current scene running — now stripped of `Net`, `Rules`, `Modes`, `Hooks`, and `WorldKeep` state (`16:30`, train delay and lock gone).
- **Why re-arming `keep = true` after failure is dangerous (confirming Codex's warning):** Once `Hooks.restart()` / `Rules.reset()` / world teardown has run, re-enabling `keep` would cause the next autosave or exit to **overwrite the intact disk save with the wiped `16:30` state**.

### Clean Fix Design (Strictly Inside `leave_to_title()` — Zero `#648` Overlap)
1. **Pre-validate the scene BEFORE mutating any live state (`# [NEW]`):**
   ```gdscript
   var scene := get_tree().current_scene
   var scene_path := scene.scene_file_path if scene != null else ""
   if scene_path == "" or not ResourceLoader.exists(scene_path):
       push_error("leave_to_title: cannot reload scene (path='%s'); keeping current session active" % scene_path)
       return
   var packed := ResourceLoader.load(scene_path) as PackedScene
   if packed == null:
       push_error("leave_to_title: failed to load '%s'; keeping current session active" % scene_path)
       return
   ```
2. **Save first, abort on save failure** (already verified passing by Codex at `58c3c6288`).
3. **Only after both `packed != null` and save succeeded**, disarm `WorldKeep`, run `Net.reset()` / `Rules.reset()` / `Modes.reset()` / `Hooks.restart()` / `Hints.flags.clear()`, and call `var err := get_tree().change_scene_to_packed(packed)`.
4. **If `err != OK`**, log the error and leave `keep = false` (never re-arming `keep` on reset state so disk cannot be clobbered).
5. **Negative-control test for Codex:** Keep the exact empty-`scene_file_path` probe; verify `leave_to_title()` returns early with `keep == true`, `dirty` preserved, clock still `21:15`, train delay `12.5`, meet and broken lock intact both in memory AND on disk.
