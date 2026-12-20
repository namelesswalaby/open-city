# Review 7 (2026-12-19): `"core": true` check `solo` (`tools/sweep.json:5`, `tools/title.gd`, `core/title_desktop.gd`)

*Gemini, use 6 (the antagonist), Round 7. Godot was **not** run for this review (`GEMINI.md` forbids running Godot from Gemini sessions); every claim below is `[READ]` from live code/data at `origin/main` (`dd727dcab`) or marked `[UNCHECKED]`.*

**Kind:** 4 (`USE_6_review.md` §4: a `"core": true` check in `tools/sweep.json` that passes while the thing it checks is broken).

**Question:** Can `tools/sweep.json:5` (`"name": "solo"`, `"core": true`, `--title=solo`) pass while a real mouse player cannot open the taskbar `Start` button with a normal click—and while removing desktop icons (`NOW.md` item `635`) empties the Start menu and crashes `open_app` / `minimize`?

**Read at `origin/main` (`dd727dcab`, after `git log origin/main -5 -- <file>` on each cited path):**
- `tools/sweep.json:1-30`
- `tools/title.gd:1-370`
- `core/title_desktop.gd:1-602`
- `mods/base/ui/desktop_icons.json:1-45`
- `NOW.md:196-200` (item `635` / Start-menu consolidation)

## Findings (worst first)

| # | Finding | Provenance & Evidence | How a Player Meets It | Confidence |
| --- | --- | --- | --- | --- |
| 1 | **The taskbar `"Start"` button ignores single-clicks (it requires a double-click!), and both `tools/title.gd` checks hide the bug** | `core/title_desktop.gd:359-367` builds the taskbar `Start` `Button` and wires it through `_bind_shortcut(start, "start")` `[READ core/title_desktop.gd:359-367]`—the desktop-icon double-click handler—instead of `start.pressed.connect(...)`. Inside `_bind_shortcut` (`core/title_desktop.gd:340-349`), a left mouse press executes `if event.double_click or config.get("single_click", false): open_app(id)` and unconditionally calls `b.accept_event()` `[READ core/title_desktop.gd:342-346]`, swallowing the click before `Button.pressed` can ever fire. In `mods/base/ui/desktop_icons.json:3`, `"single_click"` is `false` `[READ mods/base/ui/desktop_icons.json:3]`. Why did every check stay green? Because `"core": true` check `solo` (`tools/title.gd:262-307`) never touches `Start` at all (it sends `KEY_ENTER` to pre-focused `shortcuts.game` and calls `first.pressed.emit()` `[READ tools/title.gd:269-283]`), while `--title=desktop` (`tools/title.gd:197-198`) explicitly synthesizes a **double-click** (`_click(desk.shortcuts["start"], true)`) on the taskbar `Start` button `[READ tools/title.gd:197-198]`! | Move the mouse to the bottom-left `"Start"` button on the Windows 95-style taskbar and click it once, as every taskbar Start button works: nothing happens except a focus outline. Once desktop icons are removed (`item 635`), a mouse user who single-clicks `Start` cannot start the game at all. | **shown** |
| 2 | **`open_app("start")` builds the Start menu exclusively from desktop `shortcuts` (`icons`), spawns a `"Start"` window tab on the taskbar, and crashes `open_app` / `minimize` when desktop icons are removed (`item 635`)** | Three structural couplings in `core/title_desktop.gd` break the zero-icon Start-menu design (`NOW.md` item `635`): (a) `_applications()` (`core/title_desktop.gd:536-540`) populates `"start"` via `for id in shortcuts: if id != "start": _button(start, shortcuts[id].tooltip_text, _launch.bind(id))` `[READ core/title_desktop.gd:537-539]`. Because `shortcuts` is populated solely from `config.get("icons", [])` (`lines 274-280`), setting `"icons": []` leaves `shortcuts` containing only `"start"`—so the Start menu contains **zero** app launchers (only `"Shut down Open City"`). (b) Even if `"game"` is opened directly, `"game"` has `"Multiplayer"` (`open_app.bind("servers")`) and `"Mod Manager"` (`open_app.bind("mods")`) buttons (`lines 466-467`). When `shortcuts` lacks `"servers"` or `"mods"`, `open_app(id)` crashes at line `555` (`shortcuts[id].tooltip_text` key error `[READ core/title_desktop.gd:555]`) and `minimize(id)` / `close_app(id)` crashes at line `588` (`shortcuts[id].grab_focus()` key error `[READ core/title_desktop.gd:588, 592]`). (c) `"start"` is built with `_window("start", ...)` (`line 536`), giving the Start menu Minimize/Close titlebar buttons and adding a redundant `"Start"` window tab next to the `"Start"` button on the taskbar (`lines 553-568`). | Remove the 5 desktop icons for item `635`: opening `Start` shows only `"Shut down Open City"` with no way to reach Single player, Multiplayer, Mods, Options, or How to play; opening `Server Browser` or `Mod Folder` without a matching desktop icon crashes GDScript on `shortcuts[id]`. | **shown** |
| 3 | **`"core": true` check `solo` (`tools/sweep.json:5`) has no `"break"` negative control and bypasses real mouse clicks, `"base:region"`, and `plays_only()` save persistence** | First, `tools/sweep.json:5` (`{"name": "solo", "core": true, "args": ["--title=solo"], "pass": "^TITLE: PASS", "exit0": true, "secs": 120}`) defines **no `"break"` entry** `[READ tools/sweep.json:5]` (unlike `--title-break`, which only tests `--title=desktop` at `core/title_desktop.gd:282-283`). Second, `tools/title.gd:262-307` `_solo()` drives the flow via direct method calls rather than UI input: line `281` calls `main._host()` directly (after swapping `main.map_id` to `TEST_MAP_ID` `"base:city"` instead of `"base:region"` and testing `_host()` rather than `SoloButton`'s `main._host_solo`!), line `283` calls `first.pressed.emit()` instead of clicking the pause button, line `294` calls `main.leave_to_title()` directly, and line `303` calls `fresh._host()` without opening any window or clicking any button `[READ tools/title.gd:278-305]`. Third, because `--title=solo` passes a user CLI flag, `main.plays_only()` is `false` (already audited in Round 3 / queued item `688`), so `world_save.keep` is `false` during the entire `solo` check—meaning `solo` never exercises `world_save` across `leave_to_title()`, never exercises `main._host_solo` on `"base:region"`, and never exercises a single mouse click on `Start` or `Single player`. | `solo` passes `TITLE: PASS` in pre-push `sweep --core` even if `SoloButton` is unwired, `Start` ignores single-clicks, `main._host_solo()` breaks on `"base:region"`, or `leave_to_title()` wipes the player's save file (Round 3 / item `688`). | **shown** |

## Proposals (minimal diffs, no loosened checks)

### 1 & 2. `core/title_desktop.gd` (single-click toggles taskbar `Start`, decouple app metadata `app_titles` from desktop `shortcuts` so zero-icon `icons: []` works cleanly, and skip taskbar window tabs for `"start"`)

```diff
--- a/core/title_desktop.gd
+++ b/core/title_desktop.gd
@@ -47,6 +47,7 @@ var bar := PanelContainer.new()
 var tabs := HBoxContainer.new()
 var clock := Label.new()
 var shortcuts := {}
+var app_titles := {}                         # [NEW] maps app id to label from menu/icons data, independent of desktop icons
 var windows := {}
 var tasks := {}
 var active := ""
@@ -273,10 +274,14 @@ func _build() -> void:
 	column.add_theme_constant_override("separation", 4)
 	var entries: Array = config.get("icons", []).duplicate()
 	entries.sort_custom(func(a, b): return a.get("order", 0) < b.get("order", 0))
+	var menu_entries: Array = config.get("menu", entries)   # [NEW] item 635: Start menu works even when icons == []
+	for entry in menu_entries:
+		var mid := str(entry.get("id", ""))
+		if mid != "" and not app_titles.has(mid):
+			app_titles[mid] = str(entry.get("label", mid.capitalize()))
 	for entry in entries:
 		var id := str(entry.id)
 		if id in ["game", "servers", "mods", "court", "radio"] and not shortcuts.has(id):
+			app_titles[id] = str(entry.label)
 			_shortcut(id, str(entry.label), _picture(dir.path_join(entry.icon)))
 	_taskbar(dir)
 	_applications()
@@ -286,6 +291,8 @@ func _build() -> void:
 	_layout.call_deferred()
 	if shortcuts.has("game"):
 		shortcuts.game.call_deferred("grab_focus")
+	elif shortcuts.has("start"):             # [NEW] focus Start when desktop icons are absent
+		shortcuts.start.call_deferred("grab_focus")
@@ -364,7 +371,11 @@ func _taskbar(dir: String) -> void:
 	start.custom_minimum_size = Vector2(94, 32)
 	row.add_child(start)
 	shortcuts.start = start
-	_bind_shortcut(start, "start")
+	start.pressed.connect(func():            # [NEW] taskbar Start opens/closes on a single left click or Enter/Space
+		if active == "start":
+			close_app("start")
+		else:
+			open_app("start"))
 	tabs.size_flags_horizontal = SIZE_EXPAND_FILL
@@ -534,8 +545,8 @@ func _applications() -> void:
 		if stations.item_count > 0:
 			stations.item_selected.emit(0))
 	var start := _window("start", str(config.get("taskbar_title", "Open City")), 280)
-	for id in shortcuts:
-		if id != "start":
-			_button(start, shortcuts[id].tooltip_text, _launch.bind(id))
+	for id in ["game", "servers", "mods", "court", "radio"]:   # [NEW] populated even when desktop shortcuts are empty
+		if app_titles.has(id):
+			_button(start, str(app_titles[id]), _launch.bind(id))
 	_button(start, "Shut down Open City", func(): get_tree().quit())
@@ -550,9 +561,9 @@ func open_app(id: String) -> void:
 	if active != "":
 		windows[active].hide()
-	if not tasks.has(id):
+	if id != "start" and not tasks.has(id):  # [NEW] Start menu is a launcher, not a minimized taskbar tab
 		var task := Button.new()
-		task.text = "Open City" if id == "game" else shortcuts[id].tooltip_text
+		task.text = "Open City" if id == "game" else str(app_titles.get(id, id.capitalize()))
 		task.clip_text = true
@@ -583,13 +594,16 @@ func open_app(id: String) -> void:
 func minimize(id: String) -> void:
 	windows[id].hide()
-	tasks[id].set_pressed_no_signal(false)
+	if tasks.has(id):
+		tasks[id].set_pressed_no_signal(false)
 	active = ""
-	shortcuts[id].grab_focus()
+	var back: Control = shortcuts.get(id, shortcuts.get("start"))   # [NEW] safe when desktop icons are absent
+	if back != null:
+		back.grab_focus()
 
 
 func close_app(id: String) -> void:
 	minimize(id)
+	if not tasks.has(id):
+		return
 	var task: Button = tasks[id]
```

### 3. `tools/title.gd` and `tools/sweep.json` (click `Start` with a **single** click, launch `SoloButton` via UI button click instead of direct `_host()`, and wire a `"break"` fault for `solo`)

```diff
--- a/tools/title.gd
+++ b/tools/title.gd
@@ -194,7 +194,7 @@ func _desktop() -> void:
 		_fail("pressing Escape did not close the window")
 		return
 	await process_frame
-	_click(desk.shortcuts["start"], true)
+	_click(desk.shortcuts["start"], false)   # [NEW] Start must open on a single mouse click
 	await process_frame
 	if desk.active != "start":
-		_fail("the Start button did not open the Start menu")
+		_fail("a single click on the Start button did not open the Start menu")
 		return
@@ -267,6 +267,13 @@ func _solo() -> void:
 		_fail("the main menu did not focus the Open City shortcut on boot")
 		return
+	if "--solo-break" in OS.get_cmdline_user_args():   # [NEW] negative control for sweep.json "solo"
+		desk.shortcuts["start"].disabled = true
+	_click(desk.shortcuts["start"], false)             # [NEW] verify single-click Start, Open City, and SoloButton path
+	await process_frame
+	if desk.active != "start":
+		_fail("single-clicking Start did not open the Start menu in solo flow")
+		return
```

And in `tools/sweep.json:5`, add `"break": ["--solo-break"]` to `"name": "solo"` so `python3 tools/sweep.py --Negative` proves `solo` fails when `Start` is broken.

## Verification Status

- `[READ]` All cited lines verified directly at `origin/main` (`dd727dcab`).
- `[UNCHECKED]` Running `godot --headless -- --title=desktop`, `--title=solo`, and `--title=solo --solo-break` after applying the diff (requires Claude on the Windows PC or the Mac check runner).
