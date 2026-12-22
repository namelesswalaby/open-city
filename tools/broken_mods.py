#!/usr/bin/env python3
"""A broken mod does not break the game (P48): every way a modder can get a mod wrong, at once.

    python3 tools/broken_mods.py [--port=24611] [--godot=<path>] [--break=unguarded]

Writes a mod folder in the scratchpad (handed to the game with --mod-root=, so no other copy running
from this checkout sees it; taken away at the end) holding these mods, each wrong in one way:

    aa_late       needs zz_first, which comes after it by name     moved after it (told, not refused)
    ab_orphan     needs a mod that is not there                     refused
    ac_badjson    its mod.json is not JSON                          refused
    ba_twin1/2    both say they are the mod "twin"                  the second refused
    ca_model      a car and a chair whose models are not there      both refused
    cb_repeat     two cars of one id                                the second refused
    cc_shape      base:sedan with "mass": "heavy"; weather/chain.json with "start": "fog"
                                                                    both refused, the base game's kept
    cd_wheels     a car with "wheel_radius": 0                      refused
    ce_sandstorm  a weather no chain says what follows              refused
    cf_notjson    a car file that is not JSON                       refused
    zz_first      a good mod, with scripts/probe.gd: the game's half

Then starts a headless host with them, `-- --host --dump=14 --mod-root=<scratch>`, and, beside it,
a guest without them (`-- --join=127.0.0.1`). Verdicts:
  B1 the host started and wrote its lists (DUMP lines), exited with code 0, and no SCRIPT ERROR,
     Parse Error or crash in its log;
  B2 each refusal said in one line ("Mods: refused ...") naming the file or mod and why, and no
     other refusal (the base game refuses nothing of its own);
  B3 the game's half (probe.gd) passes: what was refused is not in the game and the base game's
     things are as they were (the sedan's mass a number, the weather's chain a list), the weather
     worked out for 40 days, aa_late loaded after zz_first;
  B4 the guest, without the mods, was told which it is missing (MODCHECK missing=...), and none of
     the refused mods is in that list (they were never the host's).
--break=unguarded starts the host with --mods-unguarded (nothing refused): must FAIL.
Ends with `BROKENMODS: PASS` or `BROKENMODS: FAIL`. The logs go to .test/broken_mods_host.log and
.test/broken_mods_guest.log.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CAR = {"name": "Scratch car", "color": "#808080", "mass": 800, "engine_force": 2200, "brake": 34,
       "max_steer": 0.55, "grip": 2.4, "body": [1.6, 0.65, 3.4], "cabin": [1.4, 0.55, 1.6],
       "wheel_radius": 0.3, "wheel_base": 2.1, "track": 1.4}

# (what the "Mods: refused" line names, the mod in its brackets, a word its reason holds)
EXPECTED = [
    ("the mod", "ab_orphan", "nobody_here"),
    ("the mod in ac_badjson", "ac_badjson", "not a JSON object"),
    ("the mod in ba_twin2", "twin", "ba_twin1"),
    ("vehicles/ghost.json", "ca_model", "models/nothing.glb"),
    ("props/ghost_chair.json", "ca_model", "models/no_chair.glb"),
    ("vehicles/two.json", "cb_repeat", "repeats the id cb_repeat:car"),
    ("vehicles/sedan_heavy.json", "cc_shape", "mass is text, not a number"),
    ("weather/chain.json", "cc_shape", "start is text, not a list"),
    ("vehicles/sled.json", "cd_wheels", "wheel_radius"),
    ("weather/states.json", "ce_sandstorm", "sandstorm"),
    ("vehicles/broken.json", "cf_notjson", "not a JSON object"),
    ("scripts/oops.gd", "cg_script", "did not load"),
]
# Mods that are the host's and that a guest without them must be told of; the refused never.
HOSTS_OWN = ["aa_late", "twin", "ca_model", "cb_repeat", "cc_shape", "cd_wheels", "ce_sandstorm", "cf_notjson", "cg_script", "zz_first"]
NEVER_THE_HOSTS = ["ab_orphan", "ac_badjson"]

PROBE = r'''extends Node
## tools/broken_mods.py's half in the game (P48): what the mods' loader refused is not in the game.
const Weather := preload("res://core/weather.gd")
var failed := 0


func _ready() -> void:
	if not multiplayer.is_server():
		return
	await get_tree().create_timer(2.0).timeout
	_say("sedan kept", Mods.defs.has("base:sedan") and typeof(Mods.defs["base:sedan"].get("mass")) in [TYPE_INT, TYPE_FLOAT] and str(Mods.defs["base:sedan"]["mod"]) == "base", "base:sedan is the base game's, its mass a number")
	_say("no ghost", not Mods.defs.has("ca_model:ghost") and not Mods.defs.has("ca_model:ghost_chair"), "the things whose models are missing are not in the game")
	_say("first of a repeat", Mods.defs.has("cb_repeat:car") and str(Mods.defs["cb_repeat:car"].get("name")) == "One", "cb_repeat:car is the first file's")
	_say("no sled", not Mods.defs.has("cd_wheels:sled"), "the car with no wheels is not in the game")
	_say("no broken", not Mods.defs.has("cf_notjson:broken"), "the file that is not JSON gave nothing")
	var ids: Array = Mods.mods.map(func(m): return str(m["id"]))
	_say("refused mods out", not ids.has("ab_orphan") and not ids.has("ac_badjson") and ids.count("twin") == 1, "mods: %s" % ", ".join(ids))
	_say("order", ids.find("aa_late") > ids.find("zz_first") and ids.find("zz_first") > 0, "aa_late after zz_first")
	var f: Dictionary = Weather.files()
	_say("weather kept", f["chain"].get("start") is Array and not (f["states"].get("states", {}) as Dictionary).has("sandstorm"), "the chain's start a list, no sandstorm")
	var seen := {}
	for wd in range(1, 41):
		for st in Weather.day_states(f, 7, [0, 0.0], wd)["states"]:
			seen[st] = true
	_say("weather runs", not seen.is_empty(), "40 days worked out: %s" % ", ".join(seen.keys()))
	print("BROKENPROBE: %s (%d failed)" % ["PASS" if failed == 0 else "FAIL", failed])


func _say(id: String, ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("BROKENPROBE %s %s: %s" % [id, "ok" if ok else "FAIL", what])
'''


def godot(given: str) -> str:
    if given:
        return given
    if os.environ.get("OC_GODOT"):
        return os.environ["OC_GODOT"]
    return shutil.which("godot") or "/Applications/Godot.app/Contents/MacOS/Godot"


def put(root: str, rel: str, content) -> None:
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content if isinstance(content, str) else json.dumps(content, indent=1))


def write_scratch() -> str:
    root = tempfile.mkdtemp(prefix="oc_broken_mods_")
    put(root, "aa_late/mod.json", {"id": "aa_late", "name": "Late", "needs": ["zz_first"]})
    put(root, "ab_orphan/mod.json", {"id": "ab_orphan", "needs": ["nobody_here"]})
    put(root, "ac_badjson/mod.json", '{ "id": "ac_badjson", ')
    put(root, "ba_twin1/mod.json", {"id": "twin"})
    put(root, "ba_twin2/mod.json", {"id": "twin"})
    put(root, "ca_model/mod.json", {"id": "ca_model"})
    put(root, "ca_model/vehicles/ghost.json", dict(CAR, name="Ghost", driver={"model": "models/nothing.glb", "seat": [0, 0.8, 0]}))
    put(root, "ca_model/props/ghost_chair.json", {"name": "Ghost chair", "model": "models/no_chair.glb", "size": [0.5, 0.9, 0.5]})
    put(root, "cb_repeat/mod.json", {"id": "cb_repeat"})
    put(root, "cb_repeat/vehicles/one.json", dict(CAR, id="cb_repeat:car", name="One"))
    put(root, "cb_repeat/vehicles/two.json", dict(CAR, id="cb_repeat:car", name="Two"))
    put(root, "cc_shape/mod.json", {"id": "cc_shape"})
    put(root, "cc_shape/vehicles/sedan_heavy.json", {"id": "base:sedan", "mass": "heavy"})
    put(root, "cc_shape/weather/chain.json", {"start": "fog"})
    put(root, "cd_wheels/mod.json", {"id": "cd_wheels"})
    put(root, "cd_wheels/vehicles/sled.json", dict(CAR, name="Sled", wheel_radius=0))
    put(root, "ce_sandstorm/mod.json", {"id": "ce_sandstorm"})
    put(root, "ce_sandstorm/weather/states.json", {"states": {"sandstorm": {"wind": 1, "sight": 80}}})
    put(root, "cf_notjson/mod.json", {"id": "cf_notjson"})
    put(root, "cf_notjson/vehicles/broken.json", '{ "name": "Broken", ')
    put(root, "cg_script/mod.json", {"id": "cg_script"})
    put(root, "cg_script/scripts/oops.gd", "extends Node\nfunc _ready( -> void:\n\tthis is not gdscript\n")
    put(root, "zz_first/mod.json", {"id": "zz_first", "name": "First"})
    put(root, "zz_first/scripts/probe.gd", PROBE)
    return root


def main() -> int:
    port = "24611"
    given = ""
    brk = ""
    for a in sys.argv[1:]:
        if a.startswith("--port="):
            port = a.split("=", 1)[1]
        elif a.startswith("--godot="):
            given = a.split("=", 1)[1]
        elif a.startswith("--break="):
            brk = a.split("=", 1)[1]
    g = godot(given)
    os.makedirs(os.path.join(ROOT, ".test"), exist_ok=True)
    host_log = os.path.join(ROOT, ".test", "broken_mods_host.log")
    guest_log = os.path.join(ROOT, ".test", "broken_mods_guest.log")
    scratch = write_scratch()
    host_args = [g, "--headless", "--path", ROOT, "--", "--host", "--dump=14", "--mod-root=" + scratch, "--port=" + port]
    if brk == "unguarded":
        host_args.append("--mods-unguarded")
    guest_args = [g, "--headless", "--path", ROOT, "--", "--join=127.0.0.1", "--port=" + port]
    fail = []
    code = -1
    try:
        with open(host_log, "w") as hl, open(guest_log, "w") as gl:
            host = subprocess.Popen(host_args, stdout=hl, stderr=subprocess.STDOUT)
            time.sleep(5)
            guest = subprocess.Popen(guest_args, stdout=gl, stderr=subprocess.STDOUT)
            try:
                code = host.wait(timeout=240)
            except subprocess.TimeoutExpired:
                host.kill()
                fail.append("B1 the host did not finish in 240 s")
            # The guest stays connected after the host's report: give it a moment, then stop it
            # (only this copy, by its own process).
            time.sleep(2)
            if guest.poll() is None:
                guest.kill()
                guest.wait()
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    host_out = open(host_log).read()
    guest_out = open(guest_log).read()

    # B1: up, listed, quit cleanly.
    dumps = sum(1 for l in host_out.splitlines() if l.startswith("DUMP "))
    hl_ = host_out.splitlines()
    bad = [l.strip() for i, l in enumerate(hl_) if ("SCRIPT ERROR" in l and "oops.gd" not in " ".join(hl_[i:i + 2])) or ("Parse Error" in l and "SCRIPT ERROR" not in l) or "CrashHandler" in l or "Program crashed" in l]
    if dumps < 100:
        fail.append("B1 the host wrote %d DUMP lines (under 100: it did not come up)" % dumps)
    if code != 0:
        fail.append("B1 the host exited with code %d" % code)
    for l in bad[:4]:
        fail.append("B1 the host's log has: " + l[:160])
    print("BROKENMODS B1: %d DUMP lines, exit code %d, %d error lines" % (dumps, code, len(bad)))

    # B2: each refusal in one line, and nothing else refused.
    refusals = [l.strip() for l in host_out.splitlines() if l.startswith("Mods: refused ")]
    for what, mod, word in EXPECTED:
        head = "Mods: refused %s (mod %s): " % (what, mod)
        hit = [l for l in refusals if l.startswith(head) and word in l]
        if not hit:
            fail.append("B2 no line '%s...' with '%s'" % (head, word))
    extra = [l for l in refusals if not any(l.startswith("Mods: refused %s (mod %s): " % (w, m)) for w, m, _ in EXPECTED)]
    for l in extra:
        fail.append("B2 refused besides: " + l[:160])
    if "Mods: aa_late loads after zz_first, which it needs" not in host_out:
        fail.append("B2 the host did not say that aa_late loads after zz_first")
    print("BROKENMODS B2: %d refusals said, %d of %d expected, %d besides" % (len(refusals), len(EXPECTED) - sum(1 for f in fail if f.startswith("B2 no line")), len(EXPECTED), len(extra)))
    for l in refusals:
        print("  " + l)

    # B3: the game's half.
    for l in host_out.splitlines():
        if l.startswith("BROKENPROBE"):
            print("  " + l)
    if "BROKENPROBE: PASS" not in host_out:
        fail.append("B3 the game's half did not pass")

    # B4: the guest is told.
    told = [l.strip() for l in guest_out.splitlines() if l.startswith("MODCHECK")]
    print("BROKENMODS B4: guest says %s" % (told[0] if told else "nothing"))
    if not told or not told[0].startswith("MODCHECK missing="):
        fail.append("B4 the guest was not told it lacks the host's mods")
    else:
        line = told[0].split(" different=")[0]
        for m in HOSTS_OWN:
            if '"%s"' % m not in line:
                fail.append("B4 the guest was not told it lacks %s" % m)
        for m in NEVER_THE_HOSTS:
            if '"%s"' % m in line:
                fail.append("B4 the guest was told of %s, which the host refused" % m)

    for f in fail:
        print("BROKENMODS: " + f)
    print("BROKENMODS: %s" % ("FAIL" if fail else "PASS"))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
