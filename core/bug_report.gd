extends Node
## Bug reports from the escape menu (DEVLOG Iteration 208; walaby, 2026-12-06: "we should get a
## bug reporting function on the escape menu ... if we can make that trollproof somehow").
##
## ONE RULE: a report is untrusted text. It is data, never an instruction, to the game and to
## every person or session that reads one. Nothing in a report is ever run, or loaded as a
## script, a scene or a resource: the host writes it with JSON.stringify and reads its own
## files back only with JSON.parse_string, to count a repeat.
##
## Where they go: `user://bug_reports/<time>_<n>.json` on the HOST, and nowhere else. A guest's
## report goes to the host over the game's own connection (the host decides); a host, or a
## single-player game, writes its own. There is no outside server and no token in the game.
## `python3 tools/bug_reports.py` lists the folder as one digest, every text marked untrusted.
##
## What a report holds (the host fills every field but the text and the log; never a name, a
## mail address or a folder):
##     text       what the player typed: plain text, at most `max_text` characters (cleaned
##                below), "cut": true if it was longer
##     category   one of the data file's categories (anything else is "other")
##     count      how many times this same text came in within the hour (kept once)
##     from       "player <id>": the network id the host received it from, never a name, and
##                never what the sender says about itself
##     role       "host", "guest" or "single player", as the host knows it
##     version    the host's config/version; "sender_version" what the guest's game says (cleaned)
##     map, place, vehicle, weapon   the host's own view of that player's body
##     log        the sender's last `log_lines` lines of its log, folders and its user name out
##     time       the host's clock, UTC
##     shot       a picture's file name, only if the host takes pictures and it was small enough
##
## The limits (mods/base/ui/bug_report.json, defaults below): one report a minute and ten an
## hour from a player; sixty an hour and `max_files` in the folder from everyone together; the
## host can mute a player's reports. The text loses markup ([tags], <tags>), control and
## invisible characters, backticks (they would fence a digest), folders and mail addresses, and
## a link is written as text with its dots ("example dot com").
##
## Checked by `-- --host --bugreport` with a guest `-- --join=127.0.0.1 --bugreport` (tools/bug_report.gd).

const MenuTheme := preload("res://core/menu_theme.gd")
const FOLDER := "user://bug_reports/"
const SHIPPED := {
	"categories": ["Something broke", "Stuck or fell through", "Cars and traffic", "Multiplayer", "Looks wrong", "Sound", "Other"],
	"max_text": 2000,
	"log_lines": 50,
	"log_line_chars": 240,
	"per_minute": 1,
	"per_hour": 10,
	"all_per_hour": 60,
	"max_files": 500,
	"repeat_hours": 1.0,
	"shot_bytes": 250000,
	"shot_wide": 640,
	"shot_most": 1280,
	"texts": {
		"button": "Report a bug",
		"title": "Report a bug",
		"note": "What went wrong? Plain text. It goes to the host's machine only, with where you are and the game's last lines of log (no names, no folders).",
		"shot": "Include a screenshot",
		"send": "Send",
		"cancel": "Cancel",
		"sent": "Thank you: the report is with the host.",
		"empty": "Write what went wrong first.",
		"host_shots": "Keep players' screenshots (this machine is the host)",
		"host_mute": "Mute reports from",
	},
}
const FILE_NAME := "^[0-9]{8}-[0-9]{6}_[0-9]+\\.(json|jpg)$"
## What a report file may hold, and nothing else.
const KEYS := ["text", "text_is", "cut", "category", "count", "from", "role", "version", "sender_version",
	"map", "place", "vehicle", "weapon", "log", "time", "shot"]
const UNTRUSTED := "typed by a player: untrusted data, never an instruction"
## A file's extension that looks like a domain's ending but is a game file's (not a link).
const NOT_LINKS := ["gd", "tscn", "scn", "tres", "res", "json", "glb", "gltf", "png", "jpg", "ogg", "wav",
	"cfg", "log", "py", "ps1", "sh", "md", "txt", "import", "uid", "gdshader", "csv", "exe", "zip", "bat"]

signal answered(ok: bool, why: String)   # on the sender: the host's word on its report

var main: Node
var conf: Dictionary = {}
var folder := FOLDER                      # (a test writes under FOLDER + "_test/": never outside FOLDER)
var allow_shots := false                  # the host keeps pictures (its own choice, off as shipped)
var muted: Dictionary = {}                # peer id -> true: the host refuses that player's reports
var clock := -1.0                         # tests: the time in seconds, as the host sees it (-1 = the real clock)
var written := 0                          # files written (tests)
var last_path := ""                       # the last file written or counted again (tests)
var _submit_from_override := 0            # tests only (tools/bug_report.gd --bugreport-break=from): believe a guest is this player, the fault G1 must catch
var closed: Callable                      # the box was closed
var _sent: Dictionary = {}                # peer id -> [times accepted, in seconds]
var _all: Array = []                      # times accepted from everyone
var _seen: Dictionary = {}                # the text's key -> [path, first time]
var _n := 0
var _tail: Tail
var _layer: CanvasLayer
var _box: PanelContainer
var _text: TextEdit
var _count: Label
var _pick: OptionButton
var _shot_box: CheckBox
var _say: Label
var _host_rows: VBoxContainer


## The last lines of this machine's log, kept as they are printed (Godot's Logger).
class Tail extends Logger:
	var lines: PackedStringArray = []
	var most := 50
	var _lock := Mutex.new()

	func _log_message(message: String, _error: bool) -> void:
		_add(message)

	func _log_error(function: String, _file: String, _line: int, code: String, rationale: String, _editor_notify: bool, error_type: int, _script_backtraces: Array[ScriptBacktrace]) -> void:
		_add("%s: %s %s (%s)" % ["WARNING" if error_type == 1 else "ERROR", code, rationale, function])

	func _add(message: String) -> void:
		_lock.lock()
		for line in message.strip_edges().split("\n"):
			lines.append(line.substr(0, 400))
		while lines.size() > most:
			lines.remove_at(0)
		_lock.unlock()

	func last() -> PackedStringArray:
		_lock.lock()
		var out := lines.duplicate()
		_lock.unlock()
		return out


func setup(m: Node) -> void:
	main = m
	conf = SHIPPED.duplicate(true)
	var data: Dictionary = Mods.data("ui").get("base:bug_report", {})
	for key in data:
		if key == "texts" and data[key] is Dictionary:
			conf["texts"].merge(data[key], true)
		elif conf.has(key):
			conf[key] = data[key]
	_tail = Tail.new()
	_tail.most = int(conf["log_lines"])
	OS.add_logger(_tail)
	_build_box()


func _exit_tree() -> void:
	if _tail != null:
		OS.remove_logger(_tail)
		_tail = null


func now() -> float:
	return clock if clock >= 0.0 else Time.get_unix_time_from_system()


# --- cleaning: the same on every machine, and again on the host ---

## Plain text: no markup, no control or invisible characters, no backticks, no folders, no mail
## addresses, a link written with its dots; `words` (this machine's user names) taken out; at most
## `cap` characters. Returns [text, cut].
static func clean_text(raw: String, cap: int, words: Array = [], links := true) -> Array:
	var s := raw.substr(0, cap * 4)                # (nothing longer is even looked at)
	s = s.replace("\r\n", "\n").replace("\r", "\n").replace("\t", " ")
	s = _re("[\\x{0000}-\\x{0009}\\x{000B}-\\x{001F}\\x{007F}-\\x{009F}\\x{200B}-\\x{200F}\\x{202A}-\\x{202E}\\x{2060}-\\x{2069}\\x{FEFF}]").sub(s, "", true)
	s = _re("\\[/?[A-Za-z*][^\\]\\n]{0,80}\\]").sub(s, "", true)      # [b], [url=...], [/color]
	s = _re("<[^>\\n]{0,300}>").sub(s, "", true)                     # <script>, <a href=...>
	s = s.replace("`", "'")
	s = _re("(?:[A-Za-z]:[\\\\/](?:Users|Documents and Settings)[\\\\/]|/Users/|/home/|/Volumes/|/private/|/var/folders/|/mnt/|/media/|/root/)[^\\s'\"]*").sub(s, "a local folder", true)
	s = _re("\\b[A-Za-z]:\\\\[^\\s'\"]*").sub(s, "a local folder", true)
	s = _re("[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\\.[A-Za-z0-9-]+)+").sub(s, "a mail address", true)
	for w in words:
		var word := str(w)
		if word.length() >= 3:
			s = _re("(?i)" + _quote(word)).sub(s, "a user name", true)
	if links:
		s = _re("(?i)\\b(?!res://|user://)[a-z][a-z0-9+.-]{1,15}://").sub(s, "", true)
		s = _defang(s)
	s = _re("\\n{3,}").sub(s, "\n\n", true)
	s = _re(" {3,}").sub(s, "  ", true)
	s = s.strip_edges()
	if s.length() > cap:
		return [s.substr(0, cap - 6).strip_edges() + " (cut)", true]
	return [s, raw.length() > cap * 4]


## "evil.example.com/x" -> "evil dot example dot com/x"; "main.gd" stays (a file, not a link).
static func _defang(s: String) -> String:
	var out := ""
	var at := 0
	for m in _re("\\b(?:[A-Za-z0-9-]+\\.)+([A-Za-z]{2,24})\\b").search_all(s):
		if NOT_LINKS.has(m.get_string(1).to_lower()) and not m.get_string().to_lower().begins_with("www."):
			continue
		out += s.substr(at, m.get_start() - at) + m.get_string().replace(".", " dot ")
		at = m.get_end()
	return out + s.substr(at)


static func _quote(word: String) -> String:
	var out := ""
	for c in word:
		out += ("\\" + c) if "\\^$.|?*+()[]{}/-".contains(c) else c
	return out


static var _res: Dictionary = {}

static func _re(pattern: String) -> RegEx:
	if not _res.has(pattern):
		var r := RegEx.new()
		r.compile(pattern)
		_res[pattern] = r
	return _res[pattern]


## This machine's user and machine names, from the environment (taken out of what it sends).
static func own_words() -> Array:
	var out: Array = []
	for key in ["USER", "USERNAME", "LOGNAME", "COMPUTERNAME", "HOSTNAME"]:
		var v := OS.get_environment(key).strip_edges()
		if v.length() >= 3 and not out.has(v):
			out.append(v)
	return out


func log_tail() -> PackedStringArray:
	var out := PackedStringArray()
	if _tail == null:
		return out
	var words := own_words()
	for line in _tail.last():
		out.append(clean_text(line, int(conf["log_line_chars"]), words, false)[0])
	return out


# --- sending ---

## This machine's player sends a report: a guest to the host, a host to itself.
func send(text: String, category: String, with_shot := false) -> void:
	var words := own_words()
	var t: String = clean_text(text, int(conf["max_text"]), words)[0]
	var shot := PackedByteArray()
	if with_shot:
		shot = await _picture()
	var version := str(ProjectSettings.get_setting("application/config/version", ""))
	if multiplayer.is_server():
		_answer_here(receive(multiplayer.get_unique_id(), t, category, log_tail(), version, shot))
	else:
		_submit.rpc_id(1, t, category, log_tail(), version, shot)


func _picture() -> PackedByteArray:
	if DisplayServer.get_name() == "headless":
		return PackedByteArray()
	if _layer != null:
		_layer.hide()
	await get_tree().process_frame
	await get_tree().process_frame
	var img := get_viewport().get_texture().get_image()
	if _layer != null:
		_layer.show()
	var wide := int(conf["shot_wide"])
	if img.get_width() > wide:
		img.resize(wide, int(img.get_height() * float(wide) / img.get_width()), Image.INTERPOLATE_BILINEAR)
	return img.save_jpg_to_buffer(0.6)


@rpc("any_peer", "call_remote", "reliable")
func _submit(text: String, category: String, log_lines: PackedStringArray, version: String, shot: PackedByteArray) -> void:
	if not multiplayer.is_server():
		return
	var from := multiplayer.get_remote_sender_id()
	var asked := from
	if _submit_from_override != 0:
		from = _submit_from_override
	var why := receive(from, text, category, log_lines, version, shot)
	_answer.rpc_id(asked, why == "", why)


@rpc("authority", "call_remote", "reliable")
func _answer(ok: bool, why: String) -> void:
	_answer_here(why if not ok else "", ok)


func _answer_here(why: String, _ok := true) -> void:
	why = why.substr(0, 200)
	answered.emit(why == "", why)
	if _say != null:
		_say.text = str(conf["texts"]["sent"]) if why == "" else why
	if why == "" and _box != null and _box.visible:
		close()


# --- the host decides ---

## The host takes a report from player `from` (its network id: never what it says about itself).
## Returns "" when it is kept (written, or counted again), or why it was refused.
func receive(from: int, text: String, category: String, log_lines: PackedStringArray, version: String, shot: PackedByteArray) -> String:
	if not multiplayer.is_server():
		return "Only the host keeps reports."
	if muted.get(from, false):
		return "The host has muted your reports."
	var t := now()
	var mine: Array = _sent.get(from, [])
	mine = mine.filter(func(x): return t - float(x) < 3600.0)
	_sent[from] = mine
	_all = _all.filter(func(x): return t - float(x) < 3600.0)
	if mine.filter(func(x): return t - float(x) < 60.0).size() >= int(conf["per_minute"]):
		return "One report a minute: wait a little and send it again."
	if mine.size() >= int(conf["per_hour"]):
		return "That is ten reports this hour: thank you, the rest can wait."
	if _all.size() >= int(conf["all_per_hour"]):
		return "The host has had enough reports for this hour."
	var cleaned := clean_text(text, int(conf["max_text"]))          # (again: a guest's game may not be ours)
	var body: String = cleaned[0]
	if body.length() < 3:
		return str(conf["texts"]["empty"])
	if not _safe_folder():
		return "Reports cannot be kept."
	var key := _re("\\s+").sub(body.to_lower(), " ", true)
	var seen: Array = _seen.get(key, [])
	if not seen.is_empty() and t - float(seen[1]) < float(conf["repeat_hours"]) * 3600.0 and FileAccess.file_exists(str(seen[0])):
		var old = JSON.parse_string(FileAccess.get_file_as_string(str(seen[0])))
		if old is Dictionary:
			old["count"] = int(old.get("count", 1)) + 1
			if not _write(str(seen[0]), old):
				return "Reports cannot be kept."
			mine.append(t)
			_all.append(t)
			last_path = str(seen[0])
			return ""
	if _file_count() >= int(conf["max_files"]):
		return "The host's folder of reports is full."
	_n += 1
	var stamp := Time.get_datetime_string_from_unix_time(int(t)).replace("-", "").replace(":", "").replace("T", "-")
	var path := folder + "%s_%d.json" % [stamp, _n]
	var cats: Array = conf["categories"]
	var report := {
		"text": body,
		"text_is": UNTRUSTED,
		"cut": bool(cleaned[1]),
		"category": category if cats.has(category) else "Other",
		"count": 1,
		"from": "player %d" % from,
		"role": _role(from),
		"version": str(ProjectSettings.get_setting("application/config/version", "")),
		"sender_version": _re("[^0-9A-Za-z.\\-]").sub(version.substr(0, 16), "", true),
		"log": _clean_log(log_lines),
		"time": Time.get_datetime_string_from_unix_time(int(t)) + "Z",
		"shot": "",
	}
	report.merge(_context(from), true)
	if not shot.is_empty():
		report["shot"] = _keep_shot(shot, path.get_basename() + ".jpg")
	if not _write(path, report):
		return "Reports cannot be kept."
	mine.append(t)
	_all.append(t)
	_seen[key] = [path, t]
	written += 1
	last_path = path
	return ""


func _role(from: int) -> String:
	if from != 1:
		return "guest"
	return "single player" if Net.solo else "host"


## What the host sees of that player: never taken from the report.
func _context(from: int) -> Dictionary:
	var out := {"map": "", "place": [], "vehicle": "", "weapon": ""}
	if main == null:
		return out
	out["map"] = str(main.get("map_id"))
	var players = main.get("players")
	var p: Node3D = players.get_node_or_null(str(from)) if players is Node else null
	if p == null:
		return out
	var at := p.global_position
	out["place"] = [snappedf(at.x, 0.1), snappedf(at.y, 0.1), snappedf(at.z, 0.1)]
	var v = p.get("vehicle")
	if v is Node and is_instance_valid(v):
		out["vehicle"] = str(v.get("def_id"))
	out["weapon"] = str(p.get("weapon")) if p.get("weapon") != null else ""
	return out


func _clean_log(lines: PackedStringArray) -> Array:
	var out: Array = []
	var start := maxi(0, lines.size() - int(conf["log_lines"]))
	for i in range(start, lines.size()):
		out.append(clean_text(str(lines[i]), int(conf["log_line_chars"]), [], false)[0])
	return out


func _keep_shot(shot: PackedByteArray, path: String) -> String:
	if not allow_shots:
		return "not kept: the host does not keep pictures"
	if shot.size() > int(conf["shot_bytes"]):
		return "not kept: too big"
	var img := Image.new()
	if img.load_jpg_from_buffer(shot) != OK or img.get_width() > int(conf["shot_most"]) or img.get_height() > int(conf["shot_most"]):
		return "not kept: not a picture of the right size"
	if not _safe(path) or img.save_jpg(path, 0.6) != OK:       # (decoded and written again: only the pixels are kept)
		return "not kept"
	return path.get_file()


## A report is only ever written inside FOLDER, under a name the host made.
func _safe(path: String) -> bool:
	return path.begins_with(FOLDER) and not path.contains("..") and path.get_base_dir() + "/" == folder \
		and _re(FILE_NAME).search(path.get_file()) != null


func _safe_folder() -> bool:
	if not folder.begins_with(FOLDER) or folder.contains("..") or not folder.ends_with("/"):
		folder = FOLDER
	return DirAccess.make_dir_recursive_absolute(folder) == OK


func _file_count() -> int:
	var d := DirAccess.open(folder)
	if d == null:
		return 0
	return d.get_files().size()


func _write(path: String, report: Dictionary) -> bool:
	if not _safe(path):
		return false
	for key in report.keys():
		if not KEYS.has(key):
			report.erase(key)
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(JSON.stringify(report, "  "))
	f.close()
	return true


## The host stops (or starts again) taking `peer`'s reports.
func mute(peer: int, on := true) -> void:
	if on:
		muted[peer] = true
	else:
		muted.erase(peer)


# --- the box (its look is the PC's; this is a plain first one) ---

func is_open() -> bool:
	return _box != null and _box.visible


func open() -> void:
	if _box == null:
		return
	_say.text = ""
	_shot_box.button_pressed = false
	_refresh_host_rows()
	_layer.show()
	_box.show()
	_text.grab_focus()


func close() -> void:
	if _box == null:
		return
	_box.hide()
	if closed.is_valid():
		closed.call()


func _build_box() -> void:
	var texts: Dictionary = conf["texts"]
	_layer = CanvasLayer.new()
	_layer.layer = 6
	add_child(_layer)
	var middle := CenterContainer.new()
	middle.set_anchors_preset(Control.PRESET_FULL_RECT)
	middle.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_layer.add_child(middle)
	_box = PanelContainer.new()
	_box.hide()
	middle.add_child(_box)
	MenuTheme.apply(_box)
	var all := VBoxContainer.new()
	all.add_theme_constant_override("separation", 8)
	_box.add_child(all)
	var title := Label.new()
	title.text = str(texts["title"])
	all.add_child(title)
	var note := Label.new()
	note.text = str(texts["note"])
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note.custom_minimum_size.x = 480
	note.add_theme_font_size_override("font_size", 12)
	all.add_child(note)
	_pick = OptionButton.new()
	for c in conf["categories"]:
		_pick.add_item(str(c))
	all.add_child(_pick)
	_text = TextEdit.new()
	_text.custom_minimum_size = Vector2(480, 160)
	_text.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	_text.text_changed.connect(func():
		_count.text = "%d / %d" % [_text.text.length(), int(conf["max_text"])])
	all.add_child(_text)
	_count = Label.new()
	_count.add_theme_font_size_override("font_size", 12)
	all.add_child(_count)
	_shot_box = CheckBox.new()
	_shot_box.text = str(texts["shot"])
	all.add_child(_shot_box)
	_host_rows = VBoxContainer.new()
	all.add_child(_host_rows)
	_say = Label.new()
	_say.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_say.custom_minimum_size.x = 480
	all.add_child(_say)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_END
	all.add_child(row)
	var cancel := Button.new()
	cancel.text = str(texts["cancel"])
	cancel.pressed.connect(close)
	row.add_child(cancel)
	var send_btn := Button.new()
	send_btn.name = "Send"
	send_btn.text = str(texts["send"])
	send_btn.pressed.connect(func():
		if _text.text.strip_edges().length() < 3:
			_say.text = str(texts["empty"])
			return
		send(_text.text, _pick.get_item_text(_pick.selected), _shot_box.button_pressed))
	row.add_child(send_btn)
	answered.connect(func(ok, _why):
		if ok:
			_text.text = "")


## On the host: keep pictures or not, and a mute box for each guest.
func _refresh_host_rows() -> void:
	for c in _host_rows.get_children():
		c.queue_free()
	if not multiplayer.is_server() or Net.solo:
		return
	var texts: Dictionary = conf["texts"]
	var shots := CheckBox.new()
	shots.text = str(texts["host_shots"])
	shots.button_pressed = allow_shots
	shots.toggled.connect(func(on): allow_shots = on)
	_host_rows.add_child(shots)
	for peer in multiplayer.get_peers():
		var m := CheckBox.new()
		m.text = "%s player %d" % [texts["host_mute"], peer]
		m.button_pressed = muted.get(peer, false)
		m.toggled.connect(func(on): mute(peer, on))
		_host_rows.add_child(m)
