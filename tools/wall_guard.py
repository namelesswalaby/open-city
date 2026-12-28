#!/usr/bin/env python3
"""The walls (walaby, 2026-12-27): one work slot per post, used again for each job; nothing left unpushed when the job
changes; and only Mr. Scott's own folder pushes main. The three machines had filled up with more than 230 copies of the project,
because every job made its own and nobody took them away.

Each folder that may work says whose it is, once, in its own git settings:

  git config opencity.post scott        (or sulu, uhura, codex)

  python3 tools/wall_guard.py status             whose folder this is, and what in it is not on GitHub
  python3 tools/wall_guard.py switch BRANCH      go to BRANCH (made from origin/main when it is new); refused while this
                                                 folder holds uncommitted files, stashes or commits that are not on GitHub,
                                                 and until the job before it was handed off
  python3 tools/wall_guard.py --handoff NAM-30   the job is done here: free this slot, and print the six lines for the post's
                                                 card in Linear; refused, and the slot stays locked, over a tracked file not
                                                 committed, a commit not pushed, or a new file nobody added
  python3 tools/wall_guard.py copies FOLDER ...  every copy of the project under those folders; FAIL when there are
                                                 more than the posts named in SLOTS may have
  python3 tools/wall_guard.py --selftest         each wall seen refusing, and an ordinary job let through

tools/prepush_checks.py asks main_push() on every push. walaby's own key (OC_WALABY_GATE) opens that wall as it opens
the locked files; no agent sets it. Ends WALL_GUARD: PASS or FAIL."""
import os, re, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN_POST = "scott"
SLOTS = {"scott": 1, "sulu": 1, "uhura": 1, "codex": 3}    # Codex's three are walaby's to confirm
MACHINES = {"scott": "Sherry", "codex": "Sherry", "sulu": "Paul", "uhura": "Mark"}
FREE = "free"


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


def ticket(branch):
    """NAM-30 for nam-30/guest-meal, or nothing."""
    m = re.match(r"nam-([0-9]+)/", branch)
    return "NAM-" + m[1] if m else ""


def held(d):
    """The job this slot is locked for: its issue, or its branch when the branch names none. Nothing when it is free."""
    v = git(d, "config", "--get", "opencity.slot").stdout.strip()
    if v:
        return "" if v == FREE else v
    b = git(d, "branch", "--show-current").stdout.strip()      # a folder from before the lock: what it is on is its job
    return "" if b in ("", "main") else ticket(b) or b


def handoff(d, issue):
    """(lines of refusal, the six lines for the post's card). The slot is freed only when there is no refusal (walaby, 2026-12-28, NAM-41)."""
    issue = issue.upper()
    if not re.fullmatch(r"NAM-[0-9]+", issue):
        return ["name the issue as NAM-30, not %s" % issue], []
    who = post(d)
    if who not in MACHINES:
        return ["this folder has no post: git config opencity.post NAME"], []
    branch = git(d, "branch", "--show-current").stdout.strip()
    if not branch:
        return ["this folder is on no branch, so nothing shows its work is on GitHub"], []
    for has in (held(d), ticket(branch)):
        if re.fullmatch(r"NAM-[0-9]+", has) and has != issue:
            return ["this slot holds %s, not %s" % (has, issue)], []
    out = []

    def ask(*a):                                     # a git that fails is a refusal, never "nothing found"
        r = git(d, *a)
        if r.returncode:
            out.append("git %s failed, so nothing is shown to be saved: %s" % (a[0], r.stderr.strip()[-160:]))
        return r.stdout
    ask("fetch", "--prune", "origin")
    dirty = ask("status", "--porcelain", "-uno").splitlines()
    if dirty:
        out.append("%d tracked file(s) not committed, the first %s" % (len(dirty), dirty[0][3:]))
    sha = ask("rev-parse", "HEAD").strip()
    there = git(d, "rev-parse", "-q", "--verify", "refs/remotes/origin/" + branch).stdout.strip()
    if sha != there:
        out.append("%s is not on GitHub as it is here (%s here, %s there): push it" % (branch, sha[:9], there[:9] or "nothing"))
    stray = [f for f in ask("ls-files", "--others", "--exclude-standard", "-z").split("\0")
             if f and not f.endswith(".import") and not f.startswith(".test/") and "/.godot/" not in "/" + f]
    if stray:
        out.append("%d new file(s) nobody added, the first %s: commit or remove them" % (len(stray), stray[0]))
    r = git(d, "config", "opencity.slot", (held(d) or issue) if out else FREE)
    if r.returncode:
        out.append("the slot's lock could not be written: " + r.stderr.strip()[-160:])
    if out:
        return out, []
    return [], ["State: idle, slot free", "Machine: " + MACHINES[who], "Branch: " + branch, "Commit SHA: " + sha, "Issue: " + issue,
                "Updated (UTC): " + time.strftime("%Y-%m-%d %H:%M", time.gmtime())]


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
    job = held(d)
    if job and (ticket(branch) or branch) != job:
        return ["this slot is locked for %s: python3 tools/wall_guard.py --handoff %s first" % (job, job if job.startswith("NAM-") else "NAM-<id>")]
    if git(d, "rev-parse", "-q", "--verify", "refs/remotes/origin/" + branch).returncode == 0:
        r = git(d, "checkout", "-q", "-B", branch, "--track", "origin/" + branch)
    else:
        r = git(d, "checkout", "-q", "-B", branch, "--no-track", "origin/main")
    if not r.returncode:
        r = git(d, "config", "opencity.slot", FREE if branch == "main" else ticket(branch) or branch)
    return [r.stderr.strip()[-200:] or "git failed"] if r.returncode else []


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
            want("change of job before the handoff", switch(w, "job/two"), True, "--handoff")
            want("handoff over a script's .uid nobody added", handoff(w, "NAM-1")[0], True, "s.gd.uid")
            os.remove(os.path.join(w, "s.gd.uid"))
            want("handoff over Godot's .import files", handoff(w, "NAM-1")[0], False)
            write("s.gd.uid")
            want("change of job over Godot's own files, after the handoff", switch(w, "job/two"), False)
            write("a.txt", "changed\n"); git(w, "stash", "-q")
            want("change of job over a stash", switch(w, "job/one"), True, "stash")
            git(w, "stash", "drop", "-q")
            os.remove(os.path.join(w, "s.gd.uid"))

            def locked(name, yes):
                ok = bool(held(w)) == yes
                print("  %s %s" % ("ok " if ok else "BAD", name))
                if not ok:
                    bad.append(name)
            git(w, "push", "-q", "origin", "job/two")
            handoff(w, "NAM-2")
            want("a job with a ticket", switch(w, "nam-30/meal"), False)
            want("handoff over a branch never pushed", handoff(w, "NAM-30")[0], True, "nothing there")
            git(w, "push", "-q", "origin", "nam-30/meal")          # from here each refusal below has one cause and no other

            def only(name, word):
                got = handoff(w, "NAM-30")[0]
                want(name, got if len(got) == 1 else [], True, word)
            write("a.txt", "dirty\n")
            only("handoff over a tracked file not committed", "not committed, the first a.txt")
            locked("the slot stays locked after it", True)
            git(w, "checkout", "-q", "--", "a.txt"); write("meal.gd")
            only("handoff over a new .gd file", "the first meal.gd")
            locked("the slot stays locked after it", True)
            git(w, "add", "meal.gd"); git(w, "commit", "-qm", "meal")
            only("handoff over a commit not pushed", "is not on GitHub as it is here")
            locked("the slot stays locked after it", True)
            git(w, "push", "-q", "origin", "nam-30/meal")
            want("all pushed, but no handoff", switch(w, "nam-31/next"), True, "--handoff NAM-30")
            want("handoff of another issue", handoff(w, "NAM-31")[0], True, "holds NAM-30")
            got, card = handoff(w, "nam-30")
            want("handoff once committed and pushed", got, False)
            locked("the slot is free after it", False)
            six = ["State", "Machine", "Branch", "Commit SHA", "Issue", "Updated (UTC)"]
            ok = [x.split(": ")[0] for x in card] == six and card[1:3] == ["Machine: Mark", "Branch: nam-30/meal"] and git(w, "rev-parse", "HEAD").stdout.strip() in card[3]
            print("  %s its six lines: %s" % ("ok " if ok else "BAD", " | ".join(card)))
            if not ok:
                bad.append("the six lines")
            want("the next job after the handoff", switch(w, "nam-31/next"), False)
            locked("the slot is locked for the next job", True)
            git(w, "checkout", "-q", "--detach")
            want("handoff from no branch", handoff(w, "NAM-31")[0], True, "no branch")
            git(w, "checkout", "-q", "nam-31/next")
            git(remote, "update-ref", "-d", "refs/heads/job/one")
            want("change of job after its branch went from GitHub", switch(w, "job/three"), True, "not on GitHub")
            git(w, "remote", "set-url", "origin", os.path.join(t, "nowhere"))
            want("change of job with GitHub out of reach", switch(w, "job/three"), True, "cannot be reached")
            want("handoff with GitHub out of reach", handoff(w, "NAM-31")[0], True, "git fetch failed")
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
        print("post: %s\nslot: %s" % (post(ROOT) or "none", "locked for " + held(ROOT) if held(ROOT) else "free"))
        bad = unsaved(ROOT)
    elif argv[:1] == ["switch"] and len(argv) == 2:
        bad = switch(ROOT, argv[1])
    elif argv[:1] == ["--handoff"] and len(argv) == 2:
        bad, card = handoff(ROOT, argv[1])
        if card:
            print("\n".join(card) + "\n")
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
