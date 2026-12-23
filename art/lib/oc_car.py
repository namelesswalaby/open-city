"""Painted vehicles: a rounded body from a few measured curves, one picture for all of it, one surface a part.

The worked example is art/borg220.py (walaby's own truck). It goes one step on from the painted saloon
(art/sedan_painted.py on oxgate/car-sedan), because a black car showed two things that one could not do:

  * THE PICTURE'S ALPHA IS THE GLOSS COAT. 1: the car's own paint, glossy. 0: no paint there, and dull: the
    picture's own colour (dust, a panel gap, rubber, cloth). In between: a film of dust over the paint. The game
    multiplies the picture by the paint, so on black paint nothing pale could show without this. core/look.gd
    (PAINT_MASK) reads it. A picture with no alpha reads as 1 everywhere, as before.
  * So one role, "paint", carries body, black trim, chrome, rubber, seats and dash: one surface a part.
    Only what the game lights or breaks by itself is another role: "glass", "headlight", "taillight" and the
    instruments ("marking", "needle").

THE TINT, per face, in the corner colour's alpha, as Iteration 913 has it: BODY 1 takes the paint colour, ROOF 0.5
the roof colour, PLAIN 0 neither (the picture's own colour; its alpha is then only how glossy: chrome 1, cloth 0).
The corner colour's red, green and blue are the shade, baked here by rays (bake()).

Measured in metres, Blender's axes: the vehicle faces -Y, +X is its left, Z up.
"""
import json
import math
import os
import random

import bpy
import mathutils
from mathutils.bvhtree import BVHTree

import oc_build as oc
import oc_painter as op

np = op.np
V = mathutils.Vector
BODY, ROOF, PLAIN = 1.0, 0.5, 0.0
ROLES = ("paint", "glass", "headlight", "taillight", "marking")


def finer(pts, times=1, mirror=False):
    """A bent line with a point put between each pair, on the curve through them (the four-point rule): the corners it had
    stay, and the angle at each is halved. mirror: the line starts on the middle of the car, and carries on the other side."""
    for _ in range(times):
        out, n = [], len(pts)
        for i in range(n - 1):
            a, b, c, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
            if i == 0 and mirror:
                a = (-c[0],) + tuple(c[1:])
            out += [b, tuple((-a[k] + 9 * b[k] + 9 * c[k] - d[k]) / 16 for k in range(len(b)))]
        pts = out + [pts[-1]]
    return pts


def curve(table, v):
    """A line through (at, value) pairs."""
    if v <= table[0][0]:
        return table[0][1]
    for (a, p), (b, q) in zip(table, table[1:]):
        if v <= b:
            return p + (q - p) * (v - a) / (b - a)
    return table[-1][1]


# ---------------------------------------------------------------- painting
def coat(r, mask, value):
    """How much gloss coat is there (1 paint or chrome, 0 bare and dull), by a mask."""
    if not hasattr(r, "gloss"):
        r.gloss = np.zeros((r.ny, r.nx), np.float32)
    m = np.broadcast_to(np.asarray(mask, np.float32), r.gloss.shape)
    r.gloss[:] = r.gloss * (1 - m) + value * m


def dust(r, mask, colour="#8a7a63", most=0.6):
    """A film of dirt over the paint: the picture takes the dirt's colour and the coat thins."""
    m = np.clip(np.broadcast_to(np.asarray(mask, np.float32), (r.ny, r.nx)), 0, 1) * most
    r.fill(colour, np.clip(m * 5, 0, 1))
    r.gloss[:] = r.gloss * (1 - m)


def matt(r, colour, mask=1.0, alpha=1.0, gloss=0.0):
    """Paint something that is not car paint: a gap, rubber, plastic."""
    r.fill(colour, mask, alpha)
    coat(r, np.asarray(mask, np.float32) * alpha, gloss)


def sheen(r, mask, colour="#d5e0ee", amount=0.16):
    """A painted reflection on the gloss coat: a pale glaze that shows on any paint, black too."""
    m = np.clip(np.broadcast_to(np.asarray(mask, np.float32), (r.ny, r.nx)), 0, 1)
    r.fill(colour, m * 0.9)
    r.gloss[:] = r.gloss * (1 - m * amount)


def save(sheet, path, shrink=1):
    """The sheet with its coat in the alpha, as a PNG. shrink=4: a quarter the size, for the far model."""
    if sheet.path is None:
        sheet.path = path
    sheet.pack()
    rgb = sheet.small()
    a = np.zeros((sheet.h, sheet.w), np.float32)
    s, g = sheet.ss, op.GUTTER
    for r in sheet.pieces:
        x, y, w, h = r.rect
        c = getattr(r, "gloss", np.zeros((r.ny, r.nx), np.float32)).reshape(h, s, w, s).mean(axis=(1, 3))
        a[y - g:y + h + g, x - g:x + w + g] = np.pad(c, g, mode="edge")
    out = np.concatenate([rgb, a[..., None]], axis=2)
    if shrink > 1:
        out = out.reshape(sheet.h // shrink, shrink, sheet.w // shrink, shrink, 4).mean(axis=(1, 3))
    else:
        sheet._remember()
    out[..., :3] = np.round(out[..., :3] * 63) / 63
    out[..., 3] = (1 + np.round(out[..., 3] * 14)) / 15           # never 0: a tool that tidies see-through pixels would take their colour
    _write_rgba(path, np.round(np.clip(out, 0, 1) * 255).astype(np.uint8))


def _write_rgba(path, px):
    import struct
    import zlib

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    h, w = px.shape[:2]
    up = px.astype(np.int16)
    up[1:] -= px[:-1].astype(np.int16)
    raw = b"".join(b"\2" + (up[y] & 255).astype(np.uint8).tobytes() for y in range(h))
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def spot(r, mx, my):
    """A place in a piece, in its metres, to a UV."""
    x, y, _, _ = r.uv(mx, my, mx, my)
    return (x / r.sheet.w, 1 - y / r.sheet.h)


def flat(r):
    """A plain piece: any point lands in it somewhere."""
    return lambda p: spot(r, r.mw * (.5 + .35 * math.sin(p[1] * 3 + p[0])), r.mh * (.5 + .35 * math.sin(p[2] * 5 + p[0])))


def across(r, axis_u, axis_v, u0, v0, su=1.0, sv=1.0):
    """The picture laid flat on the model: metre for metre from (u0, v0) along two axes."""
    return lambda p: spot(r, (p[axis_u] - u0) * su, (p[axis_v] - v0) * sv)


# ---------------------------------------------------------------- one part
class Panel:
    """One part: faces by corners in world metres, each with its own place in the picture, role, tint and shade."""

    def __init__(self, name, origin, parent=None, lean=0.0):
        self.name, self.origin, self.parent, self.lean = name, tuple(origin), parent, lean
        self.verts, self.index, self.faces, self.hard = [], {}, [], set()

    def _v(self, p):
        k = tuple(round(c, 4) for c in p)
        if k not in self.index:
            self.index[k] = len(self.verts)
            self.verts.append(tuple(p))
        return self.index[k]

    def warp(self, move):
        """Move every corner made so far: move(x, y, z) gives its new place (a flat grille bowed to the nose's curve)."""
        self.verts = [tuple(move(*p)) for p in self.verts]

    def face(self, pts, out, uv, role="paint", tint=PLAIN, shade=None):
        """pts in order round the face; out: roughly which way it looks; uv: a function of a point, or a list."""
        uvs = [uv(p) for p in pts] if callable(uv) else list(uv)
        n = V()
        for a, b in zip(pts, list(pts[1:]) + [pts[0]]):
            n += V(a).cross(V(b))
        if n.length < 1e-9:
            return
        if n.dot(V(out)) < 0:
            pts, uvs = pts[::-1], uvs[::-1]
        ids = [self._v(p) for p in pts]
        keep = [i for i in range(len(ids)) if ids[i] != ids[i - 1]]
        if len(keep) > 2:
            self.faces.append([[ids[i] for i in keep], [uvs[i] for i in keep], role, tint, shade])

    def grid(self, rows, out, uv, role="paint", tint=PLAIN, shade=None, skip=()):
        for r in range(len(rows) - 1):
            for c in range(len(rows[r]) - 1):
                if (r, c) not in skip:
                    q = [rows[r][c], rows[r][c + 1], rows[r + 1][c + 1], rows[r + 1][c]]
                    self.face(q, out(q) if callable(out) else out, uv, role, tint, shade)

    def slab(self, q, far, uv, role="paint", tint=PLAIN, skip="", shade=None):
        """A box between two four-cornered ends. skip: any of "n" the near end, "f" the far one, "0" to "3" the sides."""
        mid = sum((V(p) for p in list(q) + list(far)), V()) / 8
        sides = {"n": list(q), "f": list(far)}
        for i in range(4):
            j = (i + 1) % 4
            sides[str(i)] = [q[i], q[j], far[j], far[i]]
        for k, f in sides.items():
            if k not in skip:
                self.face(f, sum((V(p) for p in f), V()) / 4 - mid, uv, role, tint, shade)

    def box(self, lo, hi, uv, role="paint", tint=PLAIN, skip="", shade=None):
        """skip: any of "l" (+X) "r" "f" (-Y) "b" "u" "d"."""
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        for k, q, o in (("r", [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-1, 0, 0)), ("l", [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0)),
                        ("f", [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)), ("b", [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)),
                        ("d", [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1)), ("u", [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1))):
            if k not in skip:
                self.face(q, o, uv, role, tint, shade)

    def tube(self, a, b, r0, r1, sides, uv, role="paint", tint=PLAIN, ends="", turn=0.0, squash=1.0):
        """A round bar from a to b."""
        a, b = V(a), V(b)
        z = (b - a).normalized()
        x = (z.cross(V((0, 0, 1))) if abs(z.z) < .9 else V((1, 0, 0)))
        x.normalize()
        y = z.cross(x)
        ring = lambda c, r: [tuple(c + x * math.cos(math.tau * i / sides + turn) * r + y * math.sin(math.tau * i / sides + turn) * r * squash) for i in range(sides)]
        p, q = ring(a, r0), ring(b, r1)
        for i in range(sides):
            j = (i + 1) % sides
            f = [p[i], p[j], q[j], q[i]]
            self.face(f, sum((V(c) for c in f), V()) / 4 - (a + b) / 2, uv, role, tint)
        if "a" in ends:
            self.face(p, -z, uv, role, tint)
        if "b" in ends:
            self.face(q, z, uv, role, tint)

    def pipe(self, path, r, sides, uv, role="paint", tint=PLAIN, ends=True):
        """A round bar along a bent line, mitred at each bend."""
        path = [V(p) for p in path]
        rings = []
        for k, c in enumerate(path):
            a = (c - path[k - 1]).normalized() if k else (path[1] - c).normalized()
            b = (path[k + 1] - c).normalized() if k < len(path) - 1 else a
            z = (a + b).normalized()
            x = z.cross(V((0, 0, 1))).normalized()
            rings.append([tuple(c + (x * math.cos(math.tau * i / sides) / max(.5, z.dot(a)) + x.cross(z) * -math.sin(math.tau * i / sides)) * r) for i in range(sides)])
        for k in range(len(rings) - 1):
            mid = (path[k] + path[k + 1]) / 2
            for i in range(sides):
                j = (i + 1) % sides
                q = [rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]]
                self.face(q, sum((V(p) for p in q), V()) / 4 - mid, uv, role, tint)
        if ends:
            self.face(rings[0], path[0] - path[1], uv, role, tint)
            self.face(rings[-1], path[-1] - path[-2], uv, role, tint)

    def finish(self, mats, sharp=38):
        me = bpy.data.meshes.new(self.name)
        o = self.origin
        me.from_pydata([[p[i] - o[i] for i in range(3)] for p in self.verts], [], [f[0] for f in self.faces])
        roles = [r for r in ROLES if any(f[2] == r for f in self.faces)]
        for r in roles:
            me.materials.append(mats[r])
        uv, col = me.uv_layers.new(name="UVMap"), me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        k = 0
        for poly, (ids, uvs, role, tint, shade) in zip(me.polygons, self.faces):
            poly.material_index, poly.use_smooth = roles.index(role), True
            for i in range(len(ids)):
                s = shade[i] if isinstance(shade, (list, tuple)) else 1.0 if shade is None else shade
                uv.data[k].uv = uvs[i]
                col.data[k].color = (s, s, s, tint)
                k += 1
        me.color_attributes.active_color = col
        me.set_sharp_from_angle(angle=math.radians(sharp))
        self.obj = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(self.obj)
        base = self.parent.origin if self.parent else (0, 0, 0)
        self.obj.location = [o[i] - base[i] for i in range(3)]
        if self.lean:
            self.obj.rotation_euler = (math.radians(self.lean), 0, 0)
        if self.parent:
            self.obj.parent = self.parent.obj
        m = self.obj.modifiers.new("tri", "TRIANGULATE")
        m.keep_custom_normals = True

    def triangles(self):
        return sum(len(f[0]) - 2 for f in self.faces)


def bake(panels, rays=56, reach=1.6, floor=0.22, ground=-0.06, power=0.9, seed=4, casters=None):
    """The shade where parts meet: how much sky each corner sees past every other part, the road counted as a third as
    bright. Written into the faces that were given no shade of their own."""
    vs, fs, solid = [], [], []
    for p in casters or panels:
        if p.lean:
            continue
        off = len(vs)
        vs += [V(v) for v in p.verts]
        fs += [[i + off for i in f[0]] for f in p.faces if f[2] != "glass"]
    tree = BVHTree.FromPolygons(vs, fs)
    rng = random.Random(seed)
    dirs = []
    for i in range(rays):                                   # a sunflower over the half ball, weighted to the middle
        r, a = math.sqrt((i + .5) / rays), i * 2.39996
        dirs.append((r * math.cos(a), r * math.sin(a), math.sqrt(max(0, 1 - r * r))))
    for p in panels:
        kept = {}
        for f in p.faces:
            if f[4] is not None or f[2] == "glass":
                continue
            pts = [V(p.verts[i]) for i in f[0]]
            n = V()
            for a, b in zip(pts, pts[1:] + pts[:1]):
                n += a.cross(b)
            n.normalize()
            mid = sum(pts, V()) / len(pts)
            t = n.orthogonal().normalized()
            b = n.cross(t)
            out = []
            for i, at in zip(f[0], pts):
                key = (i, round(n.x, 1), round(n.y, 1), round(n.z, 1))
                if key not in kept:
                    start = at + (mid - at) * .06 + n * .006
                    lit = 0.0
                    for dx, dy, dz in dirs:
                        d = t * dx + b * dy + n * dz
                        hit = tree.ray_cast(start, d, reach)
                        if hit[0] is not None:
                            lit += min(1.0, hit[3] / reach) ** 1.5 * .7
                        elif d.z < -.05:
                            lit += .42
                        else:
                            lit += 1.0
                    kept[key] = floor + (1 - floor) * min(1.0, lit / rays * 1.12) ** power
                out.append(kept[key])
            f[4] = out


# ---------------------------------------------------------------- out
def materials(sheet, png, name, rough=None):
    im = bpy.data.images.load(png)
    im.name = name + "_sheet"
    im.alpha_mode = "CHANNEL_PACKED"                  # its alpha is the gloss coat, not see-through: the colour under it is kept
    out = {}
    for role, r in (("paint", .12), ("headlight", .12), ("taillight", .12), ("marking", .5)):
        out[role] = op.painted_material(role, im)
        out[role].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = (rough or {}).get(role, r)
    out["glass"] = oc.mat("glass", "#8fb4c8", rough=.1)
    return out


def write(name, panels, mats, root, notes):
    for p in panels:
        p.finish(mats)
    rec = op.export_painted(name, root, notes)
    pts = [v for p in panels for v in p.verts]
    rec["size_m"] = [round(max(v[i] for v in pts) - min(v[i] for v in pts), 3) for i in range(3)]
    rec["tint_mask"] = "corner colour alpha: 1 paint colour, 0.5 roof colour, 0 untinted (role paint only); picture alpha: 1 gloss coat, 0 bare and dull"
    rec["parts"] = [{"name": p.name, "hangs_from": p.parent.name if p.parent else None, "joint_m": [round(c, 3) for c in p.origin], "lean_deg": p.lean,
                     "triangles": p.triangles(), "roles": [m.name for m in p.obj.data.materials]} for p in panels]
    with open(os.path.join(root, "art", "data", name + ".json"), "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=2)
    return rec


# ---------------------------------------------------------------- a look at it without the game
def show(panels, sheet_png, shots, folder, prefix, paint="#0b0c0f", roof=None, clay=False, size=(1280, 720), samples=10):
    """Pictures from Blender (Cycles, four processor threads, a plain sky): the shape in clay, or the paint as the game's
    shader mixes it. For work in progress only: a look is judged in the game."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "CPU", samples, True
    sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ.get("OC_THREADS", "6"))
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("sky")
    w.use_nodes = True
    sc.world = w
    nt = w.node_tree
    bg = nt.nodes["Background"]
    co, sep, rmp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(co.outputs["Generated"], sep.inputs[0])
    mp = nt.nodes.new("ShaderNodeMapRange")
    mp.inputs["From Min"].default_value = -1
    nt.links.new(sep.outputs["Z"], mp.inputs["Value"])
    nt.links.new(mp.outputs[0], rmp.inputs[0])
    e = rmp.color_ramp.elements
    e[0].position, e[0].color = .48, (.10, .10, .095, 1)
    e[1].position, e[1].color = 1, (.16, .30, .62, 1)
    k = e.new(.505)
    k.color = (.62, .70, .78, 1)
    nt.links.new(rmp.outputs[0], bg.inputs["Color"])
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle = 3.0, .02
    sun.rotation_euler = (math.radians(48), 0, math.radians(35))
    sc.collection.objects.link(sun)
    g = bpy.data.meshes.new("road")
    g.from_pydata([(-40, -40, -.06), (40, -40, -.06), (40, 40, -.06), (-40, 40, -.06)], [], [(0, 1, 2, 3)])
    go = bpy.data.objects.new("road", g)
    rm = bpy.data.materials.new("road")
    rm.use_nodes = True
    rm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.16, .16, .155, 1)
    rm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .95
    g.materials.append(rm)
    sc.collection.objects.link(go)
    lin = lambda h: tuple(oc._linear(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)) + (1,)

    def made(name, col, rough):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = col, rough
        return m, m.node_tree, b
    swap = {}
    if clay:
        for role, c, r in (("paint", (.42, .42, .43, 1), .45), ("glass", (.05, .07, .09, 1), .08), ("headlight", (.60, .64, .68, 1), .12), ("taillight", (.5, .06, .05, 1), .2), ("marking", (.8,) * 3 + (1,), .5), ("needle", (.1, .3, 1, 1), .5)):
            swap[role] = made("clay_" + role, c, r)[0]
    else:
        im = bpy.data.images.load(sheet_png)
        for role in ("paint", "headlight", "taillight", "marking"):
            m, t, b = made("shown_" + role, (1, 1, 1, 1), .16)
            i, c = t.nodes.new("ShaderNodeTexImage"), t.nodes.new("ShaderNodeVertexColor")
            i.image, c.layer_name = im, "Color"
            im.alpha_mode = "CHANNEL_PACKED"

            def mixed(f, a, z, kind="MIX"):
                x = t.nodes.new("ShaderNodeMix")
                x.data_type, x.blend_type = "RGBA", kind
                for s, v in (("Factor", f), ("A", a), ("B", z)):
                    if hasattr(v, "links"):
                        t.links.new(v, x.inputs[0 if s == "Factor" else 6 if s == "A" else 7])
                    else:
                        x.inputs[0 if s == "Factor" else 6 if s == "A" else 7].default_value = v
                return x.outputs[2]

            def over(v, lim):
                x = t.nodes.new("ShaderNodeMath")
                x.operation = "GREATER_THAN"
                t.links.new(v, x.inputs[0])
                x.inputs[1].default_value = lim
                return x.outputs[0]
            col = i.outputs["Color"]
            if role == "paint":
                own = mixed(over(c.outputs["Alpha"], .75), mixed(over(c.outputs["Alpha"], .25), (1, 1, 1, 1), lin(roof or paint)), lin(paint))
                col = mixed(1.0, col, mixed(i.outputs["Alpha"], (1, 1, 1, 1), own), "MULTIPLY")
                r = t.nodes.new("ShaderNodeMapRange")
                r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = .82, .12
                t.links.new(i.outputs["Alpha"], r.inputs["Value"])
                t.links.new(r.outputs[0], b.inputs["Roughness"])
            t.links.new(mixed(1.0, col, c.outputs["Color"], "MULTIPLY"), b.inputs["Base Color"])
            swap[role] = m
        gl = bpy.data.materials.new("shown_glass")
        gl.use_nodes = True
        t = gl.node_tree
        b = t.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Alpha"].default_value = (.03, .04, .05, 1), .03, .45
        swap["glass"] = gl
    for p in panels:
        for s in p.obj.material_slots:
            if s.material.name in swap:
                s.material = swap[s.material.name]
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.clip_start = .02
    for name, at, look, lens in shots:
        cam.location, cam.data.lens = at, lens
        cam.rotation_euler = (V(look) - V(at)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(folder, "%s_%s.png" % (prefix, name))
        bpy.ops.render.render(write_still=True)
        print("OC_BUILD   shown %s" % name)
    if os.environ.get("OC_OUTLINE"):                                             # the same views as a black outline on white: does the edge curve?
        ink = bpy.data.materials.new("ink")
        ink.use_nodes = True
        t = ink.node_tree
        t.nodes.remove(t.nodes["Principled BSDF"])
        em = t.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value, em.inputs["Strength"].default_value = (0, 0, 0, 1), 0
        t.links.new(em.outputs[0], t.nodes["Material Output"].inputs["Surface"])
        for p in panels:
            for s in p.obj.material_slots:
                s.material = ink
        go.hide_render = sun.hide_render = True
        for l in list(bg.inputs["Color"].links):
            nt.links.remove(l)
        bg.inputs["Color"].default_value = (1, 1, 1, 1)
        sc.cycles.samples, sc.cycles.use_denoising = 4, False
        for name, at, look, lens in shots:
            cam.location, cam.data.lens = at, lens
            cam.rotation_euler = (V(look) - V(at)).to_track_quat("-Z", "Y").to_euler()
            sc.render.filepath = os.path.join(folder, "outline_%s.png" % name)
            bpy.ops.render.render(write_still=True)
            print("OC_BUILD   outline %s" % name)
