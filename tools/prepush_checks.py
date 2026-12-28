#!/usr/bin/env python3
"""The push guard's queue and version checks (tools/hooks/pre-push; step 2d, Windows 614, and its mend, Windows 615).

On every commit a push adds, oldest first, not only its tip and never the working folder (Codex's verification of
2026-12-21 08:38: the tip alone let a fault fixed later in the range through, and a commit's missing file was skipped):
  - tools/queue_lint.py's rules on its NOW.md (with its staging/PLAYTEST.md where NOW names it), and
  - tools/version_check.py's rule on its project.godot against its DEVLOG.md.
A commit without NOW.md, DEVLOG.md or project.godot is refused by name, and so is one whose NOW.md names
staging/PLAYTEST.md when the commit has no such file. A push onto a commit this clone has not fetched is refused in one
line that says to fetch: what it adds cannot be compared.

The range, for each line git gives the hook (`<local ref> <local sha> <remote ref> <remote sha>`; Gemini, 2026-12-21
08:41): old..new when the remote's old sha is not all zeros; `git rev-list new --not --remotes` when it is (a branch new
to the remote), so such a push never walks the history before step 2d. A deletion adds none.
One git process reads every file (`git cat-file --batch`), and a commit whose four files are the same blobs as one
already checked is not checked again, so a long range costs little more than one commit.

Two more checks run on the pushed tip, each only when the push changes what it guards (Windows 770, Emmett's ruling):
  - tools/check_contributing.py when it changes a path under tools/, CONTRIBUTING.md, docs/testing_catalog.md or
    docs/watcher_ops.md;
  - tools/sound_files.py when it changes a path under mods/base/sounds/, docs/credits.md or tools/sound_files.py.
The paths are those the pushed commits change (`git diff-tree`, each commit against its parent). When they cannot be
worked out (a merge in the range, a new branch whose range is empty, any git error) both run: when in doubt, check.
They run on the tip as committed, never the working folder: `git archive` of only what they read, into a folder under
$TMPDIR that is removed afterwards, pass or fail; a file whose contents they never read (a model, a sound) is written
there as an empty file of the same name, so a path that exists still exists. With TMPDIR unset that is said in one line,
and on Windows (where the system's folder is on C:) the folder is made under this repository's .test/tmp instead.

A branch new to GitHub is named for its Linear issue, nam-<id>/<slug> (walaby, 2026-12-28, NAM-41; name_violations below).

  python tools/prepush_checks.py hook < pre-push lines     what the hook runs; exit 1 refuses the push
  python tools/prepush_checks.py --selftest                which branch names are refused and which pass; ends BRANCH_NAMES: PASS or FAIL
  python tools/prepush_checks.py SHA ...                   the same checks on the commits named (default HEAD)
Ends PREPUSH_CHECKS: PASS (n commits) or FAIL, on stderr. tools/prepush_test.py runs the hook end to end."""
import os, re, shutil, subprocess, sys, tarfile, tempfile, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import queue_lint      # noqa: E402
import version_check   # noqa: E402
import wall_guard      # noqa: E402

NEEDED = ("NOW.md", "DEVLOG.md", "project.godot")
PLAYTEST = queue_lint.PLAYTEST
GATE_FILES = (
    "CLAUDE.md",
    "AGENTS.md",
    "tools/hooks/pre-push",
    "tools/prepush_checks.py",
    "tools/verdicts.py",
    "tools/check_makers_clean.py",
    "tools/check_models_built.py",
    "tools/wall_guard.py",
    "docs/org/who.md",
    "art/CODEX_ART_DEPT.md",
    ".claude/",                          # a "/" at the end is a whole folder
)

GATE_FOLDERS = tuple(p for p in GATE_FILES if p.endswith("/"))

TICKET_BRANCH = re.compile(r"nam-[0-9]+/[a-z0-9][a-z0-9._-]*")   # nam-30/guest-meal (walaby, 2026-12-28, NAM-41)


def git(*a):
    return subprocess.check_output(["git", "-C", ROOT, *a], stderr=subprocess.DEVNULL).decode("utf-8")


class Unfetched(Exception):
    """The branch pushed to holds a commit this clone does not have, so what the push adds cannot be worked out."""


def have(sha):
    return subprocess.run(["git", "-C", ROOT, "cat-file", "-e", sha + "^{commit}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


def pushes_of(stdin):
    """[(tip, [commits it adds, oldest first], is a new branch, remote ref)] for each line git gives the hook that pushes content."""
    out = []
    for line in stdin.splitlines():
        p = line.split()
        if len(p) != 4 or set(p[1]) == {"0"}:
            continue                     # a deletion pushes no content
        if set(p[3]) != {"0"} and not have(p[3]):
            raise Unfetched("%s is at %s, which this clone has not fetched" % (p[2], p[3][:9]))
        new_branch = set(p[3]) == {"0"}
        rng = [p[1], "--not", "--remotes"] if new_branch else [p[3] + ".." + p[1]]
        out.append((p[1], git("rev-list", "--reverse", *rng).split(), new_branch, p[2]))
    return out


def gate_violations(pushes):
    """Refuse pushes to refs/heads/main that edit locked gate files unless OC_WALABY_GATE=1 is set in walaby's shell."""
    if os.environ.get("OC_WALABY_GATE") == "1":
        return []
    main_commits = [c for _, cs, _, ref in pushes if ref == "refs/heads/main" for c in cs]
    if not main_commits:
        return []
    r = subprocess.run(["git", "-C", ROOT, "diff-tree", "--stdin", "-r", "--root", "--name-only", "--no-commit-id",
                        "--no-renames", "-z"], input="\n".join(main_commits) + "\n", capture_output=True, text=True, encoding="utf-8")
    touched = sorted({p for p in r.stdout.split("\0") if p.startswith(GATE_FOLDERS) or p in GATE_FILES})
    return ["PREPUSH_CHECKS: FAIL, the push is refused: %s is a locked gate file (walaby-only; agents must never set OC_WALABY_GATE)" % p for p in touched]


def name_violations(pushes):
    """Refuse a branch new to GitHub that is not named for its Linear issue. A branch GitHub already has keeps its name (the
    ones from before this rule), save/ is for rescued work, main is wall_guard.main_push's to refuse, and walaby's own key opens
    the rest: a new walls/ branch, and approved, new or old."""
    if os.environ.get("OC_WALABY_GATE") == "1":
        return []
    out = []
    for _, _, new_branch, ref in pushes:
        if not ref.startswith("refs/heads/"):
            continue
        name = ref[len("refs/heads/"):]
        if name == "approved":
            out.append("PREPUSH_CHECKS: FAIL, the push is refused: only walaby moves the approved branch")
        elif not new_branch or name == "main" or re.match(r"save/.", name):
            continue
        elif name.startswith("walls/"):
            out.append("PREPUSH_CHECKS: FAIL, the push is refused: only walaby starts a walls/ branch (%s)" % name)
        elif not TICKET_BRANCH.fullmatch(name):
            out.append("PREPUSH_CHECKS: FAIL, the push is refused: the new branch %s is not named for its Linear issue. Name it nam-<id>/<slug>, "
                       "in small letters, for example nam-30/guest-meal: git branch -m nam-<id>/<slug>" % name)
    return out


def commits_of(stdin):
    out = []
    for _, cs, _, _ in pushes_of(stdin):
        for c in cs:
            if c not in out:
                out.append(c)
    return out


class Blobs:
    """`git cat-file --batch`, one process: (object id, text) of rev:path, or (None, None) when the commit has no such file."""
    def __init__(self):
        self.p = subprocess.Popen(["git", "-C", ROOT, "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def get(self, name):
        self.p.stdin.write((name + "\n").encode("utf-8"))
        self.p.stdin.flush()
        head = self.p.stdout.readline().decode("utf-8").split()
        if len(head) < 3 or head[1] != "blob":
            return None, None            # "<name> missing"
        data = self.p.stdout.read(int(head[2]))
        self.p.stdout.read(1)            # the newline after each object
        return head[0], data.decode("utf-8")

    def close(self):
        self.p.stdin.close()
        self.p.wait()


def check(commits):
    """[(short sha, fault)] for the commits, in order."""
    bad, seen, blobs = [], set(), Blobs()
    tmp = tempfile.mkdtemp(prefix="prepush_", dir=scratch()[0])
    try:
        os.makedirs(os.path.join(tmp, "staging"))
        pt = os.path.join(tmp, PLAYTEST)
        for c in commits:
            short = c[:9]
            got = {f: blobs.get("%s:%s" % (c, f)) for f in NEEDED + (PLAYTEST,)}
            gone = [f for f in NEEDED if got[f][0] is None]
            for f in gone:
                bad.append((short, "has no %s" % f))
            if gone:
                continue
            key = tuple(got[f][0] for f in NEEDED + (PLAYTEST,))
            if key in seen:
                continue                 # the same four files as a commit already checked: the same answer
            seen.add(key)
            now = got["NOW.md"][1]
            if got[PLAYTEST][0] is None:
                if os.path.exists(pt):
                    os.remove(pt)
                if queue_lint.playtest_named(now):
                    bad.append((short, "has no %s, which its NOW.md names" % PLAYTEST))
            else:
                with open(pt, "w", encoding="utf-8", newline="") as f:
                    f.write(got[PLAYTEST][1])
            for b in queue_lint.lint(queue_lint.with_playtest(now, tmp))[0]:
                bad.append((short, "tools/queue_lint.py: " + b))
            m = re.search(r'^config/version="([^"]*)"', got["project.godot"][1], re.M)
            p = version_check.problem(m.group(1) if m else "", got["DEVLOG.md"][1])
            if p:
                bad.append((short, "tools/version_check.py: VERSION_634: FAIL " + p))
    finally:
        blobs.close()
        shutil.rmtree(tmp, ignore_errors=True)
    return bad


# The checks run on the pushed tip when the push changes what they guard (Emmett's ruling, Windows 770).
# name: (script, verdict word, the paths that start it (a "/" at the end is a folder), what it reads whole, the
# folders whose other files it only needs to exist, as empty files). "*.gd" under mods/ is a glob over the whole tree.
GUARDS = {
    "check_contributing": ("tools/check_contributing.py", "CONTRIBUTING",
                           ("tools/", "CONTRIBUTING.md", "docs/testing_catalog.md", "docs/watcher_ops.md"),
                           ("tools", "core", "CONTRIBUTING.md", "docs/testing_catalog.md", "docs/watcher_ops.md", "mods/*.gd"),
                           ("mods", "art", "preview")),
    "sound_files": ("tools/sound_files.py", "SOUND_FILES",
                    ("mods/base/sounds/", "docs/credits.md", "tools/sound_files.py"),
                    ("tools", "core", "docs/credits.md", "mods/*.json", "mods/*.tscn", "mods/*.tres"),
                    ("mods",)),
}


LIMIT_S = 180          # the whole write-out and checks of one pushed tip; past it the push is REFUSED, never passed (Emmett, Windows 770)
LOW = getattr(subprocess, "IDLE_PRIORITY_CLASS", 0)   # Windows: the checks run at idle priority beside walaby's game


class TooSlow(Exception):
    """The pushed tip's checks ran past LIMIT_S."""


def low_priority():
    """This process (the write-out) at low priority: Windows' background mode (lower processor and disk priority), nice 10 elsewhere."""
    try:
        if os.name == "nt":
            import ctypes
            k = ctypes.windll.kernel32
            k.SetPriorityClass(k.GetCurrentProcess(), 0x00100000)   # PROCESS_MODE_BACKGROUND_BEGIN
        else:
            os.nice(10)
    except Exception:                    # a priority that cannot be lowered is not a reason to refuse a push
        pass


def scratch():
    """(folder for temporary files, a line to say or None). $TMPDIR when it is set; on Windows never the system's
    folder on C: (walaby's rule for the PC): this repository's .test/tmp instead, which git ignores."""
    try:
        own = subprocess.run(["git", "-C", ROOT, "config", "--get", "opencity.prepushTmp"], capture_output=True, text=True).stdout.strip()
    except OSError:
        own = ""
    if own:                              # set per clone (git config opencity.prepushTmp <folder>): wins over TMPDIR
        os.makedirs(own, exist_ok=True)
        return own, None
    t = os.environ.get("TMPDIR", "")
    if os.name != "nt":
        return (t, None) if t else (tempfile.gettempdir(), "PREPUSH_CHECKS: TMPDIR is not set, so the temporary folder is %s" % tempfile.gettempdir())
    mine = os.path.join(ROOT, ".test", "tmp")
    if not t:
        why = "TMPDIR is not set"
    elif os.path.splitdrive(os.path.abspath(t))[0].upper() == "C:" and os.path.splitdrive(ROOT)[0].upper() != "C:":
        why = "TMPDIR is on C:, which is not written to here"
    else:
        os.makedirs(t, exist_ok=True)
        return t, None
    os.makedirs(mine, exist_ok=True)
    return mine, "PREPUSH_CHECKS: %s, so the checks' temporary folder is under this repository's .test/tmp" % why


def changed_paths(pushes):
    """The paths the pushed commits change, or (None, why) when that cannot be worked out."""
    commits = [c for _, cs, _, _ in pushes for c in cs]
    if any(nb and not cs for _, cs, nb, _ in pushes):
        return None, "a new branch whose commits are all on a remote already, so the range is unclear"
    if not commits:
        return set(), ""
    try:
        r = subprocess.run(["git", "-C", ROOT, "rev-list", "--no-walk", "--parents", "--stdin"], input="\n".join(commits) + "\n",
                           capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            return None, "git rev-list failed"
        if any(len(ln.split()) > 2 for ln in r.stdout.splitlines()):
            return None, "a merge in the range"
        r = subprocess.run(["git", "-C", ROOT, "diff-tree", "--stdin", "-r", "--root", "--name-only", "--no-commit-id",
                            "--no-renames", "-z"], input="\n".join(commits) + "\n", capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            return None, "git diff-tree failed"
        return {p for p in r.stdout.split("\0") if p}, ""
    except OSError as e:
        return None, "git could not be run (%s)" % e


def guarded(path, starts):
    return any(path.startswith(s) if s.endswith("/") else path == s for s in starts)


def safe_extract(t, m, dest):
    """One member of git's own archive into dest. Python 3.12+ checks it with tarfile's "data" filter; older Pythons (a Mac's
    /usr/bin/python3 is 3.9, Mark's run of Windows 770) have no filter argument, so the same refusals are made here: no
    absolute path, no "..", no link, nothing but files and folders."""
    try:
        t.extract(m, dest, filter="data")
        return
    except TypeError:                    # (no filter= in this Python)
        pass
    name = m.name.replace("\\", "/")
    if name.startswith("/") or os.path.isabs(name) or ".." in name.split("/") or not (m.isfile() or m.isdir()):
        raise RuntimeError("the archive holds %r, which is not written out" % m.name)
    target = os.path.realpath(os.path.join(dest, name))
    if os.path.commonpath([target, os.path.realpath(dest)]) != os.path.realpath(dest):
        raise RuntimeError("the archive's %r would land outside the folder" % m.name)
    m.mode = (m.mode | 0o600) & 0o755    # (no set-id bits, readable and writable by its owner, as the filter does)
    t.extract(m, dest)


def materialise(tip, dest, names, deadline=None):
    """Write what the checks `names` read of commit `tip` into dest: `git archive` of what they read whole, empty files
    for the rest of the folders whose files need only exist."""
    whole, stubs = set(), set()
    for n in names:
        whole.update(GUARDS[n][3])
        stubs.update(GUARDS[n][4])
    tops = sorted({w.split("/*")[0] for w in whole} | stubs)
    listed = git("ls-tree", "-r", "-z", "--name-only", tip, "--", *tops).split("\0")
    listed = [p for p in listed if p]
    specs = []
    for w in sorted(whole):
        if "/*" in w:                    # "mods/*.gd": every .gd under mods/, as a glob pathspec, when there is one
            top, ext = w.split("/*")
            if any(p.startswith(top + "/") and p.endswith(ext) for p in listed):
                specs.append(":(glob)%s/**/*%s" % (top, ext))
        elif any(p == w or p.startswith(w + "/") for p in listed):
            specs.append(w)              # a file or folder the tip does not have is left out: its check says so itself
    have = set()
    if specs:
        a = subprocess.Popen(["git", "-C", ROOT, "archive", "--format=tar", tip, "--", *specs], stdout=subprocess.PIPE)
        with tarfile.open(fileobj=a.stdout, mode="r|") as t:
            for m in t:
                if deadline and time.time() > deadline:
                    a.kill()
                    raise TooSlow("writing out the pushed tip")
                safe_extract(t, m, dest)
                have.add(m.name.rstrip("/"))
                if m.isdir():
                    have.add(m.name.rstrip("/") + "/")
        # The tar stops at its end mark, but git archive still writes the padding after it: read the pipe to its end, or git
        # waits on a full pipe and this waits on git, for ever (the gorge builder's push from the PC, 2026-12-24 03:13). The wait
        # is inside the limit, and past it git is stopped and the push refused as too slow.
        while a.stdout.read(65536):
            if deadline and time.time() > deadline:
                a.kill()
                raise TooSlow("reading the end of the pushed tip")
        try:
            code = a.wait(timeout=max(1.0, deadline - time.time()) if deadline else None)
        except subprocess.TimeoutExpired:
            a.kill()
            raise TooSlow("waiting for git archive to finish")
        if code:
            raise RuntimeError("git archive %s failed" % tip[:9])
    made = 0
    for i, p in enumerate(listed):
        if deadline and i % 500 == 0 and time.time() > deadline:
            raise TooSlow("writing out the files that need only exist")
        if p.split("/")[0] in stubs and p not in have:
            up = p.rsplit("/", 1)[0] + "/"
            if up not in have:
                os.makedirs(os.path.join(dest, up), exist_ok=True)
                have.add(up)
            open(os.path.join(dest, p), "wb").close()
            made += 1
    return made


def first_fault(name, out):
    """The first fault line a check printed, or its last line when it printed none (a crash)."""
    lines = [ln.strip() for ln in out.splitlines() if ln.strip()]
    for ln in lines:
        if name == "check_contributing" and re.match(r"R\d+ ", ln):
            return ln
        if name == "sound_files" and ln.startswith("FAULT "):
            return ln[len("FAULT "):]
    return lines[-1] if lines else "it printed nothing"


def run_guards(pushes):
    """Run the guarded checks the push calls for on each pushed tip. Returns the lines that refuse it ([] to pass)."""
    paths, doubt = changed_paths(pushes)
    want = []
    for name in GUARDS:
        if paths is None:
            print("PREPUSH_CHECKS: %s runs: %s" % (name, doubt), file=sys.stderr)
            want.append(name)
            continue
        hit = sorted(p for p in paths if guarded(p, GUARDS[name][2]))
        if hit:
            print("PREPUSH_CHECKS: %s runs: the push changes %s%s" % (name, hit[0], " and %d more" % (len(hit) - 1) if len(hit) > 1 else ""), file=sys.stderr)
            want.append(name)
        else:
            print("PREPUSH_CHECKS: %s skipped: the push changes nothing it guards (%s)" % (name, ", ".join(GUARDS[name][2])), file=sys.stderr)
    if not want:
        return []
    refused = []
    low_priority()
    root, note = scratch()
    if note:
        print(note, file=sys.stderr)
    for tip in dict.fromkeys(t for t, _, _, _ in pushes):
        t0 = time.time()
        deadline = t0 + LIMIT_S
        d = tempfile.mkdtemp(prefix="prepush_tip_", dir=root)
        try:
            try:
                stubs = materialise(tip, d, want, deadline)
            except TooSlow as e:
                refused.append("PREPUSH_CHECKS: FAIL, the push is refused: %s did not finish in %d s on %s (%s); this machine is too "
                               "busy to check it now: push again when it is quiet, or from another machine" % (" and ".join(want), LIMIT_S, tip[:9], e))
                continue
            except (RuntimeError, OSError, tarfile.TarError, subprocess.CalledProcessError) as e:
                refused.append("PREPUSH_CHECKS: FAIL, the push is refused: the pushed tip %s could not be written out to check (%s)" % (tip[:9], e))
                continue
            took = time.time() - t0
            env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")

            def one(n):                  # the checks run side by side, each timed on its own, at low priority, inside the limit
                s = time.time()
                pre = None if os.name == "nt" else (lambda: os.nice(10))
                pr = subprocess.Popen([sys.executable, os.path.join(d, GUARDS[n][0])], cwd=d, env=env, creationflags=LOW,
                                      preexec_fn=pre, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                try:
                    out, _ = pr.communicate(timeout=max(1.0, deadline - time.time()))
                except subprocess.TimeoutExpired:
                    pr.kill()
                    pr.communicate()
                    return None, "", time.time() - s
                return pr.returncode, out.decode("utf-8", "replace"), time.time() - s
            with ThreadPoolExecutor(len(want)) as pool:
                got = dict(zip(want, pool.map(one, want)))
            print("PREPUSH_CHECKS: the tip %s written out for %s in %.1f s (%d files that only need to exist, written empty)"
                  % (tip[:9], " and ".join(want), took, stubs), file=sys.stderr)
            for n in want:
                code, out, secs = got[n]
                if code is None:
                    print("PREPUSH_CHECKS: %s on %s: stopped at the %d s limit" % (n, tip[:9], LIMIT_S), file=sys.stderr)
                    refused.append("PREPUSH_CHECKS: FAIL, the push is refused: %s did not finish in %d s on %s; this machine is too busy "
                                   "to check it now: push again when it is quiet, or from another machine (run python3 %s)" % (n, LIMIT_S, tip[:9], GUARDS[n][0]))
                    continue
                ok = code == 0 and ("%s: PASS" % GUARDS[n][1]) in out
                print("PREPUSH_CHECKS: %s on %s: %s in %.1f s" % (n, tip[:9], "PASS" if ok else "FAIL", secs), file=sys.stderr)
                if not ok:
                    refused.append("PREPUSH_CHECKS: FAIL, the push is refused: %s (%s, on %s; run python3 %s)"
                                   % (first_fault(n, out), n, tip[:9], GUARDS[n][0]))
        finally:
            shutil.rmtree(d, ignore_errors=True)
    return refused


def selftest():
    """Each name asked as the hook asks it, main with the wall that guards it. Returns the names answered wrongly."""
    bad = []
    had = os.environ.pop("OC_WALABY_GATE", None)
    try:
        with tempfile.TemporaryDirectory(prefix="names_", dir=scratch()[0]) as d:
            subprocess.run(["git", "init", "-q", d], check=True)

            def want(name, refused, new=True, post="uhura", key=False, word="refused"):
                subprocess.run(["git", "-C", d, "config", "opencity.post", post], check=True)
                if key:
                    os.environ["OC_WALABY_GATE"] = "1"
                ref = "refs/heads/" + name
                got = wall_guard.main_push([ref], d) + name_violations([("0" * 40, [], new, ref)])
                os.environ.pop("OC_WALABY_GATE", None)
                ok = bool(got) == refused and (not refused or word in got[0])
                print("  %s %s, %s, from %s%s: %s" % ("ok " if ok else "BAD", name, "new" if new else "already on GitHub", post,
                                                     " with walaby's key" if key else "", "refused" if got else "passes"))
                if not ok:
                    bad.append(name)
            form = "nam-<id>/<slug>"
            for n in ("fix/untracked-idea", "guest-meal", "NAM-30/guest-meal", "nam-/x", "nam-30", "nam-30/", "nam-30/Guest", "nam-30/-x", "nam-30/a/b",
                      "codex/car-pickup-1", "x/nam-30/guest-meal", "save", "saved/x"):
                want(n, True, word=form)
            for n in ("nam-30/guest-meal", "nam-7/2.0_water-b", "save/1228/test"):
                want(n, False)
            want("main", True, new=False, word="only Mr. Scott's folder pushes main")
            want("main", False, new=False, post="scott")
            want("main", False, new=False, key=True)
            want("fix/guest-meal", False, new=False)
            want("walls/two", True, post="scott", word="only walaby")
            want("walls/two", False, post="scott", key=True)
            want("walls/one-slot", False, new=False, post="scott")
            for new in (True, False):
                want("approved", True, new=new, post="scott", word="only walaby")
            want("approved", False, new=False, key=True)
    finally:
        if had is not None:
            os.environ["OC_WALABY_GATE"] = had
    return bad


def main(argv):
    refused = []
    if argv[:1] == ["--selftest"]:
        wrong = selftest()
        print("BRANCH_NAMES: " + ("FAIL (%s)" % ", ".join(wrong) if wrong else "PASS"))
        return 1 if wrong else 0
    if argv[:1] == ["hook"]:
        try:
            pushes = pushes_of(sys.stdin.read())
        except Unfetched as e:           # nothing can be compared, so nothing is pushed
            print("PREPUSH_CHECKS: FAIL, the push is refused: %s. Run git fetch, rebase your work on it and push again." % e, file=sys.stderr)
            return 1
        commits = list(dict.fromkeys(c for _, cs, _, _ in pushes for c in cs))
    else:
        commits = [git("rev-parse", a).strip() for a in (argv or ["HEAD"])]
    bad = check(commits)
    for short, what in bad:
        print("PREPUSH_CHECKS: commit %s: %s" % (short, what), file=sys.stderr)
    if argv[:1] == ["hook"]:
        refused = wall_guard.main_push([ref for _, _, _, ref in pushes]) + name_violations(pushes) + gate_violations(pushes) + run_guards(pushes)
        for ln in refused:
            print(ln, file=sys.stderr)
    if bad or refused:
        print("PREPUSH_CHECKS: FAIL, the push is refused. Mend it in an unpushed commit (or a rebase of your own unpushed "
              "work) and push again; never --no-verify.", file=sys.stderr)
        return 1
    print("PREPUSH_CHECKS: PASS (%d commit(s))" % len(commits), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
