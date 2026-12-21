"""The active ragdoll's bench (item 687; walaby, 2026-12-19: "Fix the bench first").

    python tools/active_ragdoll_bench.py [--runs=5] [--godot=<godot.exe>] [--logs=<folder>] [--break=jitter|bake|ground|noise|timeout] [-- <more args>]

Runs tools/active_ragdoll.tscn (with a window: the human rig gives the body its shape) --runs times,
on base:region (the game's own map, at its spawn) unless the extra args name another --map=,
each with APPDATA pointed at a fresh scratch folder of its own, so no run reads or writes the game's
real user folder (its baked squares, saved world, options) and none sees another's. Each run is
--solo --ar-quick: standing, then the shove ladder. The bench passes when every run gives the same
outcome for standing and for each shove, and the same tilts to within --within degrees (2).
--break=jitter gives each person a small random shove as built (the prototype's --ar-break=jitter): the
runs must disagree; it is the fault that shows the bench can fail. (bake, ground and noise below were
the suspects of 2026-12-19; none of them made runs disagree.)
--break=bake seeds each run's folder with a copy of the game's real folder's kept squares (baked/,
copied, never written to): 2026-12-19's runs disagreed with one another while they shared that folder.
--break=ground builds the first person the moment the game starts, with no wait for solid ground and
no pause to clear the street (the prototype's --ar-no-ground-wait and --ar-keep-street): in a fresh
folder the city is still being built round the spot, and the runs must then disagree, or the bench
cannot tell. --break=timeout gives each run 20 s, so it is cut off after standing: the bench must FAIL
(2026-12-21: two such runs agreed and it said PASS). A run counts only if it ended by itself, printed
its verdict, the A2 standing reading and an outcome for every shove. --logs=<folder> keeps every run's
whole output. --selftest judges made-up output, no game: a whole run must pass and every short one fail.
Ends ACTIVE_RAGDOLL_BENCH: PASS or FAIL.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINE = re.compile(r"ACTIVE_RAGDOLL (?:(A2): (ok|FAILED)\. left alone for 3 s: the hips tilted at most ([0-9.]+)"
                  r"|stepping (?:(\[[-0-9,]+\]) )?shove ([0-9.]+) N s: (\w+) \(hips tilted at most ([0-9.]+) degrees)")
# No clear spot (Windows 619; Codex, 2026-12-21: "Reject no-clear-spot errors even if the bench continues"):
# the prototype now ends there, and a log that says it, or that a run kept an unclear spot, never counts.
NO_SPOT = re.compile(r"ACTIVE_RAGDOLL bench: (no clear spot|kept where it is)")


def godot_path(args):
    for a in args:
        if a.startswith("--godot="):
            return a.split("=", 1)[1]
    if os.environ.get("GODOT"):
        return os.environ["GODOT"]
    found = glob.glob("G:/Steam/steamapps/common/Godot Engine/godot.windows.opt.tools.64.exe")
    return found[0] if found else "godot"


TIMEOUT = [900]   # seconds a run may take (--break=timeout: 20)
EXTRA = []        # the prototype's own args, for ladder()
logs = ""         # --logs=<folder>: keep each run's whole output there (run1.log, ...)
REAL_BAKE = os.path.join(os.environ.get("APPDATA", ""), "Godot", "app_userdata", "Open City", "baked")


def one_run(godot, extra, index, scratch, seed_bake=False):
    home = os.path.join(scratch, "run%d" % index)
    os.makedirs(home, exist_ok=True)
    if seed_bake and os.path.isdir(REAL_BAKE):
        # The made fault: the shared folder's kept squares, copied (never written back).
        shutil.copytree(REAL_BAKE, os.path.join(home, "Godot", "app_userdata", "Open City", "baked"))
    env = dict(os.environ)
    env["APPDATA"] = home
    env["USERPROFILE"] = home
    if not any(x.startswith("--map=") for x in extra):
        extra = extra + ["--map=base:region"]     # the game's own map (2026-12-20; walaby: "why are we still testing in the old map?")
    cmd = [godot, "--path", ROOT, "res://tools/active_ragdoll.tscn", "--", "--solo", "--ar-quick"] + extra
    code = None
    try:
        done = subprocess.run(cmd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=TIMEOUT[0])
        out = done.stdout
        code = done.returncode
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
    if logs:
        with open(os.path.join(logs, "run%d.log" % index), "w", encoding="utf-8") as f:
            f.write(out)
    return judge(out, code)


def judge(out, code):
    """One run's readings from its output and exit code (None: it timed out). A key "error" means the
    run does not count."""
    got = {}
    for m in LINE.finditer(out):
        if m.group(1):
            got["stand"] = (m.group(2), float(m.group(3)))
        else:
            # The way, when the line gives it (from Windows 619), is part of the measure: "shove 160 [1,0,0]".
            got["shove %s%s" % (m.group(5), " " + m.group(4) if m.group(4) else "")] = (m.group(6), float(m.group(7)))
    if "SCRIPT ERROR" in out or "Parse Error" in out:
        got["error"] = ("script error", 0.0)
    spot = NO_SPOT.search(out)
    if spot:
        got["error"] = ("no clear spot (%s)" % spot.group(1), 0.0)
    # A run that did not finish counts against the bench, never for it (2026-12-21, Codex: two runs
    # that both timed out after standing agreed with each other and the bench said PASS). A run must end
    # by itself with exit 0 or 1 (the prototype's own PASS or FAIL), print its verdict line, and give
    # an outcome for every shove of the ladder, and (unless it was asked for one shove only) the A2
    # standing reading (Codex, 2026-12-21: runs with all nine shoves but no A2 line still agreed).
    if code is None:
        got["error"] = ("timed out", 0.0)
    elif code not in (0, 1) or not re.search(r"^ACTIVE_RAGDOLL: (PASS|FAIL)", out, re.M):
        got["error"] = ("ended early, exit %s" % code, 0.0)
    missing = ["%.0f" % x for x in ladder() if not any(k == "shove %.0f" % x or k.startswith("shove %.0f [" % x) for k in got)]
    if missing and "error" not in got:
        got["error"] = ("no outcome for shove %s" % ", ".join(missing), 0.0)
    if "stand" not in got and "error" not in got and not any(a.startswith("--ar-only=") for a in EXTRA):
        got["error"] = ("no A2 standing reading", 0.0)
    return got


def compare(results, within=2.0):
    """(passed, why) for a list of runs' readings: every run counts, and all agree."""
    keys = sorted(set().union(*[set(r) for r in results])) if results else []
    differ = []
    for k in keys:
        vals = [r.get(k) for r in results]
        if any(v is None for v in vals):
            differ.append("%s missing in a run" % k)
            continue
        if len(set(v[0] for v in vals)) > 1 or max(v[1] for v in vals) - min(v[1] for v in vals) > within:
            differ.append("%s: %s" % (k, ", ".join("%s %.0f" % v for v in vals)))
    bad = ["run %d %s" % (i + 1, r["error"][0]) for i, r in enumerate(results) if "error" in r]
    ok = bool(keys) and not differ and not bad
    why = "all agree" if ok else "; ".join((["a run did not count: " + ", ".join(bad)] if bad else []) + (["they differ: " + "; ".join(differ)] if differ else []))
    return ok, "%d runs, %d measures; %s" % (len(results), len(keys), why)


def selftest():
    """The bench's own judging, on made-up output (no game): a whole run passes; each way a run can
    fall short must fail. Ends ACTIVE_RAGDOLL_BENCH_SELFTEST: PASS or FAIL."""
    shoves = ladder()
    stand = "ACTIVE_RAGDOLL A2: ok. left alone for 3 s: the hips tilted at most 2.3 degrees and stayed at 100% of standing height\n"
    def shove_line(x):
        return "ACTIVE_RAGDOLL stepping [1,0,0] shove %.0f N s: %s (hips tilted at most 5 degrees, lowest 100%% of standing height\n" % (x, "held" if x < 160 else "fell")
    whole = stand + "".join(shove_line(x) for x in shoves) + "ACTIVE_RAGDOLL: PASS\n"
    cases = [
        ("two whole runs", [(whole, 0), (whole, 0)], True),
        ("no A2 standing reading", [(whole.replace(stand, ""), 0), (whole.replace(stand, ""), 0)], False),
        ("both timed out after standing", [(stand, None), (stand, None)], False),
        ("no outcome for the 160", [(whole.replace(shove_line(160), ""), 0)] * 2, False),
        ("crashed after the ladder (exit 0xC0000005)", [(whole.replace("ACTIVE_RAGDOLL: PASS\n", ""), 3221225477)] * 2, False),
        ("no verdict line", [(whole.replace("ACTIVE_RAGDOLL: PASS\n", ""), 0)] * 2, False),
        ("a script error", [(whole + "SCRIPT ERROR: x\n", 0)] * 2, False),
        ("the runs disagree", [(whole, 0), (whole.replace("shove 110 N s: held", "shove 110 N s: fell"), 0)], False),
        ("the same outcomes, shoved different ways", [(whole, 0), (whole.replace("[1,0,0]", "[-1,0,0]"), 0)], False),
        ("no clear spot, ended there", [("ACTIVE_RAGDOLL bench: no clear spot: (-200.0, -559.0) is not clear (Lamps within 3.0 m)\nACTIVE_RAGDOLL: FAIL\n", 1)] * 2, False),
        ("an unclear spot kept, and the run went on (as before Windows 619)", [("ACTIVE_RAGDOLL bench: kept where it is (--ar-keep-spot, a made fault)\n" + whole, 0)] * 2, False),
    ]
    wrong = 0
    for name, runs, want in cases:
        ok, why = compare([judge(o, c) for o, c in runs])
        right = ok == want
        wrong += 0 if right else 1
        print("ACTIVE_RAGDOLL_BENCH_SELFTEST %s: %s, %s (%s)" % (name, "PASS" if ok else "FAIL", "as it should" if right else "WRONG", why))
    print("ACTIVE_RAGDOLL_BENCH_SELFTEST: %s" % ("PASS" if not wrong else "FAIL"))
    return wrong == 0


def ladder():
    """The shoves the json asks for, or the one --ar-only=shove= gives."""
    for a in EXTRA:
        if a.startswith("--ar-only=shove="):
            return [float(a.split("=", 2)[2])]
    with open(os.path.join(ROOT, "tools", "active_ragdoll.json"), encoding="utf-8") as f:
        return [float(x) for x in json.load(f)["shoves"]]


def main():
    args = sys.argv[1:]
    runs = 5
    within = 2.0
    extra = []
    seed = False
    if "--" in args:
        extra = args[args.index("--") + 1:]
        args = args[:args.index("--")]
    for a in args:
        if a.startswith("--runs="):
            runs = int(a.split("=", 1)[1])
        if a.startswith("--within="):
            within = float(a.split("=", 1)[1])
        if a == "--break=noise":
            extra.append("--ar-keep-street")
        if a == "--break=ground":
            extra += ["--ar-no-ground-wait", "--ar-keep-street"]
        if a == "--break=bake":
            seed = True
        if a == "--break=timeout":
            TIMEOUT[0] = 20
        if a == "--break=jitter":
            extra.append("--ar-break=jitter")
    global logs
    if "--selftest" in args:
        sys.exit(0 if selftest() else 1)
    for a in args:
        if a.startswith("--logs="):
            logs = a.split("=", 1)[1]
            os.makedirs(logs, exist_ok=True)
    EXTRA.extend(extra)
    godot = godot_path(args)
    scratch = tempfile.mkdtemp(prefix="ar_bench_")
    results = []
    try:
        for i in range(runs):
            got = one_run(godot, extra, i + 1, scratch, seed)
            results.append(got)
            print("ACTIVE_RAGDOLL_BENCH run %d: %s" % (i + 1, ", ".join("%s %s %.0f" % (k, v[0], v[1]) for k, v in sorted(got.items()))), flush=True)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    ok, why = compare(results, within)
    print("ACTIVE_RAGDOLL_BENCH: %s" % why)
    print("ACTIVE_RAGDOLL_BENCH: %s" % ("PASS" if ok else "FAIL"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
