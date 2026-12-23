extends Node
## The kept city, step 5, second half: when it bakes (Ada's design, the DEVLOG's Iteration 175,
## section 5, "When: three ways, none of them a wait"; Iteration 226 measured why it is needed).
## Kept as built (the first way) is the loader's own (city.gd, _keep_street). This node is the
## other two:
##
##  2. Before play, on the title screen, where a long frame is not seen, with a count shown under
##     the buttons: the world's part of the stamp (Baked.world_part, 647 ms the first time:
##     Iteration 226's slowest frame of a cold run), then the dear squares (every square with a
##     junction drawn in it: the index does not yet remember what each square took), nearest the
##     start first, each built by the loader's own steps and kept, then the stamp of every square
##     of the kept set (the index written once they are all worked out, so the next start trusts
##     it). A piece at a time, while STREAM.title_bake_ms of the frame lasts. If the player starts
##     before it is done, what is left goes on as the third way.
##  3. The rest when the loader has nothing to do (city.gd, _work, calls idle()): nothing waiting,
##     every player slower than STREAM.idle_speed, nothing waiting to be freed. One piece a frame,
##     as the loader itself does, never one its measures say would pass STREAM.ceiling_ms, on the
##     nearest square of the kept set outward from the first player (rings of squares round him)
##     that lies outside every player's disc; a square it finishes is taken down at once (its file
##     is what was wanted). A stamp or a file checked is a piece too.
##
## `--bake-title`: the title's work done whole inside city.setup, before play (a headless run has no
## title screen: tools/ahead.gd's K4 "cold, after the title" and tools/bake.gd's title check).
## `--bake-fault=title`: the title's work skips building the dear squares (its check must FAIL).

const Baked := preload("res://core/baked.gd")

var city: Node
var main: Node
var stage := "world"            # world -> lists -> dear -> stamps -> idle (the title's work done)
var dear: Array = []            # squares with a junction drawn, nearest the start first
var every: Array = []           # the whole kept set (every listed square, every square with a stretch of way), nearest the start first
var kept_set: Dictionary = {}   # the same, as a set
var done: Dictionary = {}       # square -> true: its file is fresh (checked, baked, or kept by the loader)
var at := 0                     # the next index into dear or every
var mine := Vector2i.MAX        # a square this node has begun to build (Vector2i.MAX: none)
var fault_title := false
var fault_index := false        # --stepcost-break=index: the index written in play when the stamps are done, as before item 464 (tools/step_cost.gd must FAIL)
var fault_near := false         # --bake-fault=near: in play the idle bake walks to the map's edge and reads each file it wrote back whole, as before item 442 (tools/bake.gd's T4 must FAIL)
var fault_skip := "--bake-fault=skip" in OS.get_cmdline_user_args()     # a square whose files had to be asked for is passed over (tools/ahead.gd's ST8 must FAIL)
var fault_hold := "--bake-fault=hold" in OS.get_cmdline_user_args()     # a piece too long for a frame held for ever, as before (tools/ahead.gd's ST9 must FAIL)
var passed: Dictionary = {}     # square -> true: passed over for a piece longer than STREAM.idle_most_ms (the loader keeps it when somebody comes)
var _only: Dictionary = {}      # those of the last walk of the rings: the only ones this walk is for (empty: all)
var _walks := 0                 # how many times the rings were walked again for them (AGAIN at most)
var _faded: Dictionary = {}     # a kind of piece (city.gd, _next_kind) whose long reading was made less of...
var _tried: Dictionary = {}     # ...and then done again: long still, it is not made less of a second time
const STILL := 0.5              # m/s: faster than this somebody is on the move, and no long piece is let through
const AGAIN := 2
var _held_at := Vector2i.MAX    # the square whose next piece is being held...
var _held_since := 0            # ...since when, ms...
var _held_last := 0             # ...and when it was last asked about
var _again: Dictionary = {}     # a dear square let go half built -> how many times it was put back on the list
var why := "no file"            # why `mine` is built live: "no file", or "stale" (city.gd, _square_file, which then reads none)
var saving: Dictionary = {}     # square -> [its file's stamp, the stage it was built in]: being finished off on another thread (city.gd, _write_square; _saves_in)
var idle_list: Array = []       # the squares the idle bake baked, in order (tools/bake.gd's title check)
var label: Label = null
var stats := {"world_ms": 0.0, "dear": 0, "dear_baked": 0, "dear_fresh": 0, "dear_loader": 0, "dear_refused": 0,
	"stamped": 0, "title_ms": 0.0, "title_frames": 0, "title_most": 0.0, "idle_pieces": 0, "idle_baked": 0, "idle_fresh": 0,
	"idle_ms": 0.0, "idle_most": 0.0, "idle_most_at": "", "started_in": ""}
var _ring_at := Vector2i.MAX    # the idle bake's rings: their centre square...
var _ring := 0                  # ...the ring it is on...
var _ring_i := 0                # ...and the place on that ring
var _ring_last := 0             # the furthest ring worth walking (the map's extent)


func setup(c: Node, m: Node) -> void:
	city = c
	main = m
	fault_title = "--bake-fault=title" in OS.get_cmdline_user_args()
	fault_near = "--bake-fault=near" in OS.get_cmdline_user_args()
	fault_index = "--stepcost-break=index" in OS.get_cmdline_user_args()
	if "--bake-title" in OS.get_cmdline_user_args():
		var a := Time.get_ticks_usec()
		while stage != "idle":
			title_step(1000000)
			while not city._to_free.is_empty():
				city._free_one()
		stats["started_in"] = "the title's work done before play (--bake-title)"
		print("BAKE TITLE: done before play in %.1f s" % ((Time.get_ticks_usec() - a) / 1000000.0))


## The title's work, piece by piece, while `usec` lasts (and always one piece). False once it is all done.
func title_step(usec: int) -> bool:
	var began := Time.get_ticks_usec()
	while true:
		match stage:
			"world":
				var a := Time.get_ticks_usec()
				Baked.world_part(city)
				Baked.fed_part()
				stats["world_ms"] = (Time.get_ticks_usec() - a) / 1000.0
				stage = "lists"
			"lists":
				_make_lists()
				stage = "dear"
				at = 0
			"dear":
				if mine != Vector2i.MAX:
					_build_piece()
				elif at >= dear.size():
					stage = "stamps"
					at = 0
				else:
					var k: Vector2i = dear[at]
					at += 1
					_dear(k)
			"stamps":
				if at >= every.size():
					# Item 464: written whole, the index (every square's stamp, 5530 on region.json) was one step
					# of 112 ms, standing still with nothing waiting (walaby's 70 to 474 ms steps). In play it is
					# left to the city's going (city.gd _exit_tree writes it); on the title it is written now.
					if not main.in_game or fault_index:
						Baked.write_index(city)
					stage = "idle"
					return false
				if main.in_game and not _stamp_ready(every[at]):
					at += 1 if fault_skip else 0
					return true               # (its model files are being hashed on the other thread)
				Baked.expected(city, every[at])
				stats["stamped"] += 1
				at += 1
			_:
				return false
		if Time.get_ticks_usec() - began >= usec:
			return true
	return true


func _make_lists() -> void:
	var seen: Dictionary = {}
	for k: Vector2i in city.cells.keys():
		seen[k] = true
	var w = city.ways
	if w != null:
		for k: Vector2i in w.in_cell.keys():
			if city.cell_at(k) != null and not w.strips(k).is_empty():
				seen[k] = true
	kept_set = seen
	var s: Array = city.map.get("spawn", [0, 1, 0])
	var start: Vector2i = city.cell_of(Vector3(float(s[0]), 0.0, float(s[2])))
	every = seen.keys()
	every.sort_custom(func(a: Vector2i, b: Vector2i): return (a - start).length_squared() < (b - start).length_squared())
	dear.clear()
	if w != null:
		for k: Vector2i in every:
			if w._junctions_in.has(k):
				dear.append(k)
	stats["dear"] = dear.size()
	var lo: Vector2i = city._ext_lo
	var hi: Vector2i = city._ext_hi
	_ring_last = maxi(hi.x - lo.x, hi.y - lo.y) + 2


## A dear square on the title: left alone if the loader has it, checked, built and kept if stale.
func _dear(k: Vector2i) -> void:
	if _dear_stale(k):
		mine = k
		_build_piece()


## Is dear square k one this node is to build (not the loader's, and no fresh file)?
func _dear_stale(k: Vector2i) -> bool:
	var cell = city.cell_at(k)
	if cell == null:
		return false
	if _loaders(k):
		stats["dear_loader"] += 1            # (the loader is building or has built it: it keeps it itself)
		return false
	if _fresh(k):
		stats["dear_fresh"] += 1
		return false
	return not fault_title


## Has the loader built square k, or is it building it?
func _loaders(k: Vector2i) -> bool:
	var cell = city.cell_at(k)
	return cell == null or cell["root"] != null or cell.has("building") or cell.has("waking")


## How many rings of squares round the first player the idle bake works in play (0: no limit).
func _rings() -> int:
	return 0 if fault_near else int(float(city.stream.get("idle_rings", 0.0)))


## Is square k's file there with the stamp this machine works out now (F7)? Its first line says which it
## has: read on another thread in play (_head_ready), here on the title.
func _fresh(k: Vector2i) -> bool:
	if done.has(k):
		return true
	var path := Baked.path_of(city, k)
	var has := ""
	if Baked.fault_main_disk:
		var data = Baked.load_file(path)
		has = str(data.stamp) if data != null else ""
	elif Baked.head_here(path):
		has = Baked.head_take(path)
	else:
		has = Baked.head_stamp(path)
	if has == "" or has != Baked.expected(city, k):
		why = "no file" if has == "" else "stale"
		return false
	done[k] = true
	return true


## In play: is the first line of square k's file here? If not it is asked for, with those of the squares
## that come after it, and the bake comes back to the same square until it is.
const HEADS := 16
func _head_ready(k: Vector2i) -> bool:
	if done.has(k) or Baked.fault_main_disk or Baked.head_here(Baked.path_of(city, k)):
		return true
	var next: Array = [k]
	if stage == "dear":
		next.append_array(dear.slice(at + 1, at + HEADS))
	else:
		for i in range(_ring_i, mini(_ring_i + HEADS - 1, 8 * _ring)):
			next.append(_ring_square(_ring_at, _ring, i))
	var paths: Array = []
	for q: Vector2i in next:
		if q == k or kept_set.has(q) and not done.has(q) and not _loaders(q) and not saving.has(q):
			paths.append(Baked.path_of(city, q))
	if Baked.heads_ask(paths):
		stats["heads_asked"] = int(stats.get("heads_asked", 0)) + paths.size()
	return false


## The files finished off on the other thread since the last frame: theirs are the squares done.
func _saves_in() -> void:
	for k: Vector2i in saving.keys():
		var err := Baked.saved(Baked.path_of(city, k))
		if err == ERR_BUSY:
			continue
		if k == mine:
			if err == OK:
				city.written[k] = saving[k][0]    # (it has a piece to go yet: _finished judges it, once)
		else:
			_kept(k, err == OK and str(saving[k][0]) == Baked.expected(city, k), saving[k][1])
		saving.erase(k)


## In play: can square k's stamp be had without reading a model file on the main thread? If not, its
## files are asked of the thread that hashes them for the loader (core/baked.gd, stamp_ask), and the
## bake comes back to the same square until they are here: nobody waits for it. Files the thread did
## not give back are asked for once more, and then hashed here a slice a frame (Baked.warm).
var _files_for := Vector2i.MAX
var _files: Array = []
var _asked := 0
func _stamp_ready(k: Vector2i) -> bool:
	if Baked.fault_hash == "main":
		return true                           # (--stamp-fault=main: read whole on the main thread, as before)
	if _files_for != k:
		_files_for = k
		_files = []
		_asked = 0
	if not Baked.hash_ready(_files):
		return false
	# (The loader's squares first: while one of its own waits for files, or the thread is behind on
	# them, nothing is asked. Its squares wait for all that is out before they trust the thread again.)
	if not city.stamps_free():
		return false
	if _asked < 2:
		_files = Baked.stamp_ask(city, k)     # (nothing missing: the stamp is worked out, and nothing is asked)
		_asked += 1
		if not _files.is_empty():
			stats["stamp_waits"] = int(stats.get("stamp_waits", 0)) + 1
			return false
	elif not Baked.warm(city, k, 6000):
		return false
	_files_for = Vector2i.MAX
	return true


## The next piece of the square this node is building; once it is whole, its file is checked
## and it is taken down unless somebody's disc wants it.
func _build_piece() -> void:
	var k := mine
	var cell = city.cell_at(k)
	if cell["root"] != null and not cell.has("building"):
		_finished(k)                          # (the loader finished it)
		return
	if city._build_step(k):
		_finished(k)


func _finished(k: Vector2i) -> void:
	mine = Vector2i.MAX
	# Item 442: what the loader wrote for it this run says whether its file is fresh. Read back whole
	# off the disk (the old way, and the made fault), it was a second disk read and inflate of a file
	# just written, in the same frame.
	var ok: bool
	if fault_near:
		var data = Baked.load_file(Baked.path_of(city, k))
		ok = data != null and str(data.stamp) == Baked.expected(city, k)
	else:
		ok = str(city.written.get(k, "")) == Baked.expected(city, k)
	city.written.erase(k)
	if not saving.has(k):                     # (else _saves_in says)
		_kept(k, ok, stage)
	if not _wanted(k):
		city._unload(k, false)                # (freed, not kept in memory: nobody came here; item 381)


## Square k is built: is its file good?
func _kept(k: Vector2i, ok: bool, of: String) -> void:
	if ok:
		done[k] = true
	if of == "dear":
		stats["dear_baked" if ok else "dear_refused"] += 1
	elif ok:
		stats["idle_baked"] += 1
		idle_list.append(k)


## Our half-built square thrown away (city.gd, _drop_build): begun again from the start later.
func dropped(k: Vector2i) -> void:
	mine = Vector2i.MAX
	if passed.has(k):
		return                                # (let go by _held, and counted there)
	stats["idle_dropped"] = int(stats.get("idle_dropped", 0)) + 1
	if stage == "dear":
		_dear_again(k)


## A dear square let go is tried again at the end of the list, twice at most.
func _dear_again(k: Vector2i) -> void:
	if int(_again.get(k, 0)) < 2:
		_again[k] = int(_again.get(k, 0)) + 1
		dear.append(k)


## Does any player's disc (or, on the title, the start's) reach square k?
func _wanted(k: Vector2i) -> bool:
	for sh: Array in city._shells(city._anchor_list()):
		if city._cell_gap(k, sh[0]) <= float(sh[1]) + city.cell_size:
			return true
	return false


## Every frame: the title's work while the title screen is up, and its count under the buttons.
func _process(_delta: float) -> void:
	if city == null or not city.bake:
		return
	if main.in_game:
		if not saving.is_empty():
			_saves_in()
		if label != null:
			label.queue_free()
			label = null
		if stats["started_in"] == "":
			stats["started_in"] = "play began at the title's %s (%d of %d dear squares, %d of %d stamps)" % [stage, at if stage == "dear" else (dear.size() if stage != "world" and stage != "lists" else 0), dear.size(), stats["stamped"], every.size()]
			if stage == "world" or stage == "lists":
				title_step(0)                 # (the world's part and the lists in the start's own loading, not in a frame of play)
				title_step(0)
		return
	if stage == "idle":
		_say("The city is kept: %d squares" % every.size())
		return
	var a := Time.get_ticks_usec()
	title_step(int(float(city.stream.get("title_bake_ms", 25.0)) * 1000.0))
	var ms := (Time.get_ticks_usec() - a) / 1000.0
	stats["title_ms"] += ms
	stats["title_frames"] += 1
	stats["title_most"] = maxf(float(stats["title_most"]), ms)
	if stage == "dear":
		_say("Keeping the city: %d of %d busy squares" % [at, dear.size()])
	elif stage == "stamps":
		_say("Keeping the city: %d of %d squares checked" % [at, every.size()])


func _say(text: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	if label == null:
		var menu: Node = main.start_menu.find_child("Menu", true, false) if main.start_menu != null else null
		if menu == null:
			return
		label = Label.new()
		label.name = "BakeCount"
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		label.add_theme_font_size_override("font_size", 13)
		menu.add_child(label)
	label.text = text


func can_idle(shells: Array) -> bool:
	for sh: Array in shells:
		if float(sh[2]) > float(city.stream.get("idle_speed", 6.0)):
			return false
	return true


## The third way: called by the loader's _work when it found nothing to do this frame, with the
## ceiling's usec. One piece, or nothing. True if it did something.
func idle(left: int) -> bool:
	if city == null or not city.bake or not main.in_game or every.is_empty():
		return false
	if not city._to_free.is_empty():
		return false
	var shells: Array = city._shells(city._anchor_list())
	if not can_idle(shells):
		# Let go of the unfinished square before the loader reaches it.
		if mine != Vector2i.MAX and city.cell_at(mine).has("building"):
			city._drop_build(mine)
		return false
	var a := Time.get_ticks_usec()
	var did := ""
	var stamped := int(stats["stamped"])
	if stage != "idle":
		# What the title left: its dear squares first, then its stamps; a piece a frame.
		if stage == "dear" and mine == Vector2i.MAX and at < dear.size():
			var k: Vector2i = dear[at]
			var c: Vector2i = city.cell_of(shells[0][0])
			var far: bool = _rings() > 0 and maxi(absi(k.x - c.x), absi(k.y - c.y)) > _rings()
			var ready: bool = far or _loaders(k) or _head_ready(k) and _stamp_ready(k)
			if ready or fault_skip:
				at += 1
			if not ready:
				did = "asked %s" % k          # (its files are being hashed on the other thread: this square again next frame)
			elif far:
				stats["dear_far"] = int(stats.get("dear_far", 0)) + 1   # (item 442: far off, left to the loader, which keeps it as it builds it when somebody comes)
				did = "dear far %s" % k
			elif _dear_stale(k):              # (one the loader has, or is building, is left to it)
				passed.erase(k)               # (put back on the list: another try)
				mine = k
				if city._fits(k, left):       # (item 442: begun only if its first piece fits under the ceiling; else next frame)
					_build_piece()
				did = "dear %s" % k
			else:
				did = "dear checked %s" % k
		elif stage == "stamps" or stage == "dear" and mine == Vector2i.MAX:
			title_step(0)
			did = "title"
		else:
			if _held(mine, left, shells):
				return false
			did = "piece %s" % mine
			_build_piece()
	elif mine != Vector2i.MAX:
		if _held(mine, left, shells):
			return false
		var k := mine
		_build_piece()
		did = "piece %s" % k
	else:
		var at_was := _ring_at
		var was := [_ring, _ring_i]
		var k = _next_ring(shells)
		if k == null:
			return false
		if not (_head_ready(k) and _stamp_ready(k)):
			if _ring_at == at_was:
				_ring = was[0]
				_ring_i = was[1]
			else:
				_ring = 0
				_ring_i = 0
			did = "asked %s" % k              # (its files are being hashed on the other thread: this square again next frame)
		elif _fresh(k):
			stats["idle_fresh"] += 1
			did = "checked %s" % k
		else:
			mine = k
			if not city._fits(k, left):
				return true                   # (begun next frame)
			_build_piece()
			did = "piece %s" % k
	var ms := (Time.get_ticks_usec() - a) / 1000.0
	stats["idle_pieces"] += 1
	if not did.begins_with("asked") and (did != "title" or int(stats["stamped"]) > stamped):
		stats["idle_done"] = int(stats.get("idle_done", 0)) + 1      # (one that got something done, and did not only wait)
	stats["idle_ms"] += ms
	if ms > float(stats["idle_most"]):
		stats["idle_most"] = ms
		stats["idle_most_at"] = did
	return true


## Is square k's next piece to wait, being longer (by what it lately took) than a frame has left? What
## it took is only measured again by doing it, so held for good it held the bake for as long as the
## player stood still: one slow reading, or a roundabout's own 12 ms, was enough. Held for
## STREAM.idle_hold_secs with everybody standing still and the loader done, it is let through once. One
## longer than STREAM.idle_most_ms has its square passed over, and the bake goes on; the reading is then
## worth a fifth less, so that a few squares on one of its kind is done and measured afresh. Long again,
## its kind is not tried again until the player has moved on.
func _held(k: Vector2i, left: int, shells: Array) -> bool:
	var cell: Dictionary = city.cell_at(k)
	if city._fits(k, left) or cell["root"] != null and not cell.has("building"):      # (the second: the loader has finished it, and it is only to be ticked off)
		_held_at = Vector2i.MAX
		return false
	if fault_hold or city._stamp_out.has(k) and city._stamp_waiting(k):
		return true                           # (the second: it waits for its files, not for room in the frame)
	var now := Time.get_ticks_msec()
	var hold := float(city.stream["idle_hold_secs"]) * 1000.0
	if _held_at != k or now - _held_last > hold or shells.any(func(sh): return float(sh[2]) > STILL) or city._to_build.any(func(q): return city.cell_at(q)["root"] == null):
		_held_at = k
		_held_since = now
	_held_last = now
	if now - _held_since < hold:
		return true
	_held_at = Vector2i.MAX
	var kind: String = city._next_kind(k)
	if city._next_took(k) <= float(city.stream["idle_most_ms"]):
		if _faded.has(kind):
			_tried[kind] = true
		stats["let_through"] = int(stats.get("let_through", 0)) + 1
		return false
	if not _tried.has(kind):
		city._next_fades(k)
		_faded[kind] = true
	passed[k] = true
	stats["passed_over"] = int(stats.get("passed_over", 0)) + 1
	if cell.has("building"):
		city._drop_build(k)
	mine = Vector2i.MAX
	if stage == "dear":
		_dear_again(k)
	return true


## The next square of the kept set outward from the first player, in rings, that is not fresh,
## not built and outside every disc; null when there is none (or a few hundred squares walked).
func _next_ring(shells: Array):
	var centre: Vector2i = city.cell_of(shells[0][0])
	if _ring_at == Vector2i.MAX or (centre - _ring_at).length_squared() > 4:
		_ring_at = centre
		passed.clear()                       # (the player has moved on: what was passed over has another chance)
		_only.clear()
		_faded.clear()
		_tried.clear()
		_walks = 0
		_ring = 0
		_ring_i = 0
	var walked := 0
	var last := _ring_last if _rings() <= 0 else mini(_ring_last, _rings())   # (item 442: no further than STREAM.idle_rings round the player)
	while walked < 400 and _ring <= last:
		var k := _ring_square(_ring_at, _ring, _ring_i)
		_ring_i += 1
		if _ring_i >= maxi(1, 8 * _ring):
			_ring += 1
			_ring_i = 0
		walked += 1
		if not kept_set.has(k) or done.has(k) or passed.has(k) or saving.has(k) or not _only.is_empty() and not _only.has(k):
			continue
		var cell = city.cell_at(k)
		if cell == null or cell["root"] != null or cell.has("building") or cell.has("waking"):
			continue
		var inside := false
		for sh: Array in shells:
			if city._cell_gap(k, sh[0]) <= float(sh[1]) + city.cell_size:
				inside = true
				break
		if inside:
			continue
		return k
	if _ring > last and not passed.is_empty() and _walks < AGAIN:
		_only = passed.duplicate()           # (one passed over early on, before its kind was measured afresh: the rings once more, for those alone)
		passed.clear()
		_walks += 1
		_ring = 0
		_ring_i = 0
	return null


## Square i of ring r round c (ring 0 is c itself; ring r has 8r squares).
static func _ring_square(c: Vector2i, r: int, i: int) -> Vector2i:
	if r == 0:
		return c
	var side := 2 * r
	var s := i / side
	var o := i % side
	match s:
		0: return c + Vector2i(-r + o, -r)
		1: return c + Vector2i(r, -r + o)
		2: return c + Vector2i(r - o, r)
		_: return c + Vector2i(-r, r - o)


func summary() -> String:
	return "BAKE AHEAD: %s; world part %.1f ms; title: %d dear squares (%d baked, %d fresh, %d the loader's, %d refused), %d stamps worked out, %.1f ms over %d frames (most %.1f); idle: %d pieces, %d squares baked, %d checked fresh, %d let go half built, %d long pieces let through, %d squares passed over, %.1f ms (most %.2f, %s); the stage at the end: %s" % [str(stats["started_in"]), stats["world_ms"], stats["dear"], stats["dear_baked"], stats["dear_fresh"], stats["dear_loader"], stats["dear_refused"], stats["stamped"], stats["title_ms"], stats["title_frames"], stats["title_most"], stats["idle_pieces"], stats["idle_baked"], stats["idle_fresh"], int(stats.get("idle_dropped", 0)), int(stats.get("let_through", 0)), int(stats.get("passed_over", 0)), stats["idle_ms"], stats["idle_most"], str(stats["idle_most_at"]), stage]
