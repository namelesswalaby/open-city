#!/usr/bin/env python3
"""The walls (walaby, 2026-12-27): one work slot per post, used again for each job; nothing left unpushed when the job
changes; and only Mr. Scott's own folder pushes main. The three machines had filled up with more than 230 copies of the project,
because every job made its own and nobody took them away.

Each folder that may work says whose it is, once, in its own git settings:

  git config opencity.post scott        (or sulu, uhura, codex)

  python3 tools/wall_guard.py status             whose folder this is, and what in it is not on GitHub
  python3 tools/wall_guard.py switch BRANCH      go to BRANCH (made from origin/main when it is new); refused while this
                                                 folder holds uncommitted files, stashes or commits that are not on GitHub
  python3 tools/wall_guard.py copies FOLDER ...  every copy of the project under those folders; FAIL when there are
                                                 more than the posts named in SLOTS may have
  python3 tools/wall_guard.py --selftest         each wall seen refusing, and an ordinary job let through

tools/prepush_checks.py asks main_push() on every push. walaby's own key (OC_WALABY_GATE) opens that wall as it opens
the locked files; no agent sets it. Ends WALL_GUARD: PASS or FAIL."""
import os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN_POST = "scott"
SLOTS = {"scott": 1, "sulu": 1, "uhura": 1, "codex": 3}    # Codex's three are walaby's to confirm


def git(d, *a):
    return subprocess.run(["git", *(["--git-dir=" + d] if d.endswith(".git") else ["-C", d]), *a], capture_output=True, text=True, encoding="utf-8", errors="replace")


def post(d):
    return git(d, "config", "--get", "opencity.post").stdout.strip().lower()


def main_push(refs, d=ROOT):
    """Lines of refusal for a push that touches main from a folder that is not Mr. Scott's."""
    if os.environ.get("OC_WALABY_GATE") == "1" or "refs/heads/main" not in refs or post(d) == MAIN_POST:
        return []
    return ["PREPUSH_CHECKS: FAIL, the push is refused: this folder belongs to %s, and only Mr. Scott's folder pushes main. "
            "Push your own branch and hand it to Mr. Scott" % (post(d) or "no post (git config opencity.post)")]


def unsaved(d):
    """What a job change would leave behind. Files Godot writes beside an asset (.import, .uid) are not work."""
    out = []
    dirty = [l[3:] for l in git(d, "status", "--porcelain", "--no-renames").stdout.splitlines()
             if not (l.startswith("??") and l.rstrip('"').endswith((".import", ".uid")))]
    if dirty:
        out.append("%d file(s) not committed, the first %s" % (len(dirty), dirty[0]))
    if git(d, "stash", "list").stdout.strip():
        out.append("%d stash(es)" % len(git(d, "stash", "list").stdout.splitlines()))
    ahead = git(d, "log", "--format=%h %s", "HEAD", "--branches", "--not", "--remotes=origin").stdout.splitlines()
    if ahead:
        out.append("%d commit(s) not on GitHub, the newest %s" % (len(ahead), ahead[0][:80]))
    return out


def switch(d, branch):
    if not post(d):
        return ["this folder has no post: git config opencity.post NAME"]
    if branch == "main" and post(d) != MAIN_POST:
        return ["only Mr. Scott's folder works on main: name a branch of your own"]
    f = git(d, "fetch", "--prune", "origin")         # what GitHub has now, not what it had: a deleted branch must not count as saved
    if f.returncode:
        return ["GitHub cannot be reached, so nothing can be shown to be saved: " + f.stderr.strip()[-160:]]
    left = unsaved(d)
    if left:
        return ["this folder still holds " + x for x in left]
    if git(d, "rev-parse", "-q", "--verify", "refs/remotes/origin/" + branch).returncode == 0:
        r = git(d, "checkout", "-q", "-B", branch, "--track", "origin/" + branch)
    else:
        r = git(d, "checkout", "-q", "-B", branch, "--no-track", "origin/main")
    return [r.stderr.strip()[-200:]] if r.returncode else []


def copies(tops):
    """Every folder under tops that holds the game: with git, or without."""
    found = []
    for top in tops:
        for r, ds, fs in os.walk(top):
            if "project.godot" in fs and "core" in ds and "mods" in ds:
                found.append(r)
            ds[:] = [x for x in ds if x not in (".git", ".godot", "mods", "art", "core", "node_modules")]
    return sorted(set(found))


def selftest():
    bad = []

    def want(name, got, refused, word=""):
        ok = bool(got) == refused and (not refused or word in " ".join(got))
        print("  %s %s%s" % ("ok " if ok else "BAD", name, ": " + got[0][:150] if got else ""))
        if not ok:
            bad.append(name)
    had = os.environ.pop("OC_WALABY_GATE", None)
    try:
        with tempfile.TemporaryDirectory(prefix="wall_") as t:
            remote, w = os.path.join(t, "remote.git"), os.path.join(t, "slot")
            git(t, "init", "-q", "--bare", "-b", "main", remote)
            git(t, "init", "-q", "-b", "main", w)
            for k, v in (("user.name", "test"), ("user.email", "test@example.invalid"), ("core.hooksPath", os.devnull)):
                git(w, "config", k, v)
            git(w, "remote", "add", "origin", remote)

            def write(name, text="x\n"):
                with open(os.path.join(w, name), "w") as f:
                    f.write(text)
            write("a.txt"); git(w, "add", "a.txt"); git(w, "commit", "-qm", "one"); git(w, "push", "-q", "origin", "main")
            for who, refused in (("", True), ("uhura", True), ("sulu", True), ("codex", True), ("scott", False)):
                git(w, "config", "opencity.post", who)
                want("push to main from %s" % (who or "a folder with no post"), main_push(["refs/heads/main"], w), refused, "refused")
            git(w, "config", "opencity.post", "uhura")
            want("push of a branch from uhura", main_push(["refs/heads/fix/x"], w), False)
            want("change of job, all pushed", switch(w, "job/one"), False)
            want("change of job to main from uhura", switch(w, "main"), True, "only Mr. Scott")
            write("new.txt")
            want("change of job over a new file", switch(w, "job/two"), True, "not committed")
            git(w, "add", "new.txt"); git(w, "commit", "-qm", "two")
            want("change of job over an unpushed commit", switch(w, "job/two"), True, "not on GitHub")
            git(w, "update-ref", "refs/remotes/oldcopy/job/one", "HEAD")
            want("change of job over a commit only another folder has", switch(w, "job/two"), True, "not on GitHub")
            git(w, "update-ref", "-d", "refs/remotes/oldcopy/job/one")
            git(w, "push", "-q", "origin", "job/one")
            write("model.glb.import"); write("s.gd.uid")
            want("change of job over Godot's own files", switch(w, "job/two"), False)
            write("a.txt", "changed\n"); git(w, "stash", "-q")
            want("change of job over a stash", switch(w, "job/one"), True, "stash")
            git(w, "stash", "drop", "-q")
            git(remote, "update-ref", "-d", "refs/heads/job/one")
            want("change of job after its branch went from GitHub", switch(w, "job/three"), True, "not on GitHub")
            git(w, "remote", "set-url", "origin", os.path.join(t, "nowhere"))
            want("change of job with GitHub out of reach", switch(w, "job/three"), True, "cannot be reached")
            for n in ("one", "two"):
                for s in ("core", "mods"):
                    os.makedirs(os.path.join(t, "many", n, s))
                open(os.path.join(t, "many", n, "project.godot"), "w").close()
            n = len(copies([os.path.join(t, "many")]))
            print("  %s two copies without git are both found: %d" % ("ok " if n == 2 else "BAD", n))
            if n != 2:
                bad.append("copies")
    finally:
        if had is not None:
            os.environ["OC_WALABY_GATE"] = had
    return bad


def main(argv):
    bad = []
    if argv[:1] == ["--selftest"]:
        bad = selftest()
    elif argv[:1] == ["status"]:
        print("post: %s" % (post(ROOT) or "none"))
        bad = unsaved(ROOT)
    elif argv[:1] == ["switch"] and len(argv) == 2:
        bad = switch(ROOT, argv[1])
    elif argv[:1] == ["copies"] and len(argv) > 1:
        c = copies(argv[1:])
        print("\n".join(c))
        if len(c) > sum(SLOTS.values()) + 1:         # and the main folder
            bad = ["%d copies of the project" % len(c)]
    else:
        print(__doc__)
        return 2
    for b in bad:
        print("WALL_GUARD: " + b)
    print("WALL_GUARD: %s" % ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
