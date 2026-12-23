extends Node
## Development tool and check (item 160): the helicopter's frame rate, flown over the city.
##     -- --port=24601 --host --heliframes --map=base:region        (in a window: a frame needs drawing)
## walaby, 2026-12-07, playing: "framerate is still uneven when flying in the air, specifically in
## the helicopter. airspeed doesnt seem to make a difference".
##
## The player is put at the controls of a real base:helicopter, held still in its own physics and
## moved by the script (as tools/ahead.gd's A5 does), so the same flight is flown every run: the
## rotor turns, its sound plays, the player's own camera follows it, and the city is built, kept and
## put away under it as for a player flying. People, traffic and police stay as the game has them.
## The flight (the standard one, FLIGHT below): at three places (the dense middle of the city, the
## mill and the quarry), after the city round the arrival has been built (not logged), a hover and
## straight runs at 20, 40 and 80 m/s, 30, 100 and 300 m above the ground, with climbs between.
## Vsync is off and the frame rate capped at 60, so a frame's time is the game's work, never a wait
## for the screen: a frame over 16.7 ms is a frame the game took too long over.
##
## (--heliframes-only=oxgate also writes where the craft was, x and z: heli_frames_read.py --x=FROM,TO reads one block's seconds.)
## Every frame is written to .test/heliframes/<out>.csv (--heliframes-out=NAME, default "flight"):
## the leg, the speed and height, the frame's time and its parts (tools/frame_marks.gd), shaders
## built that frame, things in view and draw calls, and what the city did that frame (squares asked
## for and waiting, built, freed, woken, put to sleep, read from their files, middle tiles put in,
## the far view's time, nodes made or freed, the events raised). Every frame over 25 ms is printed
## as a SPIKE line with all of that. One HELI line per leg (mean, worst, frames over 25 and 33 ms),
## then one for each place and height, and the end:
##     HELIFRAMES: PASS (no frame over 33 ms in the flight)         or FAIL (n frames over 33 ms ...)
## --heliframes-fault=stall makes one frame in the middle's 80 m/s run take 40 ms (a busy wait in a
## script): the check must FAIL (the proof that it can).
## --heliframes-uncapped takes the 60 a second cap off, so that a frame already under 16.7 ms still shows what it gains.
## --heliframes-legs=N flies only the first N legs (a quick look).
## --heliframes-only=ring --map=base:region follows the closed motorway at 80 m/s
## and 150 m above sea level. Each kilometre is a leg. The final CSV columns
## give metres round, x, z and shot. --heliframes-fault=route must fail.
## --heliframes-cine adds the cinematic view. Compare like camera modes.

const FrameMarks := preload("res://tools/frame_marks.gd")
const KIND := "base:helicopter"
const LIMIT_MS := 33.0
const SPIKE_MS := 25.0
const CLIMB := 25.0                 # m/s up or down between heights (not a teleport: the city sees a mover)
const PLACES := {
	"middle": [Vector3(-1800.0, 0.0, -550.0), Vector3(1.0, 0.0, 0.0)],
	"mill": [Vector3(-6400.0, 0.0, -6300.0), Vector3(0.0, 0.0, -1.0)],
	"quarry": [Vector3(7000.0, 0.0, 5400.0), Vector3(1.0, 0.0, 0.0)],
	# Item 652, --heliframes-only=downtown --map=base:region: walaby's 0.722 route over the offices
	# squares, where his solo host froze 2.6, 2.6, 12.2 and 20.5 s, flown at his speed and height.
	"downtown": [Vector3(100.0, 0.0, -450.0), Vector3(-0.71, 0.0, -0.70)],
	# --heliframes-only=oxgate --map=base:region: along Oxgate's Main Street from its east end to the river, 1,500 m, and back,
	# to compare its buildings with the painted ones (walaby, 2026-12-22: "fly a helicopter thru it").
	"oxgate": [Vector3(-6550.0, 0.0, 7950.0), Vector3(-1.0, 0.0, 0.0)],
	# --heliframes-only=flats --map=base:region: over Oxgate's flats, 1,200 m of small houses either side (tools/oxgate_painted.py), and back.
	"flats": [Vector3(-7950.0, 0.0, 8750.0), Vector3(0.0, 0.0, 1.0)],
}
## [place, name, speed m/s, height above the ground m, seconds, "back" when it turns round first]. A leg whose place differs from the
## one before is flown from that place's start after the city there is built; otherwise it goes on
## from where the last ended, climbing or descending at CLIMB to its height first (logged as a climb).
const FLIGHT := [
	["middle", "hover 100", 0.0, 100.0, 6.0],
	["middle", "20 at 30", 20.0, 30.0, 8.0],
	["middle", "40 at 100", 40.0, 100.0, 8.0],
	["middle", "80 at 300", 80.0, 300.0, 10.0],
	["middle", "hover 300", 0.0, 300.0, 6.0],
	["middle", "80 at 30", 80.0, 30.0, 8.0],
	["mill", "hover 100", 0.0, 100.0, 6.0],
	["mill", "40 at 30", 40.0, 30.0, 8.0],
	["mill", "80 at 300", 80.0, 300.0, 8.0],
	["quarry", "hover 100", 0.0, 100.0, 6.0],
	["quarry", "40 at 30", 40.0, 30.0, 8.0],
	["quarry", "80 at 300", 80.0, 300.0, 8.0],
	["downtown", "31 at 46", 31.0, 46.0, 22.0],
	["downtown", "hover 46", 0.0, 46.0, 6.0],
	["oxgate", "20 at 30", 20.0, 30.0, 75.0],
	["oxgate", "40 at 100", 40.0, 100.0, 37.5, "back"],
	["flats", "20 at 30", 20.0, 30.0, 60.0],
	["flats", "40 at 100", 40.0, 100.0, 30.0, "back"],
]
## A mark put after each of main's children: nodes of one process priority run in tree order, so the
## time between two marks is the subtree between them (its _process, and apart its _physics_process).
class Mark extends Node:
	var at := 0                     # this frame's _process, microseconds
	var phys := 0                   # this frame's physics steps: the time from the mark before, added up
	var last_phys := 0
	func _process(_d: float) -> void:
		at = Time.get_ticks_usec()
	func _physics_process(_d: float) -> void:
		last_phys = Time.get_ticks_usec()


const CITY_KEYS := ["loads", "unloads", "freed", "wakes", "sleeps", "pieces", "read", "kept", "jobs", "restored", "stale"]

var main: Node
var city: Node
var marks: Node
var craft: Node3D
var at := Vector3.ZERO
var heading := Vector3.RIGHT
var leg := ""
var speed := 0.0
var up := 0.0
var logging := false
var fault := ""
var legs_max := 999
var out := "flight"
var replay := ""                    # --heliframes-replay=<a play log's lines>: a player's own flight flown again (item 652)
var only := ""                      # --heliframes-only=quarry: that place's legs alone (a look, not the check)
var _lap_error := ""
var _lap_camera := false
var _lap_m := 0.0
var _traffic_ms: Array = []        # each leg's traffic driving, ms a physics step (item 654)
var mean_limit := 0.0              # --heliframes-mean=22: also a HELIMEAN verdict on the flight's mean frame (item 654)
var put_off_least := 0.0           # --heliframes-putoff=40: and the traffic's decisions put off, at least this % of its cars' steps
var put_max := 0.0                 # --heliframes-putmax=12: and no step spends more than this many ms putting walkers out (item 653)
var _put_flight := [0, 0, 0.0, 0.0]   # item 653, run 2: in the flight's legs only: steps that put walkers, walkers put, the worst step's whole put (ms); and the worst before the flight (loading)
var _put_off := [0.0, 0.0]         # decisions put off, cars' steps, over the flight
var _legs: Dictionary = {}          # item 654, run 2: leg -> [frames, mean ms, p99 ms, moving cars a step]
var _beats := ""                    # item 654, run 2: the far beat's decisions in 60 steps, "" until probed
const BEATS_WANT := {"straight": 15, "junction": 30, "near": 60}
const MOVING_LEAST := 3.0           # the moving leg's traffic: at least this many cars at over 2 m/s, a step, on average
var worst_max := 0.0               # --heliframes-worst=70: and HELIPUT needs no frame of the flight over this (item 653's done-line)
var crowd_mult := 0.0              # --heliframes-crowd=2: the walkers' rule times this as the first leg begins, so the flight has a street to fill (item 653, run 2)
var quiet: Array = []               # --heliframes-quiet=people,traffic,police: those rules set to 0 (to find whose a cost is)
var _file: FileAccess
var _prev_city: Dictionary = {}
var _prev_hooks: Dictionary = {}
var _prev_puts := 0
var _prev_far := 0.0
var _prev_nodes := 0
var _prev_step := 0
var _prev_bake := [0, 0.0]
var _t0 := 0
var _rows: Array = []               # [place, leg, height, total ms]
var _spike_lines := PackedStringArray()
var _over := 0
var _faulted := false
var _prio: Array = []               # marks at priority 1 and 999999: what runs after every priority-0 node
var _marks: Array = []              # [Mark, the name of the subtree before it]
var _sub: Dictionary = {}           # subtree -> [ms in _process summed over the flight, in physics]
var _first: Node                    # a mark before everything (priority 0, first child)


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--heliframes-fault="):
			fault = a.get_slice("=", 1)
		elif a.begins_with("--heliframes-legs="):
			legs_max = int(a.get_slice("=", 1))
		elif a.begins_with("--heliframes-out="):
			out = a.get_slice("=", 1)
		elif a.begins_with("--heliframes-only="):
			only = a.get_slice("=", 1)
		elif a.begins_with("--heliframes-replay="):
			replay = a.get_slice("=", 1)
		elif a.begins_with("--heliframes-mean="):
			mean_limit = float(a.get_slice("=", 1))
		elif a.begins_with("--heliframes-putmax="):
			put_max = float(a.get_slice("=", 1))
		elif a.begins_with("--heliframes-putoff="):
			put_off_least = float(a.get_slice("=", 1))
		elif a.begins_with("--heliframes-worst="):
			worst_max = float(a.get_slice("=", 1))
		elif a.begins_with("--heliframes-crowd="):
			crowd_mult = float(a.get_slice("=", 1))
		elif a.begins_with("--heliframes-quiet="):
			quiet = a.get_slice("=", 1).split(",")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	city = main.city
	for q in quiet:
		var rule: String = {"people": "base:pedestrians", "traffic": "base:traffic", "police": "base:police"}.get(q, "")
		if rule != "":
			Rules.set_value(rule, 0)
			print("HELI quiet: %s set to 0" % rule)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0 if "--heliframes-uncapped" in OS.get_cmdline_user_args() else 60
	marks = FrameMarks.new()
	add_child(marks)
	process_priority = -999999          # (after FrameMarks' first half: the frame before is closed, the marks still hold its times)
	process_physics_priority = -999999
	_first = Mark.new()
	_first.name = "HeliMarkFirst"
	main.add_child(_first)
	main.move_child(_first, 0)
	_mark_all()
	for pr in [1, 999999]:
		var pm := Mark.new()
		pm.name = "HeliMarkPrio%d" % pr
		pm.process_priority = pr
		pm.process_physics_priority = pr
		add_child(pm)
		_prio.append(pm)
	var others: Array = []
	for c: Node in get_tree().root.get_children():
		if c != main:
			others.append(str(c.name))
	print("HELI marks after %d of main's children; the root's other children: %s" % [_marks.size(), ", ".join(others)])
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/heliframes"))
	_file = FileAccess.open("res://.test/heliframes/%s.csv" % out, FileAccess.WRITE)
	var extra := ",distance_m,x,z,shot" if only == "ring" else ",x,z,triangles" if only in ["oxgate", "flats"] else ""
	_file.store_line("t,place,leg,speed,height,total,physics_scripts,physics_engine,scripts,tidying,drawing,draw_setup,draw_cpu,draw_gpu,shaders,objects,calls,to_build,%s,middle_puts,far_ms,nodes,city_ms,weather_ms,bake_pieces,bake_ms,subtrees,events" % ",".join(CITY_KEYS) + extra)
	print("HELI: window %s, driver %s, adapter %s, MSAA %d, shadow distance %.0f m, camera clip %.0f m" % [
		str(get_viewport().get_visible_rect().size), RenderingServer.get_current_rendering_driver_name(), RenderingServer.get_video_adapter_name(),
		get_viewport().msaa_3d, main.sun.directional_shadow_max_distance, main.local_player().cam.far if main.local_player().cam else -1.0])
	if replay != "":
		await _replay()
		logging = false
		_file.close()
		_report()
		main.quit_quietly()
		return
	if only == "ring":
		await _ring_lap()
		logging = false
		_file.close()
		_report()
		main.quit_quietly()
		return
	var place := ""
	var n := 0
	for l: Array in FLIGHT:
		n += 1
		if n > legs_max:
			break
		if only != "" and l[0] != only:
			continue
		if only == "" and l[0] in ["downtown", "oxgate", "flats"]:     # (item 652: a look on request, not part of the check)
			continue
		if l[0] != place:
			place = l[0]
			if not await _arrive(place, float(l[3])):
				return
		if l.size() > 5:
			heading = -heading
		await _climb(place, float(l[3]))
		await _fly(place, l[1], float(l[2]), float(l[3]), float(l[4]))
	logging = false
	_file.close()
	_report()
	main.quit_quietly()


var _phys_acc: Dictionary = {}     # subtree -> microseconds in this frame's physics steps so far


var _my_phys := 0                   # when this step's scripts began (this node runs first): the step's "before main" is from here to the first mark
var _my_at := 0                     # the same for _process, last frame
var _phys_prev: Dictionary = {}     # the physics marks of the frame not yet closed by the meter
var _meter_prev := 0.0
var _shown_msg := ""
var _shown_prev := 0                # trains made near this machine's player (core/trains.gd shown)
var _meter_phys := 0                # microseconds the frame meter (tools/frame_marks.gd) took in this frame's physics steps
var _meter_proc := 0                # ...and at the start of its _process
var _last_proc_sum := 0.0           # this frame's subtrees added up (_process; physics)
var _last_phys_sum := 0.0


func _physics_process(_d: float) -> void:
	var now := Time.get_ticks_usec()
	if marks != null and marks._p0 > 0 and now >= marks._p0:
		_meter_phys += now - marks._p0            # the frame meter's own closing of the frame before (it reads the renderer's counters)
	_add_phys()
	_my_phys = Time.get_ticks_usec()


## The physics step before: each subtree's share, from its mark's time less the mark before it.
func _add_phys() -> void:
	if _first == null or _first.last_phys == 0:
		return
	var prev: int = _first.last_phys
	if _my_phys > 0 and prev >= _my_phys:
		_phys_acc["before main (trains, autoloads)"] = int(_phys_acc.get("before main (trains, autoloads)", 0)) + prev - _my_phys
	for m: Array in _marks:
		var t: int = m[0].last_phys
		if t >= prev:
			_phys_acc[m[1]] = int(_phys_acc.get(m[1], 0)) + t - prev
			prev = t
	for i in _prio.size():
		var t: int = _prio[i].last_phys
		if t >= prev:
			var nm: String = ["after main's tree, priority 0 to 1", "priority 1 to the end"][i]
			_phys_acc[nm] = int(_phys_acc.get(nm, 0)) + t - prev
			prev = t
	_first.last_phys = 0


## This frame's subtrees over 2 ms, the largest first, and their sum into _sub.
func _subtrees() -> String:
	var out: Array = []
	var prev: int = _first.at
	_last_proc_sum = 0.0
	_last_phys_sum = 0.0
	for k in _phys_acc:
		_last_phys_sum += int(_phys_acc[k]) / 1000.0
	if _my_at > 0 and prev >= _my_at:
		var b := (prev - _my_at) / 1000.0
		var bp: float = int(_phys_acc.get("before main (trains, autoloads)", 0)) / 1000.0
		var bn := "before main (trains, autoloads)"
		if not _sub.has(bn):
			_sub[bn] = [0.0, 0.0, 0.0, 0.0]
		_sub[bn][0] += b
		_sub[bn][1] += bp
		_sub[bn][2] = maxf(_sub[bn][2], b)
		_sub[bn][3] = maxf(_sub[bn][3], bp)
		_last_proc_sum += b
		if b >= 2.0:
			out.append([b, "%s %.1f" % [bn, b]])
		if bp >= 2.0:
			out.append([bp, "%s (physics) %.1f" % [bn, bp]])
	for m: Array in _marks:
		var t: int = m[0].at
		if t < prev:
			continue
		var ms := (t - prev) / 1000.0
		prev = t
		_last_proc_sum += ms
		var name: String = m[1]
		var ph: float = int(_phys_acc.get(name, 0)) / 1000.0
		if not _sub.has(name):
			_sub[name] = [0.0, 0.0, 0.0, 0.0]
		_sub[name][0] += ms
		_sub[name][1] += ph
		_sub[name][2] = maxf(_sub[name][2], ms)
		_sub[name][3] = maxf(_sub[name][3], ph)
		if ms >= 2.0:
			out.append([ms, "%s %.1f" % [name, ms]])
		if ph >= 2.0:
			out.append([ph, "%s (physics) %.1f" % [name, ph]])
	for nm in ["after main's tree, priority 0 to 1", "priority 1 to the end"]:
		var pp: float = int(_phys_acc.get(nm, 0)) / 1000.0
		if pp >= 2.0:
			out.append([pp, "%s (physics) %.1f" % [nm, pp]])
	_phys_acc.clear()
	out.sort()
	out.reverse()
	return ", ".join(out.map(func(o): return o[1]))


## A mark after each of main's children that has none yet (children made later, too: called again
## every second), and _marks put back in tree order.
func _mark_all() -> void:
	var kids: Array = main.get_children()
	for i in kids.size():
		var c: Node = kids[i]
		if c is Mark:
			continue
		if i + 1 < kids.size() and kids[i + 1] is Mark and kids[i + 1] != _first:
			continue
		var mk := Mark.new()
		mk.name = "HeliMark"
		mk.set_meta("of", str(c.name))
		main.add_child(mk)
		main.move_child(mk, c.get_index() + 1)
	_marks.clear()
	for c: Node in main.get_children():
		if c is Mark and c != _first:
			_marks.append([c, str(c.get_meta("of", "?"))])


## The helicopter put at a place's start, the player in it, and the city round it built (not logged).
func _arrive(place: String, height: float, start: Array = []) -> bool:
	logging = false
	var p: Array = PLACES[place] if start.is_empty() else start
	heading = p[1]
	at = p[0]
	at.y = city.height(at.x, at.z) + height
	var me: Node3D = main.local_player()
	if craft == null:
		craft = main.spawn_entity({"id": KIND, "xform": Transform3D(Basis.looking_at(-heading), at)})
		if craft == null:
			print("HELIFRAMES: FAIL (no helicopter could be made)")
			main.quit_quietly()
			return false
		craft.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
		craft.freeze = true
		me.set_physics_process(true)
		me.pending_vehicle = craft
		craft.request_enter()
	craft.global_transform = Transform3D(Basis.looking_at(-heading), at)
	for i in 10:
		await get_tree().physics_frame
		craft.global_position = at
	city.refresh(false, true)
	# Built: the queue empty for a second (it fills at the city's next refresh, so a second first).
	var began := Time.get_ticks_msec()
	var calm := 0
	while Time.get_ticks_msec() - began < 90000 and calm < 60:
		await get_tree().process_frame
		craft.global_position = at
		calm = calm + 1 if city._to_build.is_empty() and Time.get_ticks_msec() - began > 1000 else 0
	var aboard: bool = me.get("in_car") == true and me.get("vehicle") == craft
	print("HELI arrived at %s (%.0f, %.0f): %d squares loaded, %d waiting, after %.1f s; the player at the controls: %s" % [
		place, at.x, at.z, city.loaded_count(), city._to_build.size(), (Time.get_ticks_msec() - began) / 1000.0, str(aboard)])
	if not aboard:
		print("HELIFRAMES: FAIL (the player is not at the helicopter's controls)")
		main.quit_quietly()
		return false
	up = height
	_snap()
	logging = true
	return true


func _climb(place: String, height: float) -> void:
	var want := height
	leg = "climb to %.0f" % height
	speed = 0.0
	while true:
		var ground: float = city.height(at.x, at.z)
		var now := at.y - ground
		if absf(now - want) < 0.5:
			break
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		at.y = ground + move_toward(now, want, CLIMB * dt)
		up = at.y - ground
		craft.global_position = at


func _ring_lap() -> void:
	var route := Curve3D.new()
	for way: Dictionary in main.map.get("ways", []):
		if way.get("name") == "ring" and way.get("kind") == "motorway" and way.get("closed", false):
			for point: Array in way["run"]:
				route.add_point(Vector3(point[0], 150.0, point[1]))
			break
	if route.point_count < 3 or fault == "route":
		_lap_error = "missing closed ring motorway"
		return
	var first := route.get_point_position(0)
	route.add_point(first)
	var length := route.get_baked_length()
	var forward := (route.get_point_position(1) - first).normalized()
	if not await _arrive("ring", first.y - city.height(first.x, first.z), [first, forward]):
		_lap_error = "could not board"
		return
	var pilot: Node = main.local_player()
	_lap_camera = OS.get_cmdline_user_args().has("--heliframes-cine")
	if _lap_camera:
		pilot.first_person = true
		var view := InputEventAction.new()
		view.action = "view"
		view.pressed = true
		pilot._unhandled_input(view)
	speed = 80.0
	var distance := 0.0
	var peak := 0
	var worst := 0.0
	var spot := first
	var cine = pilot.get("_cine")
	while distance < length:
		await get_tree().physics_frame
		if not is_instance_valid(craft) or pilot.vehicle != craft or craft.wrecked:
			_lap_error = "lost helicopter or pilot"
			break
		if _lap_camera and (not pilot.cine_on() or not cine.cam.current):
			_lap_error = "cinematic camera dropped"
			break
		distance = minf(length, distance + speed * get_physics_process_delta_time())
		at = route.sample_baked(distance)
		heading = (route.sample_baked(fposmod(distance + 12.0, length)) - at).normalized()
		up = at.y - city.height(at.x, at.z)
		craft.global_transform = Transform3D(Basis.looking_at(-heading), at)
		_lap_m = distance
		leg = "km %02d" % floori(distance / 1000.0)
		peak = maxi(peak, city._to_build.size())
		if not _rows.is_empty() and _rows[-1][3] > worst:
			worst = _rows[-1][3]
			spot = at
	if _lap_error.is_empty() and craft.global_position.distance_to(first) > 1.0:
		_lap_error = "missed the finish"
	print("LAP %.0f/%.0f m, peak queue %d, worst %.1f ms near %s, cuts %d" % [
		distance, length, peak, worst, spot, cine.stats.cuts if _lap_camera and cine != null else 0])


## Item 652: a player's flight flown again from their play log (user://playlog_<date>.txt, one line a
## second: the time, then key=value fields; x, z, h are where they were, h the height above the sea, and
## hour the game's hour). The craft goes along the line between each second's places, at the game's own
## pace, and the hour is set from the log each second (the clock itself held), as their clock moved it.
## Each frame's leg is the log's time, so a SPIKE line says which of their seconds it was. A line on
## foot puts the craft on the ground where they stood. --heliframes-replay=<file>[,from,to] (times as
## the log writes them) flies part of it.
func _replay() -> void:
	var parts := replay.split(",")
	var text := FileAccess.get_file_as_string(parts[0])
	var from := parts[1] if parts.size() > 1 else ""
	var to := parts[2] if parts.size() > 2 else "99"
	var pts: Array = []           # [time, Vector3, hour]
	for line in text.split("\n", false):
		var f := line.strip_edges().split("\t")
		if f.size() < 4 or f[0] < from or f[0] > to:
			continue
		var v := {}
		for kv in f.slice(1):
			v[kv.get_slice("=", 0)] = kv.get_slice("=", 1)
		if not v.has("x") or not v.has("z"):
			continue
		pts.append([f[0], Vector3(float(v["x"]), float(v.get("h", "0")), float(v["z"])), float(v.get("hour", "-1"))])
	if pts.size() < 2:
		print("HELIFRAMES: FAIL (no flight in %s)" % replay)
		return
	Rules.set_value("base:day_length", 0.0)
	var first: Vector3 = pts[0][1]
	var ahead: Vector3 = (pts[1][1] - first) * Vector3(1, 0, 1)
	if ahead.length() < 0.1:
		ahead = Vector3(0, 0, -1)
	if not await _arrive("replay", maxf(first.y - city.height(first.x, first.z), 2.0), [first, ahead.normalized()]):
		return
	var t := 0.0
	var i := 0
	print("REPLAY %d seconds of %s, from %s to %s" % [pts.size(), parts[0].get_file(), pts[0][0], pts[-1][0]])
	while i < pts.size() - 1:
		await get_tree().physics_frame
		if not is_instance_valid(craft):
			print("REPLAY: the helicopter was lost at %s" % pts[i][0])
			return
		t += get_physics_process_delta_time()
		while t >= 1.0 and i < pts.size() - 1:
			t -= 1.0
			i += 1
			if float(pts[i][2]) >= 0.0:
				Rules.set_value("base:time_of_day", float(pts[i][2]))
		if i >= pts.size() - 1:
			break
		var a: Vector3 = pts[i][1]
		var b: Vector3 = pts[i + 1][1]
		var pos := a.lerp(b, t)
		pos.y = maxf(pos.y, city.height(pos.x, pos.z) + 1.5)
		var flat := (b - a) * Vector3(1, 0, 1)
		if flat.length() > 0.3:
			heading = flat.normalized()
		speed = (b - a).length()
		at = pos
		up = pos.y - city.height(pos.x, pos.z)
		leg = str(pts[i][0])
		craft.global_transform = Transform3D(Basis.looking_at(-heading), at)
	var worst := {}
	for r in _rows:
		if float(r[3]) > float(worst.get(r[1], 0.0)):
			worst[r[1]] = float(r[3])
	var big: Array = worst.keys().filter(func(k): return worst[k] > 500.0)
	print("REPLAY frames over 500 ms at: %s" % (", ".join(big.map(func(k): return "%s %.0f ms" % [k, worst[k]])) if not big.is_empty() else "none"))


func _fly(place: String, name: String, v: float, height: float, secs: float) -> void:
	leg = name
	speed = v
	var gone := 0.0
	var first := _rows.size()
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	if crowd_mult > 0.0 and _legs.is_empty():      # item 653, run 2: a host turning the walkers up as the flight begins, as the
		# PC's 5 and 6 a batch over Oxgate: without it the Mac's streets are one or two short a tick, and no batch to spread
		var was := int(Rules.get_value("base:pedestrians", 0))
		Rules.set_value("base:pedestrians", roundi(was * crowd_mult))
		print("HELI crowd: base:pedestrians %d -> %d as the flight begins" % [was, roundi(was * crowd_mult)])
	if amb != null:      # item 653, run 2: the worst put is the flight's own, not the loading's 12 at a time
		_put_flight[3] = maxf(_put_flight[3], float(amb.stats.get("put_worst_ms", 0.0)))
		amb.stats["put_worst_ms"] = 0.0
		amb.stats["keep_worst_ms"] = 0.0
	var st0: Dictionary = amb.stats.duplicate() if amb != null else {}
	var cars_seen := 0
	var steps := 0
	var moving := 0
	if amb != null and mean_limit > 0.0 and _beats == "":
		_beats = _probe_beats(amb)
	while gone < secs:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		gone += dt
		steps += 1
		if amb != null:
			cars_seen += amb.cars.size()
			for c in amb.cars:
				if is_instance_valid(c["node"]) and c["node"] is RigidBody3D and (c["node"] as RigidBody3D).linear_velocity.length() > 2.0:
					moving += 1
		at += heading * v * dt
		at.y = city.height(at.x, at.z) + height
		up = height
		craft.global_transform = Transform3D(Basis.looking_at(-heading), at)
		if fault == "stall" and not _faulted and place == "middle" and name == "80 at 300" and gone > secs * 0.5:
			_faulted = true
			var t := Time.get_ticks_usec()
			while Time.get_ticks_usec() - t < 40000:
				pass
	var mine := _rows.slice(first).filter(func(r): return r[1] == name and r[0] == place)
	var ms: Array = mine.map(func(r): return r[3])
	print("HELI %s %s: %s" % [place, name, _sum(ms)])
	var ms_sorted: Array = ms.duplicate()
	ms_sorted.sort()
	var leg_total := 0.0
	for x: float in ms:
		leg_total += x
	var p99: float = float(ms_sorted[mini(ms_sorted.size() - 1, int(ms_sorted.size() * 0.99))]) if not ms.is_empty() else 0.0
	_legs[place + " " + name] = [ms.size(), leg_total / maxf(1.0, ms.size()), p99, float(moving) / maxi(1, steps)]
	if amb != null and steps > 0:      # item 654: what the traffic's own driving cost, a physics step, on this leg
		var st: Dictionary = amb.stats
		var d := func(k: String) -> float: return float(st.get(k, 0)) - float(st0.get(k, 0))
		var drive_ms: float = d.call("drive_ms") / maxf(1.0, d.call("drive_steps"))
		_traffic_ms.append(drive_ms)
		_put_off[0] += d.call("think_skipped")
		_put_flight[0] += int(d.call("put_steps"))
		_put_flight[1] += int(d.call("put_added"))
		_put_flight[2] = maxf(_put_flight[2], float(st.get("put_worst_ms", 0.0)))
		print("HELI walkers %s %s: %d put in %d steps, the worst step %.1f ms putting them out" % [place, name, int(d.call("put_added")), int(d.call("put_steps")), float(st.get("put_worst_ms", 0.0))])
		print("HELI keeping %s %s: the worst half-second keeping %.1f ms: %s; the walking network built %d times, in %d steps at most" % [place, name, float(st.get("keep_worst_ms", 0.0)), str(st.get("keep_worst", "")), int(d.call("walk_net_builds")), int(st.get("walk_net_slices", 0))])
		_put_off[1] += float(cars_seen)
		print("HELI traffic %s %s: driving %.3f ms a step, keeping %.1f ms in all, %.1f cars, %d decisions put off (%.0f%% of the cars' steps)" % [place, name, drive_ms, d.call("keep_ms"), float(cars_seen) / steps, int(d.call("think_skipped")), 100.0 * d.call("think_skipped") / maxf(1.0, cars_seen)])


func _sum(ms: Array) -> String:
	if ms.is_empty():
		return "no frames"
	var s := 0.0
	var worst := 0.0
	var o25 := 0
	var o33 := 0
	for x: float in ms:
		s += x
		worst = maxf(worst, x)
		o25 += 1 if x > SPIKE_MS else 0
		o33 += 1 if x > LIMIT_MS else 0
	return "%d frames, mean %.1f ms, worst %.1f ms, %d over 25 ms, %d over 33 ms" % [ms.size(), s / ms.size(), worst, o25, o33]


## A city counter as one number (some are tallies by kind: their sum).
func _num(v) -> int:
	if v is int or v is float:
		return int(v)
	var n := 0
	if v is Dictionary:
		for k in v:
			n += _num(v[k])
	return n


## What the city has done so far, to be taken from the next frame's.
func _snap() -> void:
	for k in CITY_KEYS:
		_prev_city[k] = _num(city.stats.get(k, 0))
	_prev_hooks = Hooks.counts.duplicate()
	_prev_puts = int(city.middle.get("puts", 0)) if not city.middle.is_empty() else 0
	_prev_far = float(city.stats.get("far_view_ms", 0.0)) + float(city.stats.get("far_country_ms", 0.0)) + float(city.stats.get("far_ways_ms", 0.0))
	_prev_nodes = int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
	_prev_step = int(city.stats.get("step_usec", 0))
	_prev_bake = _bake()


## The idle bake's pieces and milliseconds so far (core/bake_ahead.gd: in play, while every player is slower than idle_speed).
func _bake() -> Array:
	var b: Node = city.bake_ahead
	if b == null:
		return [0, 0.0]
	return [int(b.stats.get("idle_pieces", 0)), float(b.stats.get("idle_ms", 0.0))]


func _process(_delta: float) -> void:
	var now0 := Time.get_ticks_usec()
	if marks != null and marks._f0 > 0 and now0 >= marks._f0:
		_meter_proc = now0 - marks._f0
	_add_phys()
	if not logging or marks == null or marks.frames.is_empty():
		_phys_acc.clear()
		_my_at = Time.get_ticks_usec()
		return
	# This frame's physics marks belong to this frame, which frame_marks closes (frames[-1]) only next
	# frame: they are kept a frame and reported with it (and so is the meter's closing of it).
	var cur: Dictionary = _phys_acc.duplicate()
	_phys_acc = _phys_prev
	_phys_prev = cur
	var subs := _subtrees()
	if Engine.get_process_frames() % 60 == 0:
		_mark_all()
	var f: Dictionary = marks.frames[-1]
	var meter := _meter_prev
	_meter_prev = (_meter_phys + _meter_proc) / 1000.0
	_meter_phys = 0
	_meter_proc = 0
	var rest_p: float = float(f["scripts"]) - _last_proc_sum - (meter if int(f["steps"]) == 0 else 0.0)
	var rest_ph: float = float(f["physics_scripts"]) - _last_phys_sum - (meter if int(f["steps"]) > 0 else 0.0)
	if meter >= 2.0:
		subs += (", " if subs != "" else "") + "the frame meter itself %.1f" % meter
	var tr: Node = main.get("trains")
	var shown: int = (tr.shown as Dictionary).size() if tr != null else 0
	if _shown_msg != "":
		subs += (", " if subs != "" else "") + _shown_msg       # (made in the physics of the frame this row is)
	_shown_msg = "trains near: %d to %d" % [_shown_prev, shown] if shown != _shown_prev else ""
	_shown_prev = shown
	var rn := "outside the marks (after main's last child, or outside main)"
	if not _sub.has(rn):
		_sub[rn] = [0.0, 0.0, 0.0, 0.0]
	_sub[rn][0] += maxf(rest_p, 0.0)
	_sub[rn][1] += maxf(rest_ph, 0.0)
	_sub[rn][2] = maxf(_sub[rn][2], rest_p)
	_sub[rn][3] = maxf(_sub[rn][3], rest_ph)
	if rest_p >= 2.0:
		subs += (", " if subs != "" else "") + "outside the marks %.1f" % rest_p
	if rest_ph >= 2.0:
		subs += (", " if subs != "" else "") + "outside the marks (physics) %.1f" % rest_ph
	var cols: Array = []
	var did: Array = []
	for k in CITY_KEYS:
		var d: int = _num(city.stats.get(k, 0)) - int(_prev_city.get(k, 0))
		cols.append(str(d))
		if d != 0:
			did.append("%s %d" % [k, d])
	var puts: int = (int(city.middle.get("puts", 0)) if not city.middle.is_empty() else 0) - _prev_puts
	var far: float = float(city.stats.get("far_view_ms", 0.0)) + float(city.stats.get("far_country_ms", 0.0)) + float(city.stats.get("far_ways_ms", 0.0)) - _prev_far
	var nodes: int = int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)) - _prev_nodes
	var city_ms: float = (int(city.stats.get("step_usec", 0)) - _prev_step) / 1000.0      # the city's own steps this frame (refresh, loader, middle)
	var wk: Node = main.get("weather_keeper")
	var weather_ms: float = int(wk.step_usec) / 1000.0 if wk != null else 0.0
	var bk := _bake()
	var bake_pieces: int = int(bk[0]) - int(_prev_bake[0])
	var bake_ms: float = float(bk[1]) - float(_prev_bake[1])
	var events: Array = []
	for k in Hooks.counts:
		var more: int = int(Hooks.counts[k]) - int(_prev_hooks.get(k, 0))
		if more > 0:
			events.append("%s x%d" % [k, more])
	var place := ""
	for p in PLACES:
		if p in ["downtown", "oxgate", "flats"] and only != p:
			continue
		var s: Vector3 = PLACES[p][0]
		if Vector2(at.x - s.x, at.z - s.z).length() < 2500.0:
			place = p
	var extra := ""
	if only == "ring":
		place = "ring"
		var cine = main.local_player().get("_cine")
		var shot: String = cine.shot.get("kind", "none") if _lap_camera and cine != null else "chase"
		extra = ",%.1f,%.1f,%.1f,%s" % [_lap_m, at.x, at.z, shot]
	elif only in ["oxgate", "flats"]:
		extra = ",%.1f,%.1f,%d" % [at.x, at.z, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)]
	var t := (Time.get_ticks_usec() - _t0) / 1000000.0 if _t0 != 0 else 0.0
	if _t0 == 0:
		_t0 = Time.get_ticks_usec()
	_file.store_line("%.3f,%s,%s,%.0f,%.0f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%d,%d,%d,%d,%s,%d,%.2f,%d,%.2f,%.2f,%d,%.2f,%s,%s" % [
		t, place, leg, speed, up, f["total"], f["physics_scripts"], f["physics_engine"], f["scripts"], f["tidying"], f["drawing"],
		f["draw_setup"], f["draw_cpu"], f["draw_gpu"], f["shaders"], f["objects"], f["calls"], city._to_build.size(), ",".join(cols),
		puts, far, nodes, city_ms, weather_ms, bake_pieces, bake_ms, subs.replace(",", ";"), " ".join(events).replace(",", ";")] + extra)
	_rows.append([place, leg, up, float(f["total"])])
	if float(f["total"]) > SPIKE_MS:
		_over += 1 if float(f["total"]) > LIMIT_MS else 0
		_spike_lines.append("SPIKE %s %s (%.0f m/s, %.0f m up): %s; the city's own step %.1f ms, the weather keeper's %.1f ms; the idle bake %d pieces in %.1f ms; the city: %s, %d waiting, %d middle tiles put in, far view %.1f ms, %+d nodes; events: %s; by subtree (ms over 2): %s" % [
			place, leg, speed, up, marks.told(f), city_ms, weather_ms, bake_pieces, bake_ms, ", ".join(did) if not did.is_empty() else "nothing", city._to_build.size(), puts, far, nodes,
			", ".join(events) if not events.is_empty() else "none", subs if subs != "" else "none"])
	_snap()
	_my_at = Time.get_ticks_usec()


func _report() -> void:
	# Console writes can stall long enough to trigger another SPIKE on the next frame.
	var spikes := _spike_lines.size()
	for i in range(0, spikes, 64):
		print("\n".join(_spike_lines.slice(i, i + 64)))
	_spike_lines.clear()
	var by: Dictionary = {}
	for r: Array in _rows:
		for key in ["all", "at " + r[0], "%.0f m up" % r[2] if r[1].begins_with("climb") == false else "climbs"]:
			if not by.has(key):
				by[key] = []
			by[key].append(r[3])
	for key in by:
		print("HELI %s: %s" % [key, _sum(by[key])])
	var names: Array = _sub.keys()
	names.sort_custom(func(a, b): return _sub[a][0] + _sub[a][1] > _sub[b][0] + _sub[b][1])
	var n := maxi(1, _rows.size())
	for name in names.slice(0, 10):
		print("HELI subtree %s: _process %.2f ms a frame (worst %.1f), physics %.2f ms a frame (worst %.1f)" % [name, _sub[name][0] / n, _sub[name][2], _sub[name][1] / n, _sub[name][3]])
	var all: Array = by.get("all", [])
	if mean_limit > 0.0:
		var total := 0.0
		for x: float in all:
			total += x
		var mean := total / maxf(1.0, all.size())
		# (The frame's mean is item 654's measure, on the PC; a Mac draws headless under its 60 a second and hides the
		# traffic's cost under it, so the share of the traffic's decisions put off is held too, the same on any machine.)
		var share: float = 100.0 * _put_off[0] / maxf(1.0, _put_off[1])
		# Item 654, run 2 (Codex): the hover alone, or traffic standing still, must not pass. Every leg of the place is
		# flown with frames (60 at least), the moving leg's cars move, and the far beat makes 15, 30 and 60 decisions.
		var why: Array = []
		for l: Array in FLIGHT:
			if only != "" and l[0] != only:
				continue
			var key: String = l[0] + " " + l[1]
			var got: Array = _legs.get(key, [0, 0.0, 0.0, 0.0])
			print("HELI leg %s: %d frames, mean %.1f ms, p99 %.1f ms, %.1f cars moving a step" % [key, got[0], got[1], got[2], got[3]])
			if int(got[0]) < 60:
				why.append("%s not flown (%d frames)" % [key, got[0]])
			elif float(l[2]) > 0.0 and float(got[3]) < MOVING_LEAST:
				why.append("%s: %.1f cars moving, fewer than %.0f" % [key, got[3], MOVING_LEAST])
		if _beats != "ok":
			why.append("the far beat: " + (_beats if _beats != "" else "not probed"))
		var ok: bool = why.is_empty() and all.size() >= 60 and mean < mean_limit and share >= put_off_least
		print("HELIMEAN: %s (the flight's mean frame %.1f ms over %d frames, the limit %.0f ms; the traffic put off %.0f%% of its decisions, at least %.0f%%%s)" % ["PASS" if ok else "FAIL", mean, all.size(), mean_limit, share, put_off_least, ("; " + ", ".join(why)) if not why.is_empty() else ""])
	if put_max > 0.0:
		# Item 653, run 2 (Codex): counted over the flight's legs only, every put of a step added up, and a flight
		# that puts nobody out (no steps, no walkers) is not a pass.
		var amb: Node = Hooks.get_node_or_null("base_ambient")
		var worst: float = _put_flight[2]
		var put_ok: bool = amb != null and int(_put_flight[0]) > 0 and int(_put_flight[1]) > 0 and worst <= put_max
		var frame_worst := 0.0
		for x: float in all:
			frame_worst = maxf(frame_worst, x)
		var frame_ok: bool = worst_max <= 0.0 or (all.size() >= 60 and frame_worst <= worst_max)
		print("HELIPUT: %s (the worst step putting walkers out %.1f ms in the flight, %d walkers put in %d steps, the limit %.0f ms; %.1f ms the worst before the flight; the flight's worst frame %.1f ms, the limit %s)%s" % ["PASS" if put_ok and frame_ok else "FAIL", worst, int(_put_flight[1]), int(_put_flight[0]), put_max, _put_flight[3], frame_worst, ("%.0f ms" % worst_max) if worst_max > 0.0 else "none", "" if amb != null else " (no ambient)"])
	if not _lap_error.is_empty():
		print("HELIFRAMES: FAIL (", _lap_error, ")")
	elif all.size() < (600 if only == "" else 60):
		print("HELIFRAMES: FAIL (only %d frames logged)" % all.size())
	elif _over > 0:
		print("HELIFRAMES: FAIL (%d frames over %.0f ms in the flight, %d over %.0f ms; the SPIKE lines say what each held)" % [_over, LIMIT_MS, spikes, SPIKE_MS])
	else:
		print("HELIFRAMES: PASS (no frame over %.0f ms in %d frames of the flight; %d over %.0f ms)" % [LIMIT_MS, all.size(), spikes, SPIKE_MS])


## Item 654, run 2: a real car's decisions in 60 steps on the far beat, through ambient.gd's own _thinks_later, with
## the player's distance, its moving and its junction put in by a probe: far on a straight road 15 (think_every2 4),
## far coming to a line 30 (think_every 2), near 60. "ok", or what differed.
func _probe_beats(amb: Node) -> String:
	var v: Node3D = null
	var c0: Dictionary = {}
	for c in amb.cars:
		if is_instance_valid(c["node"]):
			v = c["node"]
			c0 = c
			break
	if v == null:
		return "no car to probe"
	var skipped0 = amb.stats.get("think_skipped", 0)
	var plain: Dictionary = c0.duplicate()
	plain.merge({"back": 0.0, "dodge": 0.0, "round": null, "rage": 0.0, "flee": false, "line": "", "stopping": false,
			"lining": false, "in": null, "over": false, "wait": 0.0}, true)
	var coming: Dictionary = plain.duplicate()
	coming["stopping"] = true
	var far := 100.0
	var road := {"near2": far * far, "moving": true, "to_junction": 1000.0}
	var cases := {
		"straight": [plain, road],
		"junction": [coming, road],
		"near": [plain, {"near2": 10.0 * 10.0, "moving": true, "to_junction": 1000.0}],
	}
	var out: Array = []
	var bad := false
	for name: String in cases:
		var n := 0
		for f in 60:
			var probe: Dictionary = cases[name][1].duplicate()
			probe["frame"] = f
			if not amb._thinks_later(main, cases[name][0].duplicate(), v, 0.0, probe):
				n += 1
		out.append("%s %d (want %d)" % [name, n, BEATS_WANT[name]])
		bad = bad or n != int(BEATS_WANT[name])
	amb.stats["think_skipped"] = skipped0
	print("HELI beats: " + ", ".join(out))
	return ", ".join(out) if bad else "ok"
