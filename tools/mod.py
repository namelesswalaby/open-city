#!/usr/bin/env python3
"""A modder's first hour (P14): builds a mod from data only and checks that the game takes it.

    python3 tools/mod.py [--port=24611] [--godot=<path>] [--break=horn|lore|example]

1. Reads every data file of mods/example/ (the sample mod: a car, its sound set with its own horn,
   a block on a map of its own, a rule its script reads) and checks it is well formed.
2. Writes a scratch mod, zz_modcheck, in a folder of its own in the scratchpad (handed to the game
   with --mod-root=, so no other copy running from this checkout sees it; taken away at the end), with
   what a modder does to the base game without touching mods/base/: a sound replaced by name
   (sounds/horn.wav) and one line of lore (lore/college.json, "adds": true).
3. Starts a headless host on the example's map, `-- --host --mod --map=example:yard`, whose half
   (tools/mod_check.gd) checks M1 to M7 in the game, and reads its verdicts.

Ends with `MOD: PASS` or `MOD: FAIL`. Each break must FAIL: --break=horn (the scratch horn has
another name: M6), --break=lore (the lore file without "adds", so it replaces the map's lore whole:
M7), --break=example (the example mod skipped: M1 to M5).
Godot: --godot=, else OC_GODOT, else `godot` on PATH, else the Mac's application. The log goes to
.test/mod.log.
"""
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLE = os.path.join(ROOT, "mods", "example")
LINE = "The college clock was set five minutes fast in its first year so that nobody would be late, and nobody has dared put it right."


def godot(given: str) -> str:
    if given:
        return given
    if os.environ.get("OC_GODOT"):
        return os.environ["OC_GODOT"]
    return shutil.which("godot") or "/Applications/Godot.app/Contents/MacOS/Godot"


def tone(path: str, freq: float, seconds: float) -> None:
    """A plain sine stand-in, mono 22.05 kHz 16-bit: only its name matters to the check."""
    sr = 22050
    n = int(sr * seconds)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", int(0.4 * 32767 * math.sin(2 * math.pi * freq * i / sr))) for i in range(n)))


def example_files(fail: list) -> None:
    need = ["mod.json", "vehicles/runabout.json", "car_sounds/runabout.json", "sounds/runabout_horn.wav",
            "blocks/kiosk_yard.json", "maps/yard.json", "rules/greeting.json", "scripts/greeter.gd", "README.md"]
    for rel in need:
        if not os.path.isfile(os.path.join(EXAMPLE, rel)):
            fail.append("mods/example/%s is missing" % rel)
    for folder, _dirs, files in os.walk(EXAMPLE):
        for f in files:
            if f.endswith(".json"):
                p = os.path.join(folder, f)
                try:
                    json.load(open(p, encoding="utf-8"))
                except ValueError as e:
                    fail.append("%s does not read: %s" % (os.path.relpath(p, ROOT), e))


def write_scratch(brk: str) -> str:
    """The scratch mod, in a folder of its own outside the project (--mod-root=), seen by this run only."""
    root = tempfile.mkdtemp(prefix="oc_modcheck_")
    SCRATCH = os.path.join(root, "zz_modcheck")
    os.makedirs(os.path.join(SCRATCH, "sounds"))
    os.makedirs(os.path.join(SCRATCH, "lore"))
    json.dump({"id": "zz_modcheck", "name": "Mod check (scratch)", "version": "0"}, open(os.path.join(SCRATCH, "mod.json"), "w"))
    tone(os.path.join(SCRATCH, "sounds", "horns.wav" if brk == "horn" else "horn.wav"), 523.25, 0.4)
    lore = {"map": "base:region", "districts": [{"id": "college", "story": LINE}]}
    if brk != "lore":
        lore["adds"] = True
    json.dump(lore, open(os.path.join(SCRATCH, "lore", "college.json"), "w"), indent=1)
    return root


def main() -> int:
    port, given, brk = "24611", "", ""
    for a in sys.argv[1:]:
        if a.startswith("--port="):
            port = a.split("=", 1)[1]
        elif a.startswith("--godot="):
            given = a.split("=", 1)[1]
        elif a.startswith("--break="):
            brk = a.split("=", 1)[1]
    fail: list = []
    example_files(fail)
    for f in fail:
        print("MOD: " + f)
    shown = len(fail)
    scratch_root = write_scratch(brk)
    os.makedirs(os.path.join(ROOT, ".test"), exist_ok=True)
    log_path = os.path.join(ROOT, ".test", "mod.log")
    args = [godot(given), "--headless", "--path", ROOT, "--", "--host", "--mod", "--map=example:yard", "--mod-line=" + LINE, "--mod-root=" + scratch_root, "--port=" + port]
    if brk == "example":
        args.append("--skip-mod=example")
    code = -1
    out = ""
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=240)
        code, out = r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        fail.append("the game did not finish in 240 s")
    finally:
        shutil.rmtree(scratch_root, ignore_errors=True)
    open(log_path, "w").write(out)
    for line in out.splitlines():
        if line.startswith("MODCHECK"):
            print(line)
        if "Parse Error" in line or "SCRIPT ERROR" in line:
            fail.append("the log has: " + line.strip()[:160])
    if "MOD: PASS" not in out:
        fail.append("the game's half did not pass (log: .test/mod.log)")
    if code != 0:
        fail.append("the game exited with code %d" % code)
    for f in fail[shown:]:
        print("MOD: " + f)
    print("MOD: %s" % ("FAIL" if fail else "PASS"))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
