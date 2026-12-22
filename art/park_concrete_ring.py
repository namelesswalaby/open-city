"""Precast hollow concrete culvert and manhole ring (loose theme park piece).

Single-part 1.50 m outer diameter hollow precast concrete ring standing upright on Z = 0:
- Watertight twelve-sided hollow annular barrel with flared bell base at Z = 0, stepped upper
  spigot joint lip (0.94 m), and a chipped spall notch along one side of the rim.
- Asymmetric details: darker damp concrete stain band at the foot, two recessed steel lifting-pin
  eyes at slightly different heights, and a faded orange inspection stencil patch on one flank.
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
        "concrete": oc.mat("concrete", "#a4a199", rough=0.90),
        "concrete_dark": oc.mat("concrete_dark", "#7c7971", rough=0.92),
        "concrete_raw": oc.mat("concrete_raw", "#bebbb2", rough=0.88),
        "metal": oc.mat("metal", "#554b44", rough=0.72),
        "mark": oc.mat("mark", "#bf5634", rough=0.82),
    }

    p = oc.Part("park_concrete_ring")

    # Build a watertight 12-sided hollow ring by sweeping a closed 7-point wall cross-section around Z!
    N = 12
    # Cross-section (radius, z) clockwise around the ring wall:
    # 0: inner bottom, 1: outer bottom (bell), 2: bell top, 3: barrel outer, 4: spigot shoulder,
    # 5: spigot outer top, 6: inner top
    base_sec = [
        (0.54, 0.00),
        (0.75, 0.00),
        (0.75, 0.18),
        (0.70, 0.23),
        (0.70, 0.85),
        (0.63, 0.85),
        (0.63, 0.94),
        (0.54, 0.94),
    ]
    rings = []
    for i in range(N):
        ang = math.tau * i / N + 0.15
        ca, sa = math.cos(ang), math.sin(ang)
        # Asymmetric human imperfection: station i == 2 has a chipped/spalled upper lip!
        chip = 0.05 if i == 2 else (0.02 if i == 3 else 0.0)
        ring = []
        for k, (r, z) in enumerate(base_sec):
            zz = z - chip if k in (5, 6, 7) else z
            rr = r - (0.015 if (i == 2 and k == 4) else 0.0)
            ring.append(p._v(ca * rr, sa * rr, zz))
        rings.append(ring)

    M = len(base_sec)
    # Material per cross-section edge k -> (k+1)%M
    edge_mats = [
        m["concrete_dark"],   # 0->1 bottom face
        m["concrete_dark"],   # 1->2 bell outer skirt (damp stain band)
        m["concrete"],        # 2->3 bell bevel
        m["concrete"],        # 3->4 main outer barrel
        m["concrete_raw"],    # 4->5 spigot shoulder
        m["concrete_raw"],    # 5->6 spigot outer lip
        m["concrete_raw"],    # 6->7 top rim
        m["concrete_dark"],   # 7->0 inner hollow bore wall
    ]
    for i in range(N):
        j = (i + 1) % N
        for k in range(M):
            kk = (k + 1) % M
            mat = m["concrete_raw"] if (i in (1, 2, 3) and k in (4, 5, 6)) else edge_mats[k]
            f = p.bm.faces.new((rings[i][k], rings[j][k], rings[j][kk], rings[i][kk]))
            f.material_index = p._slot(mat)
            f.smooth = False

    # Two rusted steel lifting-loop lugs embedded in opposite flanks + stencilled lot mark
    p.box((0.70, 0.06, 0.56), (0.08, 0.14, 0.12), m["metal"])
    p.box((-0.70, -0.04, 0.53), (0.08, 0.14, 0.12), m["metal"])
    p.box((0.18, -0.69, 0.54), (0.28, 0.04, 0.18), m["mark"])

    notes = (
        "Precast hollow concrete culvert ring (1.50 m outer diameter, 1.08 m bore, 0.94 m tall, "
        "single loose piece grounded at Z = 0). Watertight twelve-sided hollow concrete ring with "
        "flared damp-stained bell base, stepped upper spigot joint lip with one chipped edge, "
        "two steel lifting lugs, and an orange stencil patch."
    )
    record = oc.export("park_concrete_ring", [p], notes=notes)
    oc.preview("park_concrete_ring", record["size_m"], shots=(("front", 35, 24), ("back", 215, 24)))


if __name__ == "__main__":
    build()
