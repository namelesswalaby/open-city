extends Node
## Check: any building a bank branch (item 794; core/bank_branches.gd, core/bank.gd "(e) branches",
## mods/base/economy/branches.json).
##     host:  -- --host --branches --port=N
##     guest: -- --join=127.0.0.1 --branches --port=N      (started within 30 s of the host)
## A test place of its own, 600 m over the city on every machine: a floor, and two Node3Ds with the
## metadata "bank_branch": "bank" (Open City Bank's own) and "test_branch" (a second branch).
## Host, the Money rule on, eleven in the morning, with the guest:
##   B0 both places stood their counter, vault, alarm and staff where branches.json says;
##   B1 the guest walks to the second branch's counter and presses use: its whole purse is paid in;
##   B2 it walks to the first branch's counter and presses use: the first pays out of that account;
##   B3 asked at the second branch's counter while standing at the first's, the host refuses;
##   B-1 before any building places it, the second branch's vault and drawer hold nothing: an unplaced
##      branch costs the town nothing (item 794, run 2);
##   B4 the host's own player, bare-handed, is refused (nothing moves, no alarm); after hours, armed, refused
##      too; then armed, in hours, holds up the second branch (turned a quarter round) twice: paid what the
##      drawer's rate and the two holds' seconds come to (--branch-break=short must FAIL), its purse up by
##      what left that branch's drawer, the second branch's alarm rung once, each alarm hook naming the
##      second branch at its Alarm, worked out here from the building's transform and branches.json's
##      alarm_at, and Open City Bank's drawer, vault and alarms untouched.
## Guest:
##   G1 it was told in one line each time (paid in, paid out, refused at the wrong counter);
##   G2 its shared purse and account are the host's numbers;
##   G3 its shared state of the second branch (drawer, vault, alarms) is the host's;
##   G4 it stood the same counters in the same places as the host.
## Made faults: --branch-break=own (each branch keeps its own accounts: B2 must FAIL), =drawer (a hold-up
## anywhere robs Open City Bank's drawer: B4 must FAIL), =unarmed (bare hands may hold up: B4), =alarm (the
## alarm sent at the building's origin: B4), =fund (every branch in the file funded, placed or not: B-1).
## Ends with BRANCHES: PASS or FAIL (host), BRANCHES guest: PASS or FAIL.

const O := Vector3(0, 600, 0)
const IDS := ["bank", "test_branch"]

var main: Node
var failed := 0
var brk: Array = []
var place: Node3D
var rang: Array = []


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--branch-break="):
			brk.append(a.get_slice("=", 1))
	if multiplayer.is_server():
		for rule in ["base:pedestrians", "base:traffic"]:
			Rules.set_value(rule, 0)
		Rules.set_value("base:money", 1)
		Rules.set_value("base:time_of_day", 11.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var unplaced := ""
	if multiplayer.is_server():
		for k: String in brk:
			main.bank.breaks[k] = true
		await _wait(1.5)            # (the branches tick twice a second: an unplaced one must not be funded)
		unplaced = "vault %d, drawer %d" % [main.economy.balance("vault:test_branch"), main.economy.balance("drawer:test_branch")]
	main.bank_branches.allow_test = true
	_stand_place()
	if multiplayer.is_server():
		_say(unplaced == "vault 0, drawer 0", "B-1 the second branch, before a building placed it: %s (want 0 and 0)" % unplaced)
		await _host()
	else:
		await _guest()


## The test place: a floor and two branches, the same on every machine.
func _stand_place() -> void:
	place = Node3D.new()
	place.name = "BranchPlace"
	main.add_child(place)
	place.global_position = O
	var floor_body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(40, 1, 20)
	shape.shape = box
	shape.position.y = -0.5
	floor_body.add_child(shape)
	var mesh := MeshInstance3D.new()
	var look := BoxMesh.new()
	look.size = box.size
	mesh.mesh = look
	mesh.position.y = -0.5
	floor_body.add_child(mesh)
	place.add_child(floor_body)
	for i in IDS.size():
		var b := Node3D.new()
		b.name = "Branch_" + IDS[i]
		b.set_meta("bank_branch", IDS[i])         # how a map's block or scene places one
		b.position = Vector3(-10.0 + 20.0 * i, 0, 4)
		b.rotation_degrees.y = 90.0 * i            # the second turned, so a wrong frame shows
		place.add_child(b)


func _counter(id: String) -> Vector3:
	var n: Node3D = main.bank_branches.placed.get(id)
	return (n.get_node("Counter") as Node3D).global_position if n != null and n.has_node("Counter") else Vector3.INF


## Where a person stands to use a counter: a metre in front of it (the branch's +z).
func _stand(id: String) -> Vector3:
	var n: Node3D = main.bank_branches.placed.get(id)
	return _counter(id) + n.global_basis.z * 1.0 + Vector3.UP * 0.1


func _host() -> void:
	var e = main.economy
	var b = main.bank
	Hooks.on("bank_alarm", func(info): rang.append(info))
	var me: Node3D = main.local_player()
	me.global_position = O + Vector3(0, 0.2, -6)
	var guest: Node3D = null
	var waited := 0.0
	while waited < 30.0 and guest == null:
		for p in main.players.get_children():
			if int(p.peer_id) != 1:
				guest = p
		await _wait(0.5)
		waited += 0.5
	_say(guest != null, "a guest came")
	if guest == null:
		_end()
		return
	await _wait(2.0)
	var gid := int(guest.peer_id)
	var gk := "peer %d" % gid

	# --- B0: the places stood where the data says ---
	var bad: Array = []
	for id: String in IDS:
		var n: Node3D = main.bank_branches.placed.get(id)
		var c: Dictionary = b.branch_cfg(id)
		if n == null:
			bad.append(id + " not placed")
			continue
		var want: Array = c.get("counter", {}).get("at", [])
		var got: Node3D = n.get_node_or_null("Counter")
		if got == null or want.size() != 3 or got.position.distance_to(Vector3(want[0], want[1], want[2])) > 0.01:
			bad.append(id + " counter")
		for part in ["Vault", "Alarm"]:
			if not n.has_node(part):
				bad.append(id + " " + part)
		var staff := n.get_children().filter(func(k): return str(k.name).begins_with("Staff"))
		if staff.size() != c.get("staff", []).size() or staff.is_empty():
			bad.append(id + " staff %d of %d" % [staff.size(), c.get("staff", []).size()])
	_say(bad.is_empty(), "B0 both branches stood their counter, vault, alarm and staff: %s" % ("all" if bad.is_empty() else str(bad)))

	var home0 := [e.balance("drawer:bank"), e.balance("vault:bank"), b.alarms.size()]
	e.move(e.TOWN, "purse:" + gk, 200 - e.purse(gk), "test")
	var acc0: int = b.account(gk)
	Net.share("branches_go", {"stand2": _v(_stand("test_branch")), "stand1": _v(_stand("bank"))})

	# --- B1: paid in at the second branch ---
	var t := 0.0
	while t < 20.0 and b.account(gk) == acc0:
		await _wait(0.25)
		t += 0.25
	_say(b.account(gk) == acc0 + 200 and e.purse(gk) == 0,
		"B1 the guest paid in at the second branch: account %d (want %d), purse %d (want 0)" % [b.account(gk), acc0 + 200, e.purse(gk)])

	# --- B2: paid out at the first ---
	var withdraw := int(b.branch_file().get("use", {}).get("withdraw", 100))
	t = 0.0
	while t < 20.0 and e.purse(gk) == 0:
		await _wait(0.25)
		t += 0.25
	_say(e.purse(gk) == withdraw and b.account(gk) == acc0 + 200 - withdraw,
		"B2 the first branch paid it out: purse %d (want %d), account %d (want %d)" % [e.purse(gk), withdraw, b.account(gk), acc0 + 200 - withdraw])

	# --- B3: asked at the wrong counter ---
	await _wait(0.5)
	var p1: int = e.purse(gk)
	var a1: int = b.account(gk)
	var r: int = main.bank_branches.serve(gid, "test_branch", "deposit")
	_say(r == -1 and e.purse(gk) == p1 and b.account(gk) == a1 and main.bank_branches.counter_at(guest) == "bank",
		"B3 at the first counter, the second refuses: %d, purse %d (was %d), at %s" % [r, e.purse(gk), p1, main.bank_branches.counter_at(guest)])

	# --- B4: the host holds up the second branch ---
	me.global_position = _stand("test_branch")
	me.weapon = ""
	await _wait(1.0)
	var mine0: int = e.purse("peer 1")
	var drawer0: int = e.balance("drawer:test_branch")
	var al0: int = b.alarms_at("test_branch").size()
	var bare: int = main.bank_branches.serve(1, "test_branch", "hold_up")
	me.weapon = "base:pistol"
	Rules.set_value("base:time_of_day", 20.0)
	var late: int = main.bank_branches.serve(1, "test_branch", "hold_up")
	Rules.set_value("base:time_of_day", 11.0)
	_say(bare == -1 and late == -1 and e.purse("peer 1") == mine0 and e.balance("drawer:test_branch") == drawer0 and rang.is_empty() and b.alarms_at("test_branch").size() == al0,
		"B4a bare hands refused (%d), after hours refused (%d): purse +%d, drawer %d from %d, alarm hooks %d" % [bare, late, e.purse("peer 1") - mine0, e.balance("drawer:test_branch"), drawer0, rang.size()])
	var n1: int = main.bank_branches.serve(1, "test_branch", "hold_up")
	var n2: int = main.bank_branches.serve(1, "test_branch", "hold_up")
	var took := n1 + n2
	# (what two holds ought to bring, from the file alone: the drawer's rate, each hold's seconds. A balanced
	# underpayment passed before: item 794, Codex 2026-12-23)
	var secs := float(main.bank_branches.file().get("use", {}).get("hold_secs", 3.0))
	var rate := float(b.branch_cfg("test_branch").get("drawer", {}).get("rate", 15))
	var due := mini(drawer0, int(floor(rate * secs * 2.0 + 0.001)))
	var home1 := [e.balance("drawer:bank"), e.balance("vault:bank"), b.alarms.size()]
	var aa: Array = b.branch_cfg("test_branch").get("alarm_at", [])
	var where: Vector3 = (main.bank_branches.placed["test_branch"] as Node3D).global_transform * Vector3(aa[0], aa[1], aa[2])
	var right := rang.size() == 2
	for info: Dictionary in rang:
		right = right and str(info.get("branch")) == "test_branch" and int(info.get("peer")) == 1 and (info.get("at", Vector3.INF) as Vector3).distance_to(where) < 0.01
	_say(right, "B4b each alarm hook named the second branch at its alarm %s: %s" % [str(where), str(rang)])
	_say(took == due and n1 > 0 and n2 > 0 and e.purse("peer 1") == mine0 + took and e.balance("drawer:test_branch") == drawer0 - took and b.alarms_at("test_branch").size() == al0 + 1 and rang.size() == 2 and home1 == home0,
		"B4 held up twice for %.1f s at %.0f a second, %d due, %d and %d paid: purse +%d, the branch's drawer %d from %d, its alarms %d from %d, alarm hooks %d, Open City Bank's drawer, vault, alarms %s (were %s)" % [
			secs, rate, due, n1, n2, e.purse("peer 1") - mine0, e.balance("drawer:test_branch"), drawer0, b.alarms_at("test_branch").size(), al0, rang.size(), str(home1), str(home0)])
	await _wait(1.0)
	var c2: Vector3 = _counter("test_branch")
	Net.share("branches_expect", {"purse": e.purse(gk), "account": b.account(gk),
		"branch": [e.balance("drawer:test_branch"), b.vault_open_at("test_branch"), b.alarms_at("test_branch").size()],
		"counter": _v(c2)})
	await _wait(5.0)        # (the guest gives its verdicts)
	_end()


func _guest() -> void:
	var me: Node3D = main.local_player()
	me.global_position = O + Vector3(0, 0.2, -6)
	var began := _now()
	while _now() - began < 60.0 and not Net.shared.has("branches_go"):
		await get_tree().physics_frame
	var go: Dictionary = Net.shared.get("branches_go", {})
	if go.is_empty():
		_say(false, "G0 guest: never told to go")
		_end_guest()
		return
	for step in [["stand2", "test_branch"], ["stand1", "bank"]]:
		var at: Array = go[step[0]]
		me.global_position = Vector3(at[0], at[1], at[2])
		me.velocity = Vector3.ZERO
		await _wait(1.5)
		var won: Dictionary = main.offers.look(me)
		print("BRANCHES guest at %s: offered %s" % [step[1], str(won.get("label", "nothing"))])
		main.offers.press(me, "use")
		await _wait(1.5)
	began = _now()
	while _now() - began < 60.0 and not Net.shared.has("branches_expect"):
		await get_tree().physics_frame
	await _wait(1.0)
	var want: Dictionary = Net.shared.get("branches_expect", {})
	var told: Array = main.bank_branches.told
	var title2: String = str(main.bank_branches.cfg_of("test_branch").get("title", ""))
	_say(told.size() == 3 and str(told[0]).begins_with(title2 + ": paid in") and str(told[1]).contains("paid out") and str(told[2]) == main.bank_branches._words("far", {}),
		"G1 guest: told once each on paying in, drawing out and being refused at the wrong counter: %s" % str(told))
	var mine: Array = Net.shared.get("purses", {}).get(str(multiplayer.get_unique_id()), [])
	_say(not want.is_empty() and mine.size() == 2 and int(mine[0]) == int(want["purse"]) and int(mine[1]) == int(want["account"]),
		"G2 guest: its shared purse and account %s, the host's %s" % [str(mine), str(want)])
	var seen: Array = Net.shared.get("bank_branches", {}).get("test_branch", [])
	_say(not want.is_empty() and str(seen) == str(want["branch"]), "G3 guest: the second branch %s, the host's %s" % [str(seen), str(want.get("branch"))])
	var c2 := _counter("test_branch")
	var hc: Array = want.get("counter", [0, 0, 0])
	_say(c2.distance_to(Vector3(hc[0], hc[1], hc[2])) < 0.01, "G4 guest: its counter at %s, the host's %s" % [str(c2), str(hc)])
	_end_guest()


func _v(p: Vector3) -> Array:
	return [p.x, p.y, p.z]


func _end() -> void:
	print("BRANCHES: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


func _end_guest() -> void:
	print("BRANCHES guest: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


func _say(ok: bool, what: String) -> void:
	print("BRANCHES %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0
