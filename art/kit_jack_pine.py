"""Branches Public Places — Roof Forest & Pond (36/36, <= 1200 tris, 2 PARTS: kit_jack_pine + Serviceberry):
Young Great Lakes jack pine (~6 m) & multi-stemmed serviceberry shrub (`kit_jack_pine`).

Built in the same low-poly irregular botanical manner as `art/branches_canopy.py` (lathed
asymmetric foliage clouds with twist, lean and squash, tapered bark limbs, and the
`branches_w1` botanical palette):
  - `kit_jack_pine`: ~6.0 m windswept young jack pine with flared roots, gently leaning
    scaly trunk, crooked branches at irregular heights, and tufted asymmetric pine boughs.
  - `Serviceberry`: separate multi-stemmed native understory shrub (~1.9 m tall) with
    arching stems, layered sage/bud foliage tufts, and cream/berry blossom clusters.
Origin on ground at pine base, +Z front. Every limb >= 3.2 cm. At most 1,200 triangles.

Run with:  python3 art/build.py kit_jack_pine
Writes mods/base/models/kit_jack_pine.glb and art/data/kit_jack_pine.json.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

# Matches art/branches_w1.py & art/branches_canopy.py botanical palette.
COLOURS = {
    "bark": "#72513c",       # reddish-brown jack pine bark & serviceberry stems
    "shade": "#315a45",      # deep pine shadow underside
    "holly": "#43755a",      # core jack pine needle green
    "leaf": "#63905a",       # sunlit pine boughs & serviceberry foliage
    "bud": "#95b966",        # fresh spring growth tips
    "sage": "#86a978",       # muted northern needle & shrub highlights
    "blossom": "#f0e3c8",    # serviceberry blossom clusters
}


def bough_cloud(part, u, v, h, r, t, faces, m, rng, sides=7, lean=(0.14, -0.09)):
    """Asymmetric multi-band foliage tuft in the manner of `art/branches_canopy.py`."""
    part.lathe((u, -v),
               [(h - t * 0.36, r * 0.30), (h, r),
                (h + t * 0.38, r * 0.78), (h + t * 0.66, r * 0.24)],
               sides, [m[k] for k in faces],
               turn=rng.uniform(10.0, 24.0),
               lean=lean,
               squash=(1.0, rng.uniform(0.64, 0.94)))


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.88) for role, c in COLOURS.items()}
    b = Build("kit_jack_pine", solid_name=None)
    b.first = m["holly"]

    rng = random.Random(36)

    def limb(part, pa, pb, w):
        part.beam(bl(pa), bl(pb), w, w, m["bark"], end_width=max(0.036, w * 0.56),
                  end_height=max(0.036, w * 0.56))

    # --- 1. Young Windswept Jack Pine (~6.0 m tall, part `kit_jack_pine`) ---
    # Gently leaning, scaly trunk (y = 0.00 .. 5.45 m, 7 sides).
    trunk_lean = (0.075, -0.045)
    b.seen.lathe((0.0, 0.0),
                 [(0.00, 0.21), (0.65, 0.145), (1.90, 0.118),
                  (3.30, 0.092), (4.55, 0.064), (5.45, 0.034)],
                 7, m["bark"], turn=11.0, lean=trunk_lean)

    def trunk_pt(y):
        return (trunk_lean[0] * y, y, -trunk_lean[1] * y)

    # Four flared surface roots anchoring the trunk cleanly into roof soil.
    for i in range(4):
        ang = i * math.tau / 4.0 + 0.42
        limb(b.seen, (0.0, 0.38, 0.0),
             (math.cos(ang) * 0.56, 0.02, math.sin(ang) * 0.56), 0.115)

    # Seven irregular crooked jack pine branches spiraling unevenly up the trunk.
    branch_specs = [
        (2.10, 0.35, 1.38, 0.28, 0.98, 0.72, ("shade", "holly", "leaf")),
        (2.55, 2.30, 1.24, 0.34, 0.92, 0.68, ("shade", "holly", "sage")),
        (3.05, 4.35, 1.32, 0.30, 0.96, 0.70, ("holly", "leaf", "sage")),
        (3.55, 1.20, 1.18, 0.36, 0.88, 0.66, ("shade", "holly", "leaf")),
        (4.05, 3.40, 1.06, 0.34, 0.84, 0.64, ("holly", "leaf", "bud")),
        (4.55, 5.45, 0.92, 0.32, 0.78, 0.62, ("shade", "holly", "sage")),
        (5.00, 2.05, 0.74, 0.28, 0.70, 0.58, ("holly", "leaf", "bud")),
    ]
    for y0, ang, span, rise, r_cloud, t_cloud, faces in branch_specs:
        c, s = math.cos(ang), math.sin(ang)
        start = trunk_pt(y0)
        # Crooked mid-elbow slightly dipped/offset for authentic jack pine character.
        elbow = (start[0] + c * span * 0.52, y0 + rise * 0.35, start[2] + s * span * 0.52)
        tip = (start[0] + c * span, y0 + rise, start[2] + s * span)
        w = 0.095 if y0 < 3.5 else 0.072
        limb(b.seen, start, elbow, w)
        limb(b.seen, elbow, tip, w * 0.68)
        bough_cloud(b.seen, tip[0], tip[2], tip[1], r_cloud, t_cloud, faces, m, rng,
                    sides=7, lean=(0.14 * c + 0.06, -0.14 * s - 0.04))

    # Irregular windswept top crown tuft reaching ~6.05 m total height.
    crown_base = trunk_pt(5.45)
    bough_cloud(b.seen, crown_base[0] + 0.14, crown_base[2] - 0.10, 5.58, 0.86, 0.72,
                ("holly", "leaf", "bud"), m, rng, sides=7, lean=(0.15, -0.08))

    # --- 2. Separate Part: `Serviceberry` (Multi-Stemmed Native Understory Shrub, ~1.88 m) ---
    SX, SZ = 1.95, 0.52
    shrub = oc.Part("Serviceberry", origin=bl((SX, 0.0, SZ)))
    # Five graceful arching shrub stems rising from a tight root clump.
    for i in range(5):
        ang = i * math.tau / 5.0 + 0.28
        c, s = math.cos(ang), math.sin(ang)
        reach = rng.uniform(0.46, 0.68)
        top_y = rng.uniform(1.18, 1.56)
        tip = (SX + c * reach, top_y, SZ + s * reach)
        limb(shrub, (SX + c * 0.06, 0.02, SZ + s * 0.06), tip, 0.056)
        # Layered foliage tuft at each arching stem tip (6-sided lathe, 3 rings).
        r_tuft = rng.uniform(0.42, 0.56)
        t_tuft = rng.uniform(0.40, 0.52)
        faces = ("holly", "leaf") if i % 2 == 0 else ("leaf", "sage")
        shrub.lathe((tip[0], -tip[2]),
                    [(top_y - t_tuft * 0.30, r_tuft * 0.32),
                     (top_y + t_tuft * 0.10, r_tuft),
                     (top_y + t_tuft * 0.58, r_tuft * 0.22)],
                    6, [m[k] for k in faces],
                    turn=rng.uniform(12.0, 24.0),
                    lean=(0.18 * c, -0.18 * s),
                    squash=(1.0, rng.uniform(0.72, 0.94)))
        # Delicate cream serviceberry blossom clusters on three outer stems.
        if i in (0, 2, 4):
            shrub.lathe((tip[0] + c * 0.12, -(tip[2] + s * 0.12)),
                        [(top_y + t_tuft * 0.42, 0.05),
                         (top_y + t_tuft * 0.58, 0.14),
                         (top_y + t_tuft * 0.68, 0.05)],
                        5, m["blossom"])
    # Central upper crown foliage tuft on the serviceberry shrub.
    shrub.lathe((SX + 0.05, -(SZ - 0.04)),
                [(1.28, 0.24), (1.56, 0.54), (1.84, 0.16)],
                6, [m["leaf"], m["bud"]], turn=16.0, lean=(0.08, -0.06))

    notes = (
        "Branches Roof Forest & Pond (36/36): Young Great Lakes jack pine & serviceberry shrub "
        "(`kit_jack_pine`, ~6.05 m pine + ~1.88 m shrub, +Z front, 2 parts: `kit_jack_pine` + "
        "`Serviceberry`, <= 1200 tris). Built in the exact low-poly irregular style of "
        "`art/branches_canopy.py` with flared roots, leaning trunk, crooked pine boughs, "
        "twisted multi-band needle clouds, and a multi-stemmed flowering `Serviceberry` shrub."
    )
    record = oc.export("kit_jack_pine", [b.seen, shrub], notes=notes)
    oc.preview("kit_jack_pine", record["size_m"],
               shots=(("front", 30, 14), ("back", 210, 14)),
               middle=bl((0.55, 2.85, 0.15)))


if __name__ == "__main__":
    build()
