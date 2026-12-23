#!/usr/bin/env python3
"""Every key a modder can set is written down, and nothing is written down that the game does not read (P52).

    python3 tools/mod_docs.py [--list] [--break=row|ghost]

Each subject below is one README and the data it describes. A README keeps its keys in tables under
a heading that begins `## Every key`: one row a key, the key in back quotes in the first cell
(`parent.key` for a key inside a record is fine; the last part is the key), then its unit, its
default and what it does. For each subject:

  D1  every key in the subject's files (at any depth) that its readers name in their code is in a
      table: a key the game reads and the README does not say is a key a modder cannot find;
  D2  every key in a table is named in its readers' code: a key the game never reads is a promise
      the game does not keep;
  D3  (for a scene node's settings, the mill's drive) every `@export var` of the script is in a
      table, and every row is one of them;
  D4  each README holds at least one worked example (an indented or fenced block of JSON, or a node
      and its settings) under a heading that begins `## In a mod` or `## A worked example`.

"Named in the code" is a word in quotes in a reader script, a Python checker's too (`.get("reach", 3.0)`,
`d["doors"]`): a key read only through a variable is not seen, so a subject whose keys are read that
way lists them in `also_read`. Keys that are names a modder chooses (a weather's name, a trade's
name) are not keys and are left out with `names`. Keys that are notes for people (`about`, `_about`,
`note`, anything ending `_about`) are never checked.

--list prints, for each subject, every key found in its files with the code's default (the second
argument of the first `.get("key", ...)` in its readers), for writing a table.
--break=row drops the first row of the weather's table before checking (D1 must FAIL);
--break=ghost adds a row for a key nothing reads (D2 must FAIL).
Ends with `MOD_DOCS: PASS` or `MOD_DOCS: FAIL`.
"""

import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "mods/base"

# readers: the scripts that read the subject's files (globs from the project's root).
# names: keys that are names a modder picks, not keys of the format.
SUBJECTS = [
	{"name": "cinemas", "readme": f"{BASE}/cinemas/README.md", "files": [f"{BASE}/cinemas/*.json"],
	 "readers": ["mods/base/scripts/cinema.gd"]},
	{"name": "films", "readme": f"{BASE}/films/README.md", "files": [f"{BASE}/films/*.json"],
	 "readers": ["mods/base/scripts/cinema.gd"]},
	{"name": "freight", "readme": f"{BASE}/freight/README.md", "files": [f"{BASE}/freight/*.json"],
	 "readers": ["core/freight.gd", "core/trains.gd"]},
	{"name": "weather", "readme": f"{BASE}/weather/README.md", "files": [f"{BASE}/weather/*.json"],
	 "readers": ["core/weather.gd", "core/weather_sound.gd", "core/lightning.gd", "core/bolt_look.gd",
				 "core/haze.gd", "core/daylight.gd", "core/look.gd", "core/rain_*.gd", "core/*.gd"],
	 "names": ["clear", "overcast", "drizzle", "rain", "storm", "fog"]},
	{"name": "hours", "readme": f"{BASE}/hours/README.md", "files": [f"{BASE}/hours/*.json"],
	 "readers": ["core/hours.gd", "core/hours_keeper.gd", "core/people.gd", "core/far_crowd.gd",
				 "mods/base/scripts/ambient.gd", "core/police*.gd", "mods/base/scripts/*.gd"], "names": ["quarry"]},
	{"name": "lobbies", "readme": f"{BASE}/lobbies/README.md", "files": [f"{BASE}/lobbies/*.json"],
	 "readers": ["core/blocks/board.gd"]},
	{"name": "economy", "readme": f"{BASE}/economy/README.md", "files": [f"{BASE}/economy/*.json"],
	 "readers": ["core/economy.gd", "core/bank.gd", "core/purse_loss.gd", "tools/bank.gd", "core/bank_branches.gd", "tools/bank_branches.gd"], "names": ["baker", "shop", "pub", "filling", "van_driver", "van_guard", "bank", "test_branch"]},
	{"name": "homes", "readme": f"{BASE}/homes/README.md", "files": [f"{BASE}/homes/*.json"],
	 "readers": ["core/home.gd", "core/home_*.gd", "core/homes/*.gd"]},
	{"name": "lines", "readme": f"{BASE}/lines/README.md", "files": [f"{BASE}/lines/*.json"],
	 "readers": ["core/lines.gd", "core/trains.gd", "core/metro*.gd", "core/map_view.gd", "core/aboard.gd",
				 "core/ways.gd", "tools/check_lines.py"], "names": ["lamp"]},
	{"name": "trains", "readme": f"{BASE}/trains/README.md", "files": [f"{BASE}/trains/*.json"],
	 "readers": ["core/trains.gd", "core/metro*.gd", "core/aboard.gd", "core/ride_lights.gd", "tools/check_metro_car.py", "art/metro_car.py"],
	 "names": ["lamp"]},
	{"name": "people on foot", "readme": f"{BASE}/npcs/README.md",
	 "files": [f"{BASE}/npcs/pedestrian.json", "mods/example_people/npcs/*.json"],
	 "readers": ["core/npc.gd", "core/prop.gd", "core/figure.gd", "core/clothes.gd", "mods/base/scripts/ambient.gd"]},
	{"name": "ambience", "readme": f"{BASE}/ambience/README.md", "files": [f"{BASE}/ambience/*.json"],
	 "readers": ["core/place_sound.gd"]},
	{"name": "earthworks", "readme": f"{BASE}/maps/EARTHWORKS.md", "files": [f"{BASE}/maps/*.json"],
	 "path": "earthworks", "readers": ["core/earthworks.gd", "tools/check_earth.py"]},
	{"name": "talk", "readme": f"{BASE}/talk/README.md", "files": [f"{BASE}/talk/*.json"],
	 "readers": ["mods/base/scripts/talk.gd", "core/barks.gd"], "names": ["gun_seen"]},
	{"name": "mill drive", "readme": f"{BASE}/blocks/MILL_DRIVE.md", "exports": "core/blocks/mill_drive.gd"},
]

NOTES = re.compile(r"^(about|_about|note|_.*|.*_about)$")
WORD = re.compile(r'"([A-Za-z_][A-Za-z0-9_]*)"|\'([A-Za-z_][A-Za-z0-9_]*)\'')
GET = re.compile(r'\.get\("([A-Za-z_][A-Za-z0-9_]*)",\s*([^)\n]*?)\)')
EXPORT = re.compile(r"^@export[^\n]*?\bvar\s+([A-Za-z_][A-Za-z0-9_]*)", re.M)
ROW = re.compile(r"^\|\s*`([A-Za-z_][A-Za-z0-9_.]*)`")


def rel(p):
	return os.path.join(ROOT, p)


def keys_of(v, out):
	if isinstance(v, dict):
		for k, x in v.items():
			if not NOTES.match(k):
				out.add(k)
				keys_of(x, out)
	elif isinstance(v, list):
		for x in v:
			keys_of(x, out)
	return out


def readme_rows(text):
	"""The keys in the tables under `## Every key...` headings."""
	rows, on = [], False
	for line in text.splitlines():
		if line.startswith("## "):
			on = line.startswith("## Every key")
			continue
		m = ROW.match(line) if on else None
		if m and not set(line.replace("|", "").strip()) <= set("-: "):
			rows.append(m.group(1))
	return rows


def has_example(text):
	on, body = False, []
	for line in text.splitlines():
		if line.startswith("## "):
			on = line.startswith("## In a mod") or line.startswith("## A worked example")
			continue
		if on:
			body.append(line)
	b = "\n".join(body)
	return bool(re.search(r"^(    |\t)\S", b, re.M) or "```" in b)


def main():
	args = sys.argv[1:]
	brk = next((a.split("=", 1)[1] for a in args if a.startswith("--break=")), "")
	listing = "--list" in args
	fails = 0

	def say(ok, what):
		nonlocal fails
		if not ok:
			fails += 1
		print(("  ok   " if ok else "  FAIL ") + what)

	for s in SUBJECTS:
		print(f"{s['name']}: {s['readme']}")
		if not os.path.exists(rel(s["readme"])):
			say(False, "D0 no README")
			continue
		text = open(rel(s["readme"]), encoding="utf-8").read()
		rows = readme_rows(text)
		if s["name"] == "weather" and brk == "row" and rows:
			rows = rows[1:]
		if s["name"] == "weather" and brk == "ghost":
			rows.append("snowdrift_depth")
		documented = {r.split(".")[-1] for r in rows}
		dupes = sorted({r for r in rows if rows.count(r) > 1})
		if "exports" in s:
			code = open(rel(s["exports"]), encoding="utf-8").read()
			ex = set(EXPORT.findall(code))
			if brk == "ghost":
				documented.add("snowdrift_depth")
			say(not (ex - documented), f"D3 every setting of {s['exports']} in a table ({len(ex)})"
				+ (f": missing {sorted(ex - documented)}" if ex - documented else ""))
			say(not (documented - ex), "D3 every row a setting"
				+ (f": not settings {sorted(documented - ex)}" if documented - ex else ""))
		else:
			files = sorted({f for g in s["files"] for f in glob.glob(rel(g))})
			found = set()
			for f in files:
				d = json.load(open(f, encoding="utf-8"))
				if s.get("path"):
					d = d.get(s["path"], []) if isinstance(d, dict) else []
				keys_of(d, found)
			found = {k for k in found if ":" not in k and "*" not in k} - set(s.get("names", []))
			readers = list(dict.fromkeys(f for g in s["readers"] for f in sorted(glob.glob(rel(g)))))
			words, defaults = set(), {}
			for r in readers:
				code = open(r, encoding="utf-8").read()
				words |= {a or b for a, b in WORD.findall(code)}
				for k, dflt in GET.findall(code):
					defaults.setdefault(k, dflt.strip())
			words |= set(s.get("also_read", []))
			read = found & words
			unread = sorted(found - words)
			if listing:
				for k in sorted(found):
					print(f"    {k:24} default {defaults.get(k, '-'):18} {'' if k in words else '(no reader names it)'}")
			missing = sorted(read - documented)
			say(not missing, f"D1 every key read is in a table ({len(read)} read, {len(documented)} rows)"
				+ (f": missing {missing}" if missing else ""))
			ghosts = sorted(documented - words)
			say(not ghosts, "D2 every row is read by the code" + (f": nothing reads {ghosts}" if ghosts else ""))
			if unread:
				print(f"  note in the files but named by no reader (left for a person to judge): {unread}")
		say(not dupes, "D1 no key twice" + (f": {dupes}" if dupes else ""))
		say(has_example(text), "D4 a worked example")
	print("MOD_DOCS: " + ("PASS" if fails == 0 else f"FAIL ({fails})"))
	return 1 if fails else 0


if __name__ == "__main__":
	sys.exit(main())
