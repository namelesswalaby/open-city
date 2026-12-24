"""Helpers for building Open City models in Blender from a script.

A model script (art/<name>.py) starts with:

    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
    import oc_build as oc

and is run by art/build.py, which starts Blender with no window.

Conventions (the game relies on these):
  * Metres. Blender's Z is up. The model FACES Blender's -Y (front view shows its
    face), which arrives in the game as +Z, the same way vehicles point.
    +X is the model's own left.
  * Feet / wheels rest on Z = 0, centred on the origin.
  * Anything that can move or come off is its own object, named in lower_snake_case,
    with its origin AT THE JOINT it hangs from (shoulder, hip, hinge, axle).
    Children are parented to what they hang from.
  * Colour comes from materials named by ROLE ("skin", "shirt", "paint", "glass").
    The game can recolour a role per object, so one model serves many people or cars.
  * Flat shaded, no textures yet. Keep polygons small: the wobble needs corners.
"""
import json
import os
import time

import bmesh
import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_started = time.time()
_materials = {}
_markers = []


def reset():
    """Empty scene, nothing left over from another model."""
    global _started, _materials, _markers
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _started = time.time()
    _materials = {}
    _markers = []


def marker(name, at, parent=None, turn=0.0):
    """A named point with no geometry (an empty): where something attaches, such as a
    rider's foot on a skateboard. `at` is in world metres like a part's geometry; it hangs
    from `parent` (a Part) and arrives in the game as a Node3D of that name. turn: degrees
    about Z, for a point that has a direction (a foot standing across a board)."""
    import math
    obj = bpy.data.objects.new(name, None)
    obj.empty_display_type = "ARROWS"
    obj.empty_display_size = 0.05
    bpy.context.scene.collection.objects.link(obj)
    base = parent.origin if parent else (0, 0, 0)
    obj.location = tuple(at[i] - base[i] for i in range(3))
    obj.rotation_euler = (0.0, 0.0, math.radians(turn))
    if parent:
        obj.parent = parent.obj
    _markers.append({"name": name, "hangs_from": parent.name if parent else None,
                     "at_m": [round(c, 3) for c in at], "turn_deg": turn})
    return obj


def _linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def mat(role, hex_color, rough=0.9):
    """A material named after its role, in the given "#rrggbb" colour."""
    if role in _materials:
        return _materials[role]
    h = hex_color.lstrip("#")
    rgb = [_linear(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4)]
    m = bpy.data.materials.new(role)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = 0.0
    m.diffuse_color = (rgb[0], rgb[1], rgb[2], 1.0)
    _materials[role] = m
    return m


class Part:
    """One object. `origin` is its joint, in world metres. Geometry is given in
    world metres too, so a model script reads like a list of measurements.

    lean: degrees the finished part is tipped about its own X axis, round its joint (a
    steering wheel: model it lying flat like a plate on a table, then lean it into
    place). Give a leaning part's geometry, and the joints and geometry of whatever hangs
    from it, as they are BEFORE it is tipped. In the game the part's own axes are tipped
    with it, so "turn about its up axis" still means the plate's own middle."""

    def __init__(self, name, origin=(0, 0, 0), parent=None, lean=0.0):
        import math
        self.name = name
        self.origin = tuple(origin)
        self.parent = parent
        self.lean = lean
        self.mesh = bpy.data.meshes.new(name)
        self.obj = bpy.data.objects.new(name, self.mesh)
        bpy.context.scene.collection.objects.link(self.obj)
        base = parent.origin if parent else (0, 0, 0)
        self.obj.location = tuple(self.origin[i] - base[i] for i in range(3))
        if parent:
            self.obj.parent = parent.obj
        if lean:
            self.obj.rotation_euler = (math.radians(lean), 0.0, 0.0)
        self.bm = bmesh.new()
        self.slots = []

    def _slot(self, material):
        if material not in self.slots:
            self.slots.append(material)
            self.mesh.materials.append(material)
        return self.slots.index(material)

    def _v(self, x, y, z):
        return self.bm.verts.new((x - self.origin[0], y - self.origin[1], z - self.origin[2]))

    def prism(self, bottom, top, material, faces=None):
        """A box whose top and bottom can differ in size and position (a taper).
        bottom/top = (centre_x, centre_y, z, width_x, depth_y).
        faces: optional {"top"|"bottom"|"front"|"back"|"left"|"right": material}
        to give some faces another material (front is -Y, left is +X)."""
        rings = []
        for cx, cy, z, w, d in (bottom, top):
            rings.append([self._v(cx - w / 2, cy - d / 2, z), self._v(cx + w / 2, cy - d / 2, z),
                          self._v(cx + w / 2, cy + d / 2, z), self._v(cx - w / 2, cy + d / 2, z)])
        b, t = rings
        quads = {
            "bottom": (b[3], b[2], b[1], b[0]),
            "top": (t[0], t[1], t[2], t[3]),
            "front": (b[0], b[1], t[1], t[0]),
            "left": (b[1], b[2], t[2], t[1]),
            "back": (b[2], b[3], t[3], t[2]),
            "right": (b[3], b[0], t[0], t[3]),
        }
        for side, verts in quads.items():
            f = self.bm.faces.new(verts)
            f.material_index = self._slot((faces or {}).get(side, material))
            f.smooth = False
        return self

    def box(self, centre, size, material, faces=None):
        cx, cy, cz = centre
        w, d, h = size
        return self.prism((cx, cy, cz - h / 2, w, d), (cx, cy, cz + h / 2, w, d), material, faces)

    def wheel(self, centre, radius, width, tyre, hub, sides=10, hub_radius=None, outer=1):
        """A wheel on an axle along X. `outer` is +1 if its outside face looks towards +X.
        The outside face has a hub disc in another material; the inside is plain."""
        import math
        cx, cy, cz = centre
        hub_radius = hub_radius or radius * 0.58
        xo, xi = cx + outer * width / 2, cx - outer * width / 2
        ring_o, ring_i, ring_h = [], [], []
        for i in range(sides):
            a = math.tau * i / sides
            c, s = math.cos(a), math.sin(a)
            ring_o.append(self._v(xo, cy + c * radius, cz + s * radius))
            ring_i.append(self._v(xi, cy + c * radius, cz + s * radius))
            ring_h.append(self._v(xo, cy + c * hub_radius, cz + s * hub_radius))
        for i in range(sides):
            j = (i + 1) % sides
            for verts, material in (((ring_o[i], ring_o[j], ring_i[j], ring_i[i]), tyre),      # tread
                                    ((ring_o[i], ring_h[i], ring_h[j], ring_o[j]), tyre)):     # sidewall
                f = self.bm.faces.new(verts)
                f.material_index = self._slot(material)
        f = self.bm.faces.new(ring_h)
        f.material_index = self._slot(hub)
        f = self.bm.faces.new(ring_i[::-1])
        f.material_index = self._slot(tyre)
        return self

    def loft(self, a, b, material, faces=None, cx=0.0):
        """A box stretched between two cross-sections of something lying along Y (a car):
        a, b = (y, z_bottom, z_top, half_width). The two ends can differ in height and
        width, so a bonnet can slope down to the nose and a body can narrow.
        faces: optional {"front" (a's end) | "back" (b's end) | "top" | "bottom" |
        "left" (+X) | "right" (-X): material}."""
        rings = []
        for y, z0, z1, half in (a, b):
            rings.append([self._v(cx - half, y, z0), self._v(cx + half, y, z0),
                          self._v(cx + half, y, z1), self._v(cx - half, y, z1)])
        f, k = rings
        quads = {
            "front": (f[0], f[1], f[2], f[3]),
            "back": (k[3], k[2], k[1], k[0]),
            "bottom": (f[1], f[0], k[0], k[1]),
            "top": (f[3], f[2], k[2], k[3]),
            "left": (f[2], f[1], k[1], k[2]),
            "right": (f[0], f[3], k[3], k[0]),
        }
        for side, verts in quads.items():
            face = self.bm.faces.new(verts)
            face.material_index = self._slot((faces or {}).get(side, material))
            face.smooth = False
        return self

    def beam(self, a, b, width, height, material, end_width=None, end_height=None):
        """A box between any two points (a forearm reaching forward and inward, a strut, a
        rail): a, b = (x, y, z), the middles of its two ends. `width` is its size across
        (level, at right angles to its length) and `height` its size the other way, at a;
        end_width / end_height give b's end another size (a taper). A beam straight up or
        down takes X as its across."""
        import mathutils
        pa, pb = mathutils.Vector(a), mathutils.Vector(b)
        along = (pb - pa).normalized()
        across = along.cross(mathutils.Vector((0, 0, 1)))
        across = mathutils.Vector((1, 0, 0)) if across.length < 1e-5 else across.normalized()
        up = across.cross(along).normalized()
        rings = []
        for at, w, h in ((pa, width, height), (pb, end_width or width, end_height or height)):
            rings.append([self._v(*(at - across * w / 2 - up * h / 2)), self._v(*(at + across * w / 2 - up * h / 2)),
                          self._v(*(at + across * w / 2 + up * h / 2)), self._v(*(at - across * w / 2 + up * h / 2))])
        f, k = rings
        for verts in ((f[0], f[1], f[2], f[3]), (k[3], k[2], k[1], k[0]), (f[1], f[0], k[0], k[1]),
                      (f[3], f[2], k[2], k[3]), (f[2], f[1], k[1], k[2]), (f[0], f[3], k[3], k[0])):
            face = self.bm.faces.new(verts)
            face.material_index = self._slot(material)
            face.smooth = False
        return self

    def plate(self, x, outline, thickness, material, side=1, inner=None):
        """A flat panel standing in the Y-Z plane, any outline (a car's wing with the wheel
        arch cut out of it). outline = [(y, z), ...] round the edge, either way; it may be
        hollowed (concave). The outer face is at `x` and looks towards +X if side is 1,
        -X if -1; the panel is `thickness` deep behind it. inner: material of the back."""
        xi = x - side * thickness
        outer = [self._v(x, y, z) for y, z in outline]
        back = [self._v(xi, y, z) for y, z in outline]
        slot = self._slot(material)
        f = self.bm.faces.new(outer)
        f.material_index = slot
        f = self.bm.faces.new(back[::-1])
        f.material_index = self._slot(inner or material)
        n = len(outline)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new((outer[i], outer[j], back[j], back[i]))
            f.material_index = slot
        return self

    def lathe(self, centre, profile, sides, material, turn=0.0, lean=(0.0, 0.0), squash=(1.0, 1.0), start=0.0):
        """A turned shape (a trunk, a tree's crown, a post): a ring of `sides` corners at
        each (z, radius) in `profile`, bottom to top, closed at both ends. A radius of 0
        makes a point. centre = (x, y) at the bottom ring.
        material: one for all, or a list with one per band between rings (bottom up).
        turn: degrees each ring is turned from the last (stops it looking machined).
        lean: how far the centre drifts in (x, y) per metre of height.
        squash: (x, y) scale of every ring.
        start: degrees from +x to each ring's first corner."""
        import math
        cx, cy = centre
        z0 = profile[0][0]
        rings = []
        for n, (z, r) in enumerate(profile):
            ox, oy = cx + lean[0] * (z - z0), cy + lean[1] * (z - z0)
            if r <= 0:
                rings.append([self._v(ox, oy, z)])
                continue
            a0 = math.radians(start + turn * n)
            rings.append([self._v(ox + math.cos(a0 + math.tau * i / sides) * r * squash[0],
                                  oy + math.sin(a0 + math.tau * i / sides) * r * squash[1], z) for i in range(sides)])
        bands = material if isinstance(material, (list, tuple)) else [material] * (len(rings) - 1)
        for n in range(len(rings) - 1):
            lo, hi = rings[n], rings[n + 1]
            slot = self._slot(bands[min(n, len(bands) - 1)])
            for i in range(sides):
                j = (i + 1) % sides
                if len(lo) > 1 and len(hi) > 1:
                    verts = (lo[i], lo[j], hi[j], hi[i])
                elif len(lo) > 1:
                    verts = (lo[i], lo[j], hi[0])
                elif len(hi) > 1:
                    verts = (lo[0], hi[j], hi[i])
                else:
                    continue
                f = self.bm.faces.new(verts)
                f.material_index = slot
                f.smooth = False
        if len(rings[0]) > 1:
            f = self.bm.faces.new(rings[0][::-1])
            f.material_index = self._slot(bands[0])
        if len(rings[-1]) > 1:
            f = self.bm.faces.new(rings[-1])
            f.material_index = self._slot(bands[-1])
        return self

    def disc(self, centre, radius, depth, material, axis="y", sides=12, squash=1.0, cap=None):
        """A short round post (a dial face, a knob, a vent, a speaker, a badge): `sides`
        corners round `axis` ("x", "y" or "z"), `depth` long along it, its middle at
        `centre`. squash: the scale of its second across-direction, for an oval (that is
        Z for axis x or y, Y for axis z). cap: the two round faces' material, if another."""
        import math
        cx, cy, cz = centre
        rings = []
        for h in (-depth / 2, depth / 2):
            ring = []
            for i in range(sides):
                a = math.tau * i / sides
                u, v = math.cos(a) * radius, math.sin(a) * radius * squash
                p = (cx + h, cy + u, cz + v) if axis == "x" else (cx + u, cy + h, cz + v) if axis == "y" else (cx + u, cy + v, cz + h)
                ring.append(self._v(*p))
            rings.append(ring)
        a, b = rings
        slot = self._slot(material)
        for i in range(sides):
            j = (i + 1) % sides
            f = self.bm.faces.new((a[i], a[j], b[j], b[i]))
            f.material_index = slot
            f.smooth = False
        for ring in (a, b[::-1]):
            f = self.bm.faces.new(ring)
            f.material_index = self._slot(cap or material)
        return self

    def turn_x(self, degrees):
        """Tip everything made so far about the part's own X axis. A lathed shape is made
        standing up; turn_x(90) lays it along -Y, which is forward in the game (a bat)."""
        import math
        import mathutils
        bmesh.ops.rotate(self.bm, verts=self.bm.verts[:], cent=(0, 0, 0), matrix=mathutils.Matrix.Rotation(math.radians(degrees), 3, "X"))
        return self

    def finish(self):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        bmesh.ops.triangulate(self.bm, faces=self.bm.faces[:])
        self.bm.to_mesh(self.mesh)
        self.bm.free()
        self.mesh.update()
        return self


def front_seat(part, at, material, width=0.48):
    """A front seat for someone whose seat point is `at` = (x, y, z): a cushion under them,
    a back behind them and a headrest. The seat point is the one art/driver.py is built
    round: on the waist line, under the spine; the car faces -Y. Give one for the
    passenger too, at -x. (Not one block from door to door: a driver's lap and forearms
    are inside that, and show from the driver's seat as hands lying on a table.)"""
    x, y, z = at
    part.box((x, y - 0.10, z - 0.10), (width, 0.42, 0.14), material)            # cushion: its top is 3 cm under the seat point
    part.box((x, y + 0.17, z + 0.12), (width, 0.12, 0.40), material)            # back: its face is flush with the driver's back
    part.box((x, y + 0.18, z + 0.40), (width * 0.5, 0.09, 0.16), material)      # headrest, behind the head
    return part


def binnacle(part, at, waist, material, dial):
    """The instruments, for the driver whose seat point is `at`: a hump on the dash beyond
    the steering wheel, with two pale dial faces towards the driver. From the driver's
    eyes they show through the top half of the wheel. `waist` is the height of the dash
    top it stands on. Its far top corner is 0.68 m ahead of the seat point and 0.08 m
    above it: check that against a leaning windscreen."""
    x, y, z = at
    top = z + 0.08
    part.box((x, y - 0.62, (waist + top) / 2), (0.40, 0.12, top - waist), material)
    for side in (1, -1):
        part.box((x + side * 0.095, y - 0.555, top - 0.045), (0.13, 0.012, 0.065), dial)
    return part


def truck_wheel(part, hub, rim, material, badge, column=0.24):
    """A big steering wheel with a thick rim and four spokes (three and nine o'clock and
    two low), a padded boss and a plain oval badge on it. Give it lying flat like a plate
    on a table, its top edge towards -Y, in a part leaned about `hub` (art/driver.py says
    why); the badge is on its +Z face, which the lean turns towards the driver.
    column: how far the column reaches from the boss into the dash (0: none)."""
    import math
    x, y, z = hub
    n = 16
    pts = [(x + math.cos(math.tau * i / n) * rim, y + math.sin(math.tau * i / n) * rim, z) for i in range(n)]
    for i in range(n):
        part.beam(pts[i], pts[(i + 1) % n], 0.036, 0.034, material)                     # rim
    for deg in (0, 180, 55, 125):                                                       # +Y is the bottom of the wheel
        a = math.radians(deg)
        part.beam((x + math.cos(a) * 0.05, y + math.sin(a) * 0.05, z), (x + math.cos(a) * (rim - 0.01), y + math.sin(a) * (rim - 0.01), z),
                  0.045 if deg in (0, 180) else 0.03, 0.016, material)
    part.disc((x, y + 0.008, z + 0.012), 0.072, 0.05, material, axis="z", squash=0.82)   # the padded boss
    part.disc((x, y + 0.008, z + 0.04), 0.034, 0.008, badge, axis="z", squash=0.6)       # our own badge: a plain oval
    if column:
        part.beam((x, y, z - 0.02), (x, y, z - column), 0.06, 0.06, material)
    return part


def arch(centre_y, centre_z, radius, start=0.0, end=180.0, steps=6):
    """Points along a wheel arch, for a plate()'s outline: [(y, z), ...] from `start` to
    `end` degrees, where 0 is level with the axle on the -Y side, 90 is over the top and
    180 is level with the axle on the +Y side."""
    import math
    points = []
    for i in range(steps + 1):
        a = math.radians(start + (end - start) * i / steps)
        points.append((centre_y - math.cos(a) * radius, centre_z + math.sin(a) * radius))
    return points


def export(name, parts, mod="base", notes=""):
    """Write mods/<mod>/models/<name>.glb and art/data/<name>.json (the record)."""
    for p in parts:
        p.finish()
    out = os.path.join(ROOT, "mods", mod, "models", name + ".glb")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True, export_apply=True,
                              export_materials="EXPORT", export_normals=True, export_texcoords=False,
                              export_animations=False, export_cameras=False, export_lights=False)
    bpy.context.view_layer.update()
    corners = [p.obj.matrix_world @ v.co for p in parts for v in p.mesh.vertices]      # (as placed: leaning parts leaned)
    lo = [min(c[i] for c in corners) for i in range(3)]
    hi = [max(c[i] for c in corners) for i in range(3)]
    record = {
        "model": name,
        "file": "mods/%s/models/%s.glb" % (mod, name),
        "bytes": os.path.getsize(out),
        "blender": bpy.app.version_string,
        "built": time.strftime("%Y-%m-%d"),
        "build_seconds": round(time.time() - _started, 2),
        "triangles": sum(len(p.mesh.polygons) for p in parts),
        "size_m": [round(hi[i] - lo[i], 3) for i in range(3)],
        "roles": sorted(_materials.keys()),
        "notes": notes,
        "markers": list(_markers),
        "parts": [{
            "name": p.name,
            "hangs_from": p.parent.name if p.parent else None,
            "joint_m": [round(c, 3) for c in p.origin],
            "lean_deg": p.lean,
            "triangles": len(p.mesh.polygons),
            "roles": [m.name for m in p.slots],
        } for p in parts],
    }
    data = os.path.join(ROOT, "art", "data", name + ".json")
    os.makedirs(os.path.dirname(data), exist_ok=True)
    with open(data, "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2)
    print("OC_BUILD %s: %d triangles, %d parts, %d bytes" % (name, record["triangles"], len(parts), record["bytes"]))
    return record


def preview(name, size_m, shots=(("front", 35, 12), ("back", 215, 12)), middle=None):
    """Save art/data/<name>_front.png and _back.png: the model from two sides.
    Flat studio lighting, so the picture shows the shape and the role colours.
    middle: the point to look at, for a model that is not built round its zero
    (a driver reaches half a metre forward of the seat point)."""
    import math
    import mathutils
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_object_outline = True
    scene.render.film_transparent = False
    scene.render.resolution_x = 480
    scene.render.resolution_y = 640
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    scene.world.color = (0.35, 0.37, 0.4)
    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 70
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    centre = mathutils.Vector(middle) if middle else mathutils.Vector((0, 0, size_m[2] / 2))
    reach = max(size_m) * 2.6
    files = []
    for label, turn, lift in shots:
        a, e = math.radians(turn), math.radians(lift)
        cam.location = centre + mathutils.Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * reach
        cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
        path = os.path.join(ROOT, "art", "data", "%s_%s.png" % (name, label))
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        files.append(path)
    bpy.data.objects.remove(cam)
    return files
