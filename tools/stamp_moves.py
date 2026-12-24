#!/usr/bin/env python3
"""How often main has made every kept square of the city out of date (card H03, step 4). It measures; it changes nothing.

    python3 tools/stamp_moves.py [--days 14] [--ref origin/main] [--map region]     the counts
    python3 tools/stamp_moves.py --selftest [--break=bytes] [--godot <program>]     STAMP_MOVES: PASS or FAIL

A kept square is read only while its stamp is what the game works out now. The stamp's world part (core/baked.gd, world_part)
is the same for every square, so a commit that moves it makes the whole kept city out of date at once. This tool works out that part
for each commit on main from the files as they were, by the game's own rules: the shaping scripts' code with comments, blank
lines and line ends left out (code_part), the file's form, the map's settings that are not places, the five data folders of every mod,
and the mods and their versions. SHAPERS, FORM, MAP_PLACES and MAP_UNREAD are read from each commit's own baked.gd.
Left out, being the same for all commits: the engine's version and the command line's switches. All the mods in the repository
are taken to be on.
--selftest: a commit that changes only a comment does not move it, one that changes a character of code does, and so do a number in the data
and a setting of the map; a place on the map does not. With --godot, the game's own code_hash of each script at hand must agree.
--break=bytes compares the scripts' bytes, comments and all, and must FAIL."""
import argparse, collections, datetime, hashlib, json, os, re, struct, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = ["ways", "street", "facades", "shopfronts", "brands"]
BYTES = "--break=bytes" in sys.argv


def git(*args, text=True):
    r = subprocess.run(["git", "-C", ROOT, *args], capture_output=True, check=True)
    return r.stdout.decode("utf-8", "replace") if text else r.stdout


def code_part(text):
    """core/baked.gd, code_part, line for line."""
    out, open_ = [], ""
    for line in text.replace("\r\n", "\n").split("\n"):
        if open_ == "" and "#" not in line and '"' not in line and "'" not in line:
            line = line.rstrip(EDGES)
            if line:
                out.append(line)
            continue
        began_in, s, cut, i = open_ != "", open_, len(line), 0
        while i < len(line):
            c = line[i]
            if s:
                if c == "\\":
                    i += 2
                elif line[i:i + len(s)] == s:
                    i += len(s)
                    s = ""
                else:
                    i += 1
            elif c == "#":
                cut = i
                break
            elif c in "\"'":
                s = c * 3 if line[i:i + 3] == c * 3 else c
                i += len(s)
            else:
                i += 1
        open_ = s if len(s) == 3 else ""
        line = line[:cut]
        if began_in or open_:
            out.append(line)
        else:
            line = line.rstrip(EDGES)
            if line:
                out.append(line)
    return "\n".join(out)


EDGES = "".join(map(chr, range(33)))      # (what Godot's strip_edges takes off)


def code_hash(raw):
    """core/baked.gd, _sha(code_part(text)): the hash of Godot's var_to_bytes of the string."""
    b = raw if BYTES else code_part(raw.decode("utf-8", "replace")).encode()
    return hashlib.sha256(struct.pack("<II", 4, len(b)) + b + b"\0" * (-len(b) % 4)).hexdigest()


class Blobs:
    """Files' contents by their git name, each read once."""
    def __init__(self):
        self.p = subprocess.Popen(["git", "-C", ROOT, "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.made = {}

    def raw(self, sha):
        if sha in self.made:
            return self.made[sha]
        self.p.stdin.write(sha.encode() + b"\n")
        self.p.stdin.flush()
        n = int(self.p.stdout.readline().split()[2])
        b = self.p.stdout.read(n)
        self.p.stdout.read(1)
        return b


def const(text, name):
    m = re.search(r"^const %s := (\[.*?\]|\d+)" % name, text, re.S | re.M)
    if not m:
        return []
    return int(m[1]) if m[1].isdigit() else re.findall(r'"([^"]+)"', m[1])


def wanted(path):
    p = path.split("/")
    return (path.endswith(".gd") and (p[0] == "core" or path.startswith("mods/base/"))) or path.startswith("mods/base/maps/") or \
        (p[0] == "mods" and len(p) == 3 and p[2] == "mod.json") or (p[0] == "mods" and len(p) == 4 and p[2] in KINDS and path.endswith(".json"))


class World:
    """The stamp's world part, piece by piece: name -> hash."""
    def __init__(self, blobs, map_name):
        self.b, self.map, self.memo = blobs, "mods/base/maps/%s.json" % map_name, {}

    def of(self, key, sha, make):
        if (key, sha) not in self.memo:
            self.memo[key, sha] = make(self.b.raw(sha))
        return self.memo[key, sha]

    def parts(self, tree):
        rules = self.of("rules", tree["core/baked.gd"], lambda r: {n: const(r.decode(), n) for n in ["FORM", "SHAPERS", "MAP_PLACES", "MAP_UNREAD"]})
        out = {"the file's form": rules["FORM"]}
        for s in rules["SHAPERS"]:
            p = s.replace("res://", "")
            if p in tree:
                out[p] = self.of("code", tree[p], code_hash)
        skip = tuple(rules["MAP_PLACES"] + rules["MAP_UNREAD"])
        if self.map in tree:
            for k, h in self.of(skip, tree[self.map], lambda r: settings(r, skip)).items():
                out["the map's " + k] = h
        for p, sha in tree.items():
            q = p.split("/")
            if len(q) == 4 and q[2] in KINDS and p.endswith(".json"):
                out["data: %s/%s/%s" % (q[1], q[2], q[3])] = self.of("json", sha, plain)
            elif len(q) == 3 and q[2] == "mod.json":
                out["mod " + q[1]] = self.of("mod", sha, lambda r: plain(json.dumps([json.loads(r).get(k, "") for k in ("id", "version")]).encode()))
        return out


def plain(raw):
    try:
        return hashlib.sha256(json.dumps(json.loads(raw)).encode()).hexdigest()
    except ValueError:
        return hashlib.sha256(raw).hexdigest()


def settings(raw, skip):
    try:
        return {k: hashlib.sha256(json.dumps(v).encode()).hexdigest() for k, v in json.loads(raw).items() if k not in skip}
    except ValueError:
        return {"unreadable text": hashlib.sha256(raw).hexdigest()}


def tree_of(commit):
    out = {}
    for row in git("ls-tree", "-r", "-z", commit, "--", "core", "mods").split("\0"):
        if row:
            meta, p = row.split("\t", 1)
            if wanted(p):
                out[p] = meta.split()[2]
    return out


def count(args):
    since = (datetime.datetime.now() - datetime.timedelta(days=args.days)).strftime("%Y-%m-%d %H:%M")
    commits = git("rev-list", "--first-parent", "--reverse", "--since=" + since, args.ref).split()
    if not commits:
        sys.exit("no commits since " + since)
    log = git("log", "--first-parent", "-m", "--reverse", "--since=" + since, "--raw", "--no-abbrev", "--no-renames", "-z",
              "--format=%x01%H %cd %s", "--date=format-local:%Y-%m-%d %H:%M", args.ref, "--", "core", "mods")
    tree = tree_of(commits[0] + "^")
    world = World(Blobs(), args.map)
    now = world.parts(tree)
    moved, why, days = [], collections.Counter(), collections.Counter()
    only = collections.Counter()
    for entry in log.split("\x01")[1:]:
        f = entry.split("\0")
        head = f[0].strip().split(" ", 3)
        touched = False
        rows = [x.lstrip("\n") for x in f[1:]]
        for i in range(len(rows) - 1):
            if rows[i].startswith(":"):
                sha, kind, p = rows[i].split()[3], rows[i].split()[4], rows[i + 1]
                if wanted(p):
                    touched = True
                    if kind == "D":
                        tree.pop(p, None)
                    else:
                        tree[p] = sha
        if not touched:
            continue
        new = world.parts(tree)
        if new != now:
            what = sorted(k for k in set(new) | set(now) if new.get(k) != now.get(k))
            moved.append((head[1], head[2], head[0][:9], what, head[3] if len(head) > 3 else ""))
            days[head[1]] += 1
            for w in what:
                why[w] += 1
            groups = {"a map setting" if w.startswith("the map's") else "data" if w.startswith(("data", "mod ")) else "code" for w in what}
            only[" and ".join(sorted(groups))] += 1
        now = new
    end = tree_of(args.ref)
    if world.parts(end) != now:
        sys.exit("STAMP_MOVES: the walk through the commits did not end at the tip's own files: do not trust the counts")
    all_days = [(datetime.date.today() - datetime.timedelta(days=i)).isoformat() for i in range(args.days, -1, -1)]
    still = best = 0
    for d in all_days:
        still = 0 if days[d] else still + 1
        best = max(best, still)
    at = [datetime.datetime.strptime(m[0] + " " + m[1], "%Y-%m-%d %H:%M") for m in moved]
    gaps = sorted((b - a for a, b in zip(at, at[1:])), reverse=True)
    if args.list:
        for m in moved:
            print("  %s %s %s %s  [%s]" % (m[0], m[1], m[2], m[4][:70], ", ".join(m[3])[:160]))
    print("STAMP_MOVES: %d commits on %s since %s; %d moved every square's stamp, on %d of %d days" % (len(commits), args.ref, since, len(moved), len(days), len(all_days)))
    print("STAMP_MOVES: the longest run of whole days it stood still: %d; the longest time between two moves: %s; the middle one %s" % (best, gaps[0] if gaps else "-", gaps[len(gaps) // 2] if gaps else "-"))
    print("STAMP_MOVES: a day: " + ", ".join("%s %d" % (d[5:], days[d]) for d in all_days))
    print("STAMP_MOVES: %d of them moved it only by a setting of the map (which every square's stamp holds whole)" % only["a map setting"])
    print("STAMP_MOVES: moved by: " + ", ".join("%s %d" % x for x in only.most_common()))
    print("STAMP_MOVES: what moved it, commits each (one commit may move several): " + ", ".join("%s %d" % x for x in why.most_common(20)))


def selftest(args):
    bad = []
    def say(ok, what):
        print("STAMP_MOVES: %s: %s" % ("ok" if ok else "NOT SO", what))
        if not ok:
            bad.append(what)
    tree = tree_of("HEAD")
    blobs = Blobs()
    world = World(blobs, args.map)
    before = world.parts(tree)
    say(len(before) > 40 and "core/ways.gd" in before, "%d parts read at HEAD" % len(before))
    def with_(path, change, name):
        raw = change(blobs.raw(tree[path]))
        blobs.made[name] = raw
        return world.parts({**tree, path: name}) != before
    say(not with_("core/ways.gd", lambda r: r + b"\n# a comment\n", "c1"), "a comment at a script's end does not move it")
    say(not with_("core/ways.gd", lambda r: r.replace(b"\nfunc ", b"\n\n## a note\nfunc ", 1), "c2"), "a note above a function does not move it")
    say(not with_("core/ways.gd", lambda r: r.replace(b"\n", b"\r\n"), "c3"), "Windows line ends do not move it")
    say(with_("core/ways.gd", lambda r: r.replace(b"\nfunc ", b"\nfunc x", 1), "c4"), "one character of code moves it")
    say(with_("core/ways.gd", lambda r: r + b'\nvar s := "# not a comment"\n', "c5"), "a # inside a string is code")
    look = next(p for p in tree if p.startswith("mods/base/street/"))
    say(with_(look, lambda r: json.dumps({**json.loads(r), "x": 1}).encode(), "d1"), "a number in the street's data moves it")
    def on_map(key):
        def f(r):
            d = json.loads(r)
            d[key] = [d.get(key), 1]
            return json.dumps(d).encode()
        return f
    say(with_(world.map, on_map("tree_stands"), "m1"), "a setting of the map moves it")
    say(not with_(world.map, on_map("cells"), "m2"), "a place on the map does not (each square's own part reads it)")
    if args.godot:
        shapers = [p for p in before if p.endswith(".gd")]
        with tempfile.TemporaryDirectory() as tmp:
            s = os.path.join(tmp, "ask.gd")
            with open(s, "w") as f:
                f.write('extends SceneTree\nfunc _initialize() -> void:\n\tawait process_frame\n\tvar b = load("res://core/baked.gd")\n\tfor p in %s:\n\t\tprint("HASH ", p, " ", b.code_hash("res://" + p))\n\tquit()\n' % json.dumps(shapers))
            r = subprocess.run([args.godot, "--headless", "--path", ROOT, "-s", s], capture_output=True, text=True, timeout=180)
        game = dict(l.split()[1:3] for l in r.stdout.split("\n") if l.startswith("HASH "))
        here = {p: code_hash(open(os.path.join(ROOT, p), "rb").read()) for p in shapers}
        say(game == here, "the game's own code_hash of %d scripts, %d the same" % (len(shapers), sum(game.get(p) == here[p] for p in shapers)))
    print("STAMP_MOVES: " + ("PASS" if not bad else "FAIL (%d)" % len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--ref", default="origin/main")
    ap.add_argument("--map", default="region")
    ap.add_argument("--list", action="store_true", help="every commit that moved it")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--break", dest="brk", default="")
    ap.add_argument("--godot", default="")
    a = ap.parse_args()
    sys.exit(selftest(a) if a.selftest else count(a))
