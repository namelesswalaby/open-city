#!/usr/bin/env python3
"""Any square of the map against the settled river and the settled roads: which are wet, which stand too close
to the water, and which cut a road. Run it on a square before it lands.

    python tools/check_squares.py                       every square of this folder's region.json
    python tools/check_squares.py --rev=origin/x ...    ... of a branch's, read from git: nothing is checked out
    python tools/check_squares.py --new                 only the squares the settled map does not have yet
    python tools/check_squares.py --at=-79,83 --at=...  these places, built or not
    python tools/check_squares.py --settled=<rev>       settled means what this commit holds (origin/main if left out)
Ends with "SQUARES: PASS" or "SQUARES: FAIL (n)", exit 0 or 1.

THE SETTLED RIVER is RING, SHORE and SOUTH of tools/plan_oxgate_town.py AS IT IS ON origin/main, and today's main
river (its RIVERS_READ says which). It is read from git, never from the folder being checked, so a branch that
still carries an older plan is measured against the settled one. Only those lines and the plan's own measuring
(smooth, to_line, inside, bank, any_bank) are taken out of the file; if one of them is gone or renamed this
stops with FAIL, it does not guess. THE SETTLED ROADS are the "ways" of region.json on origin/main.

  wet    the square, all 100 m of it, touches the water
  close  its nearest edge is under 20 m from the water (the plan's own rule for places and lots)
  road   a settled road's paving runs through the square inside the 11 m its own streets take, and its block is
         not in "carry_ways" (tools/map_sections.json, of the map being checked); or it is, and a building's
         middle stands on that paving
  moved  the map being checked has a settled road missing, or more than 1 m off its line

"meets_water" in tools/map_sections.json, if it is there, names blocks that belong at the water (a landing, a
river stair, a bridge's foot): wet and close leave them out and count them.
Not looked at: railways, the students' path, the height of the land, and the rivers other than those named above.

    --break=river | close | road | building | moved | plan     a made fault, in memory; each must FAIL
"""
import ast
import json
import math
import os
import re
import struct
import subprocess
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "tools"))
import check_section as S   # noqa: E402  (a road's paved half, the 11 m a street takes, the squares a map lists)

PLAN, MAP, SECTIONS = "tools/plan_oxgate_town.py", "mods/base/maps/region.json", "tools/map_sections.json"
LOOK = "mods/base/ways/ways_look.json"
CLOSE = 20.0
OFF = 1.0                   # a settled road this far off its line has been moved
RIVERS_READ = "the ring river, the open water south of the town and today's main river"
NEED = ["RING", "SHORE", "SOUTH", "MAIN", "MAIN_WIDE", "smooth", "RIVER", "SEA", "to_line", "inside", "SEEN", "bank", "any_bank"]
GIVEN = [a.split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a]
BREAK = next((v for k, v in GIVEN if k == "--break"), "")
SETTLED = next((v for k, v in GIVEN if k == "--settled"), "origin/main")


class Stop(Exception):
    pass


def read(rev, path):
    """A file as a commit holds it, or as this folder does (rev None). None if it is not there."""
    if rev is None:
        f = os.path.join(ROOT, path)
        return open(f, encoding="utf-8").read() if os.path.isfile(f) else None
    r = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (rev, path)], capture_output=True)
    return r.stdout.decode("utf-8") if r.returncode == 0 else None


def must(rev, path):
    text = read(rev, path)
    if text is None:
        raise Stop("%s has no %s (fetch first?)" % (rev or "this folder", path))
    return text


def river(text, m):
    """The settled water: the plan's own lines and measuring, taken from its text and nothing else of it run."""
    class G:
        MAP = m
    box, got = {"math": math, "G": G, "BREAK": ""}, set()
    for node in ast.parse(text).body:
        names = [node.name] if isinstance(node, ast.FunctionDef) else [t.id for t in getattr(node, "targets", []) if isinstance(t, ast.Name)]
        if names and all(n in NEED for n in names):
            try:
                exec(compile(ast.Module([node], []), PLAN, "exec"), box)
                got.update(names)
            except NameError:               # (it leans on a line that is gone: said below)
                pass
    lost = [n for n in NEED if n not in got]
    if lost:
        raise Stop("%s no longer has %s: this check has to be taught where the settled river is now" % (PLAN, ", ".join(lost)))
    return box["any_bank"]


def water(at, bank):
    """Metres from the square's nearest point to the water, 0 or less if any of it is wet; None if it is far off.
    Going a metre changes the distance by a metre at most (the river's changing width allowed for), so a square
    whose middle is far away is not measured round its edge."""
    x, z = at[0] * 100.0, at[1] * 100.0
    if bank((x, z)) > 110.0 + CLOSE:
        return None
    rim = [(x + a, z + b) for k in range(-50, 51, 2) for a, b in ((k, -50), (k, 50), (-50, k), (50, k))]
    return min(bank(p) for p in rim + [(x + a, z + b) for a in range(-40, 41, 10) for b in range(-40, 41, 10)])


def under(m, look, squares):
    """{square: {road: how deep its paving comes inside the 11 m that the square's own streets take}}"""
    out = {}
    for w in m["ways"]:
        h = S.half_width(w, look)
        for x, z in S.samples(w["run"], 2.0):
            i, j = S.sq_of(x, z)
            for s in ((i + a, j + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                if s in squares:
                    r = 50.0 - S.STREET_TAKES
                    d = h - math.hypot(max(abs(x - s[0] * 100.0) - r, 0), max(abs(z - s[1] * 100.0) - r, 0))
                    if d > 0:
                        out.setdefault(s, {})[w["name"]] = max(d, out.get(s, {}).get(w["name"], 0))
    return out


def raw(rev, path):
    if rev is None:
        f = os.path.join(ROOT, path)
        return open(f, "rb").read() if os.path.isfile(f) else b""
    return subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (rev, path)], capture_output=True).stdout


CENTRES = {}


def centre(rev, path):
    """The middle of a model's outline, (x, z) from its own origin: many stand with their origin on the front wall."""
    if (rev, path) not in CENTRES:
        b, box = raw(rev, path), []
        if b[:4] == b"glTF":
            j = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]])
            for n in j.get("nodes", []):
                t = n.get("translation", [0, 0, 0])
                for p in j["meshes"][n["mesh"]]["primitives"] if "mesh" in n else []:
                    a = j["accessors"][p["attributes"]["POSITION"]]
                    box += [(a[k][0] + t[0], a[k][2] + t[2]) for k in ("min", "max")]
        CENTRES[rev, path] = tuple((min(q) + max(q)) / 2 for q in zip(*box)) if box else (0.0, 0.0)
    return CENTRES[rev, path]


def middles(rev, block):
    """[(name, x, z)] of the buildings a block's scene stands, from the square's middle."""
    text = read(rev, "mods/base/blocks/%s.tscn" % block.split(":")[-1]) or ""
    files, out = dict((i, f) for f, i in re.findall(r'path="res://([^"]+\.glb)" id="([^"]+)"', text)), []
    for name, model, t in re.findall(r'\[node name="([^"]+)" parent="Buildings" instance=ExtResource\("([^"]+)"\)\]\ntransform = Transform3D\(([^)]*)\)', text):
        v, (x, z) = [float(q) for q in t.split(",")], centre(rev, files[model]) if model in files else (0.0, 0.0)
        out.append((name, v[9] + v[0] * x + v[2] * z, v[11] + v[6] * x + v[8] * z))
    return out


def turns(m):
    """{square: its quarter turns}, each taking north to east (core/city_shape.gd)"""
    g = m["grid"]
    out = {(g["origin"][0] + i, g["origin"][1] + j): int(ch) for j, row in enumerate(g.get("turns", [])) for i, ch in enumerate(row)}
    out.update({tuple(c["at"]): int(c.get("turn", 0)) for c in m.get("cells", [])})
    return out


def turned(x, z, n):
    for _ in range(n % 4):
        x, z = -z, x
    return x, z


def gap(p, run):
    return min(S.seg_dist(p, a[:2], b[:2]) for a, b in zip(run, run[1:]))


def moved(settled, m):
    """The settled roads a map has lost or moved: [(name, metres off, or None if it is gone, where)]"""
    mine, out = {}, []
    for w in m["ways"]:
        mine.setdefault(w["name"], []).append(w["run"])
    for w in settled["ways"]:
        runs = mine.get(w["name"])
        if not runs:
            out.append((w["name"], None, w["run"][len(w["run"]) // 2][:2]))
        elif w["run"] not in runs:
            far = max((min(gap(p, r) for r in runs), p) for p in S.samples(w["run"], 10.0))
            if far[0] > OFF:
                out.append((w["name"], far[0], far[1]))
    return out


def fault(m, settled, bank, squares, blocks):
    """--break: spoils one thing in memory. Returns the squares to look at."""
    add = {}
    if BREAK == "river":                    # in the ring river, beside Main's bridge
        add = {(-83, 79): "base:made_fault"}
    elif BREAK == "close":                  # the first dry square under 20 m from the water, whichever it is today
        add = {next((i, j) for j in range(60, 100) for i in range(-82, -76) if 0 < (water((i, j), bank) or 0) < CLOSE): "base:made_fault"}
    elif BREAK == "road":                   # on Market Road, where it runs slantwise through a square's middle
        run = next(w for w in settled["ways"] if w["name"] == "farm_town_link")["run"]
        add = {S.sq_of(*max(S.samples(run), key=lambda p: -max(abs(p[0] - round(p[0] / 100) * 100), abs(p[1] - round(p[1] / 100) * 100)))): "base:made_fault"}
    elif BREAK == "building":               # a building on the paving of a road that its square says it carries
        s = next(s for s, b in squares.items() if b == "base:oxgate_main_15n")
        blocks[squares[s]] = [("MadeFault", *next((x - s[0] * 100.0, z - s[1] * 100.0) for x, z in S.samples(next(w for w in settled["ways"] if w["name"] == "farm_town_link")["run"], 1.0)
                                                  if max(abs(x - s[0] * 100.0), abs(z - s[1] * 100.0)) < 20))]
        add = {s: squares[s]}
    elif BREAK == "moved":
        w = next(w for w in m["ways"] if w["name"] == "farm_town_link")
        w["run"] = [[p[0] + 12.0] + list(p[1:]) for p in w["run"]]
    return {**squares, **add} if BREAK != "road" else {**{s: b for s, b in squares.items() if s not in add}, **add}


def check(rev, settled, bank, look, places, only_new):
    m, cfg = json.loads(must(rev, MAP)), json.loads(must(rev, SECTIONS))
    squares, have, blocks = S.listed_squares(m), S.listed_squares(settled), {}
    squares = fault(m, settled, bank, squares, blocks)
    if only_new:
        squares = {s: b for s, b in squares.items() if have.get(s) != b}
    if places:
        squares = {p: squares.get(p, "(nothing built)") for p in places}
    carry, wet_ok = set(cfg.get("carry_ways", [])), set(cfg.get("meets_water", []))
    if BREAK == "road":
        carry.discard("base:made_fault")
    far = {s: water(s, bank) for s in squares}
    near = {s: d for s, d in far.items() if d is not None}
    by_water = [s for s in near if near[s] < CLOSE and squares[s] in wet_ok]
    bad, on, asked, turn = [], under(settled, look, squares), set(), turns(m)
    for s, d in sorted(near.items()):
        if d < CLOSE and s not in by_water:
            bad.append("%s  [%d, %d] %s: %s" % ("wet  " if d <= 0 else "close", *s, squares[s], "%.0f m into the water" % -d if d <= 0 else "%.0f m from the water, %.0f wanted" % (d, CLOSE)))
    for s, roads in sorted(on.items()):
        if squares[s] not in carry:
            bad += ["road   [%d, %d] %s: %s runs through it, %.0f m past its edge strip" % (*s, squares[s], n, d) for n, d in sorted(roads.items())]
            continue
        asked.add(s)
        for name, x, z in blocks.get(squares[s]) or middles(rev, squares[s]):
            x, z = (x, z) if name == "MadeFault" else turned(x, z, turn.get(s, 0))
            for w in settled["ways"]:
                if w["name"] in roads and gap((s[0] * 100.0 + x, s[1] * 100.0 + z), w["run"]) < S.half_width(w, look):
                    bad.append("road   [%d, %d] %s: %s stands on %s" % (*s, squares[s], name, w["name"]))
    if not places:
        bad += ["moved  %s: %s, by (%.0f, %.0f)" % (n, "gone" if d is None else "%.0f m off its settled line" % d, *p[:2]) for n, d, p in moved(settled, m)]
    dry = min(((d, s) for s, d in near.items() if d >= CLOSE), default=None)
    print("  %s: %d squares%s; %d by the water by design, %d carry a road and say so%s" % (
        rev or "this folder", len(squares), " that %s does not have" % SETTLED if only_new else "", len(by_water), len(asked),
        "; the nearest dry one is [%d, %d], %.0f m" % (*dry[1], dry[0]) if dry else ""))
    for b in bad:
        print("    " + b)
    return len(bad)


def main():
    revs = [v for k, v in GIVEN if k == "--rev"] or [None]
    places = [tuple(int(q) for q in v.split(",")) for k, v in GIVEN if k == "--at"]
    try:
        settled = json.loads(must(SETTLED, MAP))
        text = must(SETTLED, PLAN)
        if BREAK == "plan":                 # the settled plan without its shore
            text = text.replace("SHORE = [", "SHORE_WAS = [", 1)
        bank, look = river(text, settled), json.loads(must(SETTLED, LOOK))
        at = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short=9", SETTLED], capture_output=True, text=True).stdout.strip()
        print("  settled: %s at %s; %s" % (SETTLED, at, RIVERS_READ))
        n = sum(check(r, settled, bank, look, places, "--new" in sys.argv) for r in revs)
    except Stop as e:
        print("  " + str(e))
        n = 1
    print("SQUARES: PASS" if not n else "SQUARES: FAIL (%d)" % n)
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
