extends Node
## One game, one window (item 191). A guest's recording showed a second `Open City (DEBUG)`
## window come up by itself, twice, Godot's splash and then a player in open water. Nothing in
## core/ starts a copy of the game on a plain start (the updater's copy is `--headless
## --import`, the tools' copies are behind their own switches): so every start now says in its
## log what it is, and the next stray window says in its own log who started it and how.
##
## Always: one line at the start, `OPENCITY START`, with the process, the build and the
## switches it was given (folders left out: the line may be pasted into a bug report).
## With `OC_WINDOW_WATCH=<file>` in the environment (tools/one_window.py): a line a second in
## `<file>.<process>.jsonl`, how many windows this process has open, how many of the tree's windows are
## shown as windows of their own, the title, and whether it is a debug build.
## `OC_WINDOW_WATCH_BREAK=window` opens a window of its own, `=copy` starts a second copy:
## the made faults the check must FAIL on. `OC_WINDOW_WATCH_PICTURE=<png>` saves what the
## window shows at 12 s.

var _file := ""
var _clock := 0.0
var _next := 0.0
var _broke := false
var _pictured := false


func _ready() -> void:
	print("OPENCITY START process %d, %s build%s, switches: %s" % [OS.get_process_id(),
		"debug" if OS.is_debug_build() else "release", " (Godot's editor program)" if OS.has_feature("editor") else "",
		" ".join(switches(OS.get_cmdline_args() + PackedStringArray(["--"]) + OS.get_cmdline_user_args()))])
	_file = OS.get_environment("OC_WINDOW_WATCH")
	if _file != "":
		_file += ".%d.jsonl" % OS.get_process_id()      # (one file a process: a second copy says so in its own)
	set_process(_file != "")
	if _file != "":
		_line({"ready": true, "pid": OS.get_process_id(), "os_windows": DisplayServer.get_window_list().size()})


## The command line without folders: a switch's value that is a path is said as <folder>.
static func switches(args: PackedStringArray) -> PackedStringArray:
	var out := PackedStringArray()
	var path_next := false
	for a in args:
		if path_next:
			out.append("<folder>")
			path_next = false
		elif a in ["--path", "--log-file", "--main-pack", "-s", "--script"]:
			out.append(a)
			path_next = true
		elif "/" in a or "\\" in a:
			out.append(a.get_slice("=", 0) + "=<folder>" if "=" in a else "<folder>")
		else:
			out.append(a)
	return out


func _process(delta: float) -> void:
	_clock += delta
	var made := OS.get_environment("OC_WINDOW_WATCH_BREAK")
	if made != "" and not _broke and _clock > 3.0:
		_broke = true
		if made == "window":
			var w := Window.new()
			w.title = "a window of its own (made fault)"
			w.size = Vector2i(240, 120)
			w.visible = false              # (force_native is refused on a window that is shown)
			w.force_native = true
			get_tree().root.add_child(w)
			w.show()
		elif made == "copy":
			OS.set_environment("OC_WINDOW_WATCH_BREAK", "")       # (the copy makes no copy of its own)
			var pid := OS.create_process(OS.get_executable_path(), ["--path", ProjectSettings.globalize_path("res://")])
			_line({"made_copy": pid})
	var picture := OS.get_environment("OC_WINDOW_WATCH_PICTURE")
	if picture != "" and not _pictured and _clock > 12.0:
		_pictured = true
		get_viewport().get_texture().get_image().save_png(picture)
	if _clock < _next:
		return
	_next = _clock + 1.0
	var own := 0
	for w in get_tree().root.find_children("*", "Window", true, false):
		if (w as Window).visible and not (w as Window).is_embedded():
			own += 1
	_line({"t": snappedf(_clock, 0.1), "pid": OS.get_process_id(),
		"os_windows": DisplayServer.get_window_list().size(), "own_windows": own,
		"title": get_window().title, "debug": OS.is_debug_build(), "editor": OS.has_feature("editor"),
		"embed": get_viewport().gui_embed_subwindows, "display": DisplayServer.get_name()})


func _line(d: Dictionary) -> void:
	var f := FileAccess.open(_file, FileAccess.READ_WRITE) if FileAccess.file_exists(_file) else FileAccess.open(_file, FileAccess.WRITE)
	if f == null:
		return
	f.seek_end()
	f.store_line(JSON.stringify(d))
