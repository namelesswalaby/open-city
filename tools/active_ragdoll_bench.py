"""The active ragdoll's bench (item 687; walaby, 2026-12-19: "Fix the bench first").

    python tools/active_ragdoll_bench.py [--runs=5] [--godot=<godot.exe>] [--break=jitter|bake|ground|noise] [-- <more args>]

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
cannot tell. Ends ACTIVE_RAGDOLL_BENCH: PASS or FAIL.
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINE = re.compile(r"ACTIVE_RAGDOLL (?:(A2): (ok|FAILED)\. left alone for 3 s: the hips tilted at most ([0-9.]+)"
                  r"|stepping shove ([0-9.]+) N s: (\w+) \(hips tilted at most ([0-9.]+) degrees)")


def godot_path(args):
    for a in args:
        if a.startswith("--godot="):
            return a.split("=", 1)[1]
    if os.environ.get("GODOT"):
        return os.environ["GODOT"]
    found = glob.glob("G:/Steam/steamapps/common/Godot Engine/godot.windows.opt.tools.64.exe")
    return found[0] if found else "godot"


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
    try:
        out = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=900).stdout
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
    got = {}
    for m in LINE.finditer(out):
        if m.group(1):
            got["stand"] = (m.group(2), float(m.group(3)))
        else:
            got["shove %s" % m.group(4)] = (m.group(5), float(m.group(6)))
    if "SCRIPT ERROR" in out or "Parse Error" in out:
        got["error"] = ("script error", 0.0)
    return got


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
        if a == "--break=jitter":
            extra.append("--ar-break=jitter")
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
    keys = sorted(set().union(*[set(r) for r in results]))
    differ = []
    for k in keys:
        vals = [r.get(k) for r in results]
        if any(v is None for v in vals):
            differ.append("%s missing in a run" % k)
            continue
        if len(set(v[0] for v in vals)) > 1 or max(v[1] for v in vals) - min(v[1] for v in vals) > within:
            differ.append("%s: %s" % (k, ", ".join("%s %.0f" % v for v in vals)))
    ok = bool(keys) and not differ and "error" not in keys
    print("ACTIVE_RAGDOLL_BENCH: %d runs, %d measures; %s" % (runs, len(keys), "all agree" if ok else "they differ: " + "; ".join(differ)))
    print("ACTIVE_RAGDOLL_BENCH: %s" % ("PASS" if ok else "FAIL"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
