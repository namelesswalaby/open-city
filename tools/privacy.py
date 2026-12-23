#!/usr/bin/env python3
"""walaby's privacy guard: nothing private reaches the public repository (walaby, 2026-12-06: "lets create
some rules going forward to protect me please").

  privacy.py check <rev-range>   scan the commits in the range: their author and committer mail, their
                                 messages and the lines they add. Prints one PRIVACY line a finding (what
                                 kind, the commit, the file; never the text found) and exits 1 if any.
  privacy.py hook                what tools/hooks/pre-push runs: reads git's pre-push lines on stdin. What git
                                 cannot read is refused, never passed
  privacy.py selftest            ends PRIVACY: PASS or FAIL

What is private: walaby's name, mail address, user names and machine names (the words, kept out of the
repository in <git dir>/info/private_words, one a line, and in .test/private_words.txt), any mail address
but GitHub's no-reply and a few public ones, a home folder (/Users/x, C:\\Users\\x, /home/x), a drive's
folder (/Volumes/x), and a commit whose author or committer mail is not GitHub's no-reply address.
"""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
NOREPLY = "users.noreply.github.com"

PRIVATE = [
    (re.compile(r"[A-Za-z0-9._%+-]+@(?!users\.noreply\.github\.com|anthropic\.com|example\.)[A-Za-z0-9-]+\.(com|net|org|io|me)\b"), "a mail address"),
    (re.compile(r"/Users/[a-z][a-z0-9_-]+|[A-Za-z]:[\\/]Users[\\/][A-Za-z]|/home/[a-z][a-z0-9_-]+"), "a home folder"),
    (re.compile(r"/Volumes/[A-Za-z]"), "a drive's folder"),
]
# These files hold the patterns themselves and their tests: the folder rules do not apply to them,
# the private words and mail addresses still do.
PATTERN_FILES = {"tools/privacy.py", "tools/manage.py", "tools/watch_role.py"}


def git(*args, inp=None):
    r = subprocess.run(["git"] + list(args), capture_output=True, input=inp, text=True, encoding="utf-8", errors="replace")
    return r.stdout


class Unread(Exception):
    """git could not read what a push adds, so it was not checked: the push is refused, never passed."""


def read(*args):
    """git's answer about the commits being checked. Any error is Unread: an empty answer would read as "nothing to find"."""
    try:
        r = subprocess.run(["git"] + list(args), capture_output=True, text=True, encoding="utf-8", errors="replace")
    except OSError:
        raise Unread("git would not start")
    if r.returncode:
        raise Unread("git %s ended with %d" % (args[0], r.returncode))      # (git's own words are left out: they can hold a folder)
    return r.stdout


def word_files():
    common = git("rev-parse", "--git-common-dir").strip() or ".git"
    top = git("rev-parse", "--show-toplevel").strip() or "."
    main = os.path.dirname(os.path.abspath(common)) if os.path.basename(common) == ".git" else top
    return [os.path.join(common, "info", "private_words"), os.path.join(main, ".test", "private_words.txt"),
            os.path.join(top, ".test", "private_words.txt")]


def private_words(files=None):
    out = []
    for p in files or word_files():
        try:
            out += [w.strip() for w in open(p, encoding="utf-8") if w.strip() and not w.startswith("#")]
        except OSError:
            pass
    return sorted(set(out), key=str.lower)


def findings_in_text(text, f, words, folders=True):
    """[(file, what)] for one piece of text (a line added, a message)."""
    out = []
    for pat, what in PRIVATE:
        if (folders or what == "a mail address") and pat.search(text):
            out.append((f, what))
    for w in words:
        if re.search(r"(?<![A-Za-z0-9])" + re.escape(w) + r"(?![A-Za-z0-9])", text, re.I):
            out.append((f, "a private word (<git dir>/info/private_words)"))
    return out


def scan_diff(diff, words):
    out, f = [], "?"
    for line in diff.splitlines():
        if line.startswith("+++ "):
            f = line[6:] if line.startswith("+++ b/") else line[4:]
            out += findings_in_text(f, f, words)   # a file's own name
        elif line.startswith("+") and not line.startswith("+++"):
            out += findings_in_text(line, f, words, folders=f not in PATTERN_FILES)
    return out


def check(rng, words=None):
    try:
        words = private_words() if words is None else words
    except OSError:                      # (the word list's place is git's to say)
        raise Unread("git would not start")
    found = []
    for h in read("rev-list", *rng.split()).split():
        meta = read("show", "-s", "--format=%ae%n%ce%n%an%n%cn", h).splitlines()
        for mail, who in zip(meta[:2], ("author", "committer")):
            if not mail.endswith(NOREPLY):
                found.append((h[:7], "(commit)", "the %s's mail is not GitHub's no-reply address" % who))
        for name in meta[2:4]:
            found += [(h[:7], "(commit)", w + " in the author's name") for _, w in findings_in_text(name, "", words, folders=False)]
        found += [(h[:7], "(message)", w) for _, w in findings_in_text(read("show", "-s", "--format=%B", h), "", words)]
        found += [(h[:7], f, w) for f, w in scan_diff(read("show", "--format=", "-U0", "--no-color", "--no-ext-diff", h), words)]
    return sorted(set(found))


def hook(stdin):
    found, unread = [], []
    for line in stdin.splitlines():
        parts = line.split()
        if not parts:
            continue
        if len(parts) != 4:
            unread.append("a line of git's was not understood")
            continue
        if set(parts[1]) == {"0"}:
            continue   # a deletion pushes no content
        local, remote = parts[1], parts[3]
        rng = (local + " --not --remotes=origin") if set(remote) == {"0"} else (remote + ".." + local)
        try:
            found += check(rng)
        except Unread as e:
            unread.append(str(e))
    for why in unread:
        print("PRIVACY: refused: git could not read the commits this push adds (%s), so they were not checked. Run git fetch, then push again. "
              "Never --no-verify." % why, file=sys.stderr)
    for h, f, what in found:
        print("PRIVACY: refused: commit %s, %s: %s" % (h, f, what), file=sys.stderr)
    if found:
        print("PRIVACY: the push is refused (tools/privacy.py). Take the private thing out of the unpushed commit "
              "(edit, then git commit --amend, or a new commit and a rebase of your own unpushed work) and push again. "
              "Never --no-verify: only walaby may override this, by hand.", file=sys.stderr)
    return 1 if found or unread else 0


def selftest():
    import tempfile
    bad = []
    def ok(name, cond):
        if not cond:
            bad.append(name)
    w = ["Zebedee", "zeb-laptop"]
    fake = "zz" + "@" + "mailhost.com"   # made at run time, so this file holds no address for the guard to find
    ok("a private word in a line", scan_diff("+++ b/a.md\n+hello zebedee there\n", w) == [("a.md", "a private word (<git dir>/info/private_words)")])
    ok("a word inside another word is not one", scan_diff("+++ b/a.md\n+zebedeesque\n", w) == [])
    ok("a machine name with a dash", scan_diff("+++ b/a.md\n+ran on zeb-laptop.\n", w) != [])
    ok("a Windows home folder", ("n.md", "a home folder") in scan_diff("+++ b/n.md\n+logs in C:\\Users\\zz\\AppData\n", w))
    ok("a Mac home folder", ("n.md", "a home folder") in scan_diff("+++ b/n.md\n+at /Users/zz/x\n", w))
    ok("a drive's folder", ("n.md", "a drive's folder") in scan_diff("+++ b/n.md\n+at /Volumes/Disk/x\n", w))
    ok("a mail address", ("n.md", "a mail address") in scan_diff("+++ b/n.md\n+write to " + fake + "\n", w))
    ok("the no-reply address is fine", scan_diff("+++ b/n.md\n+1+x@users.noreply.github.com\n", w) == [])
    ok("the pattern files may hold folders", scan_diff("+++ b/tools/privacy.py\n+r'/Users/zz'\n", w) == [])
    ok("but not a private word", scan_diff("+++ b/tools/privacy.py\n+Zebedee\n", w) != [])
    ok("a removed line is not a finding", scan_diff("+++ b/n.md\n-at /Users/zz/x\n", w) == [])
    ok("a file's name counts", scan_diff("+++ b/art/zebedee.png\n", w) != [])
    d = tempfile.mkdtemp()
    old = os.getcwd()
    try:
        os.chdir(d)
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_COMMITTER_NAME="t", GIT_AUTHOR_EMAIL="t@" + NOREPLY, GIT_COMMITTER_EMAIL="t@" + NOREPLY)
        run = lambda *a, **k: subprocess.run(["git"] + list(a), env=k.get("env", env), capture_output=True, text=True)
        run("init", "-q", "-b", "main")
        open("a.md", "w").write("fine\n"); run("add", "a.md"); run("commit", "-q", "-m", "one")
        base = git("rev-parse", "HEAD").strip()
        open("a.md", "a").write("still fine\n"); run("add", "a.md"); run("commit", "-q", "-m", "two")
        ok("a clean commit passes", check(base + "..HEAD", w) == [])
        open("a.md", "a").write("more\n"); run("add", "a.md")
        run("commit", "-q", "-m", "three", env=dict(env, GIT_AUTHOR_EMAIL=fake))
        got = check(base + "..HEAD", w)
        ok("a commit with a real mail as author is refused", any("author's mail" in x[2] for x in got))
        ok("so is that address in no file", not any(x[1] == "a.md" for x in got))
        open("a.md", "a").write("the log is in /Volumes/Disk/oc\n"); run("add", "a.md"); run("commit", "-q", "-m", "four, by Zebedee")
        got = check(base + "..HEAD", w)
        ok("a drive's folder in a commit is refused", ("a.md", "a drive's folder") in [x[1:] for x in got])
        ok("a private word in a message is refused", any(x[1] == "(message)" for x in got))
        os.makedirs(os.path.join(".git", "info"), exist_ok=True)
        open(os.path.join(".git", "info", "private_words"), "w").write("# words\nZebedee\n")
        ok("the words file is read", private_words() == ["Zebedee"])
        z = "0" * 40
        head = git("rev-parse", "HEAD").strip()
        ok("the hook refuses the push", hook("refs/heads/main %s refs/heads/main %s\n" % (head, base)) == 1)
        ok("the hook passes a clean push", hook("refs/heads/main %s refs/heads/main %s\n" % (base, z)) == 0)
        # What git cannot read is refused, never passed (2026-12-23). Real pushes to a bare copy beside this repository,
        # forced, because git turns a push onto an unfetched commit back by itself and only a forced one is left to the guard.
        bare = os.path.join(d, "bare.git")
        run("clone", "-q", "--bare", ".", bare)
        run("--git-dir", bare, "update-ref", "refs/heads/main", base)
        far = run("--git-dir", bare, "commit-tree", base + "^{tree}", "-p", base, "-m", "someone else's commit").stdout.strip()
        run("--git-dir", bare, "update-ref", "refs/heads/moved", far)
        os.makedirs(os.path.join(".git", "hooks"), exist_ok=True)
        with open(os.path.join(".git", "hooks", "pre-push"), "w", newline="\n") as f:
            f.write('#!/bin/sh\nexec "%s" "%s" hook\n' % (sys.executable.replace("\\", "/"), os.path.abspath(__file__).replace("\\", "/")))
        os.chmod(os.path.join(".git", "hooks", "pre-push"), 0o755)
        at = lambda ref: run("--git-dir", bare, "rev-parse", "-q", "--verify", "refs/heads/" + ref).stdout.strip()
        r = run("push", "--force", bare, "HEAD:refs/heads/moved")
        ok("a push onto a commit this clone has not fetched is refused", r.returncode != 0 and at("moved") == far)
        ok("in one plain line that says to fetch", len([x for x in r.stderr.splitlines() if x.startswith("PRIVACY: refused: git could not read") and "git fetch" in x]) == 1 and "Traceback" not in r.stderr)
        ok("which names no private word", "zebedee" not in r.stderr.lower())
        r = run("push", bare, "HEAD:refs/heads/new-dirty")
        ok("a new branch with a private word is refused for the word", r.returncode != 0 and at("new-dirty") == "" and "a private word" in r.stderr)
        ok("a clean new branch goes through", run("push", bare, base + ":refs/heads/new-clean").returncode == 0 and at("new-clean") == base)
        ok("a branch's deletion goes through", run("push", bare, ":refs/heads/new-clean").returncode == 0 and at("new-clean") == "")
        two = run("rev-parse", base + "~0", "HEAD~2").stdout.split()[1]
        ok("a clean push onto a known commit goes through", run("push", bare, two + ":refs/heads/main").returncode == 0 and at("main") == two)
        ok("a wrong hash is refused", hook("refs/heads/main %s refs/heads/main %s\n" % ("1" * 40, base)) == 1)
        ok("a line that is not git's is refused", hook("HEAD@{1 day ago} %s refs/heads/main %s\n" % (base, z)) == 1)
        blob = run("rev-parse", two + ":a.md").stdout.strip()
        away = os.path.join(".git", "objects", blob[:2], blob[2:])
        os.rename(away, away + ".gone")
        ok("a clean commit whose lines git cannot show is refused", hook("refs/heads/main %s refs/heads/main %s\n" % (two, base)) == 1)
        os.rename(away + ".gone", away)
        path = os.environ.get("PATH", "")
        try:
            os.environ["PATH"] = d
            try:
                ok("a git that will not start is refused", hook("refs/heads/main %s refs/heads/main %s\n" % (base, z)) == 1)
            except OSError:
                ok("a git that will not start is refused in a plain line", False)
        finally:
            os.environ["PATH"] = path
    finally:
        os.chdir(old)
    if os.environ.get("OC_PRIVACY_BREAK"):
        bad.append("broken on purpose (OC_PRIVACY_BREAK)")
    print("PRIVACY: " + ("PASS" if not bad else "FAIL: " + "; ".join(bad)))
    return 0 if not bad else 1


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "selftest":
        return selftest()
    if cmd == "hook":
        return hook(sys.stdin.read())
    if cmd == "check" and len(argv) > 2:
        try:
            found = check(" ".join(argv[2:]))
        except Unread as e:
            print("PRIVACY: not checked: git could not read the commits asked for (%s)" % e)
            return 1
        for h, f, what in found:
            print("PRIVACY: commit %s, %s: %s" % (h, f, what))
        print("PRIVACY: %s" % ("clean" if not found else "%d findings" % len(found)))
        return 1 if found else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
