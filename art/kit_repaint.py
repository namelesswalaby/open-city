"""Draw a box-built kit model the painted way from its own script, so doors, rooms and floors stay where they are.

The model's script is run with its boxes caught instead of built. What is thin and lies on something (mullions, sills,
stripes, floor lines, lamps, washer doors) is painted onto the face behind it; the rest stays a box, with the faces
nothing can see left out. Every flat plane gets one picture, so what was beside what still is. A painting's script then
adds what somebody who runs the place would have put there: words, cards, stock, bins, stains.

Not a model itself. A script calls `repaint(__file__, today_name, ...)`.
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_house as oh
import oc_painter as op
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin

np = op.np
# face letter: (axis it looks along, which way, the u axis and its sign, the v axis and its sign)
FACES = {"S": (2, 1, 0, 1, 1, 1), "N": (2, -1, 0, -1, 1, 1), "E": (0, 1, 2, -1, 1, 1), "W": (0, -1, 2, 1, 1, 1),
         "U": (1, 1, 0, 1, 2, -1), "D": (1, -1, 0, 1, 2, 1)}


class Box:
    def __init__(self, c, s, role, solid):
        self.lo = [c[i] - s[i] / 2.0 for i in range(3)]
        self.hi = [c[i] + s[i] / 2.0 for i in range(3)]
        self.s, self.role, self.solid = list(s), role, solid

    def face(self, f):
        """(plane coordinate, u0, v0, u1, v1) of one face, u rightwards as seen from outside."""
        ax, way, ua, us, va, vs = FACES[f]
        at = self.hi[ax] if way > 0 else self.lo[ax]
        u = sorted((self.lo[ua] * us, self.hi[ua] * us))
        v = sorted((self.lo[va] * vs, self.hi[va] * vs))
        return at, u[0], v[0], u[1], v[1]


def catch(today):
    """Today's boxes and other shapes, as its script draws them."""
    import oc_build as oc
    import oc_game
    got = {"boxes": [], "beams": [], "lathes": [], "slabs": [], "prisms": [], "colours": {}}

    class Done(Exception):
        pass
    was = (oc_game.Build.box, oc_game.Build.beam, oc_game.Build.slab, oc.Part.prism, oc.Part.lathe, oc.export)

    def box(self, c, s, material, solid=False, seen=True, faces=None):
        if seen:
            got["boxes"].append(Box(c, s, material.name, solid))
        self.first = self.first or material

    def beam(self, a, b, width, height, material, solid=False, seen=True):
        if seen:
            got["beams"].append((a, b, width, height, material.name))

    def slab(self, outline, y0, y1, material, solid=False, seen=True, top_y=None, bottom_y=None):
        if seen:
            n = len(outline)
            got["slabs"].append((outline, bottom_y or [y0] * n, top_y or [y1] * n, material.name))

    def prism(self, bottom, top, material, *a, **k):
        if self.name != "solid-colonly":
            got["prisms"].append((bottom, top, material.name))

    def lathe(self, centre, profile, segments, material, *a, **k):
        if self.name != "solid-colonly":
            got["lathes"].append(((centre[0], -centre[1]), list(profile), material.name))

    def export(*a, **k):
        raise Done
    oc_game.Build.box, oc_game.Build.beam, oc_game.Build.slab, oc.Part.prism, oc.Part.lathe, oc.export = box, beam, slab, prism, lathe, export
    try:
        module = importlib.import_module(today)
        module.build()
    except Done:
        pass
    finally:
        oc_game.Build.box, oc_game.Build.beam, oc_game.Build.slab, oc.Part.prism, oc.Part.lathe, oc.export = was
    got["colours"] = dict(module.COLOURS)
    return got


def inside_any(p, boxes, but):
    for b in boxes:
        if b is not but and all(b.lo[i] - 1e-4 <= p[i] <= b.hi[i] + 1e-4 for i in range(3)):
            return True
    return False


def point(f, at, u, v, off=0.0):
    ax, way, ua, us, va, vs = FACES[f]
    p = [0.0, 0.0, 0.0]
    p[ax], p[ua], p[va] = at + way * off, u * us, v * vs
    return p


class Plan:
    def __init__(self, got, cfg):
        self.got, self.cfg = got, cfg
        keep, flat = set(cfg.get("model", ())), set(cfg.get("flat", ()))
        drop = cfg.get("drop", lambda b: False)
        boxes = [b for b in got["boxes"] if not drop(b)] + [Box(c, s, role, False) for c, s, role in cfg.get("add", ())]
        glazed = lambda b: "glass" in b.role and b.role not in cfg.get("thin", ())
        thick = [b for b in boxes if (min(b.s) > 0.2 or b.solid or b.role in keep or (glazed(b) and sorted(b.s)[1] * sorted(b.s)[2] > 0.6))
                 and b.role not in flat]
        self.solid, self.details = list(thick), []              # details: (face, host plane, box)
        for b in boxes:
            if b in thick:
                continue
            found = []
            for f in FACES:
                ax, way = FACES[f][:2]
                if b.s[ax] > min(b.s) * 1.6 + 0.02:
                    continue
                at, u0, v0, u1, v1 = b.face(f)
                best = None
                for h in thick:
                    ha, hu0, hv0, hu1, hv1 = h.face(f)
                    proud = (at - ha) * way
                    if -0.035 <= proud <= 0.17 and min(u1, hu1) - max(u0, hu0) > 0.01 and min(v1, hv1) - max(v0, hv0) > 0.01:
                        if inside_any(point(f, ha, (max(u0, hu0) + min(u1, hu1)) / 2, (max(v0, hv0) + min(v1, hv1)) / 2, 0.21), thick, h):
                            continue                             # that face is buried
                        if best is None or proud < best[0]:
                            best = (proud, ha)
                if best is not None:
                    found.append((f, best[1], b))
            if found:
                self.details += found
            elif b.role not in flat:
                self.solid.append(b)
        self.faces = []                                          # (face, box, at, u0, v0, u1, v1, inside)
        rooms = cfg.get("rooms", ())
        for b in self.solid:
            wide = {}
            for f in FACES:
                at, u0, v0, u1, v1 = b.face(f)
                wide[f] = min(u1 - u0, v1 - v0)
            most = max(wide.values())
            for f in FACES:
                at, u0, v0, u1, v1 = b.face(f)
                if u1 - u0 < 0.015 or v1 - v0 < 0.015 or (wide[f] < 0.1 and most >= 0.1 and b.role not in cfg.get("edges", ())):
                    continue
                if f == "D" and b.lo[1] <= 0.02:
                    continue
                hidden = all(inside_any(point(f, at, u0 + (u1 - u0) * i, v0 + (v1 - v0) * j, 0.004), self.solid, b)
                             for i in (0.02, 0.2, 0.4, 0.6, 0.8, 0.98) for j in (0.02, 0.2, 0.4, 0.6, 0.8, 0.98))
                if hidden:
                    continue
                mid = point(f, at, (u0 + u1) / 2, (v0 + v1) / 2, 0.05)
                inner = any(all(r[2 * i] - 1e-3 <= mid[i] <= r[2 * i + 1] + 1e-3 for i in range(3)) for r in rooms)
                self.faces.append((f, b, at, u0, v0, u1, v1, inner))
        self.planes = {}
        for i, (f, b, at, u0, v0, u1, v1, inner) in enumerate(self.faces):
            key = (f, round(at, 2), inner)
            small = (u1 - u0) * (v1 - v0) < 0.7 or min(u1 - u0, v1 - v0) < 0.25
            if small and not any(d[0] == f and abs(d[1] - at) < 0.011 and overlap(d[2], f, (u0, v0, u1, v1)) for d in self.details):
                continue
            self.planes.setdefault(key, []).append(i)
        for i, (f, b, at, u0, v0, u1, v1, inner) in enumerate(self.faces):      # the small ones on a plane that has a picture
            key = (f, round(at, 2), inner)
            if key in self.planes and i not in self.planes[key]:
                ids = self.planes[key]
                if u0 >= min(self.faces[j][3] for j in ids) - 0.3 and u1 <= max(self.faces[j][5] for j in ids) + 0.3:
                    ids.append(i)


def overlap(box, f, rect):
    _, u0, v0, u1, v1 = box.face(f)
    return min(u1, rect[2]) - max(u0, rect[0]) > 0.01 and min(v1, rect[3]) - max(v0, rect[1]) > 0.01


class Spot:
    """A plane's picture: at(a, y) takes the house's own x or z and height (for U and D: x and z) to the piece's metres."""

    def __init__(self, r, f, u0, v0, coord, inner):
        self.r, self.f, self.u0, self.v0, self.coord, self.inner = r, f, u0, v0, coord, inner

    def at(self, a, y):
        us, vs = FACES[self.f][3], FACES[self.f][5]
        return a * us - self.u0, y * vs - self.v0


def surface(r, role, colour, cfg, inner, f):
    """One face's material, on its own part of the plane's picture."""
    if role in cfg.get("skin", {}) and f not in ("U", "D"):
        cfg["skin"][role](r, colour)
        return
    kind = cfg.get("kinds", {}).get(role)
    if kind is None:
        kind = "brick" if "brick" in role else "block" if role == "block" else "glass" if "glass" in role else "plain"
    if kind == "brick":
        op.brick(r, colour)
    elif kind == "block":
        op.brick(r, colour, course=0.22, length=0.46)
    elif kind == "glass":
        r.fill("#2a3a42")
        op.pane(r, 0.0, 0.0, r.mw, r.mh, seed_x=r.mw * 3.1, warm=0.3)
    elif kind == "tile":
        r.fill(colour)
        r.fill(op.mix(colour, "#000000", 0.18), ((np.floor(r.X / 0.5) + np.floor(r.Y / 0.5)) % 2 == 0))
        r.shade(r.noise(1.0, 1.0) ** 2, STAIN, 0.4)
    elif kind == "boards":
        r.fill(colour)
        r.shade((r.X / 0.18) % 1 < 0.09, NIGHT, 0.45)
        r.mottle(0.2, 0.8, 0.12)
    else:
        r.fill(colour)
        r.mottle(1.2, 0.9, 0.08)
        r.mottle(0.12, 0.12, 0.04)


def paint_planes(plan, sheet, cfg, scale):
    colours = dict(plan.got["colours"], **cfg.get("colours", {}))
    plan.got["colours"] = colours
    pieces = {}
    for n, (key, ids) in enumerate(sorted(plan.planes.items())):
        f, at, inner = key
        u0 = min(plan.faces[i][3] for i in ids)
        v0 = min(plan.faces[i][4] for i in ids)
        u1 = max(plan.faces[i][5] for i in ids)
        v1 = max(plan.faces[i][6] for i in ids)
        mw, mh = u1 - u0, v1 - v0
        ppm = cfg.get("density", (30, 24))[1 if inner else 0] * scale
        if f == "D" or (f == "U" and not inner):
            ppm *= 0.5
        ppm = min(ppm, 1000.0 / mw, 700.0 / mh)
        r = sheet.place(max(8, int(mw * ppm)), max(8, int(mh * ppm)), mw, mh, name="%s at %d%s %d" % (f, round(at * 100), " inside" if inner else "", n))
        big = max(ids, key=lambda i: (plan.faces[i][5] - plan.faces[i][3]) * (plan.faces[i][6] - plan.faces[i][4]))
        r.fill(colours[plan.faces[big][1].role])         # what shows between faces, where the far model runs them together
        spot = Spot(r, f, u0, v0, at, inner)
        for g, gb, gat, a0, b0, a1, b1, _ in plan.faces:           # glass set just behind: it shows where the far wall runs over it
            if g == f and "glass" in gb.role and 0.0 < (at - gat) * FACES[f][1] < 0.4 and f not in ("U", "D"):
                x0, y0, x1, y1 = max(a0 - u0, 0), max(b0 - v0, 0), min(a1 - u0, mw), min(b1 - v0, mh)
                if x1 - x0 > 0.3 and y1 - y0 > 0.3:
                    q = r.cut(x0, y0, x1, y1, "behind")
                    op.pane(q, 0.0, 0.0, q.mw, q.mh, seed_x=a0 * 2.7, warm=0.3)
        for i in ids:
            _, b, _, a0, b0, a1, b1, _ = plan.faces[i]
            if (a1 - a0) * ppm < 2 or (b1 - b0) * ppm < 2:
                continue
            q = r.cut(a0 - u0, b0 - v0, a1 - u0, b1 - v0, "face")
            if inner and f == "D":
                surface(q, "ceiling", cfg.get("ceiling", "#cdc8b8"), cfg, inner, f)
            else:
                surface(q, b.role, colours[b.role], cfg, inner, f)
        here = sorted((d for d in plan.details if d[0] == f and abs(d[1] - at) < 0.011), key=lambda d: d[2].face(f)[0] * FACES[f][1])
        for _, _, b in here:
            _, a0, b0, a1, b1 = b.face(f)
            a0, a1, b0, b1 = a0 - u0, a1 - u0, b0 - v0, b1 - v0
            if a1 <= 0 or a0 >= mw or b1 <= 0 or b0 >= mh:
                continue
            thin = 1.3 / ppm
            a1, b1 = max(a1, a0 + thin), max(b1, b0 + thin)
            if f not in ("U", "D") and b.s[FACES[f][0]] > 0.025:
                r.shade(r.box(a0 + 0.02, b0 - 0.05, a1 + 0.04, b1 - 0.02), NIGHT, 0.35)
            if "glass" in b.role:
                x0, y0, x1, y1 = max(a0, 0), max(b0, 0), min(a1, mw), min(b1, mh)
                if x1 - x0 > 0.06 and y1 - y0 > 0.06:
                    q = r.cut(x0, y0, x1, y1, "glass")
                    op.pane(q, 0.0, 0.0, q.mw, q.mh, seed_x=a0 * 2.7, warm=0.3)
                continue
            col = colours[b.role]
            if b.role in cfg.get("kinds", {}) and min(a1, mw) - max(a0, 0) > 0.3 and min(b1, mh) - max(b0, 0) > 0.3:
                surface(r.cut(max(a0, 0), max(b0, 0), min(a1, mw), min(b1, mh), "laid"), b.role, col, cfg, inner, f)
                continue
            r.fill(col, r.box(a0, b0, a1, b1))
            if b1 - b0 > 0.07 and f not in ("U", "D"):
                r.light(r.box(a0, b1 - 0.035, a1, b1), "#fffdf0", 0.3)
            r.shade(r.box(a0, b0, a1, b1) * r.noise(0.25, 0.25) ** 2, STAIN, 0.3)
        if f not in ("U", "D"):
            ground = -v0                                        # where y = 0 lies on this piece
            r.shade((1 - op.ramp(r.Y - ground, 0.0, 1.3)) * (0.3 + 0.7 * r.noise(0.5, 0.35)), STAIN, 0.55 if not inner else 0.35)
            if not inner:
                for x in np.arange(1.7, mw - 0.3, 4.3):
                    r.drip(x, mh - 0.15, min(1.6, mh * 0.45), 0.11, STAIN, 0.35)
        elif f == "U":
            r.shade(r.noise(1.1, 1.1) ** 3, STAIN, 0.6)
        for where, coord, fn in cfg.get("extra", ()):
            if where == f and abs(coord - at) < 0.03:
                fn(spot)
        if np.isnan(r.px).any():                                  # too small a piece for the paint's grain: leave it plain
            r.px[:] = 0.0
            r.fill(cfg.get("ceiling", "#cdc8b8") if inner and f == "D" else colours[plan.faces[big][1].role])
        pieces[key] = (r, u0, v0)
    used = {(b.role) for f, b, *_ in plan.faces} | {b[4] for b in list(plan.got["beams"]) + list(cfg.get("beams", ()))} | {x[2] for x in plan.got["lathes"]} \
        | {x[3] for x in plan.got["slabs"]} | {x[2] for x in plan.got["prisms"]}
    for role in sorted(used):
        if role in cfg.get("swatch", {}):
            r = pieces[role] = sheet.place(192, 16, 12.0, 1.0, name="plain " + role)
            r.fill(colours[role])
            cfg["swatch"][role](r)
            continue
        r = pieces[role] = sheet.place(14, 14, 0.5, 0.5, name="plain " + role)
        r.fill(colours[role])
        r.mottle(0.2, 0.2, 0.06)
    return pieces


def shapes(k, plan, pieces):
    """The beams, poles, sloped slabs and gables, as today, in their own colours."""
    for a, b, w, h, role in list(plan.got["beams"]) + list(plan.cfg.get("beams", ())):
        if role in plan.cfg.get("no_beams", ()):
            continue
        uv = pieces[role].uv()
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        side = np.cross(d, (0, 1, 0)) if abs(d[1]) < 0.99 else np.array((1.0, 0, 0))
        side /= np.linalg.norm(side)
        up = np.cross(side, d)
        c = [side * w / 2 + up * h / 2, -side * w / 2 + up * h / 2, -side * w / 2 - up * h / 2, side * w / 2 - up * h / 2]
        if plan.cfg.get("ribbon"):                                # a brace is one flat strip, seen from both sides
            strip = [a - up * h / 2, b - up * h / 2, b + up * h / 2, a + up * h / 2]
            k.quad(strip, uv)
            k.quad(strip[::-1], uv)
            continue
        for i in range(4):
            p, q = c[i], c[(i + 1) % 4]
            k.quad([a + q, b + q, b + p, a + p], uv)
    for (x, z), profile, role in plan.got["lathes"]:
        uv = pieces[role].uv()
        for (y0, r0), (y1, r1) in zip(profile, profile[1:]):
            if y1 - y0 < 0.1:
                continue
            for i in range(6):
                a, b = i * np.pi / 3, (i + 1) * np.pi / 3
                k.quad([(x + r0 * np.cos(a), y0, z - r0 * np.sin(a)), (x + r0 * np.cos(b), y0, z - r0 * np.sin(b)),
                        (x + r1 * np.cos(b), y1, z - r1 * np.sin(b)), (x + r1 * np.cos(a), y1, z - r1 * np.sin(a))], uv)
    for outline, lo, hi, role in plan.got["slabs"]:
        uv = pieces[role].uv()
        n = len(outline)
        low = [(x, lo[i], z) for i, (x, z) in enumerate(outline)]
        top = [(x, hi[i], z) for i, (x, z) in enumerate(outline)]
        area = sum(outline[i][0] * outline[(i + 1) % n][1] - outline[(i + 1) % n][0] * outline[i][1] for i in range(n))
        order = list(range(n)) if area < 0 else list(range(n))[::-1]     # anticlockwise seen from above
        if n == 4:
            k.quad([top[i] for i in order], uv)
            k.quad([low[i] for i in order[::-1]], uv)
        for j in range(n):
            a, b = order[j], order[(j + 1) % n]
            k.quad([low[a], low[b], top[b], top[a]], uv)
    for bottom, top, role in plan.got["prisms"]:
        uv = pieces[role].uv()
        rings = []
        for x, y, z, w, d in (bottom, top):                              # blender's y is the game's -z
            rings.append([(x - w / 2, z, -y + d / 2), (x + w / 2, z, -y + d / 2), (x + w / 2, z, -y - d / 2), (x - w / 2, z, -y - d / 2)])
        lo, hi = rings
        for i in range(4):
            k.quad([lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]], uv)
        k.quad(hi, uv)


def joined(faces):
    """The far model's faces: outside ones, neighbours on one plane run together (a wall and its piers are one quad),
    the biggest first."""
    planes = {}
    for f, b, at, u0, v0, u1, v1, inner in faces:
        if not inner and f != "D":
            planes.setdefault((f, round(at, 2)), []).append((u0, v0, u1, v1, b, at))

    def area(r):
        return (r[2] - r[0]) * (r[3] - r[1])
    out = []
    for (f, _), rects in planes.items():
        rects.sort(key=area, reverse=True)
        again = True
        while again:
            again = False
            for i in range(len(rects)):
                for j in range(i + 1, len(rects)):
                    m, n = rects[i], rects[j]
                    both = (min(m[0], n[0]), min(m[1], n[1]), max(m[2], n[2]), max(m[3], n[3]))
                    if area(m) + area(n) >= 0.72 * area(both):
                        rects[i] = both + m[4:]
                        del rects[j]
                        again = True
                        break
                if again:
                    break
        out += [(f, r[4], r[5], r[0], r[1], r[2], r[3], False) for r in rects if area(r) > 0.4]
    return sorted(out, key=lambda q: -(q[5] - q[3]) * (q[6] - q[4]))


def model(plan, cfg, sheet, pieces, far, hits):
    k = Skin(sheet)
    faces = list(enumerate(plan.faces))
    if far:
        faces = list(enumerate(joined([f for f in plan.faces if f[1].role not in cfg.get("far_skip", ())])[:cfg.get("far_faces", 48)]))
        down = cfg.get("far_ground", ())                         # posts reach the floor where their piers are left out
        faces = [(i, x[:4] + (0.04,) + x[5:]) if x[1].role in down and x[6] - x[4] > 1.5 else (i, x) for i, x in faces]
    faces = sorted(faces, key=lambda q: q[1][7])                  # outside first
    keep = cfg.get("roles", {})

    def quad(f, b, at, u0, v0, u1, v1, inner):
        pts = [point(f, at, u, v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        key = (f, round(at, 2), inner)
        if key in pieces and (u1 - u0) >= 0.02:
            r, a, c = pieces[key]
            if u0 >= a - 1e-3 and v0 >= c - 1e-3 and u1 <= a + r.mw + 1e-3 and v1 <= c + r.mh + 1e-3:
                k.quad(pts, r.uv(u0 - a, v0 - c, u1 - a, v1 - c), role=keep.get(b.role, "painted"))
                return
        k.quad(pts, pieces[b.role].uv(), role=keep.get(b.role, "painted"))
    for _, x in faces:
        if not x[7]:
            quad(*x)
    if not far:
        shapes(k, plan, pieces)
        if cfg.get("rooms"):
            k.start_inside()
            for _, x in faces:
                if x[7]:
                    quad(*x)
    else:
        shapes(k, type("P", (), {"cfg": {}, "got": dict(plan.got, beams=[], lathes=[])}), pieces)          # roofs only
    rooms = cfg.get("rooms", ())

    def indoors(q):
        for r in rooms:
            if all(r[2 * i] - 0.005 <= q[i] <= r[2 * i + 1] + 0.005 for i in range(3)):
                return 1.06
        return None
    oh.bake(k, strength=0.25 if far else 0.45, inset=1.2 if far else 0.7, inside=None if far else indoors)
    return k


def repaint(file, today, seed, notes, **cfg):
    got = catch(today)
    plan = Plan(got, cfg)

    def paint(st, png):
        height = cfg.get("sheet", 1024)
        for scale in (1.0, 0.86, 0.74, 0.63, 0.54, 0.46, 0.39, 0.33, 0.28, 0.23):
            s = Sheet(1024, height, ss=2, seed=st["seed"])
            try:
                p = paint_planes(plan, s, cfg, scale)
                s.pack()
            except (ValueError, RuntimeError) as e:
                print("OC_BUILD   sheet at %.2f: %s" % (scale, e))
                continue
            s.save(png)
            return s, p
        raise RuntimeError("the pictures do not fit the sheet")
    oh.houses(file, today, {"": dict(seed=seed)}, paint, lambda s, p, st, far, hits: model(plan, cfg, s, p, far, hits), notes)


# ------------------------------------------------------------------ what people leave about
def hung(cloths):
    """A rail of shirts seen side on."""
    def skin(r, colour):
        r.fill(colour)
        for i, x in enumerate(np.arange(0.0, r.mw, 0.11)):
            r.fill(cloths[(i * 7) % len(cloths)], r.box(x, 0.0 + 0.06 * (i % 3), x + 0.09, r.mh - 0.07))
            r.shade(r.box(x + 0.09, 0, x + 0.11, r.mh), NIGHT, 0.6)
        r.fill("#c8ced2", r.box(0, r.mh - 0.07, r.mw, r.mh - 0.02))
    return skin


def stocked(colours, shelf_high=0.45):
    """Shelves of packets and bottles."""
    def skin(r, colour):
        r.fill(colour)
        r.shade(r.box(0, 0, r.mw, r.mh), NIGHT, 0.25)
        for j, y in enumerate(np.arange(0.1, r.mh - 0.2, shelf_high)):
            r.fill("#e4dfd4", r.box(0, y - 0.05, r.mw, y))
            for i, x in enumerate(np.arange(0.05, r.mw - 0.1, 0.19)):
                r.fill(colours[(i * 3 + j) % len(colours)], r.box(x, y, x + 0.15, y + shelf_high * (0.45 + 0.15 * ((i + j) % 3))))
    return skin


def heads(colours):
    """Blooms packed close."""
    def skin(r, colour):
        r.fill("#33582f")
        for i, x in enumerate(np.arange(0.07, r.mw, 0.13)):
            for j, y in enumerate(np.arange(0.07, r.mh, 0.12)):
                r.fill(colours[(i + j * 2 + i // 3) % len(colours)], r.oval(x + 0.04 * (j % 2), y, 0.065, 0.065))
    return skin


def words(spot, a, y, text, size, ink, plate=None, wide=None):
    """Lettering centred on the house's own (x or z, height), on a board if plate is a colour."""
    r = spot.r
    x, b = spot.at(a, y)
    w = wide or len(text) * size * 0.88 + 0.2
    if plate:
        r.shade(r.box(x - w / 2 + 0.04, b - size * 0.45, x + w / 2 + 0.04, b + size * 1.25), NIGHT, 0.4)
        r.fill(plate, r.box(x - w / 2, b - size * 0.35, x + w / 2, b + size * 1.35))
        r.raised(x - w / 2, b - size * 0.35, x + w / 2, b + size * 1.35, 0.025)
    size = min(size, w * 0.9 / max(1.0, len(text) * 0.86))
    r.letters(text, x, b, size, ink, thick=0.2, thin=0.15, serif=False)


def panel(spot, a0, y0, a1, y1, colour, shade=True):
    r = spot.r
    p, q = spot.at(a0, y0), spot.at(a1, y1)
    x0, x1 = sorted((p[0], q[0]))
    b0, b1 = sorted((p[1], q[1]))
    if shade:
        r.shade(r.box(x0 + 0.05, b0 - 0.05, x1 + 0.05, b1 - 0.02), NIGHT, 0.35)
    r.fill(colour, r.box(x0, b0, x1, b1))
    return x0, b0, x1, b1


def oval(spot, a, y, rx, ry, colour):
    x, b = spot.at(a, y)
    spot.r.fill(colour, spot.r.oval(x, b, rx, ry))


def crates(spot, a, y, n, colour):
    for i in range(n):
        panel(spot, a - 0.3, y + i * 0.26, a + 0.3, y + i * 0.26 + 0.23, colour)
        for j in range(5):
            panel(spot, a - 0.25 + j * 0.11, y + i * 0.26 + 0.14, a - 0.19 + j * 0.11, y + i * 0.26 + 0.25, "#3b6b45", False)


def bins(spot, a, y, n):
    for i in range(n):
        x = a + i * 0.8
        panel(spot, x - 0.33, y, x + 0.33, y + 1.1, ("#3f5a40", "#4a5058", "#3f5a40")[i % 3])
        panel(spot, x - 0.37, y + 1.1, x + 0.37, y + 1.22, "#22262a", False)


def card(spot, a, y, text, paper="#f3ecd6", ink="#8c2f26", size=0.13):
    """A card taped inside a window."""
    w = len(text) * size * 0.9 + 0.14
    x, b = spot.at(a, y)
    r = spot.r
    r.fill(paper, r.box(x - w / 2, b - size * 0.5, x + w / 2, b + size * 1.5))
    r.letters(text, x, b, size, ink, thick=0.2, thin=0.14, serif=False)


def shelf(spot, a0, a1, y, colours, high=0.3, step=0.2):
    """A shelf of small stock."""
    a, i = a0, 0
    while a < a1 - step:
        panel(spot, a, y, a + step * 0.75, y + high * (0.7 + 0.15 * (i % 3)), colours[i % len(colours)], False)
        a += step
        i += 1
    panel(spot, a0 - 0.05, y - 0.05, a1 + 0.05, y, "#6a5a48", False)
