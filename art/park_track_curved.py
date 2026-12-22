"""Curved and banked length of prefabricated steel roller-coaster track (loose theme park piece).

Single-part ~4.35 m curved, progressively banked steel coaster track section resting on Z = 0:
- Five-segment horizontal arc with progressive banking tilt from 7 deg to 25 deg (transition curve),
  crimson-orange tubular backbone spine with bolted end flanges, inner and outer running rails with
  bare-steel top strips, six banked V-rib cross-ties, and diagonal web lacing.
- Supported cleanly on two uneven notched wooden shipping cradle skids resting flat at Z = 0.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc


def build():
    oc.reset()
    m = {
        "paint": oc.mat("paint", "#c93b2b", rough=0.52),
        "steel": oc.mat("steel", "#a9b0b6", rough=0.38),
        "metal": oc.mat("metal", "#4c5258", rough=0.60),
        "wood": oc.mat("wood", "#7e5c3a", rough=0.88),
        "label": oc.mat("label", "#e5dfd0", rough=0.80),
    }

    p = oc.Part("park_track_curved")

    # Arc of radius R = 6.60 m centred at x = -6.60 (so midpoint sits near x = 0, y = 0!)
    R = 6.60
    CX = -6.42
    N = 6
    spine_pts = []
    left_pts = []
    right_pts = []
    top_l_pts = []
    top_r_pts = []

    for i in range(N):
        t = i / (N - 1)
        ang = math.radians(-18.5 + 37.0 * t)
        # Progressive transition banking: 7 deg at -Y end to 25 deg at +Y end (asymmetric!)
        bank = math.radians(7.0 + 18.0 * t)
        nx, ny = math.cos(ang), math.sin(ang)
        sx = CX + R * nx
        sy = R * ny
        sz = 0.28 + 0.06 * t
        spine_pts.append((sx, sy, sz))

        # Radial outward unit vector (nx, ny, 0) tilted by `bank` around tangent (-ny, nx, 0)
        cb, sb = math.cos(bank), math.sin(bank)
        # Vector across rails (half-gauge 0.48 m) and up from spine (0.46 m)
        up_x, up_y, up_z = -nx * sb, -ny * sb, cb
        ac_x, ac_y, ac_z = nx * cb, ny * cb, sb
        for sgn, arr, t_arr in ((-1, left_pts, top_l_pts), (1, right_pts, top_r_pts)):
            rx = sx + up_x * 0.46 + ac_x * (sgn * 0.48)
            ry = sy + up_y * 0.46 + ac_y * (sgn * 0.48)
            rz = sz + up_z * 0.46 + ac_z * (sgn * 0.48)
            arr.append((rx, ry, rz))
            t_arr.append((rx + up_x * 0.065, ry + up_y * 0.065, rz + up_z * 0.065))

    # Backbone spine segments, inner/outer running rails, steel rail tops & diagonal web struts
    for i in range(N - 1):
        p.beam(spine_pts[i], spine_pts[i + 1], 0.26, 0.26, m["paint"])
        p.beam(left_pts[i], left_pts[i + 1], 0.125, 0.125, m["paint"])
        p.beam(right_pts[i], right_pts[i + 1], 0.125, 0.125, m["paint"])
        p.beam(top_l_pts[i], top_l_pts[i + 1], 0.08, 0.032, m["steel"])
        p.beam(top_r_pts[i], top_r_pts[i + 1], 0.08, 0.032, m["steel"])
        rail_next = right_pts[i + 1] if i % 2 == 0 else left_pts[i + 1]
        p.beam(spine_pts[i], rail_next, 0.055, 0.055, m["paint"])

    # Six banked V-rib cross-ties & cross-chord bars
    for i in range(N):
        p.beam(spine_pts[i], left_pts[i], 0.09, 0.08, m["paint"])
        p.beam(spine_pts[i], right_pts[i], 0.09, 0.08, m["paint"])
        mid_l = tuple(spine_pts[i][k] * 0.22 + left_pts[i][k] * 0.78 for k in range(3))
        mid_r = tuple(spine_pts[i][k] * 0.22 + right_pts[i][k] * 0.78 for k in range(3))
        p.beam(mid_l, mid_r, 0.065, 0.06, m["paint"])

    # End splice flanges on spine and running rails at i = 0 and i = N - 1
    for idx, nxt, sgn in ((0, 1, -1), (N - 1, N - 2, 1)):
        dx = spine_pts[idx][0] - spine_pts[nxt][0]
        dy = spine_pts[idx][1] - spine_pts[nxt][1]
        dz = spine_pts[idx][2] - spine_pts[nxt][2]
        L = math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
        ux, uy, uz = dx / L, dy / L, dz / L
        sp = spine_pts[idx]
        p.beam(sp, (sp[0] + ux * 0.07, sp[1] + uy * 0.07, sp[2] + uz * 0.07), 0.38, 0.38, m["metal"])
        for rp in (left_pts[idx], right_pts[idx]):
            p.beam(rp, (rp[0] + ux * 0.07, rp[1] + uy * 0.07, rp[2] + uz * 0.07), 0.16, 0.16, m["metal"])

    # Shipping stencil plate on one V-rib + two uneven notched timber shipping cradles at Z = 0.00
    p.box((spine_pts[2][0] + 0.15, spine_pts[2][1], spine_pts[2][2] + 0.05), (0.04, 0.30, 0.12), m["label"])
    for idx, w_skid in ((1, 1.18), (4, 1.26)):
        sx, sy, sz = spine_pts[idx]
        p.box((sx - 0.04, sy, 0.06), (w_skid, 0.20, 0.12), m["wood"])
        p.box((sx, sy, 0.14), (0.34, 0.18, 0.06), m["wood"])
        # Taller cradle block on the lower banked (-X) side to chock the tilted truss
        p.box((sx - 0.42, sy, 0.19), (0.20, 0.18, 0.16), m["wood"])

    notes = (
        "Curved and progressively banked 4.35 m length of steel roller-coaster track (single "
        "loose piece grounded on two uneven timber shipping cradles at Z = 0). Crimson-orange "
        "curved backbone spine, bolted splice flanges, six banked V-ribs, diagonal web struts, "
        "and bare-steel-topped inner and outer running rails."
    )
    record = oc.export("park_track_curved", [p], notes=notes)
    oc.preview("park_track_curved", record["size_m"], shots=(("front", 40, 22), ("back", 220, 22)))


if __name__ == "__main__":
    build()
