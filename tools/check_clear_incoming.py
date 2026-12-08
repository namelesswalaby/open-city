#!/usr/bin/env python3
"""CLEARINCOMING: tools/watch.ps1 clears Godot's own incoming files before a fast-forward (item 273).

2026-12-08 08:51: Iteration 462 committed 196 `.uid` files that each checkout's Godot had already
made untracked, and the PC's watcher stopped ("cannot fast-forward"). `Clear-Incoming`
(tools/clear_incoming.ps1, dot-sourced by watch.ps1) takes out, of the untracked files origin/main
adds, the `.uid` and `.import` ones and any other only when byte for byte the one coming in.

In scratch repositories (a bare origin and clones of it, in $TMPDIR):
  1. a fast-forward blocked by an untracked .uid, an .import and an identical file goes through
     once Clear-Incoming has run, and the committed .uid wins;
  2. the same for a slot's `git checkout --detach origin/main`;
  3. a file with work in it (not the one coming in) is kept, byte for byte, and still blocks;
  4. watch.ps1 parses, dot-sources clear_incoming.ps1 and calls Clear-Incoming before each of its
     fast-forwards and its checkout.
--break=noclear skips Clear-Incoming: 1 and 2 must then fail.

  python tools/check_clear_incoming.py [--break=noclear]
"""
import os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PS1 = os.path.join(ROOT, "tools", "clear_incoming.ps1")
WATCH = os.path.join(ROOT, "tools", "watch.ps1")
BREAK = "--break=noclear" in sys.argv
fails = []


def ok(what, cond, detail=""):
    print("  %s %s%s" % ("ok  " if cond else "FAIL", what, (": " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(what)


def shell():
    for p in ("pwsh", "powershell"):
        if shutil.which(p):
            return p
    return None


def git(cwd, *a, check=True):
    r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false", *a],
                       cwd=cwd, capture_output=True, text=True, timeout=60)
    if check and r.returncode != 0:
        raise RuntimeError("git %s: %s" % (" ".join(a), r.stderr.strip()))
    return r


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        f.write(text)


def read(path):
    with open(path, newline="") as f:
        return f.read()


def clear(ps, cwd):
    if BREAK:
        return ""
    cmd = ". '%s'; $g = Clear-Incoming; ($g -join ',')" % PS1.replace("'", "''")
    r = subprocess.run([ps, "-NoProfile", "-NonInteractive", "-Command", cmd], cwd=cwd,
                       capture_output=True, text=True, timeout=120)
    return (r.stdout or "").strip() + (r.stderr or "").strip()


def main():
    ps = shell()
    if not ps:
        print("CLEARINCOMING: FAIL (neither pwsh nor powershell found)")
        return 1
    tmp = tempfile.mkdtemp(prefix="oc_clearin_")
    try:
        origin = os.path.join(tmp, "origin.git")
        seed = os.path.join(tmp, "seed")
        git(tmp, "init", "-q", "--bare", "-b", "main", origin)
        git(tmp, "clone", "-q", origin, seed)
        git(seed, "checkout", "-q", "-b", "main")
        write(os.path.join(seed, "README"), "a\n")
        git(seed, "add", "-A"); git(seed, "commit", "-q", "-m", "A"); git(seed, "push", "-q", "origin", "main")
        clones = {}
        for n in ("ff", "co", "work"):
            d = os.path.join(tmp, n)
            git(tmp, "clone", "-q", origin, d)
            clones[n] = d
        # what the build commits: Godot's files, a plain identical one, a plain one with other text here
        write(os.path.join(seed, "core", "x.gd.uid"), "uid://committed\n")
        write(os.path.join(seed, "art", "y.png.import"), "[remap]\ncommitted\n")
        write(os.path.join(seed, "docs", "same.txt"), "the same\n")
        write(os.path.join(seed, "docs", "work.txt"), "theirs\n")
        git(seed, "add", "-A"); git(seed, "commit", "-q", "-m", "B"); git(seed, "push", "-q", "origin", "main")

        def godot_made(d):            # what each checkout's Godot made on its own, untracked
            write(os.path.join(d, "core", "x.gd.uid"), "uid://made_here\n")
            write(os.path.join(d, "art", "y.png.import"), "[remap]\nmade here\n")
            write(os.path.join(d, "docs", "same.txt"), "the same\n")
            git(d, "fetch", "-q", "origin", "main")

        # 1. the main folder's fast-forward
        d = clones["ff"]; godot_made(d)
        before = git(d, "merge", "--ff-only", "-q", "origin/main", check=False).returncode
        ok("1. without it the fast-forward is blocked", before != 0)
        out = clear(ps, d)
        after = git(d, "merge", "--ff-only", "-q", "origin/main", check=False)
        ok("1. after Clear-Incoming the fast-forward goes through", after.returncode == 0, after.stderr.strip()[:200])
        if after.returncode == 0:
            ok("1. the committed .uid wins", read(os.path.join(d, "core", "x.gd.uid")) == "uid://committed\n")
        ok("1. it says what it took out (3 files)", len([x for x in out.split(",") if x]) == 3, out[:200])

        # 2. a slot's checkout
        d = clones["co"]; godot_made(d)
        git(d, "checkout", "-q", "--detach", "HEAD")
        before = git(d, "checkout", "-q", "--detach", "origin/main", check=False).returncode
        ok("2. without it a slot's checkout is blocked", before != 0)
        clear(ps, d)
        after = git(d, "checkout", "-q", "--detach", "origin/main", check=False)
        ok("2. after Clear-Incoming the checkout goes through", after.returncode == 0, after.stderr.strip()[:200])

        # 3. a file with work in it is kept and still blocks
        d = clones["work"]; godot_made(d)
        write(os.path.join(d, "docs", "work.txt"), "work of mine\n")
        clear(ps, d)
        ok("3. the file with work in it is kept, byte for byte",
           os.path.exists(os.path.join(d, "docs", "work.txt")) and read(os.path.join(d, "docs", "work.txt")) == "work of mine\n")
        if not BREAK:
            ok("3. Godot's own files beside it are taken out", not os.path.exists(os.path.join(d, "core", "x.gd.uid")))
        ok("3. and the fast-forward still stops on it",
           git(d, "merge", "--ff-only", "-q", "origin/main", check=False).returncode != 0)

        # 4. watch.ps1 uses it
        src = read(WATCH)
        cmd = ("$e = $null; [System.Management.Automation.Language.Parser]::ParseFile('%s', [ref]$null, [ref]$e) | Out-Null; $e.Count"
               % WATCH.replace("'", "''"))
        r = subprocess.run([ps, "-NoProfile", "-NonInteractive", "-Command", cmd], capture_output=True, text=True, timeout=120)
        ok("4. watch.ps1 parses", r.stdout.strip() == "0", (r.stdout + r.stderr).strip()[:200])
        ok("4. watch.ps1 dot-sources clear_incoming.ps1", re.search(r'^\. \(Join-Path \$PSScriptRoot "clear_incoming\.ps1"\)', src, re.M) is not None)
        moves = [l for l in src.splitlines() if re.search(r"git (merge --ff-only|checkout -q --detach)", l) and not l.lstrip().startswith("#")]
        bare = [l.strip()[:90] for l in moves if "Clear-Incoming" not in l]
        # the main folder's merge has Clear-Incoming on the line above it
        lines = src.splitlines()
        bare = [b for b in bare if not any("Clear-Incoming" in lines[i - 1] for i, l in enumerate(lines) if l.strip()[:90] == b)]
        ok("4. every fast-forward and checkout in watch.ps1 (%d) clears first" % len(moves), len(moves) >= 3 and not bare, "; ".join(bare))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("CLEARINCOMING: %s%s" % ("FAIL (" + "; ".join(fails) + ")" if fails else "PASS", " [broken: noclear]" if BREAK else ""))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
