#!/usr/bin/env python3
"""walaby's privacy guard: nothing private reaches the public repository (walaby, 2026-12-06: "lets create
some rules going forward to protect me please").

  privacy.py check <rev-range>   scan the commits in the range: their author and committer mail, their
                                 messages and the lines they add. Prints one PRIVACY line a finding (what
                                 kind, the commit, the file; never the text found) and exits 1 if any.
  privacy.py hook                what tools/hooks/pre-push runs: reads git's pre-push lines on stdin. What git
                                 cannot read is refused, never passed
  privacy.py text [FILE]         scan a pull request's, comment's or issue's words before they go up (stdin when no file)
  privacy.py gh REAL ARGS...     what the stand-in for `gh` runs (tools/privacy_setup.sh): reads what a command would post
                                 to this repository, refuses it if private, else hands it to the REAL gh
  privacy.py event               GitHub's own check (.github/workflows/privacy.yml): the pull request, comment or issue
                                 in $GITHUB_EVENT_PATH, and a pull request's commits
  privacy.py public [HOURS]      what went public in the last HOURS (26): commits on every branch, and every pull
                                 request, issue, comment and review touched
  privacy.py selftest            ends PRIVACY: PASS or FAIL

What is private: walaby's name, mail address, user names and machine names (the words, kept out of the
repository in <git dir>/info/private_words, one a line, and in .test/private_words.txt), any mail address
but GitHub's no-reply and a few public ones, a home folder (/Users/x, C:\\Users\\x, /home/x), a drive's
folder (/Volumes/x), a phone, card or social security number, a key, a link to a private project thread, a
"Requested by" line, and a commit not made as namelesswalaby with GitHub's no-reply address. Pictures, sounds, models and
zips are read for what is hidden in them (notes, file paths, and the place a picture was taken). What a picture SHOWS
is not read: look at it.

The private words also come from $OC_PRIVATE_WORDS (GitHub's secret) and, in a cloud thread, the project's own files.
"""
import io, json, os, re, struct, subprocess, sys, tempfile, zipfile, zlib
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
NOREPLY = "users.noreply.github.com"
OWNER = "namelesswalaby"
REPO = OWNER + "/open-city"
CLOUD_WORDS = "/mnt/project-files/private/private_words.txt"

PRIVATE = [
    (re.compile(r"[A-Za-z0-9._%+-]+@(?!users\.noreply\.github\.com|anthropic\.com|github\.com:|example\.)[A-Za-z0-9-]+\.(com|net|org|edu|gov|io|me|us|co|dev|app)\b"), "a mail address"),
    (re.compile(r"/Users/[a-z][a-z0-9_-]+|(?:[A-Za-z]:|/[a-z]|/mnt/[a-z])[\\/]{1,2}Users[\\/]{1,2}[A-Za-z]|/home/[a-z][a-z0-9_-]+"), "a home folder"),
    (re.compile(r"/Volumes/[A-Za-z]"), "a drive's folder"),
    (re.compile(r"(?<![\d.\-])(?:\+?1[ .-])?\(?[2-9]\d{2}\)?[ .-](?!555)[2-9]\d{2}[ .-]\d{4}(?![\d.\-])"), "a phone number"),
    (re.compile(r"(?<![\d.\-])(?:\d{4}[ -]){3}\d{4}(?![\d.\-])"), "a card number"),
    (re.compile(r"(?<![\d.\-])\d{3}-\d{2}-\d{4}(?![\d.\-])"), "a social security number"),
    (re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}|sk-[A-Za-z0-9_-]{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|"
                r"discord(?:app)?\.com/api/webhooks/\d+/\w"), "a key"),
    (re.compile(r"claude\.ai/code/project/\w"), "a link to a private project thread"),
    (re.compile(r"Requested by \*\*"), "a \"Requested by\" line"),
]
FOLDERS = ("a home folder", "a drive's folder")
# These files hold the patterns themselves and their tests: the folder rules do not apply to them,
# the private words and mail addresses still do.
PATTERN_FILES = {"tools/privacy.py", "tools/manage.py", "tools/watch_role.py", "tools/bug_report.gd"}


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
    lines = [] if files else os.environ.get("OC_PRIVATE_WORDS", "").splitlines()
    for p in files or word_files() + [CLOUD_WORDS]:
        try:
            lines += open(p, encoding="utf-8").read().splitlines()
        except OSError:
            pass
    out = [w.strip() for w in lines if w.strip() and not w.startswith("#")]
    return sorted(set(out), key=str.lower)


def findings_in_text(text, f, words, folders=True):
    """[(file, what)] for one piece of text (a line added, a message)."""
    out = []
    for pat, what in PRIVATE:
        if (folders or what not in FOLDERS) and pat.search(text):
            out.append((f, what))
    for w in words:
        if re.search(r"(?<![A-Za-z0-9])" + re.escape(w) + r"(?![A-Za-z0-9])", text, re.I):
            out.append((f, "a private word (<git dir>/info/private_words)"))
    return out


def scan_diff(diff, words):
    """The lines a diff adds. Only the head of a file's part names the file: a line that itself begins with "++ " is a line."""
    out, f, head = [], "?", True
    for line in diff.splitlines():
        if line.startswith("diff --"):
            head = True
        elif head and line.startswith("+++ "):
            f, head = (line[6:] if line.startswith("+++ b/") else line[4:]), False
        elif line.startswith("+"):
            out += findings_in_text(line, f, words, folders=f not in PATTERN_FILES)
    return out


def strings(raw):
    """The readable runs in some bytes, plain and in the two-byte letters Windows writes."""
    return "\n".join([m.decode("latin-1") for m in re.findall(rb"[\x20-\x7e]{6,}", raw)]
                     + [m.decode("utf-16-le") for m in re.findall(rb"(?:[\x20-\x7e]\x00){4,}", raw)])


def exif_place(tiff):
    """Does a picture's EXIF say where it was taken? (A latitude in its GPS block.)"""
    try:
        e = {b"II": "<", b"MM": ">"}[tiff[:2]]
        def entries(at):
            n = struct.unpack_from(e + "H", tiff, at)[0]
            return {t: v for t, _, _, v in (struct.unpack_from(e + "HHII", tiff, at + 2 + 12 * i) for i in range(n))}
        gps = entries(struct.unpack_from(e + "I", tiff, 4)[0]).get(0x8825)
        return gps is not None and 2 in entries(gps)
    except (KeyError, struct.error):
        return False


def unzip_limited(raw):
    try:
        return zlib.decompressobj().decompress(raw, 1 << 22)
    except zlib.error:
        return b""


def hidden(data, depth=0):
    """(words, place): the words hidden in a picture, sound, model or zip, and whether it says where it was taken."""
    words, place = [], False
    def inner(d):
        nonlocal place
        w, p = hidden(d, depth + 1)
        words.append(w)
        place = place or p
    def exif(d):
        nonlocal place
        d = d[6:] if d[:6] == b"Exif\0\0" else d
        words.append(strings(d))
        place = place or exif_place(d)
    try:
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            at = 8
            while at + 8 <= len(data):
                n, kind = struct.unpack_from(">I4s", data, at)
                d = data[at + 8:at + 8 + n]
                at += 12 + n
                if kind == b"eXIf":
                    exif(d)
                elif kind in (b"tEXt", b"zTXt", b"iTXt"):
                    key, _, rest = d.partition(b"\0")
                    if kind == b"zTXt":
                        rest = unzip_limited(rest[1:])
                    elif kind == b"iTXt" and rest[:1] == b"\1":
                        rest = unzip_limited(rest[2:].split(b"\0", 2)[-1])
                    words.append((key + b" " + rest).decode("utf-8", "replace"))
                    if b"raw profile" in key.lower():      # (ImageMagick keeps EXIF as hex letters)
                        h = re.sub(rb"\s", b"", rest.strip().partition(b"\n")[2].strip().partition(b"\n")[2])
                        exif(bytes.fromhex(h[:len(h) // 2 * 2].decode("latin-1")))
        elif data[:2] == b"\xff\xd8":
            at = 2
            while at + 4 <= len(data) and data[at] == 0xff and data[at + 1] != 0xda:
                n = struct.unpack_from(">H", data, at + 2)[0]
                d = data[at + 4:at + 2 + n]
                if data[at + 1] == 0xe1 and d[:4] == b"Exif":
                    exif(d)
                elif 0xe1 <= data[at + 1] <= 0xef or data[at + 1] == 0xfe:
                    words.append(strings(d))
                at += 2 + n
        elif data[:4] == b"RIFF":
            at = 12
            while at + 8 <= len(data):
                kind, n = struct.unpack_from("<4sI", data, at)
                d = data[at + 8:at + 8 + n]
                if kind == b"EXIF":
                    exif(d)
                elif kind not in (b"data", b"VP8 ", b"VP8L", b"ALPH", b"ANMF"):
                    words.append(strings(d))
                at += 8 + n + n % 2
        elif data[:4] == b"glTF":
            n = struct.unpack_from("<I", data, 12)[0]
            js = data[20:20 + n]
            words.append(js.decode("utf-8", "replace"))
            doc, body = json.loads(js), data[28 + n:]
            for im in doc.get("images", []):
                if "bufferView" in im:
                    v = doc["bufferViews"][im["bufferView"]]
                    inner(body[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]])
        elif data[:4] == b"PK\3\4" and depth < 3:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                for i in z.infolist():
                    words.append(i.filename)
                    if i.file_size < 1 << 26:
                        inner(z.read(i))
        elif b"\0" not in data[:8000]:
            words.append(data.decode("utf-8", "replace"))
        else:                                # a sound, a film, anything else: its notes sit at one end or the other
            ends = data if len(data) < 1 << 21 else data[:1 << 20] + b"\0" + data[-(1 << 20):]
            words.append(strings(ends))
            place = b"\xa9xyz" in ends or b"location.ISO6709" in ends
    except (struct.error, ValueError, KeyError, IndexError, TypeError, AttributeError, RuntimeError, NotImplementedError, zipfile.BadZipFile, zlib.error):
        words.append(strings(data[:1 << 20]))   # a broken or odd file: read what can be read
    text = "\n".join(words)
    return text, place or "GPSLatitude" in text


def scan_file(data, f, words):
    text, place = hidden(data)
    out = [(f, w + ", hidden in the file") for _, w in findings_in_text(text, f, words)]
    return sorted(set(out + ([(f, "the place a picture was taken, hidden in the file")] if place else [])))


def scan_blobs(rng, words):
    """[(file, what)] for every file that is not plain text among those the range adds (git show prints none of their lines)."""
    todo = [x.split(" ", 1) for x in read("-c", "core.quotePath=false", "rev-list", "--objects", *rng.split()).splitlines() if " " in x]
    out = []
    if not todo:
        return out
    p = subprocess.Popen(["git", "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        for sha, f in todo:
            p.stdin.write(sha.encode() + b"\n")
            p.stdin.flush()
            head = p.stdout.readline().split()
            if len(head) != 3:
                raise Unread("git cat-file could not show a file")
            data = p.stdout.read(int(head[2]))
            p.stdout.read(1)
            if head[1] == b"blob" and b"\0" in data[:8000]:
                out += scan_file(data, f, words)
    except OSError:
        raise Unread("git cat-file stopped")
    finally:
        p.stdin.close()
        p.stdout.close()
        p.wait()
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
            if who == "committer" and mail == "noreply@" + "github.com":
                continue                 # a merge made with GitHub's own button
            if not mail.endswith(NOREPLY):
                found.append((h[:7], "(commit)", "the %s's mail is not GitHub's no-reply address" % who))
        for name, who in zip(meta[2:4], ("author", "committer")):
            if name != OWNER and (who, name) != ("committer", "GitHub"):
                found.append((h[:7], "(commit)", "the %s's name is not %s" % (who, OWNER)))
            found += [(h[:7], "(commit)", w + " in the author's name") for _, w in findings_in_text(name, "", words, folders=False)]
        found += [(h[:7], "(message)", w) for _, w in findings_in_text(read("show", "-s", "--format=%B", h), "", words)]
        found += [(h[:7], f, w) for f, w in scan_diff(read("-c", "core.quotePath=false", "show", "--format=", "-U0", "--no-color", "--no-ext-diff", "--no-renames", h), words)]
        for f in read("show", "--format=", "--name-only", "-z", "--no-renames", "--diff-filter=d", h).split("\0"):
            found += [(h[:7], f.strip("\n"), w + ", in the file's name") for _, w in findings_in_text(f, f, words)]
    found += [("(files)", f, w) for f, w in scan_blobs(rng, words)]
    return sorted(set(found))


def commits(rng):
    return len(read("rev-list", *rng.split()).split())


def refuse_text(text, where, words):
    """Prints what is private in some words that are about to be posted; how many things were found."""
    found = sorted(set(w for _, w in findings_in_text(text, where, words)))
    for w in found:
        tell("%s: %s" % (where, w))
    return len(found)


def tell(what):
    """One finding. On GitHub the log is public, so there only the count is printed: run the same check at home for the rest."""
    if not os.environ.get("GITHUB_ACTIONS"):
        print("PRIVACY: " + what, file=sys.stderr)


def words_for(x, words):
    """The private words are looked for only in what the repository's own people post. In a stranger's post a red mark would
    tell the stranger that a guess was right, so those get the general rules alone."""
    return words if x.get("author_association") in ("OWNER", "MEMBER", "COLLABORATOR") else []


def gh(real, args):
    """Stands in front of gh: what a command would post to this repository is read first."""
    posts, stdin, i = [], None, 0
    def from_file(p):
        nonlocal stdin
        if p == "-":
            stdin = sys.stdin.buffer.read() if stdin is None else stdin
            raw = stdin
        else:
            try:
                raw = open(p, "rb").read()
            except OSError:
                return ""                # gh says so itself
        text = raw.decode("utf-8", "replace")
        try:                             # JSON writes some letters as codes: read it as gh will send it
            return text + "\n" + json.dumps(json.loads(text), ensure_ascii=False).replace("\\n", "\n")
        except ValueError:
            return text
    api = args[:1] == ["api"]
    method, fields = "", False
    while i < len(args):
        a, i = args[i], i + 1
        if a.startswith("--") and "=" in a:
            a, v = a.split("=", 1)
        elif re.match(r"-[fFXbt].", a) and not a.startswith("--"):
            a, v = a[:2], a[2:].lstrip("=")
        elif a in ("-f", "-F", "-X", "-b", "-t", "--field", "--raw-field", "--method", "--input", "--body", "--title", "--body-file", "--notes", "--notes-file"):
            v, i = (args[i] if i < len(args) else ""), i + 1
        else:
            v = None
        if a in ("-X", "--method"):
            method = (v or "").upper()
        elif a == "--input" or a in ("--body-file", "--notes-file") or (a == "-F" and not api):
            fields = True
            posts.append(from_file(v or ""))
        elif api and a in ("-F", "--field") and "=@" in (v or ""):
            fields = True
            posts.append(from_file(v.split("=@", 1)[1]))
        elif v is not None:
            fields = fields or a in ("-f", "-F", "--field", "--raw-field")
            posts.append(v)
    writes = (method not in ("", "GET") or (not method and fields)) if api else \
        args[:1] in (["pr"], ["issue"], ["release"]) and bool(posts)
    here = REPO in " ".join(args) or REPO in git("config", "--get", "remote.origin.url")
    if writes and here and refuse_text("\n".join(posts), "this post to GitHub", private_words()):
        print("PRIVACY: refused, nothing was posted. Take it out and post again. walaby's ask: no \"Requested by\" line and no project "
              "thread link in public text.", file=sys.stderr)
        return 1
    return subprocess.run([real] + args, **({"input": stdin} if stdin is not None else {})).returncode


def event(path, words=None):
    """GitHub's check on one pull request, issue, comment or review."""
    words = private_words() if words is None else words
    with open(path, encoding="utf-8") as fh:
        e = json.load(fh)
    bad = 0
    for kind in ("pull_request", "issue", "comment", "review"):
        x = e.get(kind) or {}
        bad += refuse_text("%s\n%s\n%s" % (x.get("title") or "", x.get("body") or "", (x.get("head") or {}).get("ref") or ""), "the " + kind.replace("_", " ") + "'s words", words_for(x, words))
    pr = e.get("pull_request")
    if pr and "comment" not in e and "review" not in e:
        found = check(pr["base"]["sha"] + ".." + pr["head"]["sha"], words_for(pr, words))
        for h, f, w in found:
            tell("commit %s, %s: %s" % (h, f, w))
        bad += len(found)
    return bad


def public(hours, words=None):
    """What went public lately. Everything is asked for or this raises: a list that could not be read is not a clean one."""
    from datetime import datetime, timedelta, timezone
    words = private_words() if words is None else words
    since = (datetime.now(timezone.utc) - timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
    def ask(what):
        out = []
        for page in range(1, 100):
            r = subprocess.run(["gh", "api", "repos/%s/%s%sper_page=100&page=%d" % (REPO, what, "&" if "?" in what else "?", page)], capture_output=True, text=True, encoding="utf-8")
            if r.returncode:
                raise Unread("GitHub would not show " + what.split("?")[0])
            got = json.loads(r.stdout)
            out += got
            if len(got) < 100:
                break
        return out
    bad = seen = 0
    issues = ask("issues?state=all&since=" + since)
    posts = [("number %d" % x["number"], x) for x in issues]
    posts += [(x["html_url"].split("/")[-1], x) for w in ("issues/comments", "pulls/comments") for x in ask(w + "?since=" + since)]
    for x in issues:
        if "pull_request" in x:
            posts += [(r["html_url"].split("/")[-1], r) for r in ask("pulls/%d/reviews" % x["number"])]
    for where, x in posts:
        seen += 1
        bad += refuse_text("%s\n%s" % (x.get("title") or "", x.get("body") or ""), where, words_for(x, words))
    new = read("rev-list", "--remotes=origin", "--since=" + since).split()
    with ThreadPoolExecutor(4) as pool:      # (git does the work, and on GitHub's machine waits for the files)
        for h, found in zip(new, pool.map(lambda h: check(h + "^!", words), new)):
            for c, f, w in found:
                bad += 1
                tell("commit %s, %s: %s" % (h[:7], f, w))
    return bad, "%d posts and %d commits since %s" % (seen, len(new), since)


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
            found += [("(branch)", "its name", w) for _, w in findings_in_text(parts[2], "", private_words())]
        except Unread as e:
            unread.append(str(e))
    for why in unread:
        print("PRIVACY: refused: git could not read the commits this push adds (%s), so they were not checked. Run git fetch, then push again. "
              "Never --no-verify." % why, file=sys.stderr)
    for h, f, what in sorted(set(found)):
        print("PRIVACY: refused: commit %s, %s: %s" % (h, f, what), file=sys.stderr)
    if found:
        print("PRIVACY: the push is refused (tools/privacy.py). Take the private thing out of the unpushed commit "
              "(edit, then git commit --amend, or a new commit and a rebase of your own unpushed work) and push again. "
              "Never --no-verify: only walaby may override this, by hand.", file=sys.stderr)
    return 1 if found or unread else 0


def selftest():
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
    ok("one written in code, with two strokes", ("n.md", "a home folder") in scan_diff("+++ b/n.md\n+p = 'C:\\\\Users\\\\zz'\n", w))
    ok("and the way Git Bash writes it", ("n.md", "a home folder") in scan_diff("+++ b/n.md\n+cd /c/Users/zz\n", w))
    ok("a drive's folder in a compiled file", scan_file(b"\xa7\r\r\n\0\0\0\0z\x1b/Volumes/Disk/art/lib/kit.py\0", "k.pyc", w) == [("k.pyc", "a drive's folder, hidden in the file")])
    ok("a Mac home folder", ("n.md", "a home folder") in scan_diff("+++ b/n.md\n+at /Users/zz/x\n", w))
    ok("a drive's folder", ("n.md", "a drive's folder") in scan_diff("+++ b/n.md\n+at /Volumes/Disk/x\n", w))
    ok("a mail address", ("n.md", "a mail address") in scan_diff("+++ b/n.md\n+write to " + fake + "\n", w))
    ok("the no-reply address is fine", scan_diff("+++ b/n.md\n+1+x@users.noreply.github.com\n", w) == [])
    ok("so is a repository's own ssh address", scan_diff("+++ b/n.md\n+git@github.com:x/y\n", w) == [])
    ok("the pattern files may hold folders", scan_diff("+++ b/tools/privacy.py\n+r'/Users/zz'\n", w) == [])
    ok("but not a private word", scan_diff("+++ b/tools/privacy.py\n+Zebedee\n", w) != [])
    ok("a removed line is not a finding", scan_diff("+++ b/n.md\n-at /Users/zz/x\n", w) == [])
    got = scan_diff("diff --git a/a.md b/a.md\n+++ b/a.md\n@@ -0,0 +1 @@\n+++ zebedee\n", w)
    ok("a line that looks like a file's name is read as a line, and not repeated", got == [("a.md", "a private word (<git dir>/info/private_words)")])
    # Every example is made up, and put together at run time where the guard would find it in this file.
    def says(text, what):
        return ("x", what) in findings_in_text(text, "x", w)
    ok("a phone number", says("call 212 " + "867 5309", "a phone number") and not says("call 212 555 0123", "a phone number"))
    ok("a card number", says("4111 1111 " + "1111 1111", "a card number"))
    ok("a social security number", says("078-05" + "-1120", "a social security number"))
    ok("a key", says("ghp_" + "a" * 36, "a key"))
    ok("a project link", says("claude.ai/code/" + "project/chan_x", "a link to a private project thread"))
    ok("a Requested by line", says("_Requested by " + "**Zed** x_", 'a "Requested by" line'))
    ok("ordinary words pass", findings_in_text("Fixes the bus stop at 14 Mill Road, 2027-01-01, build 0.1.1118.", "x", w) == [])
    png = lambda *c: b"\x89PNG\r\n\x1a\n" + b"".join(struct.pack(">I4s", len(b), k) + b + b"\0\0\0\0" for k, b in c)
    plain = png((b"IHDR", b"\0" * 13), (b"IDAT", b"Zebedee "), (b"IEND", b""))
    tiff = lambda gps: b"II*\0\x08\0\0\0" + struct.pack("<HHHIII", 1, 0x8825, 4, 1, 26, 0) + struct.pack("<HHHIII", 1, 2 if gps else 0, 5, 3, 0, 0)
    jpg = lambda t: b"\xff\xd8\xff\xe1" + struct.pack(">H", len(t) + 8) + b"Exif\0\0" + t + b"\xff\xda\0\0"
    note = "a private word (<git dir>/info/private_words), hidden in the file"
    spot = "the place a picture was taken, hidden in the file"
    ok("a plain picture passes", scan_file(plain, "p", w) == [])
    ok("a word in a picture's notes", scan_file(png((b"tEXt", b"Author\0Zebedee")), "p", w) == [("p", note)])
    ok("and in its packed notes", scan_file(png((b"zTXt", b"Author\0\0" + zlib.compress(b"by Zebedee"))), "p", w) == [("p", note)])
    ok("a folder in a picture's notes", scan_file(png((b"tEXt", b"File\0/Users/zz/a.blend")), "p", w) == [("p", "a home folder, hidden in the file")])
    ok("where a photo was taken", scan_file(jpg(tiff(True)), "p", w) == [("p", spot)] and scan_file(jpg(tiff(False)), "p", w) == [])
    js = lambda pic: json.dumps({"images": [{"bufferView": 0}], "bufferViews": [{"buffer": 0, "byteLength": len(pic)}]}).encode()
    glb = lambda pic: b"glTF" + b"\0" * 8 + struct.pack("<I4s", len(js(pic)), b"JSON") + js(pic) + b"\0" * 8 + pic
    ok("a picture inside a model", scan_file(glb(jpg(tiff(True))), "m", w) == [("m", spot)] and scan_file(glb(plain), "m", w) == [])
    ok("a sound's notes", scan_file(b"ID3\3\0\0" + "Zebedee".encode("utf-16-le") + b"\0" * 9, "s", w) == [("s", note)])
    z = io.BytesIO()
    with zipfile.ZipFile(z, "w") as zz:
        zz.writestr("in/a.txt", "by Zebedee")
    ok("a file inside a zip", scan_file(z.getvalue(), "z", w) == [("z", note)])
    d = tempfile.mkdtemp()
    old = os.getcwd()
    try:
        os.chdir(d)
        env = dict(os.environ, GIT_AUTHOR_NAME=OWNER, GIT_COMMITTER_NAME=OWNER, GIT_AUTHOR_EMAIL="t@" + NOREPLY, GIT_COMMITTER_EMAIL="t@" + NOREPLY)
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
        open("p.png", "wb").write(png((b"tEXt", b"Author\0Zebedee"))); run("add", "p.png"); run("commit", "-q", "-m", "five")
        ok("a picture's notes in a commit are refused", ("(files)", "p.png", note) in check("HEAD~1..HEAD", w))
        run("commit", "-q", "--allow-empty", "-m", "six", env=dict(env, GIT_AUTHOR_NAME="Some Body", GIT_AUTHOR_EMAIL="body@bodys-laptop.local"))
        got = [x[2] for x in check("HEAD~1..HEAD", w)]
        ok("a computer's own user and name as author are refused", "the author's name is not " + OWNER in got and "the author's mail is not GitHub's no-reply address" in got)
        run("reset", "-q", "--hard", "HEAD~1")
        run("commit", "-q", "--allow-empty", "-m", "seven", env=dict(env, GIT_COMMITTER_NAME="GitHub", GIT_COMMITTER_EMAIL="noreply@" + "github.com"))
        ok("a merge by GitHub's own button passes", check("HEAD~1..HEAD", w) == [])
        run("mv", "a.md", "zebedee.md"); run("commit", "-q", "-m", "eight")
        ok("a file renamed to a private name is refused", any(x[1] == "zebedee.md" and "in the file's name" in x[2] for x in check("HEAD~1..HEAD", w)))
        run("mv", "zebedee.md", "a.md"); run("commit", "-q", "-m", "nine")
        ok("and taking the name away again is not", not any("name" in x[2] for x in check("HEAD~1..HEAD", w)))
        run("reset", "-q", "--hard", "HEAD~2")
        run("reset", "-q", "--hard", "HEAD~2")
        # Posts: the real gh is never started, so nothing leaves this machine
        from unittest import mock
        def guarded(args):
            with mock.patch.dict(os.environ, {"OC_PRIVATE_WORDS": "Zebedee"}), mock.patch.object(subprocess, "run", side_effect=lambda c, **k:
                    sent.append(c) or subprocess.CompletedProcess(c, 0) if c[0] == "realgh" else real_run(c, **k)):
                return gh("realgh", args)
        sent, real_run = [], subprocess.run
        at_repo = "repos/" + REPO + "/pulls"
        open("body.md", "w").write("_Requested by " + "**Zed**_\n")
        ok("a post with a private word is refused", guarded(["api", at_repo, "-f", "title=x", "-f", "body=hi Zebedee"]) == 1 and not sent)
        ok("and one read from a file", guarded(["api", at_repo, "-f", "title=x", "-F", "body=@body.md"]) == 1 and not sent)
        ok("an ordinary post goes through", guarded(["api", at_repo, "-f", "body=Fixes the bus stop"]) == 0 and len(sent) == 1)
        ok("so does a question", guarded(["api", "-X", "GET", "search/code", "-f", "q=Zebedee repo:" + REPO]) == 0 and len(sent) == 2)
        ok("another repository is left alone", guarded(["api", "repos/a/b/issues", "-f", "body=Zebedee"]) == 0 and len(sent) == 3)
        ev = lambda **k: (open("e.json", "w").write(json.dumps(k)), event("e.json", w))[1]
        ok("GitHub's check finds a word in a comment", ev(comment={"body": "by Zebedee", "author_association": "OWNER"}) == 1)
        ok("and passes an ordinary one", ev(comment={"body": "Looks right."}, issue={"title": "Bus stop", "body": None}) == 0)
        mine = {"author_association": "OWNER"}
        ok("a stranger's post is not held to the private words", ev(comment={"body": "is it Zebedee?", "author_association": "NONE"}) == 0
           and ev(comment={"body": "is it Zebedee?"}) == 0)
        ok("but it is to the general rules", ev(comment={"body": "at /Users/" + "zz", "author_association": "NONE"}) == 1)
        import contextlib
        err, out = io.StringIO(), io.StringIO()
        with mock.patch.dict(os.environ, {"GITHUB_ACTIONS": "true", "GITHUB_EVENT_PATH": "e.json", "OC_PRIVATE_WORDS": "Zebedee"}), \
                contextlib.redirect_stderr(err), contextlib.redirect_stdout(out):
            json.dump({"comment": dict(mine, body="by Zebedee")}, open("e.json", "w"))
            code = main(["privacy.py", "event"])
        ok("on GitHub only the count is printed", code == 1 and err.getvalue() == "" and out.getvalue().startswith("PRIVACY: 1 findings (this event;"))
        sides = lambda a, b: {"title": "x", "body": "y", "base": {"sha": a}, "head": {"sha": b, "ref": "nam-1/x"}, **mine}
        ok("it reads a pull request's commits", ev(pull_request=sides(base, "HEAD")) > 0 and ev(pull_request=sides(base, "HEAD~2")) == 0)
        for f in ("body.md", "e.json"):
            os.remove(f)
        os.makedirs(os.path.join(".git", "info"), exist_ok=True)
        open(os.path.join(".git", "info", "private_words"), "w").write("# words\nZebedee\n")
        ok("the words file is read", "Zebedee" in private_words())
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
    if cmd == "gh" and len(argv) > 2:
        return gh(argv[2], argv[3:])
    if cmd == "text":
        text = open(argv[2], encoding="utf-8").read() if len(argv) > 2 else sys.stdin.read()
        n = refuse_text(text, "these words", private_words())
        print("PRIVACY: %s" % ("clean" if not n else "%d findings" % n))
        return 1 if n else 0
    if cmd in ("event", "public"):
        try:
            n, what = (event(os.environ["GITHUB_EVENT_PATH"]), "this event") if cmd == "event" else public(float(argv[2]) if len(argv) > 2 else 26)
        except Unread as e:
            print("PRIVACY: not checked: %s" % e)
            return 1
        except Exception as e:           # its words could hold what was being read
            print("PRIVACY: not checked: it stopped with %s" % type(e).__name__)
            return 1
        print("PRIVACY: %s (%s; %s)" % ("clean" if not n else "%d findings" % n, what, "the private words are known here" if private_words() else "NO private words here, the general rules only"))
        return 1 if n else 0
    if cmd == "check" and len(argv) > 2:
        try:
            found = check(" ".join(argv[2:]))
            n = commits(" ".join(argv[2:]))
        except Unread as e:
            print("PRIVACY: not checked: git could not read the commits asked for (%s)" % e)
            return 1
        for h, f, what in found:
            print("PRIVACY: commit %s, %s: %s" % (h, f, what))
        print("PRIVACY: %s (%d commits)" % ("clean" if not found else "%d findings" % len(found), n))
        return 1 if found else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
