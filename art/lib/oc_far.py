"""The far level of a building: `<name>_far`, drawn past a distance in place of the near model
(art/MODELLING.md, rules 5 and 6; station_open_far was the first).

A far script says the building's masses by hand, in the game's axes (x to the east, y up, z to the
south, the near model's own zero), and this does the rest:

    f = Far("oxgate_x")                                 # reads mods/base/models/oxgate_x.glb
    f.box(x0, x1, z0, z1, y0, y1, "brick", top="roof")  # a mass: four walls and a top, no underside
    f.gable(x0, x1, z0, z1, eave, ridge, "roof", along="x", ends="brick")
    f.done("what it is")

One surface, one small image. The image is painted from the near model itself: from every point of
every face a ray goes in to the near model, and the colour of what it meets is what is painted. So
the windows, doors, bands and signs stand where they stand near, nothing is copied by hand, and the
two cannot drift apart: change the near model, run its far script again. No photograph, no other file.

Night: the windows that are lit are painted with an alpha of LAMP (0.6), all else is 1. A shader that
knows it adds the lamp's light there after dark ((1 - alpha) / 0.4); one that does not sees no change,
since nothing here is see-through. Which are lit is this script's own throw, about LIT of them.

A near model that is painted itself (art/lib/oc_painter.py) is read the same way: its image times the shade in its corners.

What the game needs before it can draw these as painted: core/look.gd (_converted) makes a material
of a model's one colour and leaves its image out.
"""
import json
import math
import os
import random
import struct
import tempfile
import zlib

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import oc_build as oc

FROM = 160.0                        # metres: where station_open.tscn, the first to do it, changes over
GLASS = (0.14, 0.20, 0.24)          # the panes' colour by day as Oxgate's scenes give it to night_glass.gd (not the model's own)
LIT, LAMP = 0.42, 0.6
EDGE = 3                            # dots of its own edge round every piece, so its neighbour does not bleed in when the image shrinks
RAYS = 3                            # so many rays across a dot of the image, squared
INSIDE, SHADE = 45.0, 0.5          # how far in through an open doorway is looked, and how much darker that is painted
WELD = 1e-3
_COMP = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}
_WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def srgb(c):
    return tuple(12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055 for v in c[:3])


def read_near(name):
    """What is seen of the near model: {role: colour (linear)}, {role: [triangle, ...]}, its surfaces."""
    data = open(os.path.join(oc.ROOT, "mods", "base", "models", name + ".glb"), "rb").read()
    size = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20 + size])
    blob = data[20 + size + 8:]

    def get(i):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        n, w = a["count"], _WIDE[a["type"]]
        at = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        flat = struct.unpack_from("<%d%s" % (n * w, _COMP[a["componentType"]]), blob, at)
        if a.get("normalized"):
            flat = [v / {"B": 255.0, "H": 65535.0}[_COMP[a["componentType"]]] for v in flat]
        return flat if w == 1 else [flat[k:k + w] for k in range(0, n * w, w)]

    images = [_shrunk(blob[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]) for v in
              (doc["bufferViews"][i["bufferView"]] for i in doc.get("images", []))]
    colours, tris, skins, surfaces = {}, {}, {}, 0
    for node in doc["nodes"]:
        if "mesh" not in node or "colonly" in node["name"]:
            continue
        t = node.get("translation", (0, 0, 0))
        for prim in doc["meshes"][node["mesh"]]["primitives"]:
            m = doc["materials"][prim["material"]]
            surfaces += 1
            colours[m["name"]] = m.get("pbrMetallicRoughness", {}).get("baseColorFactor", (1, 1, 1, 1))
            index = get(prim["indices"])
            p = [tuple(c[i] + t[i] for i in range(3)) for c in get(prim["attributes"]["POSITION"])]
            tris.setdefault(m["name"], []).extend((p[index[k]], p[index[k + 1]], p[index[k + 2]]) for k in range(0, len(index), 3))
            image = m.get("pbrMetallicRoughness", {}).get("baseColorTexture")
            uv = get(prim["attributes"]["TEXCOORD_0"]) if image else None
            shade = get(prim["attributes"]["COLOR_0"]) if "COLOR_0" in prim["attributes"] else [(1.0, 1.0, 1.0)] * len(p)
            picture = images[doc["textures"][image["index"]]["source"]] if image else None
            skins.setdefault(m["name"], []).extend((picture, [uv[index[k + i]] for i in range(3)], [shade[index[k + i]][:3] for i in range(3)]) if image else None
                                                   for k in range(0, len(index), 3))
    return colours, tris, skins, surfaces


def _shrunk(png, by=2):
    """An image out of a .glb as rows from the top, linear, each `by` x `by` dots made one."""
    path = os.path.join(tempfile.mkdtemp(), "near.png")
    with open(path, "wb") as f:
        f.write(png)
    i = bpy.data.images.load(path)
    i.colorspace_settings.name = "Non-Color"
    w, h = i.size
    a = np.array(i.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3]
    bpy.data.images.remove(i)
    os.remove(path)
    a = a[:h - h % by, :w - w % by].reshape(h // by, by, w // by, by, 3).mean(axis=(1, 3))
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def _painted(skin, t, at):
    """The colour of a painted triangle at a place on it."""
    picture, uv, shade = skin
    a, b, c = (np.array(p) for p in t)
    v0, v1, v2 = b - a, c - a, np.array(at) - a
    d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
    d = d00 * d11 - d01 * d01 or 1.0
    v = (d11 * d20 - d01 * d21) / d
    w = (d00 * d21 - d01 * d20) / d
    k = (1 - v - w, v, w)
    x, y = (sum(k[i] * uv[i][j] for i in range(3)) for j in (0, 1))
    h, wide = picture.shape[:2]
    p = picture[min(h - 1, max(0, int(y * h))), int(x * wide) % wide]
    return srgb([max(0.0, float(p[j] * sum(k[i] * shade[i][j] for i in range(3)))) for j in range(3)])


def pieces(tris):
    """For each triangle the number of the piece it is of (those that share corners), and how many there are."""
    up = {}

    def find(a):
        while up[a] != a:
            up[a] = up[up[a]]
            a = up[a]
        return a

    keys = [[tuple(round(c / WELD) for c in p) for p in t] for t in tris]
    for ks in keys:
        for k in ks:
            up.setdefault(k, k)
        up[find(ks[0])] = find(ks[1])
        up[find(ks[1])] = find(ks[2])
    names = {}
    return [names.setdefault(find(ks[0]), len(names)) for ks in keys], len(names)


def write_png(path, a):
    """An RGBA image (rows from the top, 0 to 255)."""
    def chunk(tag, d):
        return struct.pack(">I", len(d)) + tag + d + struct.pack(">I", zlib.crc32(tag + d) & 0xffffffff)
    h, w = a.shape[:2]
    rows = a.reshape(h, w * 4)
    before = np.vstack([np.zeros((1, w * 4), np.uint8), rows[:-1]])
    raw = b"".join(b"\2" + r.tobytes() for r in (rows - before))
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


class _Part(oc.Part):
    """A Part whose faces were all given the right way round, so nothing guesses for it (Blender's
    own turning of normals cannot tell which side of a lone flat face is its front)."""

    def finish(self):
        bmesh.ops.triangulate(self.bm, faces=self.bm.faces[:])
        self.bm.to_mesh(self.mesh)
        self.bm.free()
        self.mesh.update()
        return self


class Far:
    def __init__(self, name, seed=1):
        oc.reset()
        self.name, self.seed = name, seed
        self.colours, self.tris, self.skins, self.near_surfaces = read_near(name)
        self.near_tris = sum(len(t) for t in self.tris.values())
        self.masses, self.faces = [], []

    # -- shapes -------------------------------------------------------------------------------

    def face(self, points, role, away=None, facing=None, of=-1, out=1.0, deep=1.6):
        """One flat face through points (x, y, z). It fronts away from the point `away`, or along `facing`.
        role: its colour where the near model has nothing there. out, deep: how far in front of it and behind
        it the near model is looked for."""
        clean = []
        for p in points:
            if not clean or math.dist(p, clean[-1]) > 1e-4:
                clean.append(p)
        if len(clean) > 1 and math.dist(clean[0], clean[-1]) <= 1e-4:
            clean.pop()
        if len(clean) < 3:
            return
        n = Vector((0.0, 0.0, 0.0))
        for p, q in zip(clean, clean[1:] + clean[:1]):
            for i in range(3):
                j, k = (i + 1) % 3, (i + 2) % 3
                n[i] += (p[j] - q[j]) * (p[k] + q[k])
        n.normalize()
        mid = [sum(p[i] for p in clean) / len(clean) for i in range(3)]
        want = facing or [mid[i] - away[i] for i in range(3)]
        if sum(a * b for a, b in zip(n, want)) < 0:
            clean.reverse()
            n = -n
        self.faces.append((clean, n, role, of, out, deep))

    def mass(self, outline, y0, y1, role, top=None, tops=None, skip=(), under=False, **ray):
        """An upright mass of any convex outline [(x, z), ...] (clockwise from above: east, south, west,
        north) from y0 to y1. top: the role of its top (False: no top). tops: a height for each corner.
        skip: the numbers of walls left out; under: draw its underside."""
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1])) < 0:
            raise ValueError("mass: give the outline clockwise seen from above")
        n = len(outline)
        hi = tops or [y1] * n
        mid = (sum(p[0] for p in outline) / n, (y0 + sum(hi) / n) / 2, sum(p[1] for p in outline) / n)
        self.masses.append((outline, y0, min(hi)))
        of = len(self.masses) - 1
        for i in range(n):
            j = (i + 1) % n
            a, b = outline[i], outline[j]
            if i not in skip:
                self.face([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], hi[j], b[1]), (a[0], hi[i], a[1])], role, away=mid, of=of, **ray)
        if top is not False:
            self.face([(p[0], h, p[1]) for p, h in zip(outline, hi)], top or role, facing=(0, 1, 0), of=of, **ray)
        if under:
            self.face([(p[0], y0, p[1]) for p in outline], role, facing=(0, -1, 0), of=of, **ray)

    def box(self, x0, x1, z0, z1, y0, y1, role, top=None, skip="", tops=None, **more):
        """A mass square to the axes. skip names the walls left out by where they look: "n" (-z), "e" (+x),
        "s" (+z), "w" (-x). tops: (nw, ne, se, sw) heights."""
        self.mass([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, role, top=top, tops=tops, skip=["nesw".index(c) for c in skip], **more)

    def gable(self, x0, x1, z0, z1, eave, ridge, role, along="x", ends=None, hip=0.0, at=None, only=None, **ray):
        """A pitched roof on nothing: its two slopes and two ends. hip: how far in from each end the ridge
        stops (0: upright gable ends, in the role `ends`), one number or one for each end. at: where the ridge
        stands across (the middle if None). only: a height the slopes stop at (a mansard's flat top), as a share of the rise."""
        h0, h1 = hip if isinstance(hip, tuple) else (hip, hip)
        c = ((z0 + z1) / 2 if along == "x" else (x0 + x1) / 2) if at is None else at
        if along == "x":
            r0, r1 = (x0 + h0, ridge, c), (x1 - h1, ridge, c)
            a, b, d, e = (x0, eave, z0), (x1, eave, z0), (x1, eave, z1), (x0, eave, z1)
        else:
            r0, r1 = (c, ridge, z0 + h0), (c, ridge, z1 - h1)
            a, b, d, e = (x0, eave, z0), (x0, eave, z1), (x1, eave, z1), (x1, eave, z0)
        mid = ((x0 + x1) / 2, eave, (z0 + z1) / 2)
        for points, r in (([a, b, r1, r0], role), ([e, d, r1, r0], role), ([a, e, r0], role if h0 else ends or role), ([b, d, r1], role if h1 else ends or role)):
            self.face(points, r, away=mid, **ray)

    def frustum(self, lo, hi, y0, y1, role, top=None, **ray):
        """Sloping sides between two outlines of the same number of corners (a mansard, a spire's foot, a dome's
        ring). hi may be one point (x, z): a pyramid. top: the role of a flat top (None: none)."""
        n = len(lo)
        if isinstance(hi[0], (int, float)):
            hi = [hi] * n
        mid = (sum(p[0] for p in lo) / n, y0 - 1.0, sum(p[1] for p in lo) / n)
        for i in range(n):
            j = (i + 1) % n
            self.face([(lo[i][0], y0, lo[i][1]), (lo[j][0], y0, lo[j][1]), (hi[j][0], y1, hi[j][1]), (hi[i][0], y1, hi[i][1])], role, away=mid, **ray)
        if top:
            self.face([(p[0], y1, p[1]) for p in hi], top, facing=(0, 1, 0), **ray)

    def tree(self, x, z, radius, y0, y1, role="leaves", sides=6, wide=0.45):
        """A round crown: two cones foot to foot, widest at the share `wide` of its height."""
        ring, mid = self.ring(x, z, radius, sides), y0 + (y1 - y0) * wide
        self.frustum(ring, (x, z), mid, y1, role)
        for a, b in zip(ring, ring[1:] + ring[:1]):
            self.face([(a[0], mid, a[1]), (b[0], mid, b[1]), (x, y0, z)], role, away=(x, mid, z))

    @staticmethod
    def ring(x, z, radius, sides=8, turn=0.5):
        """The corners of a drum, clockwise from above."""
        return [(x + radius * math.cos(math.tau * (i + turn) / sides), z + radius * math.sin(math.tau * (i + turn) / sides)) for i in range(sides)]

    @staticmethod
    def rect(x0, x1, z0, z1):
        return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]

    def ground(self, x0, x1, z0, z1, y, role):
        """A flat piece of paving."""
        self.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], role, facing=(0, 1, 0))

    # -- the image ----------------------------------------------------------------------------

    def _inside(self, x, y, z, but):
        for i, (outline, y0, y1) in enumerate(self.masses):
            if i != but and y0 - 0.02 <= y <= y1 + 0.02 and all(
                    (b[0] - a[0]) * (z - a[1]) - (b[1] - a[1]) * (x - a[0]) > -1e-6 for a, b in zip(outline, outline[1:] + outline[:1])):
                return True
        return False

    def _hidden(self, points, n, of):
        """A face that stands wholly inside or against another mass."""
        mid = [sum(p[i] for p in points) / len(points) for i in range(3)]
        for s in (0.02, 0.5, 0.98):                       # rings of places from the middle out
            for p, q in zip(points, points[1:] + points[:1]):
                for t in (0.0, 0.33, 0.67):
                    at = [mid[i] + (p[i] + (q[i] - p[i]) * t - mid[i]) * s + n[i] * 0.03 for i in range(3)]
                    if not self._inside(*at, but=of):
                        return False
        return True

    @staticmethod
    def _pack(sizes, wide, high):
        """Places for the pieces on shelves, tallest first; None if they do not fit."""
        x = y = shelf = 0
        at = [None] * len(sizes)
        for i in sorted(range(len(sizes)), key=lambda i: (-sizes[i][1], -sizes[i][0])):
            w, h = sizes[i]
            if w > wide:
                return None
            if x + w > wide:
                x, y, shelf = 0, y + shelf, 0
            if y + h > high:
                return None
            at[i] = (x, y)
            x += w
            shelf = max(shelf, h)
        return at

    def _paint(self, faces, side, most):
        """The image, and for each face the place of its corners on it."""
        flat = []
        for points, n, role, of, out, deep in faces:
            up = Vector((0, 1, 0)) if abs(n.y) < 0.95 else Vector((0, 0, -1))
            across = up.cross(n).normalized()
            up = n.cross(across)
            q = [(Vector(p).dot(across), Vector(p).dot(up)) for p in points]
            u0, v0 = min(p[0] for p in q), min(p[1] for p in q)
            flat.append((across, up, u0, v0, max(p[0] for p in q) - u0, max(p[1] for p in q) - v0, q))
        scale = most
        while True:                                       # the most dots a metre that fit
            sizes = [(max(1, math.ceil(f[4] * scale)) + 2 * EDGE, max(1, math.ceil(f[5] * scale)) + 2 * EDGE) for f in flat]
            at = self._pack(sizes, side, side)
            if at:
                break
            scale *= 0.97
        verts, corners, tri_role, glow, skins, near = [], [], [], [], [], []
        throw = random.Random("%s %d" % (self.name, self.seed))
        for role, ts in self.tris.items():
            if role == "glass":
                number, count = pieces(ts)
                lit = [throw.random() < LIT for _ in range(count)]
            for k, t in enumerate(ts):
                m = len(verts)
                verts += [Vector(p) for p in t]
                corners.append((m, m + 1, m + 2))
                tri_role.append(role)
                skins.append(self.skins[role][k])
                near.append(t)
                glow.append(LAMP if role == "glass" and lit[number[k]] else 1.0)
        tree = BVHTree.FromPolygons(verts, corners)
        colour = {r: (GLASS if r == "glass" else srgb(c)) for r, c in self.colours.items()}
        paint = [colour[r] + (g,) for r, g in zip(tri_role, glow)]

        def look(k, at):
            return paint[k] if skins[k] is None else _painted(skins[k], near[k], at) + (glow[k],)
        image = np.zeros((side, side, 4), np.float32)
        done = np.zeros((side, side), bool)
        missed = total = 0
        uvs = []
        for (points, n, role, of, out, deep), (across, up, u0, v0, w, h, q), (pw, ph), (px, py) in zip(faces, flat, sizes, at):
            nu, nv = pw - 2 * EDGE, ph - 2 * EDGE
            base = across * u0 + up * v0 + n * (Vector(points[0]).dot(n) + out)
            du, dv = across * (w / nu / RAYS), up * (h / nv / RAYS)
            into, reach = -n, out + deep
            got = np.zeros((nv, nu, 4), np.float32)
            hits = np.zeros((nv, nu), np.float32)
            for j in range(nv * RAYS):
                row = base + dv * (j + 0.5) + du * 0.5
                for i in range(nu * RAYS):
                    where, _, k, _ = tree.ray_cast(row + du * i, into, reach)
                    if k is None and abs(n.y) < 0.5:      # an opening (a door standing open): the inside, in its own shade
                        where, _, k, _ = tree.ray_cast(row + du * i + into * reach, into, INSIDE)
                        if k is not None:
                            got[j // RAYS, i // RAYS] += [c * SHADE for c in look(k, where)[:3]] + [1.0]
                            hits[j // RAYS, i // RAYS] += 1
                    elif k is not None:
                        got[j // RAYS, i // RAYS] += look(k, where)
                        hits[j // RAYS, i // RAYS] += 1
            ok = hits > 0
            total += ok.size
            missed += ok.size - int(ok.sum())
            got[ok] /= hits[ok][:, None]
            got[~ok] = colour.get(role, (0.0, 0.0, 0.0)) + (1.0,) if role in colour or not ok.any() else np.append(got[ok][:, :3].mean(axis=0), 1.0)
            full = np.pad(got, ((EDGE, EDGE), (EDGE, EDGE), (0, 0)), mode="edge")      # an edge of its own, so its neighbour does not bleed in
            image[py:py + ph, px:px + pw] = full
            done[py:py + ph, px:px + pw] = True
            uvs.append([((px + EDGE + (a - u0) / max(w, 1e-6) * nu) / side, (py + EDGE + (b - v0) / max(h, 1e-6) * nv) / side) for a, b in q])
        image[~done] = np.append(image[done][:, :3].mean(axis=0), 1.0)     # (what is left over: the mean, for the small copies of the image)
        print("OC_FAR %s: image %d, %.1f dots a metre, %.0f%% of it used, %.1f%% met nothing" % (self.name, side, scale, 100 * done.mean(), 100.0 * missed / total))
        image = np.clip(image, 0, 1) * 255
        image[..., :3] = np.round(image[..., :3] / 6) * 6                  # (steps too small to see, a file a third the size)
        return np.clip(image + 0.5, 0, 255).astype(np.uint8)[::-1], uvs, scale

    def done(self, notes, side=512, most=6.0):
        """Paint and write mods/base/models/<name>_far.glb, its record and its two pictures. side: the image's
        dots across; most: never more dots a metre than this (a metre is 5 dots of a 1080-line screen at 160 m)."""
        faces = [f for f in self.faces if not self._hidden(f[0], f[1], f[3])]
        image, uvs, scale = self._paint(faces, side, most)
        far = self.name + "_far"
        part = _Part(far)
        layer = part.bm.loops.layers.uv.new("UVMap")
        path = os.path.join(tempfile.mkdtemp(), far + ".png")
        write_png(path, image)
        m = bpy.data.materials.new("painted")
        m.use_nodes = True
        node = m.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(path)
        node.image.name = "paint"
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        m.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.9
        bsdf.inputs["Metallic"].default_value = 0.0
        slot = part._slot(m)
        for (points, n, role, of, out, deep), uv in zip(faces, uvs):
            f = part.bm.faces.new([part._v(p[0], -p[2], p[1]) for p in points])
            f.material_index = slot
            for loop, c in zip(f.loops, uv):
                loop[layer].uv = c
        part.finish()
        glb = os.path.join(oc.ROOT, "mods", "base", "models", far + ".glb")
        bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", export_yup=True, export_apply=True, export_materials="EXPORT",
                                  export_normals=True, export_texcoords=True, export_image_format="AUTO", export_animations=False,
                                  export_cameras=False, export_lights=False)
        co = [v.co for v in part.mesh.vertices]
        lo, hi = [min(c[i] for c in co) for i in range(3)], [max(c[i] for c in co) for i in range(3)]
        count = len(part.mesh.polygons)
        size = [round(b - a, 3) for a, b in zip(lo, hi)]
        record = {"model": far, "file": "mods/base/models/%s.glb" % far, "bytes": os.path.getsize(glb), "blender": bpy.app.version_string,
                  "triangles": count, "near_triangles": self.near_tris, "near_surfaces": self.near_surfaces, "size_m": size, "roles": ["painted"],
                  "image": {"size": [side, side], "png_bytes": os.path.getsize(path), "dots_a_metre": round(scale, 2)},
                  "notes": "%s Drawn only, past %d m, in place of %s, whose zero it shares; no solid, no inside. One image, painted from the near model; "
                           "alpha %.1f marks a window lit at night." % (notes, FROM, self.name, LAMP),
                  "markers": [], "parts": [{"name": far, "hangs_from": None, "joint_m": [0, 0, 0], "lean_deg": 0.0, "triangles": count, "roles": ["painted"]}]}
        with open(os.path.join(oc.ROOT, "art", "data", far + ".json"), "w", encoding="utf-8") as f:
            json.dump(record, f, indent=2)
        print("OC_BUILD %s: %d to %d triangles, %d to 1 surfaces, %d bytes" % (far, self.near_tris, count, self.near_surfaces, record["bytes"]))
        m.node_tree.nodes.active = node
        shading = bpy.context.scene.display.shading
        # (oc.preview asks for the materials' colours: these are in the image)
        bpy.app.handlers.render_pre.append(lambda *_: setattr(shading, "color_type", "TEXTURE"))
        oc.preview(far, size, middle=tuple((a + b) / 2 for a, b in zip(lo, hi)))
        os.remove(path)
        return record
