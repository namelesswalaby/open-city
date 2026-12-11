#!/usr/bin/env python3
"""The PC's relay between git and its `.test/` folder, with no model (walaby, 2026-12-10).

The PC's `.test/` is a folder its owner reads and writes from outside the repository. Two things cross
it, both by this script, run from the watcher's five-minute no-model pass (`tools/watch.ps1`, Relay-Pass):

    python3 tools/pc_relay.py --mirror [--stage] [--force]
    python3 tools/pc_relay.py selftest [--break]

  --mirror   out of git. When HEAD is not the commit named in `.test/gd_mirror.head`, bring
             `.test/gd_mirror/` up to date: one Markdown file a script (`core/x.gd` becomes
             `.test/gd_mirror/core/x.gd.md`; `core/*.gd` and `mods/base/scripts/*.gd`), each line numbered,
             so a reader that indexes Markdown and not GDScript can search the source. Only a file whose
             text changed is written, and the mirror of a deleted script is removed. Anything
             `tools/privacy.py` calls private is replaced by `[private]` on the way.
             Beside the code, in `.test/gd_mirror/_state/`: `NOW.md` and `STATUS.md` whole and the
             DEVLOG's newest ten entries, so a reader knows what is queued, what is red and what just
             changed, and not only the code.
             On Windows it also makes the street reference once: if `.test/research/streets/manifest.json`
             is not there, and `ffmpeg` and `~/Downloads/*.mp4` are, the three newest videos give one
             still every 5 s and 3x4 contact sheets, in `.test/research/streets/`. The videos are read
             where they are and never copied.
  --stage    into git. Every file under `.test/to_repo/` that is text, is no bigger than 1 MB and passes
             `tools/privacy.py`'s rules (its name and every line) is copied to `staging/` at the same
             relative path, committed ("Staging: sync from .test/to_repo", `staging/` only) and pushed to
             origin main; its original moves to `.test/to_repo_pushed/`. A file that fails stays where it
             is and is named with the kind of fault, never the text. `staging/` is not part of the game:
             Godot does not import it (`staging/.gdignore`) and the player's copy leaves it out
             (`launcher.json`). Nothing outside `staging/` is ever written, added or committed here.
  --force    do it on a machine that is not Windows (off Windows the script does nothing and says so).
  selftest   both halves against a made repository with a bare origin, in a temporary folder; ends
             `PC_RELAY: PASS` or `PC_RELAY: FAIL`. `--break` leaves the privacy rules out of both halves
             and must turn it red.

Each run prints one line a half (`RELAY: mirror: ...`, `RELAY: stage: ...`) and exits 0 unless a git
command it needed failed.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import privacy  # noqa: E402

SOURCES = ["core/*.gd", "mods/base/scripts/*.gd"]
STAGE_MSG = "Staging: sync from .test/to_repo"
MAX_BYTES = 1024 * 1024
BROKEN = False          # selftest --break: the privacy rules are left out


def git(root, *args, timeout=120):
    r = subprocess.run(["git"] + list(args), cwd=root, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=timeout)
    return r.returncode, (r.stdout + r.stderr).strip()


def words(root):
    here = os.getcwd()
    os.chdir(root)                      # privacy.py finds the words file from the folder it is run in
    try:
        return privacy.private_words()
    finally:
        os.chdir(here)


def scrub(line, wl):
    """The line with everything private replaced."""
    if BROKEN:
        return line
    for pat, _what in privacy.PRIVATE:
        line = pat.sub("[private]", line)
    for w in wl:
        line = re.sub(r"(?<![A-Za-z0-9])" + re.escape(w) + r"(?![A-Za-z0-9])", "[private]", line, flags=re.I)
    return line


def faults(text, name, wl):
    """The kinds of private thing in a file's name or text ([] when it is clean)."""
    if BROKEN:
        return []
    out = [what for _f, what in privacy.findings_in_text(name, name, wl)]
    for line in text.split("\n"):
        out += [what for _f, what in privacy.findings_in_text(line, name, wl)]
    return sorted(set(out))


# ---------------------------------------------------------------- out of git: the mirror

def mirror(root):
    """One Markdown file a script under .test/gd_mirror/, written only where the text changed."""
    rc, head = git(root, "rev-parse", "HEAD")
    if rc != 0:
        return 1, "no HEAD to read"
    test = os.path.join(root, ".test")
    dest = os.path.join(test, "gd_mirror")
    mark = os.path.join(test, "gd_mirror.head")
    try:
        if open(mark, encoding="utf-8").read().strip() == head and os.path.isdir(dest):
            return 0, "up to date"
    except OSError:
        pass
    wl = words(root)
    files = sorted(f for pat in SOURCES for f in glob.glob(os.path.join(root, pat)))
    want, wrote = set(), 0
    for f in files:
        rel = os.path.relpath(f, root).replace(os.sep, "/")
        with open(f, encoding="utf-8", errors="replace") as fh:
            body = ["%5d  %s" % (n, scrub(line, wl)) for n, line in enumerate(fh.read().split("\n"), 1)]
        text = "# %s\n\nMirrored by `tools/pc_relay.py --mirror`; do not edit.\n\n```gdscript\n%s\n```\n" % (rel, "\n".join(body))
        out = os.path.join(dest, rel + ".md")
        want.add(os.path.normpath(out))
        try:
            if open(out, encoding="utf-8", newline="").read() == text:
                continue                                  # the same: not written, so not sent again
        except OSError:
            pass
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out + ".tmp", "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        os.replace(out + ".tmp", out)
        wrote += 1
    # The project's state beside its code: what is queued and in hand, which checks are red, and what the last
    # builds changed. Without these a reader of the mirror knows the code and not where the work stands.
    for name, text in state_files(root):
        out = os.path.join(dest, "_state", name)
        want.add(os.path.normpath(out))
        text = "\n".join(scrub(line, wl) for line in text.split("\n"))
        try:
            if open(out, encoding="utf-8", newline="").read() == text:
                continue
        except OSError:
            pass
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out + ".tmp", "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        os.replace(out + ".tmp", out)
        wrote += 1
    gone = 0
    for d, _dirs, names in os.walk(dest):                 # a script deleted: its mirror goes too
        for n in names:
            p = os.path.normpath(os.path.join(d, n))
            if p not in want:
                os.remove(p)
                gone += 1
    old = os.path.join(test, "gd_mirror.md")              # the one big file of Iteration 594
    if os.path.exists(old):
        os.remove(old)
    with open(mark, "w", encoding="utf-8") as fh:
        fh.write(head + "\n")
    return 0, "%d files, %d written, %d removed at %s" % (len(files), wrote, gone, head[:8])


STATE = ["NOW.md", "STATUS.md"]
DEVLOG_LAST = 10
DEVLOG_END = "## walaby's direction"


def state_files(root):
    """[(name, text)]: NOW.md and STATUS.md whole, and the DEVLOG's newest entries (it is far too long whole)."""
    out = []
    for name in STATE:
        try:
            out.append((name, open(os.path.join(root, name), encoding="utf-8", errors="replace").read()))
        except OSError:
            pass
    try:
        log = open(os.path.join(root, "DEVLOG.md"), encoding="utf-8", errors="replace").read()
    except OSError:
        return out
    end = log.find("\n" + DEVLOG_END)
    entries = re.split(r"\n(?=## (?:Iteration|Windows) [0-9])", log[:end] if end >= 0 else log)[1:]
    last = entries[-DEVLOG_LAST:]
    if last:
        out.append(("DEVLOG_latest.md", "# The DEVLOG's newest %d entries (the oldest first)\n\n" % len(last) + "\n".join(e.rstrip("\n") + "\n" for e in last)))
    return out


def streets(root, downloads=None):
    """Once: stills and contact sheets of the three newest videos in the downloads folder."""
    dest = os.path.join(root, ".test", "research", "streets")
    if os.path.exists(os.path.join(dest, "manifest.json")):
        return "done before"
    ff = shutil.which("ffmpeg")
    if not ff:
        return "no ffmpeg"
    downloads = downloads or os.path.join(os.path.expanduser("~"), "Downloads")
    vids = sorted(glob.glob(os.path.join(downloads, "*.mp4")), key=os.path.getmtime, reverse=True)[:3]
    if not vids:
        return "no videos"
    made = []
    for i, v in enumerate(vids, 1):
        d = os.path.join(dest, "video_%d" % i)
        os.makedirs(d, exist_ok=True)
        try:
            subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-i", v, "-vf", "fps=1/5,scale=1280:-2",
                            "-q:v", "3", os.path.join(d, "still_%04d.jpg")], capture_output=True, timeout=3600)
            stills = len(glob.glob(os.path.join(d, "still_*.jpg")))
            if stills:
                subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-framerate", "1", "-i",
                                os.path.join(d, "still_%04d.jpg"), "-vf", "scale=480:-2,tile=3x4", "-q:v", "4",
                                os.path.join(d, "sheet_%03d.jpg")], capture_output=True, timeout=1800)
        except subprocess.TimeoutExpired:
            return "ffmpeg ran out of time on video %d; no manifest, so it is tried again" % i
        made.append({"folder": "video_%d" % i, "file": os.path.basename(v),
                     "stills": len(glob.glob(os.path.join(d, "still_*.jpg"))),
                     "sheets": len(glob.glob(os.path.join(d, "sheet_*.jpg"))), "every_s": 5, "sheet": "3x4"})
    if not any(m["stills"] for m in made):
        return "ffmpeg made no stills"
    with open(os.path.join(dest, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump({"videos": made}, fh, indent=1)
    return "%d videos, %d stills, %d sheets" % (len(made), sum(m["stills"] for m in made), sum(m["sheets"] for m in made))


# ---------------------------------------------------------------- into git: the staging folder

def waiting(src):
    out = []
    for d, _dirs, names in os.walk(src):
        for n in sorted(names):
            out.append(os.path.join(d, n))
    return sorted(out)


def stage(root):
    src = os.path.join(root, ".test", "to_repo")
    files = waiting(src) if os.path.isdir(src) else []
    if not files:
        return 0, "nothing waiting"
    wl = words(root)
    good, bad = [], []
    for f in files:
        rel = os.path.relpath(f, src).replace(os.sep, "/")
        if os.path.islink(f) or rel.startswith("../") or "/../" in "/" + rel or rel.startswith(".git"):
            bad.append((rel, "not a plain file inside the folder"))
            continue
        if os.path.getsize(f) > MAX_BYTES:
            bad.append((rel, "bigger than 1 MB"))
            continue
        try:
            text = open(f, "rb").read().decode("utf-8")
        except UnicodeDecodeError:
            bad.append((rel, "not text (a picture or a program cannot be read for private things)"))
            continue
        if "\x00" in text:
            bad.append((rel, "not text (a picture or a program cannot be read for private things)"))
            continue
        found = faults(text, rel, wl)
        if found:
            bad.append((rel, "; ".join(found)))
            continue
        good.append((f, rel))
    said = ["refused %s: %s" % (privacy_safe(rel), why) for rel, why in bad]
    if not good:
        return 0, "; ".join(said) if said else "nothing waiting"
    for f, rel in good:
        to = os.path.join(root, "staging", rel)
        os.makedirs(os.path.dirname(to), exist_ok=True)
        shutil.copyfile(f, to)
    rc, out = git(root, "add", "--", "staging/")
    if rc == 0 and git(root, "diff", "--cached", "--quiet", "--", "staging/")[0] != 0:     # (the same files again: nothing new)
        rc, out = git(root, "commit", "-q", "-m", STAGE_MSG, "--", "staging/")
    if rc != 0:
        return 1, "git would not commit staging/ (%s)" % out.split("\n")[-1][:120]
    for f, rel in good:                                   # committed: the originals are done with
        to = os.path.join(root, ".test", "to_repo_pushed", rel)
        os.makedirs(os.path.dirname(to), exist_ok=True)
        os.replace(f, to)
    rc, out = git(root, "push", "origin", "HEAD:main", timeout=300)
    if rc != 0:                                           # the other machine pushed first: once more on top of it
        git(root, "pull", "--rebase", "origin", "main", timeout=300)
        rc, out = git(root, "push", "origin", "HEAD:main", timeout=300)
    said.insert(0, "%d file(s) into staging/, %s" % (len(good), "pushed" if rc == 0 else "committed, the push is owed"))
    return (0 if rc == 0 else 1), "; ".join(said)


def privacy_safe(rel):
    """A refused file's name is not printed if the name itself is the fault."""
    return rel if not privacy.findings_in_text(rel, rel, []) else "(a file)"


# ---------------------------------------------------------------- the self-test

def selftest(broken):
    global BROKEN
    bad = []

    def ok(name, cond):
        print("  %s %s" % ("ok  " if cond else "FAIL", name))
        if not cond:
            bad.append(name)

    HOME = "/" + "Users" + "/zebedee"             # (put together here, so this file holds no folder itself)
    WINHOME = "C:" + "\\" + "Users" + "\\" + "Zeb"
    tmp = tempfile.mkdtemp(prefix="pc_relay_")
    try:
        origin = os.path.join(tmp, "origin.git")
        root = os.path.join(tmp, "clone")
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", origin], check=True)
        subprocess.run(["git", "init", "-q", "-b", "main", root], check=True)
        for k, v in (("user.name", "namelesswalaby"), ("user.email", "namelesswalaby@users.noreply.github.com"),
                     ("commit.gpgsign", "false"), ("core.hooksPath", os.path.join(tmp, "nohooks"))):
            git(root, "config", "--local", k, v)
        os.makedirs(os.path.join(root, "core"))
        os.makedirs(os.path.join(root, "mods", "base", "scripts"))
        open(os.path.join(root, "core", "a.gd"), "w").write("extends Node\n# written in " + HOME + "/x by quimby\nvar n := 1\n")
        open(os.path.join(root, "mods", "base", "scripts", "b.gd"), "w").write("extends Node\n")
        open(os.path.join(root, "core", "notes.txt"), "w").write("not a script\n")
        open(os.path.join(root, ".gitignore"), "w").write(".test/\n")
        open(os.path.join(root, "NOW.md"), "w").write("## Queue\n7. [bea] a job, asked for by quimby\n")
        open(os.path.join(root, "STATUS.md"), "w").write("# Status\n2 reds\n")
        open(os.path.join(root, "DEVLOG.md"), "w").write("# Log\n" + "".join("\n## Iteration %d (x): t\nbody %d\n" % (n, n) for n in range(1, 13))
                                                         + "\n## walaby's direction (then)\n- a word\n")
        os.makedirs(os.path.join(root, ".git", "info"), exist_ok=True)
        open(os.path.join(root, ".git", "info", "private_words"), "w").write("quimby\n")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "first")
        git(root, "remote", "add", "origin", origin)
        git(root, "push", "-q", "origin", "HEAD:main")
        BROKEN = broken

        # the mirror
        rc, said = mirror(root)
        mdir = os.path.join(root, ".test", "gd_mirror")
        md = os.path.join(mdir, "core", "a.gd.md")
        mb = os.path.join(mdir, "mods", "base", "scripts", "b.gd.md")
        text = open(md, encoding="utf-8").read() if os.path.exists(md) else ""
        ok("a file a script, its path kept, both folders", rc == 0 and text.startswith("# core/a.gd\n") and os.path.exists(mb))
        ok("its lines are numbered", "    3  var n := 1" in text)
        ok("only .gd files are mirrored", not os.path.exists(os.path.join(mdir, "core", "notes.txt.md")))
        ok("a home folder and a private word are scrubbed out of it", "zebedee" not in text and "quimby" not in text and "[private]" in text)
        st = os.path.join(mdir, "_state")
        now = open(os.path.join(st, "NOW.md"), encoding="utf-8").read() if os.path.exists(os.path.join(st, "NOW.md")) else ""
        dl = open(os.path.join(st, "DEVLOG_latest.md"), encoding="utf-8").read() if os.path.exists(os.path.join(st, "DEVLOG_latest.md")) else ""
        ok("the state is beside the code: the list and the status", "7. [bea] a job" in now and os.path.exists(os.path.join(st, "STATUS.md")))
        ok("the DEVLOG's newest ten entries, no older one, none of what follows them",
           "## Iteration 12 " in dl and "## Iteration 3 " in dl and "## Iteration 2 " not in dl and "direction" not in dl)
        ok("the state is scrubbed too", "quimby" not in now and "[private]" in now)
        ok("the same commit is not written twice", mirror(root)[1] == "up to date")
        os.utime(mb, (1000000000, 1000000000))
        open(os.path.join(root, "core", "a.gd"), "a").write("var m := 2\n")
        git(root, "commit", "-q", "-am", "second")
        rc, said = mirror(root)
        ok("a new commit: the changed script is written again", "var m := 2" in open(md, encoding="utf-8").read() and ", 1 written, 0 removed" in said)
        ok("and the unchanged one is left untouched", os.path.getmtime(mb) == 1000000000)
        git(root, "rm", "-q", "mods/base/scripts/b.gd")
        git(root, "commit", "-q", "-m", "third")
        rc, said = mirror(root)
        ok("a deleted script's mirror is removed", not os.path.exists(mb) and os.path.exists(md) and ", 0 written, 1 removed" in said)

        # the staging folder
        ok("nothing waiting, nothing done", stage(root) == (0, "nothing waiting"))
        src = os.path.join(root, ".test", "to_repo")
        os.makedirs(os.path.join(src, "docs"))
        open(os.path.join(src, "docs", "spec.md"), "w").write("# A spec\nThe bar hides after 4 s.\n")
        open(os.path.join(src, "leak.md"), "w").write("see " + WINHOME + "\\notes\n")
        open(os.path.join(src, "word.md"), "w").write("ask Quimby about it\n")
        open(os.path.join(src, "shot.png"), "wb").write(b"\x89PNG\r\n\x1a\n\x00\x00\xff\xfe")
        before = git(origin, "rev-parse", "main")[1]
        rc, said = stage(root)
        tree = git(origin, "ls-tree", "-r", "--name-only", "main")[1].split("\n")
        ok("a clean file is pushed under staging/, its path kept", rc == 0 and "staging/docs/spec.md" in tree and git(origin, "rev-parse", "main")[1] != before)
        ok("the commit is the staging one and holds staging/ only", git(origin, "log", "-1", "--format=%s", "main")[1] == STAGE_MSG
           and all(f.startswith("staging/") for f in git(origin, "show", "--name-only", "--format=", "main")[1].split("\n") if f))
        ok("its original moved to to_repo_pushed", os.path.exists(os.path.join(root, ".test", "to_repo_pushed", "docs", "spec.md"))
           and not os.path.exists(os.path.join(src, "docs", "spec.md")))
        ok("a file with a home folder in it is refused and stays", "staging/leak.md" not in tree and os.path.exists(os.path.join(src, "leak.md")))
        ok("a file with a private word in it is refused and stays", "staging/word.md" not in tree and os.path.exists(os.path.join(src, "word.md")))
        ok("a picture is refused: it cannot be read", "staging/shot.png" not in tree and os.path.exists(os.path.join(src, "shot.png")))
        ok("the refusals say the kind, never the text", "refused leak.md: a home folder" in said and "Zeb" not in said and "Quimby" not in said)
        ok("no video means no street reference", streets(root, os.path.join(tmp, "none")) in ("no videos", "no ffmpeg"))
    finally:
        BROKEN = False
        shutil.rmtree(tmp, ignore_errors=True)
    print("PC_RELAY: PASS" if not bad else "PC_RELAY: FAIL (%d): %s" % (len(bad), "; ".join(bad)))
    return 0 if not bad else 1


def main(argv):
    args = argv[1:]
    if "selftest" in args:
        return selftest("--break" in args)
    if "--mirror" not in args and "--stage" not in args:
        print(__doc__)
        return 2
    windows = sys.platform.startswith("win")
    if not windows and "--force" not in args:
        print("RELAY: not Windows: nothing done (--force to do it here)")
        return 0
    root = os.path.dirname(HERE)
    rc = 0
    if "--mirror" in args:
        r, said = mirror(root)
        rc |= r
        print("RELAY: mirror: " + said)
        if windows:
            print("RELAY: streets: " + streets(root))
    if "--stage" in args:
        r, said = stage(root)
        rc |= r
        print("RELAY: stage: " + said)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
