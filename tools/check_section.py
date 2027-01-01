"""The map checks over one section of the map only (the PC's item 353; walaby, 2026-12-09 07:15: "id rather
you focus more specifically on smaller sections"; CLAUDE.md, the map's lane).

    python tools/check_section.py <section> [--quick] [--pictures] [--port=N] [--break=buildings|stations|ways|junctions|r2]
    python tools/check_section.py list
    python tools/check_section.py --mark <section> <item> <open|in hand|done> [--by=<who>]
    python tools/check_section.py --selftest [--break=loose|order]

The sections are tools/map_sections.json (its "_about" says how a square or a way belongs to one).
Reads mods/base/maps/region.json; changes nothing but map_sections.json, and that only with --mark.
Prints one line a part and ends with "SECTION <name>: PASS" or "SECTION <name>: FAIL (n)", exit 0 or 1.

  R1 roads and junctions: tools/check_ways.py over the whole map, and of its FAIL lines those that
     name a place (metres, or a square or corner) in this section. A line that names no place is
     shown, as "not placed", and judged by hand: it fails no section.
  R2 asphalt within its lanes, and the roundabout rule (item 347), from the same run as R3: no junction's
     ground reaches more than 4 m outside every arm's lanes, and every junction with a corner under 50
     degrees or five arms or more is on a roundabout (a way named "circle" or "roundabout..."). A slip
     road's merge (an arm that is a ramp) is a gore by design and left out. --break=r2 reads every
     junction's reach 10 m more (tools/junction_shape.gd --jshape-break-r2). --quick leaves it out.
  R3 the junctions: the game's record of every junction (tools/junction_shape.gd, headless, on --port):
     its faults (a mouth, an outline that turns back, an arc, a slot) and its N11 pairs (two junctions'
     grounds within 4 m) at a place in this section. --quick leaves it out (no Godot).
  K1 kerbs (core/ways.gd's kerbs on the section's kerbed ways, no kerb across another way's paving):
     OWED, tools/kerbs.gd picks its own stretch; the first map item that needs it adds it here.
  S1 the metro's stations in the section stand off the roads: the station's place is not on the
     paving of any way (its lanes, median and shoulder) nor on a street of the squares.
  S2 each station's entrances are stairs down from a pavement, on both sides of its road, and joined
     to it (item 352): OWED, item 352 adds it here.
  B1 buildings not on roads: no listed square of the section (the grid's letters, the map's cells),
     inside the 11 m its streets and pavements take, comes within a way's paved half of the way's
     middle line. Blocks a way runs through by design are "carry_ways" in map_sections.json.
  D1 doorways clear in the model and the scene: for each home in the section, tools/check_homes.py;
     for the family house (base:house), tools/house_scene.gd (S7: rays through every opening of the
     plan's walls meet no face of the model). Other blocks' doorways: OWED, the sections' items add
     them a block at a time.
  A1 the ads' frames (item 349): OWED, item 349 adds it here.
  P1 pictures from the section's fixed spots ("views"), from the air and at street height, with
     --pictures (a window: tools/shots.gd --views=..., on --port, 24601 by default, never the game's
     24565): written to .test/sections/<name>/; without --pictures this part says "not taken".

An OWED part fails nothing: it is listed in the verdict, so a section is never called done while one
is owed for the item that owns it. --break= spoils one thing in memory to show that a part can fail:
buildings stands a terrace in a square of the section that a way runs over (B1), stations puts a station on one (S1),
ways feeds R1 a FAIL line placed in the section, junctions feeds R3 a fault placed in it.
"""
import json
import math
import os
import re
import subprocess
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SECTIONS = os.path.join(ROOT, "tools", "map_sections.json")
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
LOOK = os.path.join(ROOT, "mods", "base", "ways", "ways_look.json")
CELL = 100.0
LANE = 3.5                  # as tools/check_ways.py LANE
STREET_TAKES = 11.0         # a square's street half (7.0) and kerb and pavement (4.0): city.gd ROAD_HALF, the street look
STREET_HALF = 7.0           # a street of the squares' paved half, on each corner line between listed squares
WAY_NEAR = 30.0             # a placed point this near a way's place belongs to that way (for the road sections)
GAME_PORT = 24565           # Net.PORT in core/net.gd: walaby's game; never hosted on here
OWED = [("K1", "kerbs on the section's kerbed ways", "the first map item that needs it"),
        ("S2", "station entrances: stairs down from both pavements, joined", "item 352"),
        ("D2", "doorways of the section's other blocks", "each section's own item"),
        ("A1", "the ads' frames", "item 349")]


def arg(name, default=None):
    for a in sys.argv[1:]:
        if a.startswith("--%s=" % name):
            return a.split("=", 1)[1]
    return default


def load():
    return (json.load(open(SECTIONS, encoding="utf-8")), json.load(open(MAP, encoding="utf-8")),
            json.load(open(LOOK, encoding="utf-8")))


def sq_of(x, z):
    return (math.floor(x / CELL + 0.5), math.floor(z / CELL + 0.5))


class Sections:
    """Who owns a square, and who owns a way (map_sections.json's "_about")."""

    def __init__(self, cfg, m):
        self.cfg = cfg
        self.list = cfg["sections"]
        self.by = {s["name"]: s for s in self.list}
        self.roads = [s for s in self.list if s.get("ways")]
        self.way_owner = {}
        for w in m["ways"]:
            for s in self.roads:
                if any(self._owns(n, w["name"]) for n in s["ways"]):
                    self.way_owner[w["name"]] = s["name"]
                    break

    @staticmethod
    def _owns(n, name):
        return name == n or name.startswith(n + "_to_") or re.search("_to_" + re.escape(n) + r"_\d+$", name) is not None

    def square_owner(self, sq):
        for s in self.list:
            for i0, j0, i1, j1 in s.get("squares", []):
                if i0 <= sq[0] <= i1 and j0 <= sq[1] <= j1:
                    return s["name"]
        return None

    def point_owner(self, x, z, ways):
        """A point's section: the road section of a way whose place is within WAY_NEAR, else its square's."""
        best = (WAY_NEAR, None)
        for w in ways:
            if w["name"] not in self.way_owner:
                continue
            for p in w["run"]:
                d = math.hypot(p[0] - x, p[1] - z)
                if d < best[0]:
                    best = (d, self.way_owner[w["name"]])
        return best[1] or self.square_owner(sq_of(x, z))


def half_width(w, look):
    return (w.get("lanes", 2) * w.get("lane_width", LANE) + w.get("median", 0.0)) / 2 + w.get("shoulder", look.get(w["kind"], {}).get("shoulder", 0.0))


def listed_squares(m):
    g = m["grid"]
    oi, oj = g["origin"]
    out = {}
    for r, row in enumerate(g["rows"]):
        for c, ch in enumerate(row):
            if ch != ".":
                out[(oi + c, oj + r)] = m["legend"].get(ch, ch)
    for cell in m.get("cells", []):
        out[tuple(cell["at"])] = cell["block"]
    return out


def samples(run, step=4.0):
    for a, b in zip(run, run[1:]):
        n = max(1, int(math.dist(a[:2], b[:2]) / step))
        for k in range(n + 1):
            yield a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n


def section_places(name, secs, m):
    """Places of ways that are in this section (for --break and for the road sections' extent)."""
    out = []
    for w in m["ways"]:
        owner = secs.way_owner.get(w["name"])
        for p in w["run"]:
            if (owner == name) or (owner is None and secs.square_owner(sq_of(p[0], p[1])) == name):
                out.append((w["name"], p[0], p[1]))
    return out


# ---------------------------------------------------------------- the parts

def part_ways(name, secs, m, brk, say):
    """R1: check_ways.py's FAIL lines placed in this section."""
    try:
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "check_ways.py"), MAP], cwd=ROOT,
                           capture_output=True, text=True, timeout=240)
        lines = (r.stdout + r.stderr).splitlines()
    except subprocess.TimeoutExpired:
        say("R1", False, "tools/check_ways.py did not finish in 240 s")
        return
    fails = [l for l in lines if l.startswith("FAIL")]
    if brk == "ways":
        pl = section_places(name, secs, m)
        if pl:
            fails.append("FAIL  (--break=ways) a made-up fault at (%.1f, %.1f)" % (pl[0][1], pl[0][2]))
    mine, unplaced = [], []
    for l in fails:
        where = place_line(l, secs, m)
        if not where:
            unplaced.append(l)
        elif name in where:
            mine.append(l)
    total = sum(1 for l in lines if l.startswith("ok") or l.startswith("FAIL"))
    say("R1", not mine, "tools/check_ways.py: %d lines, %d FAIL map-wide, %d placed here%s" % (
        total, len(fails), len(mine), "".join("\n        " + l[:300] for l in mine)))
    for l in unplaced:
        print("      not placed (judge by hand): %s" % l[:300])


NUM = r"(-?\d+(?:\.\d+)?)"


def place_line(line, secs, m):
    """The sections a FAIL line names a place in: "square [i, j]" or "corner [i, j]" are squares (a corner
    touches the four squares round it); any other pair with a decimal point, or beyond 150, is metres."""
    out = set()
    for kind, a, b in re.findall(r"(square|corner|squares?)\s*\[\s*" + NUM + r"\s*,\s*" + NUM + r"\s*\]", line):
        i, j = int(float(a)), int(float(b))
        if kind == "corner":
            for di in (-1, 0):
                for dj in (-1, 0):
                    out.add(secs.square_owner((i + di, j + dj)))
        else:
            out.add(secs.square_owner((i, j)))
    stripped = re.sub(r"(square|corner|squares?)\s*\[[^\]]*\]", "", line)
    for a, b in re.findall(r"[\[(]\s*" + NUM + r"\s*,\s*" + NUM + r"(?:\s*,\s*-?\d+(?:\.\d+)?)?\s*[\])]", stripped):
        if ("." in a + b or abs(float(a)) > 150 or abs(float(b)) > 150) and max(abs(float(a)), abs(float(b))) < 12000:     # (a junction's key, (77, 1048576), is not a place)
            out.add(secs.point_owner(float(a), float(b), m["ways"]))
    out.discard(None)
    return out


def part_junctions(name, secs, m, brk, say):
    """R3: the game's junction record (tools/junction_shape.gd, headless, on --port): its faults (mouth,
    outline, arc, slot) and its N11 pairs (two junctions' grounds within 4 m) placed in this section."""
    if "--quick" in sys.argv:
        say("R3", True, "junctions' record not read (--quick)")
        say("R2", True, "junctions' asphalt and the roundabout rule not read (--quick)")
        return
    port = int(arg("port", "24601"))
    if port == GAME_PORT:
        say("R3", False, "refused: --port=%d is the game's own port" % port)
        return
    cmd = [godot(), "--headless", "--path", ROOT, "--", "--host", "--jshape", "--jshape-alone", "--map=base:region",
           "--port=%d" % port] + (["--jshape-break-r2"] if brk == "r2" else [])
    try:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=300)
        lines = (r.stdout + r.stderr).splitlines()
    except (subprocess.TimeoutExpired, OSError) as e:
        say("R3", False, "tools/junction_shape.gd did not run: %s" % e.__class__.__name__)
        return
    found = []
    for l in lines:
        if l.startswith("JSHAPE fault"):
            found.append(l)
        elif l.startswith("JSHAPE N11:") and ": " in l[12:]:
            found += ["JSHAPE N11 pair " + p for p in l.split(": ", 2)[-1].split("; ")]
    if brk == "junctions":
        pl = section_places(name, secs, m)
        if pl:
            found.append("JSHAPE fault (outline): (--break=junctions) at (%.1f, %.1f)" % (pl[0][1], pl[0][2]))
    count = next((l for l in lines if "8. on the real map" in l), "")
    mine = [l for l in found if name in place_line(l, secs, m)]
    unplaced = [l for l in found if not place_line(l, secs, m)]
    ok_run = any(l.startswith("JSHAPE:") for l in lines)
    say("R3", ok_run and not mine, "tools/junction_shape.gd: %s; %d of them here%s" % (
        (re.search(r"\d+ junctions of three arms or more.*", count).group(0) if re.search(r"\d+ junctions", count) else "no record read"),
        len(mine), "".join("\n        " + l[:300] for l in mine)))
    for l in unplaced:
        print("      not placed (judge by hand): %s" % l[:300])
    # R2 (item 347): the same run's measure of each junction's asphalt and the roundabout rule
    r2 = [l for l in lines if l.startswith("JSHAPE R2 fault")]
    r2_mine = [l for l in r2 if name in place_line(l, secs, m)]
    r2_sum = next((l for l in lines if l.startswith("JSHAPE R2:")), "")
    say("R2", ok_run and bool(r2_sum) and not r2_mine, "%s; %d of them here%s" % (
        r2_sum[len("JSHAPE R2: "):] if r2_sum else "no R2 line read (tools/junction_shape.gd older than item 347?)",
        len(r2_mine), "".join("\n        " + l[len("JSHAPE R2 fault: "):][:300] for l in r2_mine[:12])
        + ("\n        (and %d more)" % (len(r2_mine) - 12) if len(r2_mine) > 12 else "")))


def terrace_places(name, secs, m, look):
    """For --break=buildings: the section's own squares that a way runs over inside the ground their buildings take
    (or, where there is none, one that a way's paving reaches a metre into).
    (The middle place of a section's ways would not do: a way along a square's edge lies in its street's strip,
    or in a square of another section, and a terrace there is under no way.)"""
    core = CELL / 2 - STREET_TAKES
    out, edge = [], []
    for w in m["ways"]:
        for x, z in samples(w["run"]):
            s = sq_of(x, z)
            if s in out or secs.square_owner(s) != name:
                continue
            dx, dz = abs(x - s[0] * CELL), abs(z - s[1] * CELL)
            if max(dx, dz) <= core:
                out.append(s)
            elif s not in edge and math.hypot(max(dx - core, 0), max(dz - core, 0)) <= half_width(w, look) - 1.0:
                edge.append(s)
    return out or edge


def part_buildings(name, secs, m, look, cfg, brk, say):
    """B1: no building of a listed square of the section within a way's paved half of its middle line."""
    sq = listed_squares(m)
    if brk == "buildings":
        on = terrace_places(name, secs, m, look)
        if on:
            sq[on[len(on) // 2]] = "base:terrace (--break)"
        else:
            print("  NOT PROVED: --break=buildings found no way over the building ground of a square of this section: nothing was spoiled")
    carry = set(cfg.get("carry_ways", []))
    mine = {s: b for s, b in sq.items() if secs.square_owner(s) == name and b not in carry}
    hits = {}
    for w in m["ways"]:
        h = half_width(w, look)
        for x, z in samples(w["run"]):
            i, j = sq_of(x, z)
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    s = (i + di, j + dj)
                    if s not in mine:
                        continue
                    x0, x1 = (s[0] - 0.5) * CELL + STREET_TAKES, (s[0] + 0.5) * CELL - STREET_TAKES
                    z0, z1 = (s[1] - 0.5) * CELL + STREET_TAKES, (s[1] + 0.5) * CELL - STREET_TAKES
                    d = math.hypot(max(x0 - x, 0, x - x1), max(z0 - z, 0, z - z1))
                    if d < h:
                        k = (s, mine[s], w["name"])
                        hits[k] = min(hits.get(k, 99.0), d)
    say("B1", not hits, "%d listed squares here (less %d that carry ways by design), %d under a way%s" % (
        len(mine), sum(1 for s, b in sq.items() if secs.square_owner(s) == name and b in carry), len(hits),
        "".join("\n        square [%d, %d] %s: %s's paving %.1f m into its buildings" % (k[0][0], k[0][1], k[1], k[2], half_width(next(w for w in m["ways"] if w["name"] == k[2]), look) - hits[k])
                for k in sorted(hits)[:12])))


def part_stations(name, secs, m, look, brk, say):
    """S1: the section's stations off the roads."""
    st = []
    for line in m.get("lines", []):
        for s in line.get("stations", []):
            p = line["run"][s["at"]] if isinstance(s["at"], int) else s["at"]
            st.append((line["name"], s["name"], s.get("block", ""), p[0], p[1]))
    if brk == "stations":
        pl = section_places(name, secs, m)
        if pl:
            st.append(("(--break)", "made_up", "base:station_under", pl[0][1], pl[0][2]))
    sq = listed_squares(m)
    mine = [s for s in st if secs.point_owner(s[3], s[4], m["ways"]) == name or
            (s[0] == "(--break)")]
    bad = []
    for ln, sn, blk, x, z in mine:
        for w in m["ways"]:
            h = half_width(w, look)
            for a, b in zip(w["run"], w["run"][1:]):
                if seg_dist((x, z), a, b) < h:
                    bad.append("%s %s at (%.1f, %.1f): on %s's paving" % (ln, sn, x, z, w["name"]))
                    break
            else:
                continue
            break
        # a street of the squares: the corner line between two squares, either of them listed
        cx, cz = x / CELL + 0.5, z / CELL + 0.5
        for along, near in (("x", cx), ("z", cz)):
            k = round(near)
            if abs(near - k) * CELL < STREET_HALF:
                other = math.floor(cz if along == "x" else cx)
                a = (k - 1, other) if along == "x" else (other, k - 1)
                b = (k, other) if along == "x" else (other, k)
                if a in sq or b in sq:
                    bad.append("%s %s at (%.1f, %.1f): on a street of the squares (the %s = %.0f line)" % (
                        ln, sn, x, z, along, (k - 0.5) * CELL))
    say("S1", not bad, "%d station%s here%s" % (len(mine), "" if len(mine) == 1 else "s",
                                                 "".join("\n        " + b for b in bad)))


def seg_dist(p, a, b):
    ax, az, bx, bz = a[0], a[1], b[0], b[1]
    dx, dz = bx - ax, bz - az
    L = dx * dx + dz * dz
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - az) * dz) / L))
    return math.hypot(p[0] - ax - t * dx, p[1] - az - t * dz)


def godot():
    for p in (os.environ.get("GODOT"), os.environ.get("OC_GODOT")):
        if p and os.path.exists(p):
            return p
    import shutil
    return shutil.which("godot") or "godot"


def part_doorways(name, secs, m, say):
    """D1: the section's homes (tools/check_homes.py) and the family house's scene (tools/house_scene.gd)."""
    homes = [h for h in m.get("homes", []) if secs.point_owner(h["at"][0], h["at"][1], []) == name]
    if not homes:
        say("D1", True, "no home here")
        return
    try:
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "check_homes.py")], cwd=ROOT,
                           capture_output=True, text=True, timeout=120)
        out = r.stdout.splitlines()
        verdict = next((l for l in out if l.startswith("HOMES:")), "HOMES: no verdict")
        say("D1", verdict.startswith("HOMES: PASS"), "%d home%s here (%s): tools/check_homes.py: %s%s" % (
            len(homes), "" if len(homes) == 1 else "s", ", ".join(h["id"] for h in homes), verdict,
            "".join("\n        " + l.strip()[:300] for l in out if l.strip().startswith("FAIL"))))
    except subprocess.TimeoutExpired:
        say("D1", False, "tools/check_homes.py did not finish in 120 s")
    if any(h.get("home") == "base:house" for h in homes):
        try:
            r = subprocess.run([godot(), "--headless", "--path", ROOT, "-s", "tools/house_scene.gd"], cwd=ROOT,
                               capture_output=True, text=True, timeout=120)
            out = (r.stdout + r.stderr).splitlines()
            verdict = next((l for l in out if l.startswith("HOUSESCENE:")), "HOUSESCENE: no verdict (%s)" % godot())
            say("D1", verdict.startswith("HOUSESCENE: PASS"), "the family house's scene: tools/house_scene.gd: %s%s" % (
                verdict, "".join("\n        " + l.strip()[:300] for l in out if "FAIL" in l and not l.startswith("HOUSESCENE"))))
        except (subprocess.TimeoutExpired, OSError) as e:
            say("D1", False, "tools/house_scene.gd did not run: %s" % e.__class__.__name__)


def land(m, x, z):
    """The land's height at (x, z) from the map's corner heights (as tools/check_ways.py land())."""
    first, rows = m["heights"]["origin"], m["heights"]["rows"]

    def corner(i, j):
        r, c = j - first[1], i - first[0]
        return rows[r][c] if 0 <= r < len(rows) and 0 <= c < len(rows[r]) else 0.0
    fx, fz = x / CELL + 0.5, z / CELL + 0.5
    i, j = int(math.floor(fx)), int(math.floor(fz))
    tx, tz = fx - i, fz - j
    a, b, c, d = corner(i, j), corner(i + 1, j), corner(i, j + 1), corner(i + 1, j + 1)
    return (a * (1 - tx) + b * tx) * (1 - tz) + (c * (1 - tx) + d * tx) * tz


def view_points(m, v):
    """A view's from and at in the game's metres: a view with "ground": true gives its heights above the land."""
    out = []
    for p in (v["from"], v["at"]):
        out.append([p[0], p[1] + (land(m, p[0], p[2]) if v.get("ground") else 0.0), p[2]])
    return out


def part_pictures(name, sec, m, say):
    """P1: pictures from the section's fixed spots, with a window (tools/shots.gd --views)."""
    folder = os.path.join(ROOT, ".test", "sections", name)
    os.makedirs(folder, exist_ok=True)
    views = []
    for v in sec.get("views", []):
        f, a = view_points(m, v)
        views.append({"name": "%s_%s" % (name, v["name"]), "from": f, "at": a, "hour": v.get("hour", 13.0)})
    if "--pictures" not in sys.argv:
        say("P1", True, "%d spots; pictures not taken (--pictures, with a window)" % len(views))
        return
    port = int(arg("port", "24601"))
    if port == GAME_PORT:
        say("P1", False, "refused: --port=%d is the game's own port" % port)
        return
    # Item 200: no game window while one this session did not start is open (walaby's game, another slot's test).
    gate = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "godot_running.py"), "gate"], cwd=ROOT,
                          capture_output=True, text=True, timeout=60)
    if gate.returncode != 0:
        say("P1", False, "pictures not taken: %s" % (gate.stdout.strip().splitlines() or ["the window gate refused"])[-1][:200])
        return
    json.dump(views, open(os.path.join(folder, "views.json"), "w", encoding="utf-8"), indent=1)
    cmd = [godot(), "--path", ROOT, "--", "--host", "--map=base:region", "--port=%d" % port, "--shots",
           "--views=res://.test/sections/%s/views.json" % name, "--out=sections/%s" % name]
    try:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=60 + 25 * len(views))
        out = r.stdout + r.stderr
    except subprocess.TimeoutExpired:
        out = "timed out"
    got = [v["name"] for v in views if os.path.exists(os.path.join(folder, v["name"] + ".png"))]
    refused = "WINDOW: refused" in out
    say("P1", len(got) == len(views), "%d of %d pictures in .test/sections/%s/%s" % (
        len(got), len(views), name, " (a window was refused: run it when no other window is open)" if refused else ""))


# ---------------------------------------------------------------- run, mark, list

def run(name):
    cfg, m, look = load()
    secs = Sections(cfg, m)
    if name not in secs.by:
        print("no section %r: python tools/check_section.py list" % name)
        print("SECTION %s: FAIL (no such section)" % name)
        return 1
    sec = secs.by[name]
    brk = arg("break", "")
    fails = []

    def say(code, ok, text):
        print("  %s  %s %s" % ("ok  " if ok else "FAIL", code, text))
        if not ok:
            fails.append(code)

    print("Section %s: %s (state %s%s)" % (name, sec.get("title", ""), sec.get("state", "open"),
                                           "; done " + ", ".join("%s at %s" % kv for kv in sec.get("done", {}).items()) if sec.get("done") else ""))
    part_ways(name, secs, m, brk, say)
    part_junctions(name, secs, m, brk, say)
    part_buildings(name, secs, m, look, cfg, brk, say)
    part_stations(name, secs, m, look, brk, say)
    part_doorways(name, secs, m, say)
    part_pictures(name, sec, m, say)
    for code, what, who in OWED:
        print("  OWED %s %s (%s adds it)" % (code, what, who))
    print("SECTION %s: %s (%d owed: %s)" % (name, "PASS" if not fails else "FAIL (%d: %s)" % (len(fails), ", ".join(fails)),
                                             len(OWED), ", ".join(c for c, _, _ in OWED)))
    return 0 if not fails else 1


def listing():
    cfg, m, look = load()
    secs = Sections(cfg, m)
    for s in cfg["sections"]:
        n = len(section_places(s["name"], secs, m))
        print("%-20s %-8s %-8s %5d way places  %s" % (s["name"], s.get("kind", ""), s.get("state", "open"), n, s.get("title", "")))
    return 0


def version():
    for l in open(os.path.join(ROOT, "project.godot"), encoding="utf-8"):
        if l.startswith("config/version="):
            return l.split("=", 1)[1].strip().strip('"')
    return "?"


def mark(name, item, state):
    """Sets one section's state in map_sections.json, in place (its line's "state" and "done" only)."""
    if state not in ("open", "in hand", "done"):
        print("a state is open, in hand or done")
        return 1
    text = open(SECTIONS, encoding="utf-8").read()
    at = text.find('{"name": "%s"' % name)
    if at < 0:
        print("no section %r" % name)
        return 1
    mo = re.compile(r'"state": "[^"]*"(, "by": "[^"]*")?, "done": (\{[^}]*\})').search(text, at)
    done = json.loads(mo.group(2))
    if state == "done":
        done[str(item)] = version()
    else:
        done.pop(str(item), None)
    by = arg("by")
    new = '"state": "%s"%s, "done": %s' % (state, (', "by": "%s"' % by) if (by and state == "in hand") else "",
                                           json.dumps(done))
    open(SECTIONS, "w", encoding="utf-8", newline="\n").write(text[:mo.start()] + new + text[mo.end():])
    json.load(open(SECTIONS, encoding="utf-8"))     # still JSON
    print("section %s: %s%s" % (name, state, (" (item %s at %s)" % (item, done[str(item)])) if state == "done" else ""))
    return 0


def selftest():
    """The sections themselves: every square of the map's grid and cells is in a section, each way has a
    section, names are given once, every view has from and at, and a state is one of the three."""
    cfg, m, look = load()
    if arg("break") == "loose":         # the west's squares left out: its listed squares are in no section (FAIL)
        cfg["sections"] = [s for s in cfg["sections"] if s["name"] not in ("west", "inside_ring", "country_north_west")]
    if arg("break") == "order":         # the centre put after the Plat (FAIL)
        cfg["sections"].insert(3, cfg["sections"].pop(1))
    secs = Sections(cfg, m)
    bad = []
    names = [s["name"] for s in cfg["sections"]]
    if len(names) != len(set(names)):
        bad.append("a name given twice")
    for s in cfg["sections"]:
        if s.get("state") not in ("open", "in hand", "done"):
            bad.append("%s: state %r" % (s["name"], s.get("state")))
        if not s.get("views"):
            bad.append("%s: no views" % s["name"])
        for v in s.get("views", []):
            if len(v.get("from", [])) != 3 or len(v.get("at", [])) != 3:
                bad.append("%s: view %s" % (s["name"], v.get("name")))
        if not s.get("squares") and not s.get("ways"):
            bad.append("%s: neither squares nor ways" % s["name"])
    loose = [sq for sq in listed_squares(m) if secs.square_owner(sq) is None]
    if loose:
        bad.append("%d listed squares in no section, first %s" % (len(loose), loose[0]))
    for w in m["ways"]:
        if w["name"] not in secs.way_owner and not any(secs.square_owner(sq_of(p[0], p[1])) for p in w["run"]):
            bad.append("way %s in no section" % w["name"])
    for name in ("start", "centre"):
        if name not in names[:2]:
            bad.append("%s is not among the first two sections (walaby's order)" % name)
    for b in bad:
        print("  FAIL  " + b)
    print("SECTIONS SELFTEST: %s" % ("PASS" if not bad else "FAIL (%d)" % len(bad)))
    return 0 if not bad else 1


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if "--mark" in sys.argv:
        if len(a) < 3:
            print(__doc__)
            return 1
        return mark(a[0], a[1], " ".join(a[2:]))
    if "--selftest" in sys.argv:
        return selftest()
    if not a:
        print(__doc__)
        return 1
    if a[0] == "list":
        return listing()
    return run(a[0])


if __name__ == "__main__":
    sys.exit(main())
