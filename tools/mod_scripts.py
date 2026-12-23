#!/usr/bin/env python3
"""Does this one mod's scripts load? Says each refusal and why (card B04).

    python3 tools/mod_scripts.py <mod folder> [--port=24650] [--godot=<path>] [--secs=240]

Starts one headless host with the base game and only this mod (every other mod in mods/ is switched
off with --skip-mod=; a folder outside mods/ is copied to a scratch root and given with --mod-root=),
reads the loader's own `Mods: refused ...` lines (core/mod_loader.gd, core/hooks.gd: a script that
does not load, or does not extend Node), and prints each one for this mod, with any `SCRIPT ERROR`
line the engine wrote about its scripts. It does not judge what a script does, only whether it loads.
A mod's data refused for another reason (a car without wheels) is printed too: it is the same
loader's word. Ends with `MOD_SCRIPTS: PASS` (the mod loaded and nothing of it was refused) or
`MOD_SCRIPTS: FAIL` (each reason above it). `--selftest` runs the reading of a log alone.
It starts one game copy and runs on any machine with Python (the Windows room gate is not used (E): it is one headless copy,
with a time limit of its own). A mod whose mod.json is an empty object is skipped by the loader without a word; this
tool says so and fails. It fails too when the log shows the loader did not load exactly the base game and this mod, or
when the engine wrote a parse error about this mod's scripts even though the loader said nothing.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFUSED = re.compile(r"^Mods: refused (.*?) \(mod ([^)]*)\): (.*)$")
SCRIPT_ERR = re.compile(r"^(SCRIPT ERROR|ERROR): .*")


def read_log(text, mod_id, folder):
	"""(refusals of this mod [(what, why)], engine error lines about this mod's scripts, how many mods the loader said it loaded or None)"""
	refusals, errors, loaded = [], [], None
	lines = text.split("\n")
	mark = folder + "/scripts/"
	for i, line in enumerate(lines):
		m = REFUSED.match(line.strip())
		if m and m.group(2) == mod_id:
			refusals.append((m.group(1), m.group(3)))
		n = re.match(r"Mods: (\d+) loaded", line)
		if n:
			loaded = int(n.group(1))
		if SCRIPT_ERR.match(line):
			nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
			if mark in line or (nxt.startswith("at:") and mark in nxt):
				errors.append(line.strip())
				if nxt.startswith("at:"):
					errors.append(nxt)
	return refusals, errors, loaded


def mod_id_of(folder):
	with open(os.path.join(folder, "mod.json"), encoding="utf-8") as f:
		info = json.load(f)
	return str(info.get("id", os.path.basename(os.path.normpath(folder))))


def judge(text, mod_id, code, folder="", want=2):
	"""want: how many mods the loader should have loaded: the base game and this mod (1 when this is the base)."""
	refusals, errors, loaded = read_log(text, mod_id, folder or mod_id)
	for what, why in refusals:
		print(f"refused {what}: {why}")
	for e in errors:
		print("  engine: " + e)
	if code != 0:
		print(f"the game exited with code {code}, not 0")
	if loaded is None:
		print("the game did not get as far as loading mods")
	elif loaded != want:
		print(f"the loader loaded {loaded} mods, not {want} (the base game and this mod): this mod was not loaded, and the loader did not say why")
	ok = not refusals and not errors and code == 0 and loaded == want
	return "PASS" if ok else "FAIL"


def main():
	args = [a for a in sys.argv[1:] if not a.startswith("--")]
	opt = {a.split("=", 1)[0]: a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--") and "=" in a}
	if "--selftest" in sys.argv:
		bad = "Mods: refused scripts/x.gd (mod m): a script must extend Node\nMods: 2 loaded, 0 spawnable things, 1 maps, 1 refused, from a\n"
		ok = "Mods: 2 loaded, 0 spawnable things, 1 maps, 0 refused, from a\n"
		base_only = "Mods: 1 loaded, 0 spawnable things, 1 maps, 0 refused, from a\n"
		silent = "SCRIPT ERROR: Parse Error: Expected X\n          at: GDScript::reload (res://mods/m/scripts/o.gd:3)\n" + ok
		got = (judge(bad, "m", 0, "m"), judge(ok, "m", 0, "m"), judge(ok, "m", 139, "m"), judge(base_only, "m", 0, "m"), judge(silent, "m", 0, "m"))
		good = got == ("FAIL", "PASS", "FAIL", "FAIL", "FAIL")
		print("MOD_SCRIPTS: " + ("PASS" if good else "FAIL") + " (selftest)")
		return 0 if good else 1
	if not args or not os.path.exists(os.path.join(args[0], "mod.json")):
		print("usage: mod_scripts.py <a mod folder with a mod.json>")
		print("MOD_SCRIPTS: FAIL")
		return 2
	folder = os.path.abspath(args[0])
	try:
		with open(os.path.join(folder, "mod.json"), encoding="utf-8") as f:
			info = json.load(f)
	except ValueError:
		info = None
	if not isinstance(info, dict) or not info:
		print("mod.json is not a JSON object, or is an empty one: the loader skips it without a word, so no script of this mod would load")
		print("MOD_SCRIPTS: FAIL")
		return 1
	mod_id = mod_id_of(folder)
	mods_dir = os.path.join(ROOT, "mods")
	skip = []
	for name in sorted(os.listdir(mods_dir)):
		mj = os.path.join(mods_dir, name, "mod.json")
		if os.path.exists(mj):
			i = mod_id_of(os.path.join(mods_dir, name))
			if i not in ("base", mod_id):
				skip.append("--skip-mod=" + i)
	scratch = None
	extra = []
	if os.path.dirname(folder) != mods_dir:
		scratch = os.path.realpath(tempfile.mkdtemp(prefix="mod_scripts_"))
		shutil.copytree(folder, os.path.join(scratch, os.path.basename(folder)))
		extra = ["--mod-root=" + scratch]
	godot = opt.get("--godot") or shutil.which("godot") or "/Applications/Godot.app/Contents/MacOS/Godot"
	secs = int(opt.get("--secs", "240"))
	cmd = [godot, "--headless", "--path", ROOT, "--", "--host", "--dump=2", "--port=" + opt.get("--port", "24650")] + skip + extra
	try:
		r = subprocess.run(cmd, capture_output=True, text=True, timeout=secs)
		code = r.returncode
		text = r.stdout + "\n" + r.stderr
		for private, shown in ((scratch or "\0", "<your mod>/.."), (ROOT, ".")):    # no folder of this machine in what is printed
			text = text.replace(os.path.join(private, ""), shown + "/") if private != "\0" else text
	except subprocess.TimeoutExpired:
		print(f"the game was still running after {secs} s")
		print("MOD_SCRIPTS: FAIL")
		return 1
	finally:
		if scratch:
			shutil.rmtree(scratch, ignore_errors=True)
	verdict = judge(text, mod_id, code, os.path.basename(folder), 1 if mod_id == "base" else 2)
	print("MOD_SCRIPTS: " + verdict)
	return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
	sys.exit(main())
