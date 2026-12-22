extends Node
## Development tool (item 694): a first name that fits the body.
##     -- --host --namefit --port=N     (needs no window; seconds)
##     ... --namefit-break=flat         any name for any body (People.name_fit_ignored): the check must FAIL
## F1 fit    over 2,000 people, no design marked "woman" carries a name only in names.json "men", and no "man"
##           design one only in "women"; every person has a name
## F2 mix    both lists and "either" are all used (a list never drawn is a list not read)
## F3 desc   describe() gives the same name as first_of (residents of a settled district excepted: their own list)
## Ends with NAMEFIT: PASS or NAMEFIT: FAIL.

const People := preload("res://core/people.gd")


func run(m: Node) -> void:
	if Array(OS.get_cmdline_user_args()).has("--namefit-break=flat"):
		People.name_fit_ignored = true
	get_tree().create_timer(120.0).timeout.connect(func():
		print("NAMEFIT: FAIL (timed out)")
		get_tree().quit(1))
	while not m.in_game or m.local_player() == null:
		await get_tree().physics_frame
	People.learn_map(m.city.cells, m.city.districts)
	var failed := 0
	var wrong := 0
	var used := {"women": 0, "men": 0, "either": 0}
	var seen := {"woman": 0, "man": 0, "either": 0}
	var same := 0
	for who in range(1, 2001):
		var reads := People.body_of(who)
		seen[reads] += 1
		var d := People.describe(who)
		var name := str(d["first"])
		if name == "":
			wrong += 1
		if People.men_names.has(name):
			used["men"] += 1
			if reads == "woman":
				wrong += 1
		elif People.women_names.has(name):
			used["women"] += 1
			if reads == "man":
				wrong += 1
		else:
			used["either"] += 1
		if d.has("district") or name == People.first_of(who):
			same += 1
	print("NAMEFIT F1 fit: %s. %d of 2000 people have a name that does not fit (bodies %s)" % ["ok" if wrong == 0 else "FAIL", wrong, str(seen)])
	failed += 1 if wrong > 0 else 0
	var mixed: bool = seen["woman"] > 100 and seen["man"] > 100 and used["women"] > 100 and used["men"] > 100 and used["either"] > 10
	print("NAMEFIT F2 mix: %s. names drawn %s" % ["ok" if mixed else "FAIL", str(used)])
	failed += 0 if mixed else 1
	print("NAMEFIT F3 desc: %s. %d of 2000 agree" % ["ok" if same == 2000 else "FAIL", same])
	failed += 0 if same == 2000 else 1
	print("NAMEFIT: %s" % ("PASS" if failed == 0 else "FAIL"))
	get_tree().quit(0 if failed == 0 else 1)
