#!/usr/bin/env python3
"""What a stranger on GitHub meets first, checked (pool P20, docs/release_readiness.md).

  python3 tools/release_check.py            check this repository; ends RELEASE: PASS or FAIL
  python3 tools/release_check.py selftest   shows each check can fail; ends RELEASE SELFTEST: PASS or FAIL

It checks only what a script can settle: the licence is there and names the publisher; the
README shows a picture that exists and links to the credits; every relative link in the
front-door documents points at a file that is there; docs/ is hidden from Godot (.gdignore),
so its pictures are not imported as game textures; .gitignore keeps Godot's cache and the
desktop's own files out; and `git status` after a run holds nothing new but the known
.uid / .import files (counted, not failed: docs/release_readiness.md says why they wait).
It publishes nothing and changes nothing.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

DOCS = ["README.md", "CONTRIBUTING.md", "mods/README.md", "mods/example/README.md",
        "art/README.md", "art/MODELLING.md", "docs/credits.md", "docs/release_readiness.md",
        "docs/sounds.md", "tools/radio_talk/README.md"]
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")


def links(text):
    for m in LINK.finditer(text):
        t = m.group(1)
        if re.match(r"^[a-z]+:", t) or t.startswith("#"):
            continue
        yield m.group(0).startswith("!"), t.split("#")[0]


def checks(root, use_git=True):
    out = []

    def ok(name, cond, why=""):
        out.append((name, bool(cond), why))

    def read(p):
        try:
            return open(os.path.join(root, p), encoding="utf-8").read()
        except OSError:
            return None

    lic = read("LICENSE")
    if "--break" in sys.argv and use_git:   # P100: the licence read as missing, in memory (the check must go red)
        lic = None
    ok("LICENSE is there, MIT, naming namelesswalaby", lic and "MIT" in lic and "namelesswalaby" in lic)
    readme = read("README.md") or ""
    pics = [t for img, t in links(readme) if img]
    ok("README shows a picture that exists", pics and all(os.path.isfile(os.path.join(root, t)) for t in pics),
       ", ".join(pics) or "no picture")
    ok("README links to the credits", "docs/credits.md" in readme)
    ok("README links to the release list", "docs/release_readiness.md" in readme)
    broken = []
    for d in DOCS:
        text = read(d)
        if text is None:
            broken.append(d + " (missing)")
            continue
        base = os.path.dirname(d)
        for _, t in links(text):
            if t and not os.path.exists(os.path.join(root, base, t)):
                broken.append(f"{d} -> {t}")
    ok("every relative link in the front-door documents resolves", not broken, "; ".join(broken[:8]))
    ok("docs/ is hidden from Godot (docs/.gdignore)", os.path.isfile(os.path.join(root, "docs/.gdignore")))
    gi = (read(".gitignore") or "").splitlines()
    ok(".gitignore keeps out .godot/, .test/ and .DS_Store",
       all(x in gi for x in (".godot/", ".test/", ".DS_Store")))
    if use_git:
        st = subprocess.run(["git", "-C", root, "status", "--porcelain", "--untracked-files=all"],
                            capture_output=True, text=True).stdout.splitlines()
        new = [l[3:] for l in st if l.startswith("??")]
        noise = [p for p in new if p.endswith((".uid", ".import"))]
        other = [p for p in new if p not in noise and not p.startswith("docs/pictures/")]
        ok("git status holds nothing new but .uid / .import files", not other, ", ".join(other[:8]))
        out.append((f"(counted, not failed) untracked .uid {sum(p.endswith('.uid') for p in noise)}, "
                    f".import {sum(p.endswith('.import') for p in noise)}", True, ""))
    return out


def report(res, tag):
    bad = 0
    for name, good, why in res:
        print(f"{tag}: {'ok  ' if good else 'FAIL'} {name}" + (f": {why}" if why and not good else ""))
        bad += not good
    return bad


def selftest():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    tmp = tempfile.mkdtemp(prefix="oc_release_")
    fails = 0
    try:
        for d in DOCS + ["LICENSE", ".gitignore", "docs/.gdignore"]:
            src = os.path.join(here, d)
            if os.path.isfile(src):
                os.makedirs(os.path.dirname(os.path.join(tmp, d)) or tmp, exist_ok=True)
                shutil.copy(src, os.path.join(tmp, d))
        # every file a front-door link names, so the copy starts out whole
        for d in DOCS:
            p = os.path.join(here, d)
            if not os.path.isfile(p):
                continue
            for _, t in links(open(p, encoding="utf-8").read()):
                src = os.path.normpath(os.path.join(here, os.path.dirname(d), t))
                dst = os.path.normpath(os.path.join(tmp, os.path.dirname(d), t))
                if t and os.path.isfile(src) and not os.path.exists(dst):
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.copy(src, dst)
                elif t and os.path.isdir(src):
                    os.makedirs(dst, exist_ok=True)
        whole = [n for n, g, _ in checks(tmp, False) if not g]
        print("RELEASE SELFTEST:", "ok  " if not whole else "FAIL", "a whole copy passes", ", ".join(whole))
        fails += bool(whole)

        def breaks(label, act, expect):
            nonlocal fails
            act()
            got = [n for n, g, _ in checks(tmp, False) if not g]
            hit = any(expect in n for n in got)
            print("RELEASE SELFTEST:", "ok  " if hit else "FAIL", label)
            fails += not hit

        pic = [t for img, t in links(open(os.path.join(tmp, "README.md")).read()) if img]
        breaks("a missing picture fails", lambda: [os.remove(os.path.join(tmp, t)) for t in pic], "picture")
        breaks("a broken link fails",
               lambda: open(os.path.join(tmp, "docs/credits.md"), "a").write("\n[x](../no_such_file.md)\n"),
               "every relative link")
        breaks("docs/ seen by Godot fails", lambda: os.remove(os.path.join(tmp, "docs/.gdignore")), ".gdignore")
        breaks("a licence without the publisher fails",
               lambda: open(os.path.join(tmp, "LICENSE"), "w").write("MIT License\n"), "LICENSE")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("RELEASE SELFTEST:", "PASS" if not fails else "FAIL")
    return 1 if fails else 0


def main(argv):
    if argv[1:2] == ["selftest"]:
        return selftest()
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    bad = report(checks(root), "RELEASE")
    print("RELEASE:", "PASS" if not bad else f"FAIL ({bad})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
