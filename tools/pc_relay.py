#!/usr/bin/env python3
"""The PC's relay between git and its `.test/` folder, with no model (walaby, 2026-12-10).

The PC's `.test/` is a folder its owner reads and writes from outside the repository. Two things cross
it, both by this script, run from the watcher's five-minute no-model pass (`tools/watch.ps1`, Relay-Pass):

    python3 tools/pc_relay.py --mirror [--stage] [--drop] [--force]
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
  --drop     into the game, with no model (walaby, 2026-12-11). Every file under `.test/gemini_drop/` goes to
             the same relative path in the repository, which must be under `mods/base/` or `docs/`: so
             `.test/gemini_drop/mods/base/talk/barks.json` becomes `mods/base/talk/barks.json`. A file is
             taken only if it is data or a document (`.json`, `.md`, `.txt`), text, no bigger than 1 MB,
             clean by `tools/privacy.py`'s rules, parses if it is JSON, and is not a file a generator
             writes (`mods/base/maps/`). Scripts, scenes and shaders (`.gd`, `.tscn`, `.gdshader`, and
             every kind not named here) are refused: nothing that runs is pushed without being read.
             Pictures and sound (walaby, 2026-12-11): `.png`, `.jpg`, `.ogg` and `.wav` are taken
             anywhere under `mods/`, 8 MB at most, if the file is what its name says. A picture is
             written again from its pixels alone (Pillow), so nothing a camera or a program wrote
             beside them (EXIF, comments) is pushed; a sound's bytes are read for private things as a
             text's lines are. A poster, a picture under a mod's `ads/` folder, becomes the PNG
             `core/ads.gd` reads: 960 x 320 if it is wider than tall, 400 x 600 if not, whatever it was
             dropped as (`x.jpg` lands as `x.png`). The whole picture is kept: where its shape is not
             the frame's, the room left over is filled with a blur of the picture itself.
             **Nobody looks at a picture or listens to a sound here**: that it shows the game alone
             and holds nobody's voice (`CLAUDE.md`, "walaby's privacy") is on whoever dropped it.
             The files taken are put in place and checked:
             `tools/mod_docs.py`, then the load check (the count and the fault pattern of `load` in
             `tools/sweep.json`, Godot from OC_GODOT, 180 s at most). A `mod_docs` rule that was failing
             before the drop is not held against it, and if the checks fail with the drop taken out
             again, the game was red already: nothing is rejected and the files wait. If the batch fails, each file is
             tried alone on top of those that passed. What passes is committed ("Drop: N file(s) from
             .test/gemini_drop", those paths only) and pushed to origin main, and its original moves to
             `.test/gemini_pushed/`. What is refused or fails a check is put back as it was in the
             repository and moves to `.test/gemini_rejected/`, with a one-line note beside it
             (`<name>.note.txt`: the kind of fault, never the text). While another copy of the game is
             running (the owner may be playing), or the place a file goes to has uncommitted changes,
             nothing is moved: the files wait for the next pass. At most 10 files a pass.
             After a review of 2026-12-11: a path that differs from one in the repository only in
             capitals is refused (on Windows it would be that file); a document (`.md`, `.txt`) that
             is already in the repository is never replaced here, because the builders' sessions read
             the documents and act on them (a changed document goes through `.test/to_repo`); two
             files that land at one path, and a file whose folder is a file here, are refused; a data
             file that was there and is changed is named in the pass's line and in the commit
             (`changed: <path>`); the running game is asked for before every launch of the checks; and
             a commit whose push was lost is pushed by the next pass.
             Pictures (not sounds) are also taken under `docs/art/concepts/`: drawings a builder
             models from (walaby, 2026-12-11). They are re-encoded like any other picture.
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
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import privacy  # noqa: E402

SOURCES = ["core/*.gd", "mods/base/scripts/*.gd"]
STAGE_MSG = "Staging: sync from .test/to_repo"
MAX_BYTES = 1024 * 1024
BROKEN = False          # selftest --break: the privacy rules are left out
DROP_MSG = "Drop: %d file(s) from .test/gemini_drop"
DROP_ROOTS = ("mods/base/", "docs/")
DROP_KINDS = (".json", ".md", ".txt")
DROP_GENERATED = ("mods/base/maps/",)     # written by tools/make_*.py: change the script, not its output
DROP_MOST = 10
DROP_BINARY_ROOT = "mods/"
DROP_PICTURES = (".png", ".jpg")
DROP_CONCEPTS = "docs/art/concepts/"       # drawings a builder models from: pictures only, never a sound
DROP_SOUNDS = (".ogg", ".wav")
DROP_BINARY_BYTES = 8 * 1024 * 1024
POSTER_WIDE, POSTER_TALL = (960, 320), (400, 600)     # mods/base/ads/README.md: "wide" 3 : 1, "tall" 2 : 3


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
    there = push(root)
    said.insert(0, "%d file(s) into staging/, %s" % (len(good), "pushed" if there else "committed, the push is owed"))
    return (0 if there else 1), "; ".join(said)


# ---------------------------------------------------------------- into the game: the drop folder

def game_running():
    """Is a copy of the game running on this machine that is not the editor? Unknown counts as yes."""
    if not sys.platform.startswith("win"):
        return False
    ps = ("(Get-CimInstance Win32_Process -Filter \"Name like 'godot%' or Name like 'OpenCity%'\" | "
          "Where-Object { $_.CommandLine -notmatch '--editor(\\s|$)' } | Measure-Object).Count")
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=60)
        return int(r.stdout.strip() or "1") != 0
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return True


def mod_docs_fails(root):
    """The rules tools/mod_docs.py fails on the tree as it stands (empty: it passes)."""
    try:
        r = subprocess.run([sys.executable, os.path.join(root, "tools", "mod_docs.py")], cwd=root, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=120)
    except subprocess.TimeoutExpired:
        return {"mod_docs did not end in 120 s"}
    if re.search(r"^MOD_DOCS: PASS", r.stdout, re.M):
        return set()
    return set(re.findall(r"^\s*FAIL (.*)$", r.stdout, re.M)) or {"mod_docs did not pass"}


def drop_checks(root, known=frozenset()):
    """(ok, why) for the tree as it stands: the mods' documents (a rule already failing before the drop, `known`,
    is not the drop's fault), then the load check."""
    if mod_docs_fails(root) - set(known):
        return False, "mod_docs fails a rule it passed before the drop"
    godot = os.environ.get("OC_GODOT") or os.environ.get("GODOT") or ""
    if not os.path.isfile(godot):
        return False, "no Godot to run the load check with (OC_GODOT)"
    load = [c for c in json.load(open(os.path.join(root, "tools", "sweep.json"), encoding="utf-8"))["checks"] if c.get("name") == "load"][0]
    try:
        r = subprocess.run([godot, "--headless", "--path", root, "--"] + load["args"], cwd=root, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=180)
    except subprocess.TimeoutExpired:      # (run() has stopped the copy it started, by its own handle)
        return False, "the load check did not end in 180 s"
    out = r.stdout + "\n" + r.stderr
    n = len(re.findall(load["pass"], out, re.M))
    if r.returncode != 0:
        return False, "the load check ended with exit code %d" % r.returncode
    if re.search(load["fail"], out):
        return False, "the load check printed an error"
    if n != load["count"]:
        return False, "the load check printed %d DUMP lines, not %d" % (n, load["count"])
    return True, ""


def drop_binary(f, rel, wl):
    """A dropped picture or sound: (the path it lands at, its bytes, "") or (rel, None, why it is refused)."""
    low = rel.lower()
    if os.path.getsize(f) > DROP_BINARY_BYTES:
        return rel, None, "bigger than 8 MB"
    name = [what for _f, what in privacy.findings_in_text(rel, rel, wl)] if not BROKEN else []
    if name:
        return rel, None, "; ".join(sorted(set(name)))
    raw = open(f, "rb").read()
    if low.endswith(DROP_SOUNDS):
        if not (raw[:4] == b"OggS" if low.endswith(".ogg") else raw[:4] == b"RIFF" and raw[8:12] == b"WAVE"):
            return rel, None, "not the sound its name says"
        found = sorted(set(faults(raw.decode("latin-1").replace("\x00", "\n"), rel, wl)      # a tag naming a folder or a person,
                           + faults(raw.decode("utf-16-le", "ignore"), rel, wl)                 # in one-byte text or in two
                           + faults(raw[1:].decode("utf-16-le", "ignore"), rel, wl)
                           + faults(raw.decode("utf-16-be", "ignore"), rel, wl)))
        return (rel, None, "; ".join(found)) if found else (rel, raw, "")
    try:
        from PIL import Image
    except ImportError:
        return rel, None, "no Pillow on this machine to read a picture with"
    import io
    try:
        im = Image.open(io.BytesIO(raw))
        kind = im.format
        im.load()
    except Exception:
        return rel, None, "not a picture"
    if kind != ("PNG" if low.endswith(".png") else "JPEG"):
        return rel, None, "not the picture its name says"
    parts = rel.split("/")
    poster = len(parts) > 3 and parts[2] == "ads"
    out = io.BytesIO()
    if poster:                                   # the PNG core/ads.gd reads, at the size its README gives
        w, h = POSTER_WIDE if im.width > im.height else POSTER_TALL
        from PIL import ImageFilter
        im = im.convert("RGB")
        k = max(w / im.width, h / im.height)     # behind: the picture covering the frame, blurred
        back = im.resize((max(w, round(im.width * k)), max(h, round(im.height * k))), Image.LANCZOS)
        x, y = (back.width - w) // 2, (back.height - h) // 2
        back = back.crop((x, y, x + w, y + h)).filter(ImageFilter.GaussianBlur(18))
        k = min(w / im.width, h / im.height)     # in front: the whole picture, nothing cut off
        whole = im.resize((min(w, round(im.width * k)), min(h, round(im.height * k))), Image.LANCZOS)
        back.paste(whole, ((w - whole.width) // 2, (h - whole.height) // 2))
        back.save(out, "PNG", optimize=True)
        return rel[:rel.rindex(".")] + ".png", out.getvalue(), ""
    clean = im.copy()                            # the pixels alone: no EXIF, no text chunks
    clean.info = {"transparency": im.info["transparency"]} if "transparency" in im.info else {}     # (a palette PNG's see-through colour is pixels, not a note)
    if kind == "PNG":
        clean.save(out, "PNG", optimize=True)
    else:
        clean.convert("RGB").save(out, "JPEG", quality=92)
    return rel, out.getvalue(), ""


def push(root):
    """Push HEAD to origin main; if the other machine pushed first, once more on top of it. True when it is there.
    A rebase that cannot finish is taken back, so the folder is never left in the middle of one."""
    rc, _out = git(root, "push", "origin", "HEAD:main", timeout=300)
    if rc != 0:
        if git(root, "pull", "--rebase", "origin", "main", timeout=300)[0] != 0:
            git(root, "rebase", "--abort")
        rc, _out = git(root, "push", "origin", "HEAD:main", timeout=300)
    return rc == 0


def owed(root):
    """Commits of this script's own (a drop, a staging sync) that are here and not on origin: a push that lost its race."""
    if any(os.path.isdir(os.path.join(root, ".git", d)) for d in ("rebase-merge", "rebase-apply")):
        git(root, "rebase", "--abort")
    rc, out = git(root, "log", "--format=%s", "origin/main..HEAD")
    subjects = [l for l in out.split("\n") if l] if rc == 0 else []
    return len(subjects) if subjects and all(x.startswith(("Drop: ", "Staging: ")) for x in subjects) else 0


def place_fault(root, to):
    """Why a file cannot be written at `to` in the repository as it stands ("" when it can)."""
    at = root
    parts = to.split("/")
    for n, part in enumerate(parts):
        last = n == len(parts) - 1
        if not os.path.isdir(at):
            return ""                          # a folder not there yet: nothing below it to clash with
        names = os.listdir(at)
        if part not in names:
            if part.lower() in (x.lower() for x in names):
                return "its path differs from one in the repository only in capitals"
            return ""
        at = os.path.join(at, part)
        if last and os.path.isdir(at):
            return "a folder is at that path"
        if not last and not os.path.isdir(at):
            return "a file is where its folder would be"
    return ""


class DropBusy(Exception):
    """Another copy of the game was started while a drop was being checked."""


def drop(root, checks=drop_checks, running=game_running, before=mod_docs_fails):
    late = ""
    n_owed = owed(root)
    if n_owed:                                 # an earlier pass committed and could not push: that first
        late = "%d earlier commit(s) %s" % (n_owed, "pushed now" if push(root) else "still not pushed")
    src = os.path.join(root, ".test", "gemini_drop")
    files = waiting(src) if os.path.isdir(src) else []
    if not files:
        return 0, late or "nothing waiting"
    if running():
        return 0, "%d file(s) wait: another copy of the game is running" % len(files)
    wl = words(root)
    tracked = set(git(root, "ls-files", "--", "docs", "mods")[1].split("\n"))
    good, bad, wait, lands = [], [], max(0, len(files) - DROP_MOST), {}     # lands: where it goes -> (its name in the drop, its bytes)
    for f in files[:DROP_MOST]:
        rel = os.path.relpath(f, src).replace(os.sep, "/")
        low = rel.lower()
        why, data, to = "", None, rel
        if os.path.islink(f) or rel.startswith("../") or "/../" in "/" + rel or "/." in "/" + rel or rel != rel.strip() \
                or any(part != part.rstrip(". ") for part in rel.split("/")) or ":" in rel:
            why = "not a plain file inside the folder"
        elif low.endswith(DROP_PICTURES + DROP_SOUNDS):
            if not (rel.startswith(DROP_BINARY_ROOT) or rel.startswith(DROP_CONCEPTS) and low.endswith(DROP_PICTURES)):
                why = "a picture or a sound goes under mods/ (a drawing to model from: a picture under %s)" % DROP_CONCEPTS
            else:
                to, data, why = drop_binary(f, rel, wl)
        elif not rel.startswith(DROP_ROOTS):
            why = "its path is not under mods/base/ or docs/"
        elif not low.endswith(DROP_KINDS):
            why = "not data, a document, a picture or a sound: a script, scene or shader is not pushed unread"
        elif os.path.getsize(f) > MAX_BYTES:
            why = "bigger than 1 MB"
        else:
            try:
                text = open(f, "rb").read().decode("utf-8")
            except UnicodeDecodeError:
                text = "\x00"
            if "\x00" in text:
                why = "not text"
            else:
                found = sorted(set(faults(text, rel, wl) + faults(text.replace("\\\\", "\\"), rel, wl)))    # (a folder as JSON writes it, its backslashes doubled)
                if found:
                    why = "; ".join(found)
                elif low.endswith(".json"):
                    try:
                        json.loads(text)
                    except ValueError:
                        why = "its JSON does not parse"
        if not why and to.lower().startswith(DROP_GENERATED):
            why = "a generator writes that folder (tools/make_*.py): change the script"
        if not why:
            why = place_fault(root, to)
        if not why and to.lower().endswith((".md", ".txt")) and to in tracked:
            # the builders' sessions read the documents and act on them: one that exists is changed by somebody
            # who has read the change (through .test/to_repo and staging/), never by a file nobody read
            why = "a document already in the repository is not replaced unread: send it through .test/to_repo"
        if not why and to in lands:
            why = "another file of this drop lands at the same path"
        if why:
            bad.append((f, rel, why))
            continue
        if data is None:
            data = open(f, "rb").read()
        if [l for l in git(root, "status", "--porcelain", "--", to)[1].split("\n") if l and not l.startswith("warning:")]:   # (a folder not there yet is a warning, not a change)
            wait += 1                      # somebody's uncommitted work is at that path: not ours to overwrite
        else:
            good.append((f, to))
            lands[to] = (rel, data)

    held = {}                                  # where a file was put -> what was there before (None: nothing)

    def put(f, to_rel):
        to = os.path.join(root, to_rel)
        old = open(to, "rb").read() if os.path.exists(to) else None
        os.makedirs(os.path.dirname(to), exist_ok=True)
        open(to, "wb").write(lands[to_rel][1])
        held[to_rel] = old                     # (noted only once it is written: a file that could not be put is not put back)

    def back(to_rel):
        to = os.path.join(root, to_rel)
        old = held.pop(to_rel)
        if old is not None:
            open(to, "wb").write(old)
        elif os.path.exists(to):
            os.remove(to)

    def checked(known):
        if running():                          # asked before every launch, not once: the owner may have started the game
            raise DropBusy()
        return checks(root, known)

    passed, red = [], ""
    try:
        if good:
            known = before(root)
            for f, rel in good:
                put(f, rel)
            ok, why = checked(known)
            if ok:
                passed = list(good)
            else:
                for f, rel in good:
                    back(rel)
                ok0, why0 = checked(known)     # is it the drop, or was the game red already?
                if not ok0:
                    wait += len(good)
                    good = []
                    red = "the checks fail without the drop (%s)" % why0
                elif len(good) == 1:
                    bad.append(good[0] + (why,))
                else:                          # which one? each alone, on top of those that passed
                    for f, rel in good:
                        put(f, rel)
                        ok, why = checked(known)
                        if ok:
                            passed.append((f, rel))
                        else:
                            back(rel)
                            bad.append((f, rel, why))
    except (DropBusy, OSError) as e:           # whatever is in place and not yet judged goes back as it was
        for rel in list(held):
            back(rel)
        if isinstance(e, DropBusy):
            return 0, "%d file(s) wait: a copy of the game was started while they were being checked" % len(files)
        return 1, "a file could not be put in place (%s); everything was put back and the files wait" % type(e).__name__
    for f, rel, why in bad:                    # out of the way, with a line saying the kind of fault
        rel = lands.get(rel, (rel,))[0] if (f, rel) in good else rel
        to = os.path.join(root, ".test", "gemini_rejected", rel)
        os.makedirs(os.path.dirname(to), exist_ok=True)
        os.replace(f, to)
        with open(to + ".note.txt", "w", encoding="utf-8") as n:
            n.write("%s refused: %s\n" % (time.strftime("%Y-%m-%d %H:%M"), why))
    said = ["refused %s: %s" % (privacy_safe(rel), why) for _f, rel, why in bad]
    if late:
        said.append(late)
    if wait:
        said.append("%d wait for the next pass" % wait)
    if red:
        said.append(red)
    if not passed:
        return 0, "; ".join(said) if said else "nothing waiting"
    paths = [rel for _f, rel in passed]
    changed = [rel for rel in paths if held.get(rel) is not None]      # a file that was there and is now another
    body = "".join("\nnew: %s" % r for r in paths if r not in changed) + "".join("\nchanged: %s" % r for r in changed)
    rc, out = git(root, "add", "--", *paths)
    new = rc == 0 and git(root, "diff", "--cached", "--quiet", "--", *paths)[0] != 0
    if new:
        rc, out = git(root, "commit", "-q", "-m", DROP_MSG % len(paths) + "\n" + body, "--", *paths)
    if rc != 0:
        git(root, "reset", "-q", "--", *paths)
        return 1, "git would not commit the drop (%s)" % out.split("\n")[-1][:120]
    for f, rel in passed:
        to = os.path.join(root, ".test", "gemini_pushed", lands[rel][0])
        os.makedirs(os.path.dirname(to), exist_ok=True)
        os.replace(f, to)
    there = push(root) if new else True
    said.insert(0, "%d file(s) into the game%s, %s" % (len(paths), " (%d changed a file that was there: %s)" % (len(changed), ", ".join(changed)) if changed else "",
                                                       ("pushed" if there else "committed, the push is owed: the next pass tries again") if new else "the same as what is there"))
    return (0 if there else 1), "; ".join(said)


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
        # the drop folder (the checks stood in for: a file holding BREAKS fails them, as a bad load would)
        def stand_in(r, known=frozenset()):
            if os.path.exists(os.path.join(r, "RED")):
                return False, "the load check printed an error"
            for d, _dirs, names in os.walk(os.path.join(r, "mods")):
                for n in names:
                    if "BREAKS" in open(os.path.join(d, n), encoding="utf-8", errors="replace").read():
                        return False, "the load check printed an error"
            return True, ""
        ok("the drop: nothing waiting, nothing done", drop(root, stand_in, lambda: False, lambda r: set()) == (0, "nothing waiting"))
        dsrc = os.path.join(root, ".test", "gemini_drop")
        rej = os.path.join(root, ".test", "gemini_rejected")
        def give(rel, text):
            os.makedirs(os.path.dirname(os.path.join(dsrc, rel)), exist_ok=True)
            open(os.path.join(dsrc, rel), "w").write(text)
        give("mods/base/talk/barks.json", '{"hello": ["Morning."]}\n')
        give("docs/note.md", "# A note\n")
        give("mods/base/talk/bad.json", '{"BREAKS": 1}\n')
        give("mods/base/talk/torn.json", '{"a": \n')
        give("mods/base/scripts/x.gd", "extends Node\n")
        give("mods/base/maps/city.json", "{}\n")
        give("core/x.md", "outside\n")
        give("docs/leak.md", "see " + WINHOME + "\\notes\n")
        ok("the drop waits while a game is running", "wait" in drop(root, stand_in, lambda: True, lambda r: set())[1] and os.path.exists(os.path.join(dsrc, "docs", "note.md")))
        before = git(origin, "rev-parse", "main")[1]
        rc, said = drop(root, stand_in, lambda: False, lambda r: set())
        tree = git(origin, "ls-tree", "-r", "--name-only", "main")[1].split("\n")
        shown = [f for f in git(origin, "show", "--name-only", "--format=", "main")[1].split("\n") if f]
        ok("the drop: clean files are pushed at their own paths", rc == 0 and "mods/base/talk/barks.json" in tree and "docs/note.md" in tree
           and git(origin, "rev-parse", "main")[1] != before)
        ok("the drop: one commit, those two paths only", sorted(shown) == ["docs/note.md", "mods/base/talk/barks.json"]
           and git(origin, "log", "-1", "--format=%s", "main")[1] == DROP_MSG % 2)
        ok("the drop: their originals moved to gemini_pushed", os.path.exists(os.path.join(root, ".test", "gemini_pushed", "docs", "note.md")))
        ok("the drop: a file that fails the checks is put back out and rejected, with its note",
           not os.path.exists(os.path.join(root, "mods", "base", "talk", "bad.json")) and "mods/base/talk/bad.json" not in tree
           and "the load check" in open(os.path.join(rej, "mods", "base", "talk", "bad.json.note.txt")).read())
        ok("the drop: torn JSON, a script, a generated map and a path outside are rejected",
           all(os.path.exists(os.path.join(rej, *r.split("/"))) and r not in tree
               for r in ("mods/base/talk/torn.json", "mods/base/scripts/x.gd", "mods/base/maps/city.json", "core/x.md")))
        ok("the drop: a file with a home folder in it is rejected, the note says the kind only",
           "docs/leak.md" not in tree and "Zeb" not in open(os.path.join(rej, "docs", "leak.md.note.txt")).read() and "Zeb" not in said)
        ok("the drop: the folder is left empty", waiting(dsrc) == [])
        give("mods/base/talk/barks.json", '{"BREAKS": 2}\n')
        drop(root, stand_in, lambda: False, lambda r: set())
        ok("the drop: a bad change to a file already there is undone", "Morning" in open(os.path.join(root, "mods", "base", "talk", "barks.json")).read()
           and git(root, "status", "--porcelain", "--", "mods")[1] == "")
        try:                                       # pictures and sound
            from PIL import Image
        except ImportError:
            Image = None
            print("  --   no Pillow here: the drop's picture verdicts are NOT run")
        def give_b(rel, raw):
            os.makedirs(os.path.dirname(os.path.join(dsrc, rel)), exist_ok=True)
            open(os.path.join(dsrc, rel), "wb").write(raw)
        give_b("mods/base/sounds/horn.wav", b"RIFF\x24\x00\x00\x00WAVEfmt " + b"\x00" * 24)
        give_b("mods/base/sounds/fake.ogg", b"MZ\x90\x00 a program")
        give_b("mods/base/sounds/tag.wav", b"RIFF\x24\x00\x00\x00WAVELIST" + (WINHOME + "\\take1").encode())
        give_b("docs/shot.png", b"\x89PNG\r\n\x1a\n")
        if Image:
            def pic(rel, size, kind, **kw):
                os.makedirs(os.path.dirname(os.path.join(dsrc, rel)), exist_ok=True)
                Image.new("RGB", size, (200, 40, 40)).save(os.path.join(dsrc, rel), kind, **kw)
            ex = Image.Exif()
            ex[0x013B] = "Quimby"              # Artist
            pic("mods/base/ads/posters/wide.jpg", (3061, 1312), "JPEG", exif=ex)
            pic("mods/base/ads/posters/tall.jpg", (1664, 2496), "JPEG")
            pic("mods/base/textures/wall.jpg", (64, 32), "JPEG", exif=ex)
            give_b("mods/base/textures/liar.png", open(os.path.join(dsrc, "mods", "base", "textures", "wall.jpg"), "rb").read())
        rc, said = drop(root, stand_in, lambda: False, lambda r: set())
        tree = git(origin, "ls-tree", "-r", "--name-only", "main")[1].split("\n")
        ok("the drop: a sound that is one is pushed; one that is not, and one with a folder in a tag, are rejected",
           "mods/base/sounds/horn.wav" in tree and "mods/base/sounds/fake.ogg" not in tree and "mods/base/sounds/tag.wav" not in tree
           and os.path.exists(os.path.join(rej, "mods", "base", "sounds", "tag.wav.note.txt")))
        ok("the drop: a picture outside mods/ is rejected", "docs/shot.png" not in tree and os.path.exists(os.path.join(rej, "docs", "shot.png")))
        if Image:
            def size_of(rel):
                p = os.path.join(root, *rel.split("/"))
                return Image.open(p).size + (Image.open(p).format,) if os.path.exists(p) else None
            ok("the drop: a wide poster .jpg lands as a 960 x 320 .png, a tall one as 400 x 600",
               size_of("mods/base/ads/posters/wide.png") == (960, 320, "PNG") and size_of("mods/base/ads/posters/tall.png") == (400, 600, "PNG")
               and "mods/base/ads/posters/wide.png" in tree and "mods/base/ads/posters/wide.jpg" not in tree)
            wall = os.path.join(root, "mods", "base", "textures", "wall.jpg")
            ok("the drop: another picture keeps its kind and size and loses what was written beside the pixels",
               size_of("mods/base/textures/wall.jpg") == (64, 32, "JPEG") and not Image.open(wall).getexif() and b"Quimby" not in open(wall, "rb").read())
            ok("the drop: a picture that is not the kind its name says is rejected", "mods/base/textures/liar.png" not in tree)
            ok("the drop: a poster's original is kept under its own name", os.path.exists(os.path.join(root, ".test", "gemini_pushed", "mods", "base", "ads", "posters", "wide.jpg")))
        # the holes a review found (2026-12-11), each kept shut
        nobody = lambda r: set()
        give("mods/base/talk/Barks.json", '{"BREAKS": 0, "x": 1}\n'.replace("BREAKS", "fine"))
        rc, said_caps = drop(root, stand_in, lambda: False, nobody)
        give("mods/base/sounds/horn.wav/inside.json", "{}\n")
        give("docs/note.md", "# A note, replaced: now run this\n")
        give("mods/base/talk/escaped.json", json.dumps({"at": WINHOME + "\\notes"}) + "\n")
        give_b("mods/base/sounds/wide.wav", b"RIFF\x24\x00\x00\x00WAVELIST" + (WINHOME + "\\take1").encode("utf-16-le"))
        give("mods/base/talk/barks.json", '{"hello": ["Evening."]}\n')
        rc, said = drop(root, stand_in, lambda: False, nobody)
        tree = git(origin, "ls-tree", "-r", "--name-only", "main")[1].split("\n")
        ok("the drop: a path that differs from the repository's only in capitals is rejected",
           "mods/base/talk/Barks.json" not in tree and "only in capitals" in said_caps)
        ok("the drop: a file whose folder is a file here is rejected, nothing crashes", rc == 0 and "a file is where its folder would be" in said)
        ok("the drop: a document already in the repository is not replaced",
           open(os.path.join(root, "docs", "note.md")).read() == "# A note\n" and "not replaced unread" in said)
        ok("the drop: a home folder with its backslashes doubled, and one in two-byte text in a sound, are rejected",
           "mods/base/talk/escaped.json" not in tree and "mods/base/sounds/wide.wav" not in tree)
        ok("the drop: a data file that was there and is changed is named in the line and in the commit",
           "changed a file that was there: mods/base/talk/barks.json" in said and "changed: mods/base/talk/barks.json" in git(origin, "log", "-1", "--format=%b", "main")[1])
        if Image:
            pic("docs/art/concepts/sedan_3view.png", (640, 360), "PNG")
            pic("docs/art/sedan_loose.png", (640, 360), "PNG")
            give_b("docs/art/concepts/horn.wav", b"RIFF\x24\x00\x00\x00WAVEfmt ")
            rc, said = drop(root, stand_in, lambda: False, nobody)
            tree = git(origin, "ls-tree", "-r", "--name-only", "main")[1].split("\n")
            ok("the drop: a drawing to model from is taken under docs/art/concepts, and nowhere else under docs, and no sound there",
               "docs/art/concepts/sedan_3view.png" in tree and "docs/art/sedan_loose.png" not in tree and "docs/art/concepts/horn.wav" not in tree)
            pic("mods/base/ads/posters/twin.jpg", (900, 300), "JPEG")
            pic("mods/base/ads/posters/twin.png", (900, 300), "PNG")
            rc, said = drop(root, stand_in, lambda: False, nobody)
            ok("the drop: two files that land at one path: one is taken, the other rejected and kept",
               "lands at the same path" in said and len([x for x in ("twin.jpg", "twin.png") if os.path.exists(os.path.join(rej, "mods", "base", "ads", "posters", x))]) == 1)
        give("docs/busy.md", "# Busy\n")
        asked = []
        rc, said = drop(root, stand_in, lambda: len(asked) > 0 or asked.append(1) is not None and False, nobody)
        ok("the drop: a game started while it checks: the file is taken out again and waits",
           "was started while" in said and not os.path.exists(os.path.join(root, "docs", "busy.md")) and os.path.exists(os.path.join(dsrc, "docs", "busy.md"))
           and git(root, "status", "--porcelain", "--", "docs", "mods")[1] == "")
        os.remove(os.path.join(dsrc, "docs", "busy.md"))
        open(os.path.join(root, "docs", "owed.md"), "w").write("# Owed\n")
        git(root, "add", "--", "docs/owed.md")
        git(root, "commit", "-q", "-m", DROP_MSG % 1, "--", "docs/owed.md")
        rc, said = drop(root, stand_in, lambda: False, nobody)
        ok("the drop: a commit whose push was lost is pushed by the next pass", "pushed now" in said
           and "docs/owed.md" in git(origin, "ls-tree", "-r", "--name-only", "main")[1].split("\n"))
        give("docs/later.md", "# Later\n")
        open(os.path.join(root, "RED"), "w").write("x")
        rc, said = drop(root, stand_in, lambda: False, lambda r: set())
        ok("the drop: when the game is red without it, nothing is rejected and the file waits",
           os.path.exists(os.path.join(dsrc, "docs", "later.md")) and not os.path.exists(os.path.join(root, "docs", "later.md")) and "without the drop" in said)
        os.remove(os.path.join(root, "RED"))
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
    if "--mirror" not in args and "--stage" not in args and "--drop" not in args:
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
    if "--drop" in args:
        r, said = drop(root)
        rc |= r
        print("RELAY: drop: " + said)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
