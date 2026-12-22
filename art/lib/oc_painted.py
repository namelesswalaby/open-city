"""A house somebody can walk into with its outside painted: geometry for what a player touches, one image for what they only
see (art/MODELLING.md, rule 5). The same calls as oc_home.Home, whose furniture, steps, rails and walk it uses.

    h = Painted("oxgate_country_split_level", {...colours...}, {"siding": ("battens", 0.3), "brick": "brick", "roof": "shingle"}, seed=1972)

The second list says how a colour is painted when it covers a wall, a roof or a floor (oc_paint._skin has the kinds). Every
other colour becomes a square in the same image, so a house is two surfaces: "painted" and "glass". A window is painted on
the wall; one a room looks out of is a real hole with a pane (win(..., hole=False) for those upstairs and in shut rooms).
done() also writes <name>_far: the outline alone, one surface, a quarter of the image.
"""
import json
import math
import os

import bpy
import numpy as np
import oc_build as oc
import oc_paint
from oc_game import bl, wall_pieces
from oc_home import Home, door, win  # noqa: F401  (a script takes all three from here)

WOODS = ("wood", "timber", "deck", "floor", "cabinet", "door", "door_in")


class Painted(Home):
    def __init__(self, name, colours=None, hows=None, seed=1, size=1024, far_size=256):
        self.tags, self.planes, self.chips = {}, {}, {}
        self.temp, self.quads, self.far = {}, [], []
        super().__init__(name, colours, lean=True)
        self.same = {}
        self.hows, self.seed, self.size, self.far_size = hows or {}, seed, size, far_size
        self.paint, self.glass = oc.mat("painted", "#ffffff"), oc.mat("glass", self.colours["glass"], rough=0.2)
        self.first = self.paint

    # -- colours and pictures --------------------------------------------------------------------------------------------
    def mat(self, role):
        if not isinstance(role, str):
            return role
        if role == "glass" and hasattr(self, "glass"):
            return self.glass
        if role not in self.temp:
            m = self.temp[role] = bpy.data.materials.new("chip " + role)
            self.chips[m.name] = (self.colours[role], "wood" if role in WOODS else "plain")
        return self.temp[role]

    def picture(self, o, u, v, w, hh, role, **k):
        """A flat piece with a picture of its own: use what comes back as a role."""
        m = bpy.data.materials.new("plane %d" % len(self.planes))
        self.planes[m.name] = oc_paint.Plane(o, u, v, w, hh, self.hows.get(role, "plain"), self.colours[role], **k)
        return m

    def quad(self, pts, role, towards, far=False):
        """One flat face, seen from the side `towards` points to."""
        self.quads.append((pts, self.mat(role), towards))
        if far:
            self.far.append((pts, self.mat(role)))

    def b(self, x0, x1, y0, y1, z0, z1, role, solid=True, seen=True, far=False):
        super().b(x0, x1, y0, y1, z0, z1, role, solid=solid, seen=seen)
        if far:
            m, x0, x1, z0, z1 = self.mat(role), min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
            y0 = max(y0, -0.3)
            c = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
            for p, q in zip(c, c[1:] + c[:1]):
                self.far.append(([(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])], m))
            self.far.append(([(x, y1, z) for x, z in c], m))

    # -- walls -------------------------------------------------------------------------------------------------------------
    def wall(self, along, at, out, a, b, y0, y1, openings=(), skin="siding", inside="plaster", thick=0.2, casing="trim", foot=None, marks=(), ends=0.0,
             shade=0.6, grime=0.5, far=True, **_):
        """As Home.wall. foot: (role, y), a foundation painted up to y; marks: painted patches (u0, u1, y0, y1, role[, strength]);
        ends: how wide a corner board is painted at each end."""
        gaps, windows, doors = [], [], []
        for o in openings:
            o["casing_role"] = o.get("casing", casing)
            if o["kind"] == "door":
                o["sill"] = self.floor_y if o["sill"] is None else o["sill"]
                o["head"] = o["sill"] + 2.2 if o["head"] is None else o["head"]
            if o.get("hole", True):
                gaps.append((o["mid"], o["width"], o["sill"], o["head"]))
            d = dict(o, casing=self.colours[o["casing_role"]], shutter=self.colours[o.get("shutter", "door")])
            if o.get("panel"):
                d["panel"] = self.colours[o["panel"]]
            (windows if o["kind"] == "win" else doors).append(d)
        face = at + out * thick / 2
        pic = skin
        if skin in self.hows:
            o3, u3 = ((a, y0, face), (1, 0, 0)) if along == "x" else ((face, y0, a), (0, 0, 1))
            ms = ([(a - 1, b + 1, y0 - 1, foot[1], self.colours[foot[0]], 0.93)] if foot else []) + [(m[0], m[1], m[2], m[3], self.colours[m[4]]) + tuple(m[5:]) for m in marks]
            pic = self.picture(o3, u3, (0, 1, 0), b - a, y1 - y0, skin, windows=windows, doors=doors, marks=ms, trim=self.colours[casing], ends=ends, shade=shade,
                               grime=grime + (foot[1] - y0 if foot else 0) if grime else 0)
        if far and out:
            self.far.append(([(u, y, face) if along == "x" else (face, y, u) for u, y in ((a, y0), (b, y0), (b, y1), (a, y1))], self.mat(pic)))
        side = {("x", 1): "front", ("x", -1): "back", ("z", 1): "left", ("z", -1): "right"}[(along, out)]
        for p0, p1, q0, q1 in wall_pieces(a, b, y0, y1, gaps):
            c, s = (p0 + p1) / 2, p1 - p0
            self.box((c, (q0 + q1) / 2, at) if along == "x" else (at, (q0 + q1) / 2, c), (s, q1 - q0, thick) if along == "x" else (thick, q1 - q0, s),
                     self.mat(inside), solid=True, faces={side: self.mat(pic)})
        for o in openings:
            m, w, s, hd = o["mid"], o["width"], o["sill"], o["head"]
            if not o.get("hole", True):
                continue
            if o["kind"] == "win":
                self.line(along, m - w / 2, m + w / 2, s, hd, at, out, "glass", 0.0)
                self._pane(along, m, s, hd, w, at)
                self.put(along, m, s - 0.03, face + out * 0.04, w + 0.24, 0.08, 0.1, o["casing_role"])
                if o.get("hung", True):
                    self.put(along, m, (s + hd) / 2, at, w, 0.06, 0.05, o["casing_role"])
                for k in range(1, o.get("lights", 1)):
                    self.put(along, m - w / 2 + k * w / o["lights"], (s + hd) / 2, at, 0.07, hd - s, 0.05, o["casing_role"])
            else:
                self.put(along, m, s + 0.01, at, w, 0.02, thick + 0.04, "wood")
                if o.get("leaf"):
                    self.put(along, m + o["leaf"] * w / 2, (s + hd) / 2, at - out * (thick / 2 + w / 2), 0.05, hd - s - 0.04, w - 0.06, o.get("role", "door"))

    def block(self, x0, x1, z0, z1, y0, y1, skin, front=(), back=(), left=(), right=(), solid=True, **k):
        """Four painted walls round something nobody gets into: eight triangles. front is +z, left is +x, as on a car; each is a
        list of win()s and door()s, a door with panel="role" being shut."""
        if solid:
            self.b(x0, x1, y0, y1, z0, z1, skin, seen=False)
        for along, at, out, a, b, on in (("x", z1, 1, x0, x1, front), ("x", z0, -1, x0, x1, back), ("z", x1, 1, z0, z1, left), ("z", x0, -1, z0, z1, right)):
            if on is None:
                continue
            o, u = ((a, y0, at), (1, 0, 0)) if along == "x" else ((at, y0, a), (0, 0, 1))
            f = dict(shade=0.5, grime=0.5, trim="trim")
            f.update(k)
            f["trim"] = self.colours[f["trim"]]
            f["marks"] = [(m[0], m[1], m[2], m[3], self.colours[m[4]]) + tuple(m[5:]) for m in f.get("marks", ())]
            ws = [dict(w, casing=self.colours[w["casing"]] if "casing" in w else None, shutter=self.colours["door"]) for w in on if w["kind"] == "win"]
            ds = [dict(d, casing=self.colours[d["casing"]] if "casing" in d else None, panel=self.colours[d["panel"]] if "panel" in d else None) for d in on if d["kind"] == "door"]
            pic = self.picture(o, u, (0, 1, 0), b - a, y1 - y0, skin, windows=ws, doors=ds, **f)
            pts = [(c, y, at) if along == "x" else (at, y, c) for c, y in ((a, y0), (b, y0), (b, y1), (a, y1))]
            self.quad(pts, pic, (0, 0, out) if along == "x" else (out, 0, 0), True)

    def _pane(self, along, m, s, hd, w, at):
        self.hit((m, (s + hd) / 2, at) if along == "x" else (at, (s + hd) / 2, m), (w, hd - s, 0.1) if along == "x" else (0.1, hd - s, w))

    def gable_end(self, along, at, out, outline, skin="siding", inside=None, thick=0.2, solid=True, windows=(), marks=(), casing="trim", far=True, shade=0.5, **_):
        d0, d1, face = at - thick / 2, at + thick / 2, at + out * thick / 2
        u0, u1, y0, y1 = min(u for u, _ in outline), max(u for u, _ in outline), min(y for _, y in outline), max(y for _, y in outline)
        pic = skin
        if skin in self.hows:
            o3, u3 = ((u0, y0, face), (1, 0, 0)) if along == "x" else ((face, y0, u0), (0, 0, 1))
            pic = self.picture(o3, u3, (0, 1, 0), u1 - u0, y1 - y0, skin, windows=[dict(w, casing=self.colours[w.get("casing", casing)], shutter=self.colours["door"]) for w in windows],
                               marks=[(m[0], m[1], m[2], m[3], self.colours[m[4]]) + tuple(m[5:]) for m in marks], trim=self.colours[casing])
        back = inside or "plaster"
        self.sheet(along, d0, d1, outline, "plaster", solid=solid, ends=(pic if out < 0 else back, pic if out > 0 else back))
        if far:
            self.far.append(([(u, y, face) if along == "x" else (face, y, u) for u, y in outline], self.mat(pic)))

    def roof(self, ridge, a0, a1, tops, role="roof", thick=0.16, solid=True, under="soffit", edge="trim", ends=None, marks=(), far=True, scale=0.62, **_):
        """As Home.roof; marks: patches on a slope, (which slope, u0, u1, v0, v1, role), u along the ridge and v up from the eave."""
        n = len(tops)
        low = [(u, y - thick) for u, y in reversed(tops)]
        edges = {i: under for i in range(n, 2 * n)}
        edges[n - 1] = edges[2 * n - 1] = edge
        p3 = lambda a, u, y: (a, y, u) if ridge == "x" else (u, y, a)
        for i, (p, q) in enumerate(zip(tops, tops[1:])):
            lo, hi = (p, q) if p[1] <= q[1] else (q, p)
            L = math.dist(lo, hi)
            du, dy = (hi[0] - lo[0]) / L, (hi[1] - lo[1]) / L
            o, u3, v3 = p3(a0, *lo), (1, 0, 0) if ridge == "x" else (0, 0, 1), (0, dy, du) if ridge == "x" else (du, dy, 0)
            ou, ov = sum(o[k] * u3[k] for k in range(3)), sum(o[k] * v3[k] for k in range(3))
            edges[i] = self.picture(o, u3, v3, a1 - a0, L, role, scale=scale,
                                    marks=[(m[1], m[2], ov + m[3], ov + m[4], self.colours[m[5]], 0.75) for m in marks if m[0] == i])
            if far:
                self.far.append(([p3(a0, *p), p3(a1, *p), p3(a1, *q), p3(a0, *q)], self.mat(edges[i])))
        self.sheet("z" if ridge == "x" else "x", a0, a1, list(tops) + low, role, solid=solid, edges=edges, ends=ends or (edge, edge))

    def floor(self, x0, x1, z0, z1, y, role="floor", way="x", far=False, **_):
        pts = [(x0, y + 0.012, z0), (x1, y + 0.012, z0), (x1, y + 0.012, z1), (x0, y + 0.012, z1)]
        o, u, v, w, hh = ((x0, y, z0), (1, 0, 0), (0, 0, 1), x1 - x0, z1 - z0) if way == "x" else ((x0, y, z0), (0, 0, 1), (1, 0, 0), z1 - z0, x1 - x0)
        self.quad(pts, self.picture(o, u, v, w, hh, role, scale=0.42) if role in self.hows else role, (0, 1, 0), far)

    def chimney(self, x, z, w, d, y0, y1, role="brick", cap="stone", pots=1):
        """Four painted sides and a cap."""
        x0, x1, z0, z1 = x - w / 2, x + w / 2, z - d / 2, z + d / 2
        self.b(x0, x1, y0, y1, z0, z1, role, seen=False)
        for a, c, t in (((x0, z1), (x1, z1), (0, 0, 1)), ((x0, z0), (x1, z0), (0, 0, -1)), ((x0, z0), (x0, z1), (-1, 0, 0)), ((x1, z0), (x1, z1), (1, 0, 0))):
            u = (1, 0, 0) if a[1] == c[1] else (0, 0, 1)
            pic = self.picture((a[0], y0, a[1]), u, (0, 1, 0), math.dist(a, c), y1 - y0, role, scale=0.7) if role in self.hows else role
            self.quad([(a[0], y0, a[1]), (c[0], y0, c[1]), (c[0], y1, c[1]), (a[0], y1, a[1])], pic, t, True)
        self.b(x0 - 0.08, x1 + 0.08, y1, y1 + 0.12, z0 - 0.08, z1 + 0.08, cap, solid=False)

    # -- the image, laid on ---------------------------------------------------------------------------------------------------
    def _uv(self, face, layer, name, places, dens):
        pts = [(v.co.x, v.co.z, -v.co.y) for v in face.verts]
        S = self.size
        if name in self.planes:
            pl = self.planes[name]
            x, y, _, _ = places[list(self.planes).index(name)]
            for loop, p in zip(face.loops, pts):
                u, v = pl.at(p)
                k = dens * pl.scale
                loop[layer].uv = ((x + oc_paint.PAD + u * k) / S, (y + oc_paint.PAD + v * k) / S)
            return
        x, y, w, _ = places[name]
        lo, hi = [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]
        flat = hi[1] - lo[1] < 1e-4
        i = 0 if hi[0] - lo[0] >= hi[2] - lo[2] else 2
        for loop, p in zip(face.loops, pts):
            u = (p[i] - lo[i]) / max(hi[i] - lo[i], 1e-6)
            v = 0.8 + 0.12 * ((p[2 - i] - lo[2 - i]) / max(hi[2 - i] - lo[2 - i], 1e-6)) if flat else (p[1] - lo[1]) / (hi[1] - lo[1])
            loop[layer].uv = ((x + 2 + u * (w - 4)) / S, (y + 2 + v * (w - 4)) / S)

    def _dress(self, bm, part):
        for pts, m, towards in self.quads:
            f = bm.faces.new([part._v(*bl(p)) for p in pts])
            f.normal_update()
            if f.normal.dot(bl(towards)) < 0:
                f.normal_flip()
            f.material_index = part._slot(m)
        planes = list(self.planes.values())
        used = {part.slots[f.material_index].name for f in bm.faces} | {m.name for _, m in self.far}
        self.places, self.dens = oc_paint.pack(planes, [c for c in self.chips if c in used], self.size)
        self.image = oc_paint.paint(planes, {c: v for c, v in self.chips.items() if c in used}, self.places, self.dens, self.size, self.seed)
        layer = bm.loops.layers.uv.new("UVMap")
        slots = list(part.slots)
        for f in bm.faces:
            m = slots[f.material_index]
            if m is self.glass or m is self.paint:
                f.material_index = 1 if m is self.glass else 0
                continue
            self._uv(f, layer, m.name, self.places, self.dens)
            f.material_index = 0
        part.mesh.materials.clear()
        part.slots = [self.paint] + ([self.glass] if any(f.material_index for f in bm.faces) else [])
        for m in part.slots:
            part.mesh.materials.append(m)
        self._picture_on(self.paint, self.name, self.image)

    @staticmethod
    def _picture_on(material, name, pixels):
        n = pixels.shape[0]
        im = bpy.data.images.new(name, n, n, alpha=False)
        im.pixels.foreach_set(np.dstack([pixels, np.ones((n, n))]).astype(np.float32).ravel())
        im.update()
        im.pack()
        t = material.node_tree
        node = t.nodes.new("ShaderNodeTexImage")
        node.image = im
        t.nodes.active = node
        t.links.new(node.outputs["Color"], t.nodes["Principled BSDF"].inputs["Base Color"])

    @staticmethod
    def _again(record):
        """The model once more over oc.export's file, with where its picture lies."""
        out = os.path.join(oc.ROOT, record["file"])
        bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True, export_apply=True, export_materials="EXPORT", export_normals=True,
                                  export_texcoords=True, export_animations=False, export_cameras=False, export_lights=False)
        record["bytes"] = os.path.getsize(out)
        with open(os.path.join(oc.ROOT, "art", "data", record["model"] + ".json"), "w", encoding="utf-8") as f:
            json.dump(record, f, indent=2)

    def done(self, notes, start=None, rooms=None, shots=(("front", 28, 14), ("back", 208, 14)), middle=None, cuts=()):
        self.seen.finish = self._finish
        record = oc.export(self.name, [self.seen] + ([self.solid] if self.solid.bm.faces else []), notes=notes)
        record["image_px"], record["surfaces"] = self.size, len(self.seen.slots)
        self._again(record)
        c = [v.co for v in self.seen.mesh.vertices]
        lo, hi = [min(p[i] for p in c) for i in range(3)], [max(p[i] for p in c) for i in range(3)]
        mid = middle or ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2] / 2)
        print("OC_BUILD %s: %d surfaces, %d px to the metre; x %.2f..%.2f z %.2f..%.2f top %.2f" % (self.name, len(self.seen.slots), self.dens, lo[0], hi[0], -hi[1], -lo[1], hi[2]))
        self.solid.obj.hide_render = True
        wide = max(0.84 * math.hypot(hi[0] - lo[0], hi[1] - lo[1]), hi[2])
        look = os.environ.get("OC_LOOK")
        self._shots(self.name, wide, mid, shots, os.path.join(oc.ROOT, "art", "data"))
        if look:
            self._look(look, lo, hi, cuts)
        if start:
            self._walk(start, rooms or {}, lo, hi)
        if record["triangles"] > 1000:           # a small one is its own far model
            self._far(notes, wide, mid, shots, look)
        return record

    @staticmethod
    def _shots(name, wide, mid, shots, folder):
        """oc.preview's two pictures, with the painted image showing."""
        import mathutils
        sc = bpy.context.scene
        sc.render.engine = "BLENDER_WORKBENCH"
        sc.display.shading.light, sc.display.shading.color_type = "STUDIO", "TEXTURE"
        sc.display.shading.show_object_outline = True
        sc.render.resolution_x, sc.render.resolution_y = 480, 640
        sc.world = sc.world or bpy.data.worlds.new("World")
        sc.world.color = (0.35, 0.37, 0.4)
        cam = bpy.data.objects.new("PreviewCam", bpy.data.cameras.new("PreviewCam"))
        cam.data.lens = 70
        sc.collection.objects.link(cam)
        sc.camera = cam
        for label, turn, lift in shots:
            a, e = math.radians(turn), math.radians(lift)
            cam.location = mathutils.Vector(mid) + mathutils.Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * wide * 2.6
            cam.rotation_euler = (mathutils.Vector(mid) - cam.location).to_track_quat("-Z", "Y").to_euler()
            sc.render.filepath = os.path.join(folder, "%s_%s.png" % (name, label))
            bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam)

    def _far(self, notes, wide, mid, shots, look):
        """<name>_far: the outline alone in one surface, its image the same one made small."""
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o)
        oc._materials.clear()
        part, m = oc.Part(self.name + "_far"), oc.mat("painted", "#ffffff")
        part._slot(m)
        layer = part.bm.loops.layers.uv.new("UVMap")
        for pts, mat in self.far:
            f = part.bm.faces.new([part._v(*bl(p)) for p in pts])
            self._uv(f, layer, mat.name, self.places, self.dens)
        k = self.size // self.far_size
        self._picture_on(m, self.name + "_far", self.image.reshape(self.far_size, k, self.far_size, k, 3).mean(axis=(1, 3)))
        name = self.name + "_far"
        record = oc.export(name, [part], notes="What %s is far away: its outline, one surface, a %d px image. No solid shape." % (self.name, self.far_size))
        self._again(record)
        if look:
            self._shots(name, wide, mid, shots, look)
