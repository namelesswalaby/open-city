extends CanvasLayer
## The card a player waits behind while the graphics driver gets the city's materials ready to draw.
##
## The first time the driver meets a kind of surface it must build a program for it, about a second of
## one core each. The first start after an update that brings new materials, after a new graphics driver
## or on a new machine asks for several hundred. Godot builds them on its worker threads, and a frame
## that draws a surface whose program is still waiting in that queue waits for it: with the queue full,
## each new square of the city was a freeze of 2 to 10 s in play (Windows 721). So play begins once the
## queue has run dry. The driver keeps what it built (its own cache on disk), so on every other start
## the queue is dry at once and the card is gone in about a second.
##
## Godot has no count of programs still to build. The queue is asked instead: a job that does nothing is
## put at the end of it, and how long it waited is how far behind the workers are.
##
##     begin()       the card comes up over the game, whose input it takes (main.gd, _enter_game)
##     up            is it up?
##     took          seconds it stood, the last time
##     why           what took it down: "ready", or "the longest wait" (MOST)
## The check: tools/first_draw.gd.

const Ui := preload("res://core/ui.gd")
const LATE := 50000              # microseconds a job may wait in a queue that is dry
const LONG := 250000             # and a frame longer than this is not play yet either
const STEADY := 1.0              # seconds it must all go well before the card goes
const MOST := 90.0               # seconds, and then the game begins whatever the queue says

var fault_blind := "--firstdraw-break=blind" in OS.get_cmdline_user_args()     # the made fault: the queue is not asked (tools/first_draw.gd must FAIL)
var main: Node
var up := false
var took := 0.0
var why := ""
var most := MOST                 # (a check may shorten it)
var _began := 0
var _last := 0                   # when the frame before began
var _good := 0                   # since when it has all gone well (0: it does not)
var _flat := false               # the city is not drawn yet: only the card
var _asked := {}                 # high (true or false) -> [when put in, when it ran (0: not yet), its task]
var _words: Label


func setup(m: Node) -> void:
	main = m
	name = "FirstDraw"
	layer = 90                   # over the HUD and every card of the game's
	var back := ColorRect.new()
	back.color = Color(0.05, 0.06, 0.08)
	back.set_anchors_preset(Control.PRESET_FULL_RECT)
	back.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(back)
	var middle := CenterContainer.new()
	middle.set_anchors_preset(Control.PRESET_FULL_RECT)
	middle.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(middle)
	_words = Ui.label("", 20)
	_words.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	middle.add_child(_words)
	hide()
	set_process(false)
	set_process_input(false)


func begin() -> void:
	if up:
		return
	up = true
	why = ""
	_began = Time.get_ticks_usec()
	_last = _began
	_good = 0
	# First the programs the models asked for as they were read, with nothing drawn but the card, so
	# that it is seen and counts; then the city, drawn behind it.
	_flat = true
	get_viewport().disable_3d = true
	main._set_ui_open(true)      # (the player stands still)
	_say()
	show()
	set_process(true)
	set_process_input(true)


func _end(because: String) -> void:
	up = false
	why = because
	took = (Time.get_ticks_usec() - _began) / 1000000.0
	_draw_city()
	hide()
	set_process(false)
	set_process_input(false)
	main._set_ui_open(false)
	print("FIRST DRAW: the card stood %.1f s (%s)" % [took, because])


func _draw_city() -> void:
	if _flat:
		_flat = false
		get_viewport().disable_3d = false


## Keys, clicks and pad buttons stop here: no menu opens under the card.
func _input(_event: InputEvent) -> void:
	get_viewport().set_input_as_handled()


func _process(_delta: float) -> void:
	var now := Time.get_ticks_usec()
	var frame := now - _last
	_last = now
	_say()
	if (now - _began) / 1000000.0 >= most:
		_end("the longest wait")
	elif not _dry(now) or frame > LONG:
		_good = 0
	elif _flat:
		_draw_city()
	elif _good == 0:
		_good = now
	elif (now - _good) / 1000000.0 >= STEADY:
		_end("ready")


## Are both of the workers' queues (programs a frame waits for, and the rest) keeping up?
func _dry(now: int) -> bool:
	if fault_blind:
		return true
	var dry := true
	for high in [true, false]:
		var a = _asked.get(high)
		if a != null:
			if a[1] == 0:
				dry = dry and now - a[0] < LATE
				continue
			WorkerThreadPool.wait_for_task_completion(a[2])
			dry = dry and a[1] - a[0] < LATE
		else:
			dry = false                  # (nothing known yet)
		_ask(high)
	return dry


func _ask(high: bool) -> void:
	var a := [Time.get_ticks_usec(), 0, 0]
	a[2] = WorkerThreadPool.add_task(func(): a[1] = Time.get_ticks_usec(), high, "is the queue dry")
	_asked[high] = a


func _say() -> void:
	_words.text = "Getting the city ready to draw\n\nThe first start after an update takes longest.   %d s" % ((Time.get_ticks_usec() - _began) / 1000000)


func _exit_tree() -> void:
	_draw_city()                     # (the window outlives the scene: "Leave to the title screen")
	for a in _asked.values():
		WorkerThreadPool.wait_for_task_completion(a[2])
	_asked.clear()
