extends Node
## Check: the card before play (core/first_draw.gd) stands while Godot's workers are behind with their
## queue, as they are while the graphics driver builds its programs, and goes once they have caught up.
##
##   godot --headless --path . -- --host --firstdraw
##     A queue filled with jobs that only wait stands in for the driver: the card must be up with the
##     city not drawn and the player's controls held, must not go before the last job is done, and must
##     give the controls and the picture back. With nothing in the queue it is gone in a few seconds. A
##     queue that never empties holds it no longer than its limit.
##   --firstdraw-break=blind     made fault: the queue is not asked; must FAIL
##
## What it cannot show: how long a real driver takes, and that play after it does not freeze. That needs
## a window, a graphics card and a driver cache that has never seen the game (Windows 721 says how).

var main: Node
var card: Node
var fails := 0
var _done := 0
var _lock := Mutex.new()
var _jobs: Array = []


func setup(m: Node) -> void:
	main = m


func _ok(good: bool, what: String) -> void:
	print("FIRSTDRAW %s %s" % ["ok" if good else "FAIL", what])
	if not good:
		fails += 1


func _fill(n: int, msec: int, high: bool = true) -> void:
	for i in n:
		_jobs.append(WorkerThreadPool.add_task(func():
			OS.delay_msec(msec)
			_lock.lock()
			_done += 1
			_lock.unlock(), high, "a stand-in for the driver"))


func _collect() -> void:
	for t: int in _jobs:
		WorkerThreadPool.wait_for_task_completion(t)
	_jobs.clear()


## Until the card goes, or `secs` have passed; the jobs done when it went.
func _until_down(secs: float) -> int:
	var end := Time.get_ticks_msec() + int(secs * 1000.0)
	while card.up and Time.get_ticks_msec() < end:
		await get_tree().process_frame
	return _done


func _ready() -> void:
	await get_tree().create_timer(2.0).timeout
	card = main.first_draw
	_ok(card != null and not card.up, "a run with switches of its own begins without the card")

	var n := OS.get_processor_count() * 3
	_fill(n, 700)
	card.begin()
	_ok(card.up and card.visible, "a full queue: the card is up")
	_ok(get_viewport().disable_3d and Net.ui_open, "a full queue: the city is not drawn yet, and the controls are held")
	var key := InputEventKey.new()
	key.keycode = KEY_ESCAPE
	key.physical_keycode = KEY_ESCAPE
	key.pressed = true
	Input.parse_input_event(key)
	await get_tree().process_frame
	await get_tree().process_frame
	_ok(not main.options_panel.visible, "a full queue: Esc opens no menu under the card")
	var done: int = await _until_down(40.0)
	_ok(not card.up and done == n and card.why == "ready", "a full queue: the card goes only when every job is done (%d of %d, %.1f s, %s)" % [done, n, card.took, card.why])
	_ok(not card.visible and not get_viewport().disable_3d and not Net.ui_open, "a full queue: the picture and the controls are given back")
	_collect()

	# The queue behind the first one (programs no frame waits for yet). Only a few workers take from it,
	# so the game itself runs on at full pace: nothing but asking the queue can hold the card here.
	_done = 0
	_fill(36, 700, false)
	card.begin()
	done = await _until_down(60.0)
	_ok(not card.up and done == 36 and card.why == "ready", "the second queue full: the card goes only when every job is done (%d of 36, %.1f s, %s)" % [done, card.took, card.why])
	_collect()

	card.begin()
	await _until_down(20.0)
	_ok(not card.up and card.why == "ready" and card.took >= card.STEADY and card.took < 15.0, "an empty queue: the card goes by itself (%.1f s, %s)" % [card.took, card.why])

	card.most = 2.0
	card.begin()
	var end := Time.get_ticks_msec() + 8000
	while card.up and Time.get_ticks_msec() < end:
		if _jobs.size() < n * 12 and Engine.get_process_frames() % 4 == 0:
			_fill(OS.get_processor_count(), 150)
		await get_tree().process_frame
	_ok(not card.up and card.why == "the longest wait", "a queue that never empties: play begins all the same (%.1f s, %s)" % [card.took, card.why])
	_collect()
	print("FIRSTDRAW: %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
	get_tree().quit(0 if fails == 0 else 1)
