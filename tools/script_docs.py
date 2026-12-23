#!/usr/bin/env python3
"""One page for script mods, made from the code's own comments, so it cannot go stale (card B04).

    python3 tools/script_docs.py [--write] [--measure] [--draft] [--parse=GODOT] [--break=event|ghost|stale]

Reads two things and writes `mods/SCRIPTING.md` (never edit that by hand):
  EVENTS  the comment block in core/hooks.gd (`##   name {what it passes}  note (machine; file)`),
          checked against every `Hooks.emit("name"` in core/ and mods/ (the code is the truth).
  CALLS   every call the base game's own scripts (mods/base/scripts/*.gd) make on `main.`, `city.`,
          `Mods.`, `Net.`, `Rules.`, `Hooks.` and on a core script they preload, each with the `##`
          comment above its `func` in core/. A call with no comment is listed under "not promised".
No flag: check only. Ends with `SCRIPT_DOCS: PASS` or `SCRIPT_DOCS: FAIL`:
  S1  every event the code raises is in the comment block (so on the page);
  S2  every event in the block is raised somewhere;
  S3  the page on disk is exactly what this tool writes now;
  S4  with --parse=GODOT, every example on the page parses (one Godot run, --check-only).
--write rewrites the page. --measure prints step 1's count (calls and which have no comment).
--draft prints a block line for each event the code raises and the block lacks (to paste, then
read each against its line). Made faults: --break=event (the block loses a line: S1 must FAIL),
--break=ghost (the block gains an event nothing raises: S2), --break=stale (the page on disk
is altered: S3).
"""

import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "mods/SCRIPTING.md"
HOOKS = "core/hooks.gd"
AUTOLOADS = {"Mods": "core/mod_loader.gd", "Net": "core/net.gd", "Rules": "core/rules.gd", "Hooks": "core/hooks.gd"}
NODES = {"main": "core/main.gd", "city": "core/city.gd"}
# names every Node has: not a call into the game
ENGINE = {"new", "get", "set", "call", "has_method", "add_child", "get_node_or_null", "get_node", "queue_free", "remove_child"}


def read(rel):
	with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
		return f.read()


def gd_files(*dirs):
	out = []
	for d in dirs:
		for base, _dirs, files in os.walk(os.path.join(ROOT, d)):
			for f in files:
				if f.endswith(".gd"):
					out.append(os.path.relpath(os.path.join(base, f), ROOT).replace(os.sep, "/"))
	return sorted(out)


# ---- events -------------------------------------------------------------------------------

NAME = re.compile(r"(?:^|[;/]\s)([a-z][a-z0-9_]+)(?=\s*(?:\{|\s/\s|\s{2}|$))")


def block_entries(text):
	"""The logical entries of the comment block: one per `##   name` line plus its continuation lines."""
	entries = []
	inside = False
	for line in text.split("\n"):
		if line.startswith("## Events are raised"):
			inside = True
			continue
		if not inside:
			continue
		if not line.startswith("##"):
			break
		body = line[2:]
		if re.match(r"   [a-z][a-z0-9_]*\b", body):
			entries.append(body.strip())
		elif entries and body.startswith("   "):
			entries[-1] += " " + body.strip()
	return entries


def parse_block(text):
	"""name -> {"passes": "{...}", "note": str, "machine": str}"""
	events = {}
	for entry in block_entries(text):
		hits = list(NAME.finditer(entry))
		for i, m in enumerate(hits):
			end = hits[i + 1].start() if i + 1 < len(hits) else len(entry)
			names = [m.group(1)]
			rest = entry[m.end():end]
			# "a / b {x}": a's braces are b's
			j = i
			while rest.strip().startswith("/") and j + 1 < len(hits) and "{" not in rest[:rest.find("/") + 1]:
				break
			events[m.group(1)] = {"seg": rest}
		# shared braces: "cell_loaded / cell_unloaded {cell} ..." gives the first no braces of its own
		for i, m in enumerate(hits):
			seg = events[m.group(1)]["seg"]
			if "{" not in seg and i + 1 < len(hits):
				events[m.group(1)]["seg"] = events[hits[i + 1].group(1)]["seg"]
	out = {}
	for name, e in events.items():
		seg = e["seg"].strip()
		b = re.search(r"\{[^}]*\}", seg)
		passes = b.group(0) if b else "NOT KNOWN"
		note = (seg[b.end():] if b else seg).strip(" ;/")
		out[name] = {"passes": passes, "note": note, "machine": machine_of(note)}
	return out


def machine_of(note):
	if "NOT KNOWN" in note and "machine" in note:
		return "not known"
	if re.search(r"every machine", note):
		return "every machine"
	if re.search(r"this machine|own machine|machine that asked|their own machine", note):
		return "one machine: the one named in the note"
	return "host"


EMIT = re.compile(r'Hooks\.emit\(\s*"([a-z][a-z0-9_]*)"')
EMIT_DATA = re.compile(r'Hooks\.emit\(\s*str\([^"]*"event",\s*"([a-z][a-z0-9_]*)"\)')


def raised():
	"""name -> [(file, line, text)] for every raise in core/ and mods/."""
	out = {}
	for f in gd_files("core", "mods"):
		for n, line in enumerate(read(f).split("\n"), 1):
			for rx in (EMIT, EMIT_DATA):
				m = rx.search(line)
				if m:
					shown = f.replace("/", "\\") if os.environ.get("SCRIPT_DOCS_BACKSLASH") else f   # made fault: paths as Windows writes them
					out.setdefault(m.group(1), []).append((shown.replace("\\", "/"), n, line.strip()))
	return out


def keys_of(line):
	m = re.search(r'Hooks\.emit\([^{]*(\{.*\})', line)
	if not m:
		return None
	return re.findall(r'"([a-z_0-9]+)"\s*:', m.group(1))


def guess_machine(files):
	"""A first draft of the machine, by the file that raises it. Read it against the line before keeping it."""
	if all(f.startswith("mods/base/scripts/") or f in ("core/npc.gd", "core/hours_keeper.gd", "core/bank_branches.gd",
			"core/world_save.gd", "core/modes.gd", "core/main.gd", "core/combat.gd", "core/notice.gd", "core/mood.gd",
			"core/street_errand.gd", "core/offers.gd", "core/barks.gd", "core/vehicle.gd", "core/prop.gd", "core/seats.gd",
			"core/radio.gd", "core/home_chest.gd", "core/home_berth.gd") for f in files):
		return "host"
	if all(f in ("core/photo_mode.gd", "core/metro_sound.gd") for f in files):
		return "this machine only"
	return "machine NOT KNOWN"


def event_example(name, passes):
	ks = re.findall(r"[a-z_][a-z0-9_]*", passes.split("}")[0]) if passes.startswith("{") else []
	ks = [k for k in ks if k not in ("and", "or", "a", "pedestrian", "player", "node", "null")][:1]
	use = f'info.get("{ks[0]}")' if ks else "info"
	return f'func _ready() -> void:\n\tHooks.on("{name}", func(info): print({use}))'


# ---- calls --------------------------------------------------------------------------------

def core_funcs(rel):
	"""function name -> (signature, comment, ...) for the non-underscore funcs of one script."""
	text = read(rel)
	lines = text.split("\n")
	out = {}
	up = re.match(r'extends "res://(core/[^"]+\.gd)"', text)
	if up and os.path.exists(os.path.join(ROOT, up.group(1))):
		out.update(core_funcs(up.group(1)))     # a method the script inherits is its own to a caller
	for i, line in enumerate(lines):
		m = re.match(r"(?:static )?func ([a-z][A-Za-z0-9_]*)\((.*?)\)(?: -> [^:]+)?:", line)
		if not m:
			continue
		doc = []
		j = i - 1
		while j >= 0 and lines[j].startswith("##"):
			doc.insert(0, lines[j][2:].strip())
			j -= 1
		out[m.group(1)] = {"args": m.group(2), "doc": " ".join(doc), "static": line.startswith("static")}
	return out


def base_calls():
	"""(receiver label, file of its script) -> {method: [script, ...]} for the base scripts."""
	calls = {}
	for f in gd_files("mods/base/scripts"):
		text = read(f)
		consts = {}
		for m in re.finditer(r'^const (\w+)\s*:?=\s*preload\("res://(core/[^"]+\.gd)"\)', text, re.M):
			consts[m.group(1)] = m.group(2)
		table = dict(NODES)
		table.update(AUTOLOADS)
		table.update(consts)
		for m in re.finditer(r"(?<![\w.])(" + "|".join(map(re.escape, table)) + r")\.([a-z][A-Za-z0-9_]*)\(", text):
			recv, meth = m.group(1), m.group(2)
			if meth in ENGINE:
				continue
			calls.setdefault((recv, table[recv]), {}).setdefault(meth, set()).add(os.path.basename(f))
	return calls


def measure():
	"""Step 1: every call the base scripts make, with or without a `##` comment above its func."""
	rows = []
	cache = {}
	for (recv, rel), meths in sorted(base_calls().items()):
		fs = cache.setdefault(rel, core_funcs(rel))
		for meth, users in sorted(meths.items()):
			f = fs.get(meth)
			state = "no func" if f is None else ("commented" if f["doc"] else "no comment")
			rows.append((recv, rel, meth, state, sorted(users)))
	return rows


def call_example(recv, rel, meth, f):
	args = [a.split(":")[0].split("=")[0].strip() for a in f["args"].split(",") if a.strip()]
	argl = ", ".join(a for a in args)
	if recv in ("main", "city"):
		head = f'func _example({argl}) -> void:\n\tvar {recv} = get_tree().current_scene' + (".city" if recv == "city" else "")
	elif recv in AUTOLOADS:
		head = f"func _example({argl}) -> void:\n\tpass"
	else:
		head = f'const {recv} := preload("res://{rel}")\n\nfunc _example({argl}) -> void:\n\tpass'
	call = f"{recv}.{meth}({argl})"
	if head.endswith("pass"):
		return head[:-4] + call
	return head + "\n\t" + call


# ---- the page -----------------------------------------------------------------------------

def render(events, rows):
	o = []
	o.append("# Script mods: every event and call you can rely on\n")
	o.append("*Written by `python3 tools/script_docs.py --write` from the comments in the code. Do not edit by hand: "
			 "change the comment in `core/hooks.gd` (events) or above the function in `core/` (calls) and write the page again. "
			 "`python3 tools/script_docs.py` fails when an event is raised in the code and not here, or the other way round, or this page is out of date.*\n")
	o.append("A script mod is any `.gd` file in a mod's `scripts/` folder. It extends Node, and in `_ready()` it listens: "
			 "`Hooks.on(\"player_joined\", func(info): ...)`. A script that does not load, or does not extend Node, is refused in one "
			 "line with its reason and the game goes on; `python3 tools/mod_scripts.py mods/<yours>` lists each refusal. "
			 "Nothing here is a fence: a script may call anything in the game. What is on this page is what the game's own scripts rely on, "
			 "and what has a written comment.\n")
	o.append("## Events\n")
	o.append("Each passes one Dictionary, `info`. \"Machine\" says where it is raised: the host (the machine that runs the world), "
			 "every machine, or one machine (the player's own). A key listed as `{a, b}` is in `info`.\n")
	ras = raised()
	for name in sorted(events):
		e = events[name]
		sites = sorted({s[0] for s in ras.get(name, [])})
		o.append(f"### `{name}`\n")
		o.append(f"- Passes: `{e['passes']}`")
		o.append(f"- Machine: {e['machine']}")
		if e["note"]:
			o.append(f"- Note: {e['note']}")
		o.append(f"- Raised in: {', '.join('`' + s + '`' for s in sites) if sites else 'nowhere'}")
		o.append("\n```gdscript\n" + event_example(name, e["passes"]) + "\n```\n")
	o.append("## Calls the base game's scripts make\n")
	o.append("Each is a function in `core/` that a script in `mods/base/scripts/` calls, with the `##` comment written above it.\n")
	promised, not_promised = [], []
	cache = {}
	for recv, rel, meth, state, users in measure():
		f = cache.setdefault(rel, core_funcs(rel)).get(meth)
		if state == "commented":
			promised.append((recv, rel, meth, f, users))
		else:
			not_promised.append((recv, rel, meth, state, users))
	for recv, rel, meth, f, users in promised:
		o.append(f"### `{recv}.{meth}({f['args']})`\n")
		o.append(f"- Defined in `{rel}`; used by {len(users)} base script{'s' if len(users) != 1 else ''}.")
		o.append(f"- {f['doc']}")
		o.append("\n```gdscript\n" + call_example(recv, rel, meth, f) + "\n```\n")
	o.append("## Not promised\n")
	o.append("The base game's scripts call these, but the function has no `##` comment in `core/` (or is not found there: a Godot "
			 "built-in or an inherited method). They may change without warning. Writing their comments is a later job.\n")
	for recv, rel, meth, state, users in not_promised:
		o.append(f"- `{recv}.{meth}` ({state}; `{rel}`)")
	return "\n".join(o) + "\n"


def examples_of(page):
	return re.findall(r"```gdscript\n(.*?)\n```", page, re.S)


def parse_examples(godot, page):
	"""S4: every example in one scratch script, parse-checked by one Godot run."""
	body = ["extends Node", "", "# --script mode has no autoloads: stand-ins, so the examples are checked for shape, not for the autoloads' own signatures", "var Hooks", "var Mods", "var Net", "var Rules", ""]
	for i, ex in enumerate(examples_of(page)):
		ex = ex.replace("func _ready()", f"func _ex{i}()").replace("func _example(", f"func _ex{i}(")
		consts = [l for l in ex.split("\n") if l.startswith("const ")]
		rest = [l for l in ex.split("\n") if not l.startswith("const ")]
		new = []
		for c in consts:       # a preloaded core script pulls the autoloads in, which --script mode lacks: stand-in, the path is checked here
			m = re.match(r'const (\w+) := preload\("res://([^"]+)"\)', c)
			if m and not os.path.exists(os.path.join(ROOT, m.group(2))):
				body.append("var path_missing_" + m.group(2).replace("/", "_").replace(".", "_"))
				body.append("this line is not GDScript")
			if m and f"var {m.group(1)}" not in body:
				new.append(f"var {m.group(1)}")
		body = [body[0], *new] + body[1:] if new else body
		body += rest + [""]
	scratch = os.path.join(ROOT, ".test", "script_docs_examples.gd")
	os.makedirs(os.path.dirname(scratch), exist_ok=True)
	with open(scratch, "w", encoding="utf-8") as f:
		f.write("\n".join(body))
	try:
		r = subprocess.run([godot, "--headless", "--path", ROOT, "--check-only", "--script", "res://.test/script_docs_examples.gd"],
						   capture_output=True, text=True, timeout=300)
	except subprocess.TimeoutExpired:
		return 1, ["the Godot parse run took more than 300 s"]
	bad = [l for l in (r.stdout + r.stderr).split("\n") if "ERROR" in l or "Parse Error" in l or "SCRIPT ERROR" in l]
	return r.returncode, bad


def main():
	args = sys.argv[1:]
	brk = next((a.split("=", 1)[1] for a in args if a.startswith("--break=")), "")
	hooks = read(HOOKS)
	if brk == "event":      # the block loses one line (an event the code raises)
		hooks = hooks.replace("##   player_left     {id}\n", "", 1)
	if brk == "ghost":      # the block gains an event nothing raises
		hooks = hooks.replace("##   player_left     {id}\n", "##   player_left     {id}\n##   ghost_event     {nothing}   nothing raises this\n", 1)
	events = parse_block(hooks)
	ras = raised()
	page = render(events, None)
	if "--draft" in args:
		for name in sorted(set(ras) - set(events)):
			sets = [keys_of(line) for _f, _n, line in ras[name]]
			ks = []
			for k in sets:
				for x in k or []:
					if x not in ks:
						ks.append(x)
			passes = "{" + ", ".join(ks) + "}" if ks and all(sets) else "{NOT KNOWN}"
			vary = len({tuple(sorted(k or [])) for k in sets}) > 1
			files = sorted({s[0] for s in ras[name]})
			where = guess_machine(files)
			print(f"##   {name:<15} {passes}   ({where}; {', '.join(files)}{'; some raises leave keys out' if vary and ks else ''})")
		return 0
	if "--measure" in args:
		rows = measure()
		for state in ("commented", "no comment", "no func"):
			print(f"{state}: {sum(1 for r in rows if r[3] == state)}")
		for r in rows:
			if r[3] != "commented":
				print(f"  {r[3]:<11} {r[0]}.{r[2]}  ({r[1]})")
		print(f"calls: {len(rows)}; base scripts: {len(gd_files('mods/base/scripts'))}")
		return 0
	if "--write" in args:
		with open(os.path.join(ROOT, PAGE), "w", encoding="utf-8", newline="\n") as f:
			f.write(page)
		print(f"wrote {PAGE}: {len(events)} events")
		return 0
	problems = []
	for name in sorted(set(ras) - set(events)):
		problems.append(f"S1 raised in the code ({ras[name][0][0]}:{ras[name][0][1]}), not in the comment block: {name}")
	for name in sorted(set(events) - set(ras)):
		problems.append(f"S2 in the comment block, raised nowhere: {name}")
	disk = read(PAGE) if os.path.exists(os.path.join(ROOT, PAGE)) else ""
	if brk == "stale":
		disk += "\nedited by hand\n"
	if disk != render(parse_block(read(HOOKS)), None):
		problems.append(f"S3 {PAGE} is not what the tool writes now (run it with --write)")
	godot = next((a.split("=", 1)[1] for a in args if a.startswith("--parse=")), "")
	if godot:
		code, bad = parse_examples(godot, page)
		for l in bad[:10]:
			problems.append("S4 " + l.strip())
		if code != 0 and not bad:
			problems.append(f"S4 the examples did not parse (godot exit {code})")
	for p in problems[:30]:
		print(p)
	if len(problems) > 30:
		print(f"... and {len(problems) - 30} more")
	print(f"events in the block: {len(events)}; raised in the code: {len(ras)}")
	print("SCRIPT_DOCS: " + ("FAIL" if problems else "PASS"))
	return 1 if problems else 0


if __name__ == "__main__":
	sys.exit(main())
