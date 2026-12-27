extends Node
## Development tool: says when this copy of the game stops for a moment.
##
## The two-copy test (tools/test.ps1) has checks that depend on a message arriving on
## time. A copy that takes a tenth of a second over one frame holds every message up by
## that long, and the check fails for a reason that has nothing to do with what it checks.
## This is added to both copies under test (--autotest and --bot) and prints a line for
## every frame that took longer than LONG, with what the copy was doing if anything said
## (see note()), and one line at the end:
##     STALL 143 ms at 12.3 s; during it: prop_broken x1, entity_spawned x24 (after: far block asked for)
## "during it" lists the events (see core/hooks.gd) that were raised in that frame.
##     STALLS: 3 frames over 60 ms, longest 143 ms, in 31.0 s
##
## It also watches the link itself. The network library (ENet) is allowed to throw away the
## frequent, unimportant kind of message when it judges the link to be crowded: it keeps a
## number from 0 to 32 for each machine it talks to (the "throttle"), and sends only that
## share of them. A line is printed whenever that number reaches a new low, and one at the end:
##     LINK throttle down to 14 of 32 at 13.2 s (round trip 46 ms)
##     LINK: throttle lowest 14 of 32 (at 13.2 s), round trip 3 ms on average and 46 ms at worst
##
## It can also make a copy stop, so that a fault that needs a busy machine can be had on an idle one
## (switches of either copy, times in ms; each is said as a STALL line like any other):
##     --stall-when=EVENT:MS[:AFTER[:NTH]]   when that event (core/hooks.gd) is raised on this copy the
##                                 first (or NTH) time, or AFTER ms later
##     --stall-every=GAP:MS        for MS after every GAP of running, from the third second on
##
## From anywhere:  var s = get_tree().current_scene.get_node_or_null("Stalls");  if s: s.note("what just began")

const LONG := 60.0         # milliseconds

var count := 0
var longest := 0.0
var _last := 0
var _start := 0
var _note := ""
var _note_at := 0
var _counts: Dictionary = {}
var throttle_low := 32
var throttle_low_at := 0.0
var trip_worst := 0.0
var _trip_sum := 0.0
var _trip_n := 0
var _samples: Array = []        # the lowest throttle in each half second
var _sample_low := 32
var _sample_at := 0
var _every := [0, 0]            # --stall-every: [ms of running, ms stopped]
var _ran_from := 0


func _ready() -> void:
	name = "Stalls"
	process_priority = -1000       # first in the frame, so the gap is the whole frame before
	_start = Time.get_ticks_usec()
	_last = _start
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--stall-when="):
			var of: PackedStringArray = arg.trim_prefix("--stall-when=").split(":")
			var nth := int(of[3]) if of.size() > 3 else 1
			var heard := [0]
			Hooks.on(of[0], func(_info):
				heard[0] += 1
				if heard[0] == nth:
					if of.size() > 2 and int(of[2]) > 0:
						await get_tree().create_timer(int(of[2]) / 1000.0).timeout
					note("made: %s" % arg)
					OS.delay_msec(int(of[1])))
		elif arg.begins_with("--stall-every="):
			var every: PackedStringArray = arg.trim_prefix("--stall-every=").split(":")
			_every = [int(every[0]), int(every[1])]


## Something that might take long has just begun or ended; the next long frame names it.
func note(what: String) -> void:
	_note = what
	_note_at = Time.get_ticks_usec()


func _process(_delta: float) -> void:
	var now := Time.get_ticks_usec()
	var gap := (now - _last) / 1000.0
	if gap > LONG and now - _start > 1500000:      # (the first second and a half is the game starting)
		count += 1
		longest = maxf(longest, gap)
		var about := ""
		if _note != "" and now - _note_at < 2000000:
			about = " (after: %s)" % _note
		var during: Array = []
		for k in Hooks.counts:
			var more: int = int(Hooks.counts[k]) - int(_counts.get(k, 0))
			if more > 0:
				during.append("%s x%d" % [k, more])
		print("STALL %.0f ms at %.1f s; during it: %s%s" % [gap, (now - _start) / 1000000.0, ", ".join(during) if not during.is_empty() else "no events", about])
	_counts = Hooks.counts.duplicate()
	_last = now
	if _every[1] > 0 and now - _start > 3000000 and now - _ran_from > _every[0] * 1000:
		note("made: --stall-every")
		OS.delay_msec(_every[1])
		_ran_from = Time.get_ticks_usec()
	var link := multiplayer.multiplayer_peer as ENetMultiplayerPeer
	if _trip_n > 0 and now - _sample_at >= 500000:
		_samples.append(_sample_low)
		_sample_low = 32
		_sample_at = now
	if link != null and link.host != null:
		for peer: ENetPacketPeer in link.host.get_peers():
			if peer.get_state() != ENetPacketPeer.STATE_CONNECTED:
				continue
			var trip := peer.get_statistic(ENetPacketPeer.PEER_LAST_ROUND_TRIP_TIME)
			trip_worst = maxf(trip_worst, trip)
			_trip_sum += trip
			_trip_n += 1
			var throttle := int(peer.get_statistic(ENetPacketPeer.PEER_PACKET_THROTTLE))
			_sample_low = mini(_sample_low, throttle)
			if throttle < throttle_low:
				throttle_low = throttle
				throttle_low_at = (now - _start) / 1000000.0
				print("LINK throttle down to %d of 32 at %.1f s (round trip %.0f ms)" % [throttle, throttle_low_at, trip])


func report() -> void:
	if _trip_n > 0:
		print("LINK throttle, the lowest in each half second since the link came up: ", " ".join(_samples.map(func(v): return str(v))))
		print("LINK: throttle lowest %d of 32 (at %.1f s), round trip %.0f ms on average and %.0f ms at worst" % [throttle_low, throttle_low_at, _trip_sum / _trip_n, trip_worst])
	print("STALLS: %d frames over %.0f ms, longest %.0f ms, in %.1f s" % [count, LONG, longest, (Time.get_ticks_usec() - _start) / 1000000.0])
