"""Reads a home's scene (mods/base/homes/<name>.tscn) and walks it, for tools/check_homes.py H7 (the
PC's item 316: the family house). No Godot: the scene's text is read for its solids (the boxes under
"Solids"), its rooms (the inside boxes under "Rooms"), its markers and its window panes.

The walk: a grid of 0.2 m over the home and its front garden, on two floors (the ground floor and
the first floor, FLOOR1 m up). A square is open on a floor when no solid comes within BODY m of it
between KNEE and HEAD over that floor (a ragdoll's or a carried body's width: doorways narrower than
2 x BODY are shut), and, upstairs, a floor is under it. The two floors meet at the stairs (the solid
called "Stairs": its foot and its head). From the front door's way out, every room must be reached.
"""
import math
import re

STEP = 0.2
BODY = 0.45           # half the width a body needs (a carried one, or a ragdoll dragged)
KNEE, HEAD = 0.4, 1.85
FLOOR1 = 3.4
SLOPE_MAX = 40.0
HEADROOM = 2.1
LANDING = 1.2         # item 336: clear at the stairs' foot and head
DOOR_CLEAR = 1.0      # item 336: clear on both sides of every doorway


def parse(text):
    """{nodes: [{name, type, parent, rows, at, shape, size, script, props}], subs: {id: size}, ext: {id: path}}"""
    subs, ext, nodes = {}, {}, []
    cur = None
    for block in re.split(r"\n(?=\[)", text):
        head = block.split("\n", 1)[0]
        body = block.split("\n", 1)[1] if "\n" in block else ""
        if head.startswith("[ext_resource"):
            ext[re.search(r'id="([^"]+)"', head).group(1)] = re.search(r'path="([^"]+)"', head).group(1)
        elif head.startswith("[sub_resource"):
            sid = re.search(r'id="([^"]+)"', head).group(1)
            m = re.search(r"size = Vector3\(([^)]*)\)", body)
            subs[sid] = tuple(float(v) for v in m.group(1).split(",")) if m else None
        elif head.startswith("[node"):
            name = re.search(r'name="([^"]+)"', head).group(1)
            par = re.search(r'parent="([^"]+)"', head)
            cur = {"name": name, "parent": par.group(1) if par else None, "rows": ((1, 0, 0), (0, 1, 0), (0, 0, 1)), "at": (0.0, 0.0, 0.0), "props": {}}
            m = re.search(r"transform = Transform3D\(([^)]*)\)", body)
            if m:
                v = [float(x) for x in m.group(1).split(",")]
                cur["rows"] = (tuple(v[0:3]), tuple(v[3:6]), tuple(v[6:9]))
                cur["at"] = tuple(v[9:12])
            m = re.search(r'shape = SubResource\("([^"]+)"\)', body)
            cur["shape"] = m.group(1) if m else None
            m = re.search(r'mesh = SubResource\("([^"]+)"\)', body)
            cur["mesh"] = m.group(1) if m else None
            m = re.search(r'script = ExtResource\("([^"]+)"\)', body)
            cur["script"] = m.group(1) if m else None
            m = re.search(r"^size = Vector3\(([^)]*)\)", body, re.M)
            cur["size"] = tuple(float(x) for x in m.group(1).split(",")) if m else None
            m = re.search(r"^metadata/gap = ([-0-9.]+)", body, re.M)
            cur["gap"] = float(m.group(1)) if m else None
            for k in ("berth_name",):
                m = re.search(r'^%s = "([^"]*)"' % k, body, re.M)
                if m:
                    cur["props"][k] = m.group(1)
            m = re.search(r"^takes = Array\[String\]\(\[([^\]]*)\]\)", body, re.M)
            if m:
                cur["props"]["takes"] = re.findall(r'"([^"]+)"', m.group(1))
            nodes.append(cur)
    return {"nodes": nodes, "subs": subs, "ext": ext}


def _script_of(scene, n):
    return scene["ext"].get(n.get("script") or "", "")


def _aabb(n, size):
    """The box's bounds in the home's space (rows: its turn, at: its middle)."""
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    r = n["rows"]
    ex = [abs(r[i][0]) * hx + abs(r[i][1]) * hy + abs(r[i][2]) * hz for i in range(3)]
    a = n["at"]
    return (a[0] - ex[0], a[1] - ex[1], a[2] - ex[2], a[0] + ex[0], a[1] + ex[1], a[2] + ex[2])


def parts(scene):
    """What the walk and the check need from a scene, everything in the home's space (its top
    nodes are all at the home's zero but for their own transform)."""
    out = {"solids": [], "rooms": {}, "door": None, "out": None, "wake": None, "bed": None, "berths": [], "garage_door": None, "panes": [], "stairs": None, "doorways": [], "door_size": None}
    for n in scene["nodes"]:
        sc = _script_of(scene, n)
        if n["parent"] == "Solids" and n.get("shape") and scene["subs"].get(n["shape"]):
            size = scene["subs"][n["shape"]]
            out["solids"].append({"name": n["name"], "box": _aabb(n, size), "turned": n["rows"] != ((1, 0, 0), (0, 1, 0), (0, 0, 1))})
            if n["name"] == "Stairs":
                r, a = n["rows"], n["at"]
                ny = (r[0][1], r[1][1], r[2][1])                       # the box's up (its Y column)
                nz = (r[0][2], r[1][2], r[2][2])                       # its length (its Z column)
                top = [a[i] + ny[i] * size[1] / 2 for i in range(3)]
                ends = [[top[i] + s * nz[i] * size[2] / 2 for i in range(3)] for s in (1, -1)]
                ends.sort(key=lambda p: p[1])
                out["stairs"] = {"foot": ends[0], "head": ends[1], "width": size[0],
                                 "slope": math.degrees(math.asin(min(1.0, abs(ends[1][1] - ends[0][1]) / max(size[2], 1e-6))))}
        elif sc.endswith("inside.gd") and n.get("size"):
            out["rooms"][n["name"]] = (n["at"], n["size"])
        elif n["parent"] == "Doorways" and n.get("gap"):
            across = abs(n["rows"][0][0]) > 0.5           # (unturned: a doorway in a wall along x, crossed along z)
            out["doorways"].append((n["name"], n["at"], n["gap"], "z" if across else "x"))
        elif sc.endswith("homes/door.gd"):
            out["door"] = n["at"]
            out["door_size"] = n.get("size")
            m = None
            out["out"] = None
        elif sc.endswith("wake.gd"):
            out["wake"] = n["at"]
        elif sc.endswith("homes/bed.gd"):
            out["bed"] = n["at"]
        elif sc.endswith("berth.gd"):
            out["berths"].append((n["props"].get("berth_name", ""), n["props"].get("takes", ["boat"]), n["at"]))
        elif sc.endswith("garage_door.gd"):
            out["garage_door"] = (n["at"], n.get("size"))
        elif n["parent"] == "WindowLights" and n.get("mesh"):
            out["panes"].append(n["at"])
    return out


def _meets(b, z):
    return b[0] < z[3] and b[3] > z[0] and b[1] < z[4] and b[4] > z[1] and b[2] < z[5] and b[5] > z[2]


def door_blocks(pp):
    """Item 336 ("there is furniture blocking the doors"): for the front door (door.gd's box) and every
    marker under Doorways, a box DOOR_CLEAR m deep on each side, the doorway's width (less 2 cm), from
    knee to head over its floor, must meet no solid. Returns what blocks, as text."""
    ways = []
    if pp["door"] is not None and pp["door_size"]:
        d, sz = pp["door"], pp["door_size"]
        ways.append(("the front door", (d[0], d[1] - sz[1] / 2, d[2]), sz[0], "z"))
    ways += pp["doorways"]
    bad = []
    for name, at, width, cross in ways:
        hw = width / 2 - 0.02
        for sgn in (-1.0, 1.0):
            near, far = 0.2 * sgn, (0.2 + DOOR_CLEAR) * sgn
            if cross == "z":
                zone = (at[0] - hw, at[1] + KNEE, at[2] + min(near, far), at[0] + hw, at[1] + HEAD, at[2] + max(near, far))
            else:
                zone = (at[0] + min(near, far), at[1] + KNEE, at[2] - hw, at[0] + max(near, far), at[1] + HEAD, at[2] + hw)
            hit = [s["name"] for s in pp["solids"] if _meets(s["box"], zone)]
            if hit:
                bad.append("%s at (%.1f, %.1f): %s" % (name, at[0], at[2], hit[0]))
    return bad


def door_out(text):
    m = re.search(r'script = ExtResource\("[^"]+"\)\nsize = Vector3\([^)]*\)\nout = Vector3\(([^)]*)\)', text)
    return tuple(float(v) for v in m.group(1).split(",")) if m else None


def in_room(p, room, grow=0.0):
    (cx, cy, cz), (sx, sy, sz) = room
    return abs(p[0] - cx) <= sx / 2 + grow and abs(p[1] - cy) <= sy / 2 + grow and abs(p[2] - cz) <= sz / 2 + grow


def walk(pp, start, extra=()):
    """Flood the two floors from `start` (a point on the ground floor). Returns (reached set of
    (level, i, j), grid origin, the cell of a point function, open set)."""
    xs = [s["box"][0] for s in pp["solids"]] + [s["box"][3] for s in pp["solids"]]
    zs = [s["box"][2] for s in pp["solids"]] + [s["box"][5] for s in pp["solids"]]
    zs += [start[2]] + [e[2] for e in extra]
    x0, x1 = min(xs) - 2.0, max(xs) + 2.0
    z0, z1 = min(zs) - 2.0, max(zs) + 2.0
    ni, nj = int((x1 - x0) / STEP) + 1, int((z1 - z0) / STEP) + 1
    bases = (0.2, FLOOR1)

    def cell(p):
        return (int(round((p[0] - x0) / STEP)), int(round((p[2] - z0) / STEP)))

    shut = [set(), set()]
    floor1 = set()
    for s in pp["solids"]:
        bx0, by0, bz0, bx1, by1, bz1 = s["box"]
        if s["name"] == "Stairs":
            shut[0].update(_cells(bx0, bz0, bx1, bz1, BODY * 0.5, x0, z0, ni, nj))
            continue
        for L, base in enumerate(bases):
            if by1 > base + KNEE and by0 < base + HEAD:
                shut[L].update(_cells(bx0, bz0, bx1, bz1, BODY, x0, z0, ni, nj))
        if abs(by1 - FLOOR1) < 0.12 and not s["turned"]:
            floor1.update(_cells(bx0, bz0, bx1, bz1, 0.0, x0, z0, ni, nj))
    open_ = [set((i, j) for i in range(ni) for j in range(nj)) - shut[0], floor1 - shut[1]]
    links = {}
    st = pp.get("stairs")
    if st:
        f, h = st["foot"], st["head"]
        d = (f[0] - h[0], f[2] - h[2])
        dl = math.hypot(*d) or 1.0
        foot = (f[0] + d[0] / dl * (BODY + 0.1), 0, f[2] + d[1] / dl * (BODY + 0.1))
        head = (h[0] - d[0] / dl * (BODY + 0.1), 0, h[2] - d[1] / dl * (BODY + 0.1))
        links[(0,) + cell(foot)] = (1,) + cell(head)
        links[(1,) + cell(head)] = (0,) + cell(foot)
    seen = set()
    s0 = (0,) + cell(start)
    todo = [s0] if s0[1:] in open_[0] else []
    while todo:
        c = todo.pop()
        if c in seen:
            continue
        seen.add(c)
        L, i, j = c
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (L, i + di, j + dj)
            if n not in seen and (n[1], n[2]) in open_[L]:
                todo.append(n)
        if c in links and links[c][1:] in open_[links[c][0]]:
            todo.append(links[c])
    return seen, cell, open_


def _cells(bx0, bz0, bx1, bz1, grow, x0, z0, ni, nj):
    i0 = max(0, int(math.ceil((bx0 - grow - x0) / STEP - 1e-9)))
    i1 = min(ni - 1, int(math.floor((bx1 + grow - x0) / STEP + 1e-9)))
    j0 = max(0, int(math.ceil((bz0 - grow - z0) / STEP - 1e-9)))
    j1 = min(nj - 1, int(math.floor((bz1 + grow - z0) / STEP + 1e-9)))
    return [(i, j) for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)]


def verdicts(text, spawn_local=None, beds_needed=6, baths_needed=2):
    """The house's verdicts: a list of (what, ok)."""
    scene = parse(text)
    pp = parts(scene)
    out_pt = door_out(text)
    v = []
    if out_pt is None or pp["door"] is None or not pp["rooms"]:
        return [("the scene has a door with a way out and rooms", False)]
    extra = [spawn_local] if spawn_local else []
    seen, cell, open_ = walk(pp, out_pt, extra)
    # every room reached
    missed = []
    for name, room in pp["rooms"].items():
        L = 0 if room[0][1] < 3.2 else 1
        (cx, cy, cz), (sx, sy, sz) = room
        hit = any((L,) + cell((cx + dx, 0, cz + dz)) in seen
                  for dx in [k * STEP for k in range(-int(sx / 2 / STEP), int(sx / 2 / STEP) + 1)]
                  for dz in [k * STEP for k in range(-int(sz / 2 / STEP), int(sz / 2 / STEP) + 1)])
        if not hit:
            missed.append(name)
    v.append(("every room (%d) is walked to from the front door, %.1f m wide for a carried body%s" % (len(pp["rooms"]), 2 * BODY, ": not %s" % missed if missed else ""), not missed))
    # the stairs
    st = pp["stairs"]
    bad = []
    if st is None:
        bad.append("no stairs")
    else:
        if st["slope"] > SLOPE_MAX:
            bad.append("%.0f degrees steep" % st["slope"])
        f, h = st["foot"], st["head"]
        for k in range(1, 10):
            t = k / 10
            p = [f[i] + (h[i] - f[i]) * t for i in range(3)]
            for s in pp["solids"]:
                if s["name"] in ("Stairs",) or s["name"].startswith("Rail") or s["name"].startswith("Step"):
                    continue
                b = s["box"]
                if b[0] < p[0] + 0.3 and b[3] > p[0] - 0.3 and b[2] < p[2] + 0.1 and b[5] > p[2] - 0.1 and b[1] < p[1] + HEADROOM and b[4] > p[1] + 0.3:
                    bad.append("%s %.1f m over the stairs" % (s["name"], b[1] - p[1]))
                    break
        dx, dz = h[0] - f[0], h[2] - f[2]
        dl = math.hypot(dx, dz) or 1.0
        ux, uz = dx / dl, dz / dl                      # the way up them, flat
        if not bad and (1,) + cell((h[0] + ux * 0.6, 0, h[2] + uz * 0.6)) not in seen:
            bad.append("the first floor is not reached by them")
        # item 336: a landing LANDING m long and the stairs' width clear at the foot and at the head, with
        # a floor under the head's ("theres no space for the staircase to land")
        w = st["width"] / 2
        for what, (px, pz), base, sgn in (("foot", (f[0], f[2]), f[1], -1.0), ("head", (h[0], h[2]), h[1], 1.0)):
            ax, az = px + ux * sgn * 0.05, pz + uz * sgn * 0.05
            bx, bz = px + ux * sgn * LANDING, pz + uz * sgn * LANDING
            zone = (min(ax, bx) - abs(uz) * w, base + KNEE, min(az, bz) - abs(ux) * w,
                    max(ax, bx) + abs(uz) * w, base + HEAD, max(az, bz) + abs(ux) * w)
            hit = [s["name"] for s in pp["solids"] if s["name"] != "Stairs" and _meets(s["box"], zone)]
            if hit:
                bad.append("%s in the %.1f m landing at their %s" % (hit[0], LANDING, what))
            if what == "head":
                for k in range(1, int(LANDING / 0.2) + 1):
                    q = (px + ux * 0.2 * k, pz + uz * 0.2 * k)
                    if not any(abs(s["box"][4] - base) < 0.12 and s["box"][0] <= q[0] <= s["box"][3] and s["box"][2] <= q[1] <= s["box"][5] for s in pp["solids"] if s["name"] != "Stairs"):
                        bad.append("no floor %.1f m past their head" % (0.2 * k))
                        break
    v.append(("the stairs: %s" % ("%.0f degrees, %.1f m wide, %.1f m clear over them, %.1f m landings clear at the foot and the head" % (st["slope"], st["width"], HEADROOM, LANDING) if st and not bad else bad), not bad))
    # item 336: every doorway (the front door and the scene's Doorways) has DOOR_CLEAR m clear on both sides
    bad = door_blocks(pp)
    v.append(("every doorway (%d) has %.1f m clear of solids on both sides%s" % (len(pp["doorways"]) + 1, DOOR_CLEAR, ": %s" % bad if bad else ""), not bad))
    # beds, each in its own bedroom with a window; the home's bed and wake in the main bedroom
    beds = [s for s in pp["solids"] if s["name"].startswith("Bed")]
    bedrooms = {n: r for n, r in pp["rooms"].items() if "Bedroom" in n}
    used, bad = set(), []
    for b in beds:
        mid = ((b["box"][0] + b["box"][3]) / 2, (b["box"][1] + b["box"][4]) / 2, (b["box"][2] + b["box"][5]) / 2)
        r = next((n for n, room in bedrooms.items() if in_room(mid, room)), None)
        if r is None or r in used:
            bad.append("%s not in a bedroom of its own" % b["name"])
        used.add(r)
    for n, room in bedrooms.items():
        if not any(in_room(p, room, 0.5) for p in pp["panes"]):
            bad.append("%s has no window" % n)
    main = bedrooms.get("MainBedroom")
    if main is None or pp["bed"] is None or not in_room(pp["bed"], main, 0.3) or pp["wake"] is None or not in_room(pp["wake"], main, 0.3):
        bad.append("the home's bed and wake point are not in MainBedroom")
    v.append(("%d beds (%d needed), each in a bedroom of its own with a window; the home's bed and wake in the main bedroom%s" % (len(beds), beds_needed, ": %s" % bad if bad else ""),
              not bad and len(beds) >= beds_needed))
    baths = [n for n in pp["rooms"] if n.startswith("Bathroom")]
    v.append(("%d bathrooms (%d needed)" % (len(baths), baths_needed), len(baths) >= baths_needed))
    # the garage: its berths for cars inside it, its roller door in its front
    g = pp["rooms"].get("Garage")
    bad = []
    cars = [bt for bt in pp["berths"] if "car" in bt[1]]
    if g is None:
        bad.append("no Garage room")
    else:
        if len(cars) < 2 or not all(in_room(bt[2], g, 0.05) for bt in cars):
            bad.append("berths for cars inside it: %s" % [(bt[0], bt[2]) for bt in cars])
        gd = pp["garage_door"]
        if gd is None or abs(gd[0][0] - g[0][0]) > g[1][0] / 2 or abs(gd[0][2] - (g[0][2] + g[1][2] / 2)) > 0.6 or (gd[1] and gd[1][0] < 5.0):
            bad.append("its roller door, 5 m or wider, in its front")
        elif (0,) + cell((gd[0][0], 0, gd[0][2] + 1.5)) not in seen:
            bad.append("the drive in front of its door is not reached from the front door")
    v.append(("the garage holds %d berths for cars, its roller door in its front%s" % (len(cars), ": %s" % bad if bad else ""), not bad))
    if spawn_local is not None:
        ok = (0,) + cell(spawn_local) in seen
        v.append(("the spawn, %.1f m in front, stands clear (%.2f m round it) and walks to the door" % (spawn_local[2], BODY), ok))
    return v
