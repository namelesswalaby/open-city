extends Node
## Development tool: health comes back, and there is no health bar (rules/health_regen.json,
## core/combat.gd _regenerate, core/hurt_view.gd's low-health state, hud/health.json).
## Both copies run it, the host and one guest:
##     host:  godot --headless --path . -- --host --regen --port=24611
##     guest: godot --headless --path . -- --join=127.0.0.1 --regen --port=24611
## The guest only reports the health it sees for itself (report); the host leads and checks:
##   delay    harm holds health where it is for the rule's "delay" seconds
##   rate     then it climbs at full health / "full_seconds" a second, scaled by the rule
##   again    a fresh harm while it climbs holds it again for the delay
##   full     it stops at full health, not above
##   guest    a guest hurt by the host sees its own health climb back, in steps, to the host's
##   bleed    someone bleeding from a lost limb does not get health back (the bleed wins)
##   off      with the rule at 0 health does not come back
##   low      the hurt view's low-health state rises as health falls under "low_below", and
##            eases back (not at once) when health comes back; the heartbeat beats
##   bar      the health bar is not on the screen (hud/health.json), and is once turned on
## Each check prints one REGEN line; the last line is REGEN: PASS or REGEN: FAIL (n).
## --regen-break: lets the bleed be healed through, so "bleed" must fail (to show it can).

var main: Node
var combat: Node
var failed := 0
var guest := 0
var seen: Array = []          # what the guest reported: [seconds, its own health]
var breaking := false


func run(m: Node) -> void:
	main = m
	combat = m.combat
	breaking = "--regen-break" in OS.get_cmdline_user_args()
	if not multiplayer.is_server():
		await _guest_half()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 40.0:
		await _wait(0.5)
		waited += 0.5
	for p in main.players.get_children():
		if int(p.peer_id) != 1:
			guest = int(p.peer_id)
	print("REGEN a guest %s after %.1f s" % ["joined (%d)" % guest if guest else "did not join", waited])
	await _wait(2.0)
	var def: Dictionary = combat._regen_def()
	var delay := float(def.get("delay", 6.0))
	var per_s: float = combat.max_health() / float(def.get("full_seconds", 20.0)) * float(Rules.get_value("base:health_regen", 0.0))
	print("REGEN the rule: %s, value %s; %.2f health a second after %.1f s" % [def, Rules.get_value("base:health_regen"), per_s, delay])
	var full: float = combat.max_health()

	# --- delay, rate, again, full (and the guest, alongside) ---
	if guest:
		combat._hurt_player(guest, full * 0.5, 0, {})
	combat._hurt_player(1, full * 0.6, 0, {})
	var hurt_to: float = combat.health_of(1)
	var t0: float = combat._now()
	await _until_t(t0 + delay - 1.0)
	var held: float = combat.health_of(1)
	_say(per_s > 0.0 and is_equal_approx(held, hurt_to), "delay: harm to %.0f holds it there for the delay (%.0f after %.1f s)" % [hurt_to, held, delay - 1.0])
	await _until_t(t0 + delay + 2.0)
	var a: float = combat.health_of(1)
	var ta: float = combat._now()
	await _until_t(t0 + delay + 4.0)
	var b: float = combat.health_of(1)
	var rate := (b - a) / maxf(0.01, combat._now() - ta)
	_say(absf(rate - per_s) <= per_s * 0.3, "rate: then it climbs, %.0f to %.0f, %.2f a second (the rule: %.2f)" % [a, b, rate, per_s])
	combat._hurt_player(1, 5.0, 0, {})
	var again_at: float = combat.health_of(1)
	var t1: float = combat._now()
	await _until_t(t1 + delay - 1.0)
	var again_held: float = combat.health_of(1)
	await _until_t(t1 + delay + 1.5)
	var again_up: float = combat.health_of(1)
	_say(is_equal_approx(again_held, again_at) and again_up > again_at, "again: a fresh harm while it climbs holds it (%.0f, still %.0f after %.1f s), then it climbs again (%.0f)" % [again_at, again_held, delay - 1.0, again_up])
	var most := 0.0
	var end: float = combat._now() + full / maxf(per_s, 0.1) + 3.0
	while combat._now() < end and combat.health_of(1) < full:
		most = maxf(most, combat.health_of(1))
		await _wait(0.25)
	await _wait(1.0)
	most = maxf(most, combat.health_of(1))
	_say(is_equal_approx(combat.health_of(1), full) and most <= full, "full: it stops at full health (%.0f of %.0f, never above: the most seen %.0f)" % [combat.health_of(1), full, most])
	if guest:
		var rising := 0
		var last := -1.0
		for s in seen:
			if float(s[1]) > last and float(s[1]) > full * 0.5 and float(s[1]) < full:
				rising += 1
			last = float(s[1])
		var guest_now := float(seen[-1][1]) if not seen.is_empty() else -1.0
		var lowest := full
		for s in seen:
			lowest = minf(lowest, float(s[1]))
		_say(is_equal_approx(lowest, full * 0.5) and rising >= 4 and is_equal_approx(guest_now, combat.health_of(guest)) and is_equal_approx(guest_now, full),
			"guest: the guest saw its own health go down to %.0f and climb back in %d steps to %.0f; the host has %.0f (%d reports)" % [lowest, rising, guest_now, combat.health_of(guest), seen.size()])
	else:
		_say(false, "guest: no guest joined")

	# --- bleed: a lost limb's bleed wins ---
	if breaking:
		def["while_bleeding"] = true
	Rules.set_value("base:bleeding", 1.0)
	combat._bleed[1] = 1.0                       # (as a lost forearm does: core/figure.gd's bleed)
	combat._hurt_player(1, full * 0.3, 0, {})
	var bled_from: float = combat.health_of(1)
	var t2: float = combat._now()
	var bled_most := bled_from
	while combat._now() < t2 + delay + 4.0:
		bled_most = maxf(bled_most, combat.health_of(1))
		await _wait(0.25)
	var bled_to: float = combat.health_of(1)
	combat._bleed.erase(1)
	def["while_bleeding"] = false
	_say(bled_to < bled_from and bled_most <= bled_from, "bleed: bleeding from a lost limb, health only falls: %.0f to %.0f over %.1f s, the most %.0f" % [bled_from, bled_to, delay + 4.0, bled_most])
	combat.heal(1)
	await _wait(0.3)

	# --- off ---
	Rules.set_value("base:health_regen", 0.0)
	combat._hurt_player(1, full * 0.3, 0, {})
	var off_from: float = combat.health_of(1)
	await _wait(delay + 2.5)
	var off_to: float = combat.health_of(1)
	Rules.set_value("base:health_regen", 1.0)
	_say(is_equal_approx(off_from, off_to), "off: with the rule at 0 health stays where harm left it (%.0f, %.0f after %.1f s)" % [off_from, off_to, delay + 2.5])
	combat.heal(1)
	await _wait(0.5)

	# --- low: the hurt view ---
	var hv: Node = main.hurt_view
	var low_full: float = hv.low
	var beats0: int = int(hv.stats["beats"])
	_set_health(full * 0.3)
	await _wait(0.6)
	var low_30: float = hv.low
	_set_health(full * 0.1)
	await _wait(0.6)
	var low_10: float = hv.low
	var grey: float = float((hv._grey.material as ShaderMaterial).get_shader_parameter("amount"))
	var grey_on: bool = hv._grey.visible
	combat._last_hurt[1] = -INF                  # free to come back
	combat.health[1] = full
	combat._share()
	await _wait(0.15)
	var low_easing: float = hv.low
	await _wait(1.2)
	var low_back: float = hv.low
	var beats: int = int(hv.stats["beats"]) - beats0
	_say(low_full == 0.0 and low_30 > 0.3 and low_30 <= 0.41 and low_10 > low_30 + 0.3 and grey > 0.2 and grey_on
			and low_easing > 0.2 and low_easing < low_10 and low_back == 0.0 and not hv._grey.visible and beats >= 1,
		"low: the hurt view's low-health state is %.2f at full health, %.2f at 30%%, %.2f at 10%% (colour taken out %.2f); healed, %.2f a moment later and %.2f after a second; %d heartbeats" % [low_full, low_30, low_10, grey, low_easing, low_back, beats])

	# --- bar ---
	var have_ui: bool = main.get("vitals") != null and main.get("weapons_panel") != null
	if have_ui:
		combat.build_hud()
		var off_absent: bool = combat.health_mode == "relevant"      # (item 193: the base game's bar is built, and seen only while it means something; tools/first_minutes.gd checks when)
		combat.show_health_bar(true)
		var on_present: bool = combat._health_bar != null and main.vitals.find_child("HealthBar", true, false) != null
		combat.show_health_bar(false)
		var off_again: bool = main.vitals.find_child("HealthBar", true, false) == null
		_say(off_absent and on_present and off_again, "bar: the base game's bar is seen when relevant (%s), one once turned on (%s), none once off again (%s)" % [off_absent, on_present, off_again])
	else:
		_say(false, "bar: no overlay to look in")

	print("REGEN stats %s" % [combat.regen])
	print("REGEN: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.5)
	get_tree().quit(1 if failed else 0)


func _set_health(hp: float) -> void:
	combat.health[1] = hp
	combat._last_hurt[1] = combat._now() + 60.0      # held: nothing comes back while the view is looked at
	combat._share()


@rpc("any_peer", "call_remote", "reliable")
func report(hp: float) -> void:
	if multiplayer.is_server():
		seen.append([combat._now(), hp])


# --- the guest's half: say what health it sees for itself, until the host goes ---

func _guest_half() -> void:
	var waited := 0.0
	while (not main.in_game or main.local_player() == null) and waited < 60.0:
		await _wait(0.25)
		waited += 0.25
	print("REGEN guest: in the game after %.1f s" % waited)
	var t := 0.0
	var last := -1.0
	while t < 240.0:
		var peer := multiplayer.multiplayer_peer
		if peer == null or peer is OfflineMultiplayerPeer or peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			break
		var hp: float = combat.health_of(multiplayer.get_unique_id())
		report.rpc_id(1, hp)
		if hp != last:
			last = hp
			print("REGEN guest: health %.0f at %.1f s" % [hp, t])
		await _wait(0.25)
		t += 0.25
	print("REGEN guest: done")
	get_tree().quit(0)


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("REGEN %s: %s" % ["ok" if ok else "FAIL", what])


func _until_t(t: float) -> void:
	while combat._now() < t:
		await get_tree().physics_frame


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
