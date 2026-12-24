extends RefCounted
## The bodies people are drawn with, kept for the next person of the same shape, and worked out on another thread
## when they can be waited for. One place for every kind of body: today core/human_geometry.gd (load_design, about 20 ms of
## script a new shape). Done as somebody is put down in the street, that is a step of the game that long, some ten times a minute.
##
## A kind of body gives a job: {"key": its name, "work": a static function, and whatever that needs}. The function is called
## with the job, on whichever thread; it reads its files and sets job.out to the design: a Dictionary whose "near" and "far" are
## surface arrays (an Array of Mesh.ARRAY_MAX), and anything else its rig wants. It touches nothing shared and asks nothing
## of the renderer: the meshes are made here, between two frames. An empty job.out is a body that cannot be made (an outfit file
## that is not JSON, a part it lacks): it is said once in the log, by "name", never tried again, and who asked for it wears the plain model.
##     Bodies.ask(job)     has it still to come? begun on another thread if it is new
##     Bodies.now(job)     the design, here and now: the kept one, or waited for, or worked out on the spot
## A new kind (a painted person's skin) needs those two calls and its function, nothing here; tools/body_shapes.gd counts
## every kind that comes through here.

## key -> design; the longest unused comes first. A shape is about 1.1 MB on the card, and no more than `keep` are held
## (human_rig.keep_shapes in the figure's file): beyond that the longest unused goes, but never one somebody is wearing.
static var cache := {}
static var keep := 120
static var making := {}           # key -> its job, on another thread now (which may be writing in it: nothing here does until it is done)
static var _tasks := {}           # key -> that thread's task
static var failed := {}           # key -> true: tried, and cannot be made
static var try_again := false     # made fault (tools/body_shapes.gd, --bodyshapes-break=again): one that cannot be made is tried for ever
static var told := {"made": 0, "again": 0, "again_here": 0, "let_go": 0}      # for tools: shapes made; made again after they were let go, and those of them on the spot; let go
static var _gone := {}            # the keys let go
static var keep_all := false      # made fault (tools/body_shapes.gd, --bodyshapes-break=keepall): none is ever let go
static var _unworn := 0           # what _holders says of a shape nobody wears


static func now(job: Dictionary) -> Dictionary:
	var key: String = job.key
	if cache.has(key):
		var item: Dictionary = cache[key]
		cache.erase(key)               # (to the end of the line: the latest used)
		cache[key] = item
		return item
	if failed.has(key):
		return {}
	if making.has(key):
		return _hand_in(key)
	job.out = {}
	told["again_here"] += int(_gone.has(key))
	(job.work as Callable).call(job)
	return _put_by(job)


## Handed in one a frame, between two frames; now(), asked before that, waits for it.
static func ask(job: Dictionary) -> bool:
	if cache.has(job.key) or failed.has(job.key):
		return false
	if making.has(job.key):
		return true
	var tree := Engine.get_main_loop() as SceneTree
	if not tree.process_frame.is_connected(_look):
		tree.process_frame.connect(_look)
	job.out = {}
	making[job.key] = job
	_tasks[job.key] = WorkerThreadPool.add_task((job.work as Callable).bind(job), true, "a body's shape")
	return true


static func _look() -> void:
	for key in making:
		if WorkerThreadPool.is_task_completed(_tasks[key]):
			_hand_in(key)
			break
	if making.is_empty():
		(Engine.get_main_loop() as SceneTree).process_frame.disconnect(_look)


static func _hand_in(key: String) -> Dictionary:
	var job: Dictionary = making[key]
	WorkerThreadPool.wait_for_task_completion(_tasks[key])
	making.erase(key)
	_tasks.erase(key)
	return _put_by(job)


## The city is left, or the game closes: nothing is being worked out after this.
static func finish() -> void:
	for key in _tasks:
		WorkerThreadPool.wait_for_task_completion(_tasks[key])
	making.clear()
	_tasks.clear()


static func _put_by(job: Dictionary) -> Dictionary:
	var item: Dictionary = job.out
	if item.is_empty():
		if not try_again:
			failed[job.key] = true
		push_warning("No body can be made of the outfit %s%s: whoever wears it is drawn as the plain model." % [job.get("name", job.key), " (%s)" % job.why if job.has("why") else ""])
		return item
	for level in ["near", "far"]:
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, item[level])
		item[level] = mesh
	cache[job.key] = item
	told["made"] += 1
	told["again"] += int(_gone.erase(job.key))
	_unworn = _holders(item)
	if cache.size() > keep and not keep_all:
		for key in cache.keys():
			if key != job.key and _holders(cache[key]) <= _unworn:
				cache.erase(key)
				_gone[key] = true
				told["let_go"] += 1
				if cache.size() <= keep:
					break
	return item


static func _holders(item: Dictionary) -> int:
	return item.near.get_reference_count() + item.far.get_reference_count()
