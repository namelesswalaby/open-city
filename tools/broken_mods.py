#!/usr/bin/env python3
"""A broken mod does not break the game (P48): every way a modder can get a mod wrong, at once.

    python3 tools/broken_mods.py [--port=24611] [--godot=<path>] [--break=unguarded|hidden] [--selftest]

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
  B5 the judge fails these logs made wrong (a runtime error by the refusal, a parse error in another
     file, a second probe verdict, a probe FAIL, a SCRIPT ERROR on the guest, two MODCHECK lines).
--break=unguarded starts the host with --mods-unguarded (nothing refused): must FAIL.
--break=hidden adds a script that takes oops.gd out of Mods.refused after the log said it: must FAIL
  (the refusal is asserted in what the screen reads, not only in the log).
--selftest runs B5 alone on the last run's logs.
Ends with `BROKENMODS: PASS` or `BROKENMODS: FAIL`. The logs go to .test/broken_mods_host.log and
.test/broken_mods_guest.log.
"""
import builtins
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
	var oops: Array = Mods.refused.filter(func(e): return str(e.get("mod")) == "cg_script" and str(e.get("what")) == "scripts/oops.gd")
	_say("script refused", oops.size() == 1 and "did not load" in str(oops[0].get("why")), "the screen's list (Mods.refused) has cg_script's scripts/oops.gd once: %s" % str(oops))
	var main = get_tree().current_scene
	var lines = main.get("_status_lines") if main != null else null
	var line = lines.get("mods_refused") if lines is Dictionary else null
	var shown: String = line.text if line is Label else ""
	_say("screen says", line is Label and line.visible and shown.begins_with("A mod was refused: ") and ("and %d more" % (Mods.refused.size() - 1)) in shown, "the mod line on the screen counts all %d refused: '%s'" % [Mods.refused.size(), shown])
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


HIDE = """extends Node
## --break=hidden: the log has said oops.gd was refused; take it out of what the screen reads.
func _ready() -> void:
	Mods.refused = Mods.refused.filter(func(e): return str(e.get("mod")) != "cg_script")
"""


def write_scratch(brk: str = "") -> str:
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
    if brk == "hidden":
        put(root, "zz_first/scripts/a_hide.gd", HIDE)
    return root


PROBE_CHECKS = 11   # the BROKENPROBE <id> lines PROBE says, each "ok" for a pass


def error_blocks(text: str) -> list:
    """Each error the engine printed, with the lines under it: [[first line, line under, ...], ...].
    An error starts at a line holding SCRIPT ERROR, Parse Error, CrashHandler or Program crashed, or
    at a line starting ERROR:, and takes the indented lines after it."""
    blocks = []
    cur = None
    for l in text.splitlines():
        s = l.strip()
        starts = ("SCRIPT ERROR" in l or "Parse Error" in l or "CrashHandler" in l or "Program crashed" in l
                  or s.startswith("ERROR:"))
        if starts and not l[:1].isspace():
            cur = [s]
            blocks.append(cur)
        elif cur is not None and l[:1].isspace() and s:
            cur.append(s)
        else:
            cur = None
    return blocks


def the_oops_parse(block: list) -> bool:
    """The one error a broken script is let off: its parse error, said where oops.gd fails, or
    the loader saying oops.gd did not load for a parse error. Nothing else, and not a runtime error."""
    head = block[0]
    at = next((x for x in block[1:] if x.startswith("at:")), "")
    if head.startswith("SCRIPT ERROR: Parse Error:"):
        return at.startswith("at: GDScript::reload (") and "/cg_script/scripts/oops.gd:" in at
    if head.startswith("ERROR: Failed to load script ") and head.endswith('with error "Parse error".'):
        return '/cg_script/scripts/oops.gd"' in head
    return False


def bad_lines(text: str, let_off_oops: bool) -> list:
    """The errors that fail the check: any SCRIPT ERROR, Parse Error or crash, except (on the host
    only) the broken script's own parse error. ERROR: lines that are none of those (a JSON file
    that is not JSON, said by the engine) are the mods' refusals, said again, and pass."""
    out = []
    for b in error_blocks(text):
        head = b[0]
        serious = ("SCRIPT ERROR" in head or "Parse Error" in head or "CrashHandler" in head or "Program crashed" in head
                   or head.startswith("ERROR: Failed to load script"))
        if not serious:
            continue
        if let_off_oops and the_oops_parse(b):
            continue
        out.append(head + (" " + b[1] if len(b) > 1 else ""))
    return out


def judge(host_out: str, guest_out: str, code: int, quiet: bool = False) -> list:
    """The verdicts B1 to B4 on the two logs and the host's exit code: the list of what failed."""
    print = (lambda *a, **k: None) if quiet else builtins.print
    fail = []
    # B1: up, listed, quit cleanly; no error on either side but the broken script's own parse error.
    dumps = sum(1 for l in host_out.splitlines() if l.startswith("DUMP "))
    bad = bad_lines(host_out, True)
    gbad = bad_lines(guest_out, False)
    if dumps < 100:
        fail.append("B1 the host wrote %d DUMP lines (under 100: it did not come up)" % dumps)
    if code != 0:
        fail.append("B1 the host exited with code %d" % code)
    for l in bad[:4]:
        fail.append("B1 the host's log has: " + l[:200])
    for l in gbad[:4]:
        fail.append("B1 the guest's log has: " + l[:200])
    print("BROKENMODS B1: %d DUMP lines, exit code %d, %d error lines on the host, %d on the guest" % (dumps, code, len(bad), len(gbad)))

    # B2: each refusal in one line, and nothing else refused.
    refusals = [l.strip() for l in host_out.splitlines() if l.startswith("Mods: refused ")]
    missing = 0
    for what, mod, word in EXPECTED:
        head = "Mods: refused %s (mod %s): " % (what, mod)
        hit = [l for l in refusals if l.startswith(head) and word in l]
        if not hit:
            missing += 1
            fail.append("B2 no line '%s...' with '%s'" % (head, word))
        elif len(hit) > 1:
            fail.append("B2 refused %d times: %s" % (len(hit), head))
    extra = [l for l in refusals if not any(l.startswith("Mods: refused %s (mod %s): " % (w, m)) for w, m, _ in EXPECTED)]
    for l in extra:
        fail.append("B2 refused besides: " + l[:160])
    if "Mods: aa_late loads after zz_first, which it needs" not in host_out:
        fail.append("B2 the host did not say that aa_late loads after zz_first")
    print("BROKENMODS B2: %d refusals said, %d of %d expected, %d besides" % (len(refusals), len(EXPECTED) - missing, len(EXPECTED), len(extra)))
    for l in refusals:
        print("  " + l)

    # B3: the game's half, one verdict, every check in it said ok, none FAIL.
    probe = [l.strip() for l in host_out.splitlines() if l.startswith("BROKENPROBE")]
    for l in probe:
        print("  " + l)
    verdicts = [l for l in probe if l.startswith("BROKENPROBE: ")]
    oks = [l for l in probe if not l.startswith("BROKENPROBE: ") and " ok: " in l]
    fails = [l for l in probe if not l.startswith("BROKENPROBE: ") and " FAIL: " in l]
    if verdicts != ["BROKENPROBE: PASS (0 failed)"]:
        fail.append("B3 the game's half did not give one PASS: %s" % (verdicts or "no verdict"))
    if fails:
        fail.append("B3 the game's half said FAIL: " + fails[0][:160])
    if len(oks) != PROBE_CHECKS:
        fail.append("B3 the game's half said %d checks ok, not %d" % (len(oks), PROBE_CHECKS))

    # B4: the guest is told, the same each time it says so.
    told = [l.strip() for l in guest_out.splitlines() if l.startswith("MODCHECK")]
    print("BROKENMODS B4: guest says %s" % (told[0] if told else "nothing"))
    if not told or not told[0].startswith("MODCHECK missing="):
        fail.append("B4 the guest was not told it lacks the host's mods")
    else:
        if len(set(told)) > 1:
            fail.append("B4 the guest was told two different things: %s" % " / ".join(sorted(set(told)))[:200])
        line = told[0].split(" different=")[0]
        for m in HOSTS_OWN:
            if '"%s"' % m not in line:
                fail.append("B4 the guest was not told it lacks %s" % m)
        for m in NEVER_THE_HOSTS:
            if '"%s"' % m in line:
                fail.append("B4 the guest was told of %s, which the host refused" % m)
    return fail


def wrong_logs(host: str, guest: str) -> list:
    """B5: the judge on this run's passing logs made wrong in each way that once passed (item 717,
    Codex 899). Returns the ways it let through (each must fail)."""
    ref = "Mods: refused scripts/oops.gd (mod cg_script)"
    runtime = "SCRIPT ERROR: Invalid call. Nonexistent function 'x' in base 'Nil'.\n          at: _start_scripts (res://core/hooks.gd:94)\n"
    other = "SCRIPT ERROR: Parse Error: Expected parameter name.\n          at: GDScript::reload (res://mods/base/scripts/ambient.gd:2)\n"
    other_load = 'ERROR: Failed to load script "res://mods/base/scripts/ambient.gd" with error "Parse error".\n   at: load (modules/gdscript/gdscript_resource_format.cpp:46)\n'
    wrong = {
        "a runtime error just before the refusal": (host.replace(ref, runtime + ref, 1), guest),
        "a parse error in another file": (host.replace(ref, other + ref, 1), guest),
        "another script failing to load": (host.replace(ref, other_load + ref, 1), guest),
        "a second, failing probe verdict": (host + "\nBROKENPROBE: FAIL (1 failed)\n", guest),
        "a probe check said FAIL": (host + "\nBROKENPROBE script refused FAIL: hidden\n", guest),
        "the screen's list without oops.gd": (host.replace("BROKENPROBE script refused ok", "BROKENPROBE script refused FAIL"), guest),
        "a SCRIPT ERROR on the guest": (host, guest + "\nSCRIPT ERROR: Invalid call. Nonexistent function 'x'.\n          at: _process (res://core/main.gd:1)\n"),
        "the guest told two things": (host, guest + "\nMODCHECK missing=[] different=[]\n"),
    }
    let = []
    for name, (h, g) in wrong.items():
        if h == host and g == guest:
            let.append(name + " (could not be made: the log lacks what it changes)")
            continue
        got = judge(h, g, 0, quiet=True)
        print("BROKENMODS B5 %s: %s" % (name, ("fails: " + got[0][:100]) if got else "PASSES (wrong)"))
        if not got:
            let.append(name)
    return let


def selftest() -> int:
    """B5 alone, on the last run's logs."""
    host = open(os.path.join(ROOT, ".test", "broken_mods_host.log")).read()
    guest = open(os.path.join(ROOT, ".test", "broken_mods_guest.log")).read()
    if judge(host, guest, 0, quiet=True):
        print("BROKENSELF: FAIL (the last run's logs do not pass: run the check first)")
        return 1
    let = wrong_logs(host, guest)
    print("BROKENSELF: %s" % ("FAIL: " + "; ".join(let) if let else "PASS"))
    return 1 if let else 0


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
        elif a == "--selftest":
            return selftest()
    g = godot(given)
    os.makedirs(os.path.join(ROOT, ".test"), exist_ok=True)
    host_log = os.path.join(ROOT, ".test", "broken_mods_host.log")
    guest_log = os.path.join(ROOT, ".test", "broken_mods_guest.log")
    scratch = write_scratch(brk)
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

    fail += judge(host_out, guest_out, code)
    if not fail:
        for name in wrong_logs(host_out, guest_out):
            fail.append("B5 the judge passes a wrong log: " + name)

    for f in fail:
        print("BROKENMODS: " + f)
    print("BROKENMODS: %s" % ("FAIL" if fail else "PASS"))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
