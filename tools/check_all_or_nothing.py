"""Do the scripts that write Oxgate's scenes write all or nothing? (tools/all_or_nothing.py. tools/oxgate_painted.py rewrote 189 blocks
and then failed for want of numpy, and the glass works' maker wrote its 19 before it refused them: 2026-12-23.)

    python3 tools/check_all_or_nothing.py            ends CHECK_ALL_OR_NOTHING: PASS or FAIL
    python3 tools/check_all_or_nothing.py --break=early | keep | all | seed | table       a tool spoiled on purpose in the copy: it must FAIL
    python3 tools/check_all_or_nothing.py --only=M1 | P1 | P2 | P3 | P4          one part
    python3 tools/check_all_or_nothing.py --tool=<file>       another copy of a tool in the place of the one its name ends with

Everything is done in a copy in the temporary folder: nothing here is written. Needs neither numpy nor Pillow: where a run has to get past
the lit windows, a stand-in for tools/make_painted_json.py says yes.

  M1  each maker in MAKERS, with no window in the light list, near or far: it fails, and not one file is changed;
  P1  tools/oxgate_painted.py run by a Python with no numpy: it says so, fails, and not one file is changed;
  P2  the lit windows fail after the blocks are written: it fails, and every file is as it was;
  P3  run on the blocks as they are committed: not one is changed (a painted model that came later, or a maker that picks its own, shows here);
  P4  blocks with their paintings taken off get the very same ones back, whatever order Python keeps its sets in.
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
INSTEAD = [a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--tool=")]
MOVED = "import sys, make_oxgate_edge as M\nk = next(k for k, S in M.EDGE.items() if S['models'])\nm = list(M.EDGE[k]['models'][0])\nm[2] += 500\nM.EDGE[k]['models'][0] = tuple(m)\nsys.exit(0 if M.check() else 1)\n"        # (the edge maker has no painted glass for an empty light list to fail on: one model 500 m off is its fault)
MAKERS = {"make_oxgate_works_west.py": ("oxgate_glass_", ""), "make_oxgate_edge.py": ("oxgate_edge_", MOVED), "make_oxgate_crossroads.py": ("oxgate_strip_", "")}     # a maker that puts its scenes in place with all_or_nothing.put(): what its blocks' names start with, and a fault for it (none: an empty light list)
UNDRESSED = 4               # blocks P4 takes the paintings off
SPOIL = {"table": ("make_oxgate_works_west.py", 'if BREAK != "dark" else {}', "if False else dict.fromkeys(placed | {g + '_far' for g in placed}, {'lit': {'windows': [1]}})"), "early": ("oxgate_painted.py", 'NEEDS = ("numpy", "PIL.Image")', "NEEDS = ()"), "keep": ("all_or_nothing.py", 'if not done and BREAK != "back":', "if False:"),
         "all": ("oxgate_painted.py", "if not mains(n) and own(n))", "if not mains(n))"), "seed": ("oxgate_painted.py", "n = zlib.crc32(key.encode()) % len(looks)", "n = hash(key) % len(looks)")}
YES, NO = "print('stand-in: PASS')\n", "import os\nopen(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mods', 'base', 'painted.json'), 'w').write('half')\nraise SystemExit(1)\n"

ONLY = {"table": "M1", "early": "P1", "keep": "P2", "all": "P3", "seed": "P4"}.get(BREAK) or next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--only=")), "")     # (a run is a minute: a made fault runs the part it is made for)
part = lambda p: ONLY in ("", p)

bad = 0


def say(ok, what):
    global bad
    bad += not ok
    print("  %-4s %s" % ("ok" if ok else "FAIL", what))


def share(a, b):
    """A folder only read: a link where the system lets us make one."""
    try:
        os.symlink(a, b, target_is_directory=True)
    except OSError:
        shutil.copytree(a, b)


def files(copy):
    out = {f: open(f, "rb").read() for f in glob.glob(os.path.join(copy, "mods", "base", "blocks", "*.tscn"))}
    out["painted.json"] = open(os.path.join(copy, "mods", "base", "painted.json"), "rb").read()
    return out


def differ(a, b):
    return sorted(os.path.basename(f) for f in set(a) | set(b) if a.get(f) != b.get(f))


def run(copy, hide="", tool="oxgate_painted.py", code="", **env):
    e = dict(os.environ, **env)
    if hide:
        e["PYTHONPATH"] = hide
    r = subprocess.run([sys.executable] + (["-c", code] if code else [os.path.join(copy, "tools", tool)]), capture_output=True, text=True, env=e, cwd=os.path.join(copy, "tools") if code else copy)
    return r.returncode, ((r.stdout + r.stderr).strip().split("\n") or [""])[-1][:200]


def main():
    with tempfile.TemporaryDirectory(prefix="oxgate_painted_") as top:
        copy, base = os.path.join(top, "copy"), os.path.join(top, "copy", "mods", "base")
        os.makedirs(os.path.join(base, "maps"))
        os.makedirs(os.path.join(copy, "tools"))
        for f in sorted(os.listdir(os.path.join(ROOT, "tools"))):
            if f.endswith((".py", ".json")):
                shutil.copy(os.path.join(ROOT, "tools", f), os.path.join(copy, "tools"))
            elif os.path.isdir(os.path.join(ROOT, "tools", f)) and f != "__pycache__":
                share(os.path.join(ROOT, "tools", f), os.path.join(copy, "tools", f))
        shutil.copytree(os.path.join(ROOT, "mods", "base", "blocks"), os.path.join(base, "blocks"), ignore=shutil.ignore_patterns("*.uid", "*.import"))
        for f in ("painted.json", os.path.join("maps", "region.json")):
            shutil.copy(os.path.join(ROOT, "mods", "base", f), os.path.join(base, f))
        for d in sorted(os.listdir(os.path.join(ROOT, "mods", "base"))):
            if os.path.isdir(os.path.join(ROOT, "mods", "base", d)) and d not in ("blocks", "maps"):
                share(os.path.join(ROOT, "mods", "base", d), os.path.join(base, d))
        share(os.path.join(ROOT, "art"), os.path.join(copy, "art"))
        for f in INSTEAD:                                   # (its name ends with the tool's own: old_oxgate_painted.py)
            name = next(n for n in ("oxgate_painted.py", *MAKERS) if f.endswith(n))
            shutil.copy(f, os.path.join(copy, "tools", name))
        if BREAK:
            name, a, b = SPOIL[BREAK]
            text = open(os.path.join(copy, "tools", name), encoding="utf-8").read()
            assert text.count(a) == 1, "the made fault finds no place in the tool: " + a
            open(os.path.join(copy, "tools", name), "w", encoding="utf-8", newline="\n").write(text.replace(a, b))
        lit, hide, there = os.path.join(copy, "tools", "make_painted_json.py"), os.path.join(top, "hide"), os.path.join(top, "there")
        for folder, says in ((hide, "raise ImportError('hidden by tools/check_all_or_nothing.py')\n"), (there, "")):
            os.makedirs(os.path.join(folder, "PIL"))
            for f in ("numpy.py", os.path.join("PIL", "__init__.py"), os.path.join("PIL", "Image.py")):       # (there: empty ones, so that P2 to P4 run on a Python without them)
                open(os.path.join(folder, f), "w").write(says if f == "numpy.py" else "")
        was = files(copy)
        # one block's painting off, so that every run has something to write
        sys.path.insert(0, os.path.join(copy, "tools"))
        argv, sys.argv = sys.argv, sys.argv[:1]
        import oxgate_painted as P
        sys.argv = argv
        own = getattr(P, "own", lambda n: not P.mains(n))
        plain = {}
        for f in sorted(was):
            n = os.path.basename(f)[:-5]
            if len(plain) < UNDRESSED and f.endswith(".tscn") and n.startswith("oxgate_") and not P.mains(n) and own(n):
                t = P.read(n)
                worn = {q[0]: P.kit_of(q[1]) for q in P.buildings(t) if q[1] != P.kit_of(q[1])}
                if len(worn) > 3 and "night_glass" not in t and "paintings = " not in t:
                    plain[f] = P.swap(t, worn).encode("utf-8")
        say(len(plain) == UNDRESSED, "P0 %d blocks to take the paintings off: %s" % (len(plain), ", ".join(os.path.basename(f)[:-5] for f in plain)))

        def lay(more=()):
            for f, t in list(was.items()) + list(dict(more).items()):
                open(os.path.join(base, f) if f == "painted.json" else f, "wb").write(t)
            return files(copy)
        # M1: each of a maker's scenes a line longer than it writes them, so that a scene it writes is seen; and nothing in the light list
        for maker, (first, fault) in MAKERS.items() if part("M1") else ():
            its = {f: t + b"\n" for f, t in was.items() if os.path.basename(f).startswith(first)}
            start = lay(dict(its, **{"painted.json": b'{"models": {}}'} if not fault else {}))
            code, last = run(copy, there, maker, fault)
            moved = differ(start, files(copy))
            say(its and code != 0 and not moved and "Error" not in last, "M1 %s, %s: exit %d, %d of its %d scenes changed; it says: %s" % (maker, "a model 500 m off" if fault else "an empty light list", code, len(moved), len(its), last))
        if part("P1"):
            start = lay(plain)
            code, last = run(copy, hide)
            moved = differ(start, files(copy))
            say(code != 0 and not moved and "numpy" in last, "P1 no numpy: exit %d, %d files changed%s; it says: %s" % (code, len(moved), " (%s ...)" % ", ".join(moved[:3]) if moved else "", last))
        if part("P2"):
            open(lit, "w").write(NO)
            start = lay(plain)
            code, last = run(copy, there)
            moved = differ(start, files(copy))
            say(code != 0 and not moved, "P2 the lit windows fail: exit %d, %d files changed%s" % (code, len(moved), " (%s ...)" % ", ".join(moved[:3]) if moved else ""))
        open(lit, "w").write(YES)
        if part("P3"):
            lay()
            code, last = run(copy, there)
            moved = differ(was, files(copy))
            kinds = sorted({re.match(r"[a-z]+_[a-z]+|.*", m).group(0) for m in moved})
            say(code == 0 and not moved, "P3 on the blocks as they are: exit %d, %d changed%s" % (code, len(moved), " (%s): %s ..." % (", ".join(kinds), ", ".join(moved[:3])) if moved else ""))
        for seed in ("1", "2") if part("P4") else ():
            lay(plain)
            code, last = run(copy, there, PYTHONHASHSEED=seed)
            moved = [m for m in differ(was, files(copy)) if os.path.join(base, "blocks", m) in plain]
            say(code == 0 and not moved, "P4 the %d get their own paintings back, order %s: exit %d, %d differ" % (len(plain), seed, code, len(moved)))
    print("CHECK_ALL_OR_NOTHING: %s" % ("FAIL (%d)" % bad if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
