"""Writes mods/base/homes/house.tscn, the family house's scene (the PC's item 316), from its plan
(art/lib/house_plan.py, which art/house.py draws the model from too): its solids (walls with their
doorways, floors, the stairs, the beds and the bigger furniture), its rooms (one inside box each),
its markers (door, wake point, bed, chest, wardrobe, two berths in the garage, the garage's roller
door), its lights for the night and its window panes.

    python tools/make_house.py

Windows are solid in the solids (only the model has the openings, glazed by the panes), so a
locked house cannot be come into through one and the camera keeps the walls. Do not hand-edit the
scene: change the plan and run this (and `python art/build.py house` for the model).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "art", "lib"))
import house_plan as P  # noqa: E402

OUT = os.path.join(HERE, "..", "mods", "base", "homes", "house.tscn")


def f(v):
    s = ("%.4f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def xf(at, rows=((1, 0, 0), (0, 1, 0), (0, 0, 1))):
    return "transform = Transform3D(%s, %s)" % (", ".join(f(v) for r in rows for v in r), ", ".join(f(v) for v in at))


def about_x(a):
    c, s = math.cos(a), math.sin(a)
    return ((1, 0, 0), (0, c, -s), (0, s, c))


def about_y(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return ((c, 0, s), (0, 1, 0), (-s, 0, c))


def is_window(gap):
    return any(abs(gap[2] - s) < 1e-6 for s in (P.W0[0], P.W1[0]))


def wall_pieces(axis, at, a, b, bottom, top, gaps, thick, windows=False):
    """Boxes (middle, size) of a wall, leaving its doorways (and its windows, if asked)."""
    cursor, pieces = a, []
    for mid, width, sill, head in sorted(g for g in gaps if windows or not is_window(g)):
        left, right = mid - width / 2, mid + width / 2
        if left > cursor:
            pieces.append((cursor, left, bottom, top))
        if head < top:
            pieces.append((left, right, head, top))
        if sill > bottom:
            pieces.append((left, right, bottom, sill))
        cursor = right
    if cursor < b:
        pieces.append((cursor, b, bottom, top))
    out = []
    for p0, p1, y0, y1 in pieces:
        m, long = (p0 + p1) / 2, p1 - p0
        if axis == "x":
            out.append(((m, (y0 + y1) / 2, at), (long, y1 - y0, thick)))
        else:
            out.append(((at, (y0 + y1) / 2, m), (thick, y1 - y0, long)))
    return out


class Scene:
    def __init__(self):
        self.ext, self.sub, self.nodes = [], [], []
        self.shapes = {}

    def script(self, path):
        sid = "%d_s" % (len(self.ext) + 1)
        self.ext.append('[ext_resource type="Script" path="%s" id="%s"]' % (path, sid))
        return sid

    def scene_res(self, path):
        sid = "%d_m" % (len(self.ext) + 1)
        self.ext.append('[ext_resource type="PackedScene" path="%s" id="%s"]' % (path, sid))
        return sid

    def res(self, kind, size):
        key = (kind, tuple(round(v, 4) for v in size))
        if key not in self.shapes:
            rid = "%s_%d" % ("box" if kind == "BoxShape3D" else "mesh", len(self.shapes) + 1)
            self.sub.append('[sub_resource type="%s" id="%s"]\nsize = Vector3(%s)' % (kind, rid, ", ".join(f(v) for v in size)))
            self.shapes[key] = rid
        return self.shapes[key]

    def node(self, name, kind, parent, lines=()):
        head = '[node name="%s" type="%s"%s]' % (name, kind, "" if parent is None else ' parent="%s"' % parent)
        self.nodes.append("\n".join([head] + list(lines)))

    def solid(self, name, at, size, rows=None):
        rid = self.res("BoxShape3D", size)
        self.node(name, "CollisionShape3D", "Solids", [xf(at, rows) if rows else xf(at), 'shape = SubResource("%s")' % rid])

    def text(self):
        return "\n\n".join(["[gd_scene format=3]", "\n".join(self.ext), "\n\n".join(self.sub)] + self.nodes) + "\n"


def build():
    s = Scene()
    door_s = s.script("res://core/homes/door.gd")
    wake_s = s.script("res://core/homes/wake.gd")
    inside_s = s.script("res://core/homes/inside.gd")
    bed_s = s.script("res://core/homes/bed.gd")
    chest_s = s.script("res://core/homes/chest.gd")
    ward_s = s.script("res://core/homes/wardrobe.gd")
    berth_s = s.script("res://core/homes/berth.gd")
    garage_s = s.script("res://core/homes/garage_door.gd")
    front_s = s.script("res://core/homes/front_door.gd")
    light_s = s.script("res://core/blocks/night_light.gd")
    model = s.scene_res("res://mods/base/models/house.glb")

    s.node("House", "Node3D", None)
    s.nodes.append('[node name="Model" parent="." instance=ExtResource("%s")]\n'
                   'metadata/_about = "Item 316: the house drawn (art/house.py, python art/build.py house). Drawn only: what is solid is '
                   'Solids, written with the rest of this scene by tools/make_house.py from art/lib/house_plan.py."' % model)
    s.node("Solids", "Node3D", ".")

    n = 0
    for axis, at, a, b, bottom, top, gaps, thick in P.WALLS:
        for mid, size in wall_pieces(axis, at, a, b, bottom, top, gaps, thick):
            n += 1
            s.solid("Wall%d" % n, mid, size)
    for i, (x0, z0, x1, z1, y0, y1) in enumerate(P.FLOORS):
        s.solid("Floor%d" % (i + 1), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0))
    for i, (x0, z0, x1, z1, y0, y1) in enumerate(P.RAILS):
        s.solid("Rail%d" % (i + 1), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0))
    # The stairs collide as their steps, one box a step, the boxes the model draws (item 336, and the Mac's
    # Iteration 500: the capsule steps up each riser and the feet land on the treads). "Stairs", the slope
    # through their nosings, stays in the scene switched off: tools/home_walk.py reads the flight from it.
    for k, (z_a, z_b, top) in enumerate(P.steps()):
        s.solid("Step%d" % (k + 1), ((P.SX0 + P.SX1) / 2, (P.FLOOR0 + top) / 2, (z_a + z_b) / 2), (P.SX1 - P.SX0, top - P.FLOOR0, abs(z_b - z_a)))
    mid, size, a, run, rise = P.stair_ramp()
    s.solid("Stairs", mid, size, about_x(a))
    s.nodes[-1] += "\ndisabled = true"
    # The front step: a slope from the doorway's floor (0.2, at the wall's middle) down to the path.
    b_ = math.atan2(P.FLOOR0, 0.9)
    L = math.hypot(P.FLOOR0, 0.9)
    s.solid("DoorRamp", (P.DOOR[0], P.FLOOR0 / 2 - 0.05 * math.cos(b_), P.Z1 + 0.45 - 0.05 * math.sin(b_)), (1.8, 0.1, L), about_x(b_))
    # The garage's apron: from its floor (0.1) down to the drive, a car's slope.
    g = math.atan2(P.GARAGE_FLOOR, 1.2)
    L = math.hypot(P.GARAGE_FLOOR, 1.2)
    s.solid("Apron", (P.GARAGE_DOOR[0], P.GARAGE_FLOOR / 2 - 0.05 * math.cos(g), P.Z1 + 0.6 - 0.05 * math.sin(g)), (P.GARAGE_DOOR[1] + 0.4, 0.1, L), about_x(g))
    for name, (at, size) in P.BEDS.items():
        s.solid(name, at, size)
    for name, (at, size, role, solid) in P.FURNITURE.items():
        if solid:
            s.solid(name, at, size)

    d = P.DOOR
    s.node("Door", "Node3D", ".", [xf((d[0], 1.25, P.Z1)), 'script = ExtResource("%s")' % door_s,
           "size = Vector3(%s, 2.3, 0.4)" % f(d[1]), "out = Vector3(%s)" % ", ".join(f(v) for v in P.DOOR_OUT)])
    s.node("Wake", "Node3D", ".", [xf(P.WAKE[0], about_y(P.WAKE[1])), 'script = ExtResource("%s")' % wake_s])
    s.node("Rooms", "Node3D", ".", ['metadata/_about = "One inside box a room (core/homes/inside.gd); tools/check_homes.py walks to each from the front door."'])
    for name, (at, size) in P.ROOMS.items():
        s.node(name, "Node3D", "Rooms", [xf(at), 'script = ExtResource("%s")' % inside_s, "size = Vector3(%s)" % ", ".join(f(v) for v in size)])
    s.node("Bed", "Node3D", ".", [xf(P.BED_MARK), 'script = ExtResource("%s")' % bed_s])
    s.node("Chest", "Node3D", ".", [xf(P.CHEST_MARK), 'script = ExtResource("%s")' % chest_s])
    s.node("Wardrobe", "Node3D", ".", [xf(P.WARDROBE_MARK), 'script = ExtResource("%s")' % ward_s])
    for name, at in P.BERTHS.items():
        s.node("Berth_" + name, "Node3D", ".", [xf(at), 'script = ExtResource("%s")' % berth_s, 'berth_name = "%s"' % name, 'takes = Array[String](["car"])'])
    s.node("Route", "Node3D", ".", ['metadata/_about = "The way from just inside the front door to the main bed, in order (tools/home_life.gd walks it: a straight walk cannot climb stairs)."'])
    for i, at in enumerate(P.ROUTE):
        s.node("R%d" % (i + 1), "Marker3D", "Route", [xf(at)])
    gd = P.GARAGE_DOOR
    gh = gd[3] - P.GARAGE_FLOOR + P.DRUM        # (the opening and the drum above it, in the wall's head: rolled up, the leaf is all in the drum)
    s.node("GarageDoor", "Node3D", ".", [xf((gd[0], P.GARAGE_FLOOR + gh / 2, P.Z1 + 0.05)), 'script = ExtResource("%s")' % garage_s,
           "size = Vector3(%s, %s, 0.12)" % (f(gd[1] + 0.2), f(gh))])
    # The front door's leaf (item 336), hung on the hinge, swinging in.
    s.node("FrontDoor", "Node3D", ".", [xf(P.LEAF_HINGE), 'script = ExtResource("%s")' % front_s, "size = Vector3(%s)" % ", ".join(f(v) for v in P.LEAF)])
    # The doorways inside (item 336), for tools/home_walk.py's check that each has 1 m clear on both sides.
    s.node("Doorways", "Node3D", ".", ['metadata/_about = "One marker a doorway inside, at its middle on its floor; metadata/gap is its width. Read by tools/home_walk.py (1 m clear on both sides)."'])
    for i, (axis, at, mid, width, base) in enumerate(P.doorways()):
        pos = (mid, base, at) if axis == "x" else (at, base, mid)
        s.node("D%d" % (i + 1), "Marker3D", "Doorways", [xf(pos, None if axis == "x" else about_y(90)) if axis != "x" else xf(pos), "metadata/gap = %s" % f(width)])
    # Every opening of every wall (item 345), for tools/house_scene.gd S7: the model must draw nothing in one.
    s.node("Openings", "Node3D", ".", ['metadata/_about = "One marker every gap in the plan\'s walls (doors, the garage, windows), at its middle on the wall\'s line; metadata/axis is the wall\'s, metadata/gap its width and height, metadata/window whether it is a window. Read by tools/house_scene.gd S7 (a ray through it meets no face of the Model)."'])
    k = 0
    for axis, at, a, b, bottom, top, gaps, thick in P.WALLS:
        for mid, width, sill, head in gaps:
            k += 1
            lo = max(sill, bottom, P.FLOOR0 if sill < P.LEVEL1 else P.FLOOR1)
            hi = min(head, top)
            pos = (mid, (lo + hi) / 2, at) if axis == "x" else (at, (lo + hi) / 2, mid)
            s.node("O%d" % k, "Marker3D", "Openings", [xf(pos), 'metadata/axis = "%s"' % axis, "metadata/gap = Vector2(%s, %s)" % (f(width), f(hi - lo)),
                   "metadata/window = %s" % ("true" if is_window((mid, width, sill, head)) else "false")])

    # Lights: on while the street lamps are (core/blocks/night_light.gd).
    s.node("NightLights", "Node3D", ".", [xf((0, 0, 0)), 'script = ExtResource("%s")' % light_s,
           'metadata/_about = "Item 316: a lamp by the front door and one over the garage, and the rooms lit, seen through the windows at night."'])
    lamp = s.res("BoxMesh", (0.22, 0.28, 0.22))
    s.node("DoorLamp", "MeshInstance3D", "NightLights", [xf((d[0] + 1.0, 2.3, P.Z1 + 0.25)), 'mesh = SubResource("%s")' % lamp])
    s.node("GarageLamp", "MeshInstance3D", "NightLights", [xf((gd[0], 2.9, P.Z1 + 0.25)), 'mesh = SubResource("%s")' % lamp])
    lights = [("DoorLight", (d[0] + 1.0, 2.1, P.Z1 + 1.0), 1.3, 7.0),
              ("GarageLight", (gd[0], 2.7, P.Z1 + 1.2), 1.2, 9.0),
              ("HallLight", (-0.6, 2.9, 2.0), 0.9, 6.0),
              ("LivingLight", (-4.75, 2.9, 3.0), 0.9, 6.5),
              ("KitchenLight", (-4.75, 2.9, -3.0), 0.9, 6.5),
              ("LandingLight", (-0.6, 5.9, -1.0), 0.8, 6.0),
              ("MainBedLight", (4.75, 5.9, 3.0), 0.8, 6.0),
              ("Bed1Light", (-4.75, 5.9, 4.0), 0.7, 5.0)]
    for name, at, energy, rng in lights:
        s.node(name, "OmniLight3D", "NightLights", [xf(at), "light_color = Color(1, 0.8, 0.52, 1)", "light_energy = %s" % f(energy),
               "omni_range = %s" % f(rng), "distance_fade_enabled = true", "distance_fade_begin = 70.0", "distance_fade_length = 25.0"])

    # Window panes, in every window opening of the outer walls, warm at night.
    s.node("WindowLights", "Node3D", ".", [xf((0, 0, 0)), 'script = ExtResource("%s")' % light_s, "glow = Color(0.95, 0.8, 0.55, 1)", "power = 1.6",
           'metadata/_about = "Item 316: the window panes, warm while the street lamps are lit (core/blocks/night_light.gd), a dim brown-grey by day. In the openings of the Model (art/house.py)."'])
    k = 0
    for axis, at, a, b, bottom, top, gaps, thick in P.WALLS[:4]:
        for mid, width, sill, head in gaps:
            if not is_window((mid, width, sill, head)):
                continue
            k += 1
            if axis == "x":
                mesh = s.res("BoxMesh", (width, head - sill, 0.04))
                pos = (mid, (sill + head) / 2, at)
            else:
                mesh = s.res("BoxMesh", (0.04, head - sill, width))
                pos = (at, (sill + head) / 2, mid)
            s.node("Pane%d" % k, "MeshInstance3D", "WindowLights", [xf(pos), 'mesh = SubResource("%s")' % mesh])
    return s


def main():
    s = build()
    text = s.text()
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print("HOUSE: wrote %s (%d nodes)" % (os.path.relpath(OUT, os.path.join(HERE, "..")), len(s.nodes)))


if __name__ == "__main__":
    main()
