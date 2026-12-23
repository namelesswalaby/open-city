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
On the Windows PC it runs through .test/checks/room.py like any game start.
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


def read_log(text, mod_id):
	"""(refusals of this mod [(what, why)], engine error lines that name a script, loaded?)"""
	refusals, errors, loaded = [], [], False
	lines = text.split("\n")
	for i, line in enumerate(lines):
		m = REFUSED.match(line.strip())
		if m and m.group(2) == mod_id:
			refusals.append((m.group(1), m.group(3)))
		if re.match(r"Mods: \d+ loaded", line):
			loaded = True
		if SCRIPT_ERR.match(line) and ("scripts/" in line or "Parse Error" in line or "Compile Error" in line):
			errors.append(line.strip())
			if i + 1 < len(lines) and lines[i + 1].strip().startswith("at:"):
				errors.append(lines[i + 1].strip())
	return refusals, errors, loaded


def mod_id_of(folder):
	with open(os.path.join(folder, "mod.json"), encoding="utf-8") as f:
		info = json.load(f)
	return str(info.get("id", os.path.basename(os.path.normpath(folder))))


def judge(text, mod_id, code):
	refusals, errors, loaded = read_log(text, mod_id)
	for what, why in refusals:
		print(f"refused {what}: {why}")
	for e in errors:
		print("  engine: " + e)
	if code != 0:
		print(f"the game exited with code {code}, not 0")
	if not loaded:
		print("the game did not get as far as loading mods")
	return "PASS" if (not refusals and code == 0 and loaded) else "FAIL"


def main():
	args = [a for a in sys.argv[1:] if not a.startswith("--")]
	opt = {a.split("=", 1)[0]: a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--") and "=" in a}
	if "--selftest" in sys.argv:
		bad = "Mods: refused scripts/x.gd (mod m): a script must extend Node\nMods: 2 loaded, 0 spawnable things, 1 maps, 1 refused, from a\n"
		ok = "Mods: 2 loaded, 0 spawnable things, 1 maps, 0 refused, from a\n"
		r1 = judge(bad, "m", 0)
		r2 = judge(ok, "m", 0)
		r3 = judge(ok, "m", 139)
		good = (r1, r2, r3) == ("FAIL", "PASS", "FAIL")
		print("MOD_SCRIPTS: " + ("PASS" if good else "FAIL") + " (selftest)")
		return 0 if good else 1
	if not args or not os.path.exists(os.path.join(args[0], "mod.json")):
		print("usage: mod_scripts.py <a mod folder with a mod.json>")
		print("MOD_SCRIPTS: FAIL")
		return 2
	folder = os.path.abspath(args[0])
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
		r = subprocess.run(["perl", "-e", f"alarm {secs}; exec @ARGV", "--"] + cmd, capture_output=True, text=True)
		code = r.returncode
		text = r.stdout + "\n" + r.stderr
		for private, shown in ((scratch or "\0", "<your mod>/.."), (ROOT, ".")):    # no folder of this machine in what is printed
			text = text.replace(os.path.join(private, ""), shown + "/") if private != "\0" else text
	finally:
		if scratch:
			shutil.rmtree(scratch, ignore_errors=True)
	verdict = judge(text, mod_id, code)
	print("MOD_SCRIPTS: " + verdict)
	return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
	sys.exit(main())
