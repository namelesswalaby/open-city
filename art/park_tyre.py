"""Heavy hollow rubber fender and loader tyre (loose theme park piece).

Single-part 1.08 m outer diameter watertight hollow rubber tyre lying flat on Z = 0:
- Twelve-sided swept hollow torus with inner rim bead opening, bulging sidewalls, and proud outer
  lug tread blocks (two adjacent lugs scuffed lower on one side).
- Asymmetric yard wear: dried mud crust caked along one lower sidewall arc and a yellow chalk
  salvage mark on the opposite upper shoulder.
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
        "rubber": oc.mat("rubber", "#242629", rough=0.86),
        "tread": oc.mat("tread", "#1a1c1e", rough=0.90),
        "mud": oc.mat("mud", "#68553d", rough=0.93),
        "chalk": oc.mat("chalk", "#d6c878", rough=0.82),
    }

    p = oc.Part("park_tyre")

    # Watertight 12-sided hollow tyre cross-section swept around Z, grounded strictly at Z = 0.00!
    N = 12
    sec = [
        (0.26, 0.05),   # 0: bottom inner bead
        (0.45, 0.00),   # 1: bottom contact patch inner
        (0.51, 0.03),   # 2: bottom outer shoulder
        (0.53, 0.17),   # 3: mid outer tread
        (0.51, 0.31),   # 4: top outer shoulder
        (0.45, 0.34),   # 5: top sidewall crown
        (0.26, 0.29),   # 6: top inner bead
        (0.24, 0.17),   # 7: inner rim lip
    ]
    rings = []
    for i in range(N):
        ang = math.tau * i / N + 0.10
        ca, sa = math.cos(ang), math.sin(ang)
        # Slight uneven tyre sag on one side so it looks weathered, never dipping below Z = 0.00
        wear = 0.015 if i in (7, 8) else 0.0
        ring = []
        for k, (r, z) in enumerate(sec):
            rr = r - (wear if k in (2, 3, 4) else 0.0)
            ring.append(p._v(ca * rr, sa * rr, z))
        rings.append(ring)

    M = len(sec)
    for i in range(N):
        j = (i + 1) % N
        for k in range(M):
            kk = (k + 1) % M
            if i in (2, 3, 4) and k in (1, 2, 3):
                mat = m["mud"]
            elif k in (2, 3):
                mat = m["tread"]
            else:
                mat = m["rubber"]
            f = p.bm.faces.new((rings[i][k], rings[j][k], rings[j][kk], rings[i][kk]))
            f.material_index = p._slot(mat)
            f.smooth = False

    # Proud heavy loader tread lugs embedded cleanly into each 12-gon chord midpoint (0.53 * cos 15 deg = 0.512)
    chord_r = 0.53 * math.cos(math.pi / N)
    for i in range(N):
        ang = math.tau * (i + 0.5) / N + 0.10
        ca, sa = math.cos(ang), math.sin(ang)
        tx, ty = -sa, ca
        wear_off = 0.014 if i in (7, 8) else 0.0
        r_lug = chord_r - wear_off + 0.004
        mat_lug = m["mud"] if i in (2, 3) else m["tread"]
        p.beam((ca * r_lug - tx * 0.055, sa * r_lug - ty * 0.055, 0.07),
               (ca * r_lug + tx * 0.055, sa * r_lug + ty * 0.055, 0.27),
               0.044, 0.07, mat_lug)

    # Asymmetric yellow chalk mark embedded flush on one upper sidewall chord
    p.beam((-0.34, -0.22, 0.326), (-0.18, -0.35, 0.326), 0.08, 0.024, m["chalk"])

    notes = (
        "Heavy 1.08 m hollow rubber loader and bumper-ride tyre (0.34 m thick, single loose "
        "piece grounded flat at Z = 0). Watertight twelve-sided hollow tyre with inner rim "
        "opening, angled outer tread lugs with two scuffed lugs on one flank, dried mud patch, "
        "and a yellow chalk salvage mark on the upper sidewall."
    )
    record = oc.export("park_tyre", [p], notes=notes)
    oc.preview("park_tyre", [1.35, 1.35, record["size_m"][2]], shots=(("front", 35, 28), ("back", 215, 28)))


if __name__ == "__main__":
    build()
