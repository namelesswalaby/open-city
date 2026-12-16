"""Rural Field Kit: Four Scattered Round Hay Bales (`kit_hay_bales`, each 1.50 m across x 1.20 m long).
Left organically where the baler dropped them (not in a straight row). One seen part only, NO
collision part (builder adds collider), <= 300 triangles. Zero on ground at group middle.

Run with:  python3 art/build.py kit_hay_bales
Writes mods/base/models/kit_hay_bales.glb and art/data/kit_hay_bales.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

RADIUS = 0.75       # 1.50 m diameter
LENGTH = 1.20       # 1.20 m long


def _round_bale(part, gx, gz, yaw_deg, side_mat, end_mat, sides=10):
    """Add one horizontal cylindrical hay bale lying on the ground at (gx, gz), turned `yaw_deg`."""
    ang = math.radians(yaw_deg)
    ax, az = math.cos(ang), math.sin(ang)     # cylinder axis along ground plane
    px, pz = -az, ax                          # perpendicular horizontal axis
    cy = RADIUS - 0.04                        # settled 4 cm into stubble so it never floats
    rings = []
    for sgn in (-1.0, 1.0):
        hx = gx + sgn * ax * (LENGTH / 2.0)
        hz = gz + sgn * az * (LENGTH / 2.0)
        ring = []
        for i in range(sides):
            a = math.tau * i / sides
            ca, sa = math.cos(a), math.sin(a)
            vx = hx + px * ca * RADIUS
            vy = cy + sa * RADIUS
            vz = hz + pz * ca * RADIUS
            ring.append(part._v(*bl((vx, vy, vz))))
        rings.append(ring)
    r0, r1 = rings
    s_slot = part._slot(side_mat)
    e_slot = part._slot(end_mat)
    for i in range(sides):
        j = (i + 1) % sides
        f = part.bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
        f.material_index = s_slot
        f.smooth = False
    for ring in (r0[::-1], r1):
        f = part.bm.faces.new(ring)
        f.material_index = e_slot
        f.smooth = False


def build():
    oc.reset()
    hay_side = oc.mat("hay_straw", "#c4a35a", rough=0.95)
    hay_end = oc.mat("hay_cut", "#b08c45", rough=0.96)
    hay_sun = oc.mat("hay_sun", "#cfb16b", rough=0.94)
    b = Build("kit_hay_bales", solid_name=None)
    b.first = hay_side

    # Four round bales dropped organically across a ~8 x 6 m field patch (not aligned in a row)
    bales = [
        (-2.85, -1.65, 18.0, hay_side, hay_end),
        (0.45, -2.10, -42.0, hay_sun, hay_end),
        (-1.10, 1.75, 67.0, hay_sun, hay_end),
        (2.70, 1.15, 12.0, hay_side, hay_end),
    ]
    for gx, gz, yaw, sm, em in bales:
        _round_bale(b.seen, gx, gz, yaw, sm, em, sides=10)

    # Centre the scattered group exactly on X=0 and Z=0 (Blender X=0, Y=0)
    xs = [v.co.x for v in b.seen.bm.verts]
    ys = [v.co.y for v in b.seen.bm.verts]
    dx = 0.5 * (min(xs) + max(xs))
    dy = 0.5 * (min(ys) + max(ys))
    for v in b.seen.bm.verts:
        v.co.x -= dx
        v.co.y -= dy

    notes = (
        "Rural Field Kit: Four Scattered Round Hay Bales (`kit_hay_bales`, each 1.50 m across x "
        "1.20 m long, dropped organically over ~7.2 x 5.4 m, not in a row). Zero on ground at group "
        "middle; settled 4 cm into stubble. One seen part only, no collision part, <= 300 tris."
    )
    record = oc.export("kit_hay_bales", [b.seen], notes=notes)
    oc.preview("kit_hay_bales", record["size_m"], shots=(("front", 32, 24), ("back", 212, 24)), middle=bl((0.0, 0.7, 0.0)))


if __name__ == "__main__":
    build()
