"""Midwest Kit: octagonal town-square park bandstand (8.00 m across), raised stage floor
with five front steps, slim turned posts, spindle railing, and bell-cast eight-sided roof.

Run with:  python3 art/build.py kit_bandstand
Writes mods/base/models/kit_bandstand.glb and art/data/kit_bandstand.json.

A classic 1890s Midwest courthouse-square / park octagonal Victorian bandstand:
  * Footprint: regular 8-sided pavilion, 8.00 m flat-to-flat across (flat faces aligned with
    cardinal axes so the front +Z stairs dock cleanly onto a flat face).
  * Raised Stage: rusticated Indiana-limestone base drum (-0.40 .. +0.90 m) topped by a warm
    stained-oak bandstand floor deck, reached via five wide walkable steps (+Z) with newel posts.
  * Superstructure: eight slim white-painted turned posts at the octagon corners, spindle
    balustrade closing 7 of the 8 sides (front +Z stair face open), decorative frieze fascia
    with brackets, warm beadboard ceiling with central hanging brass globe lamp, and a sweeping
    bell-cast 8-sided verdigris-copper / slate roof rising to a brass finial at 7.75 m.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (steps face +Z).
Zero on ground at centre.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "stone": "#b6afa0",
    "stone_cap": "#d6d0c2",
    "deck": "#7d5938",
    "trim": "#f2ede0",
    "trim_shadow": "#dad3c3",
    "roof": "#3d6b59",
    "roof_dark": "#2d5244",
    "brass": "#cfa446",
    "lamp": "#f5e8ba",
    "dark": "#1b1d1f",
}

APOTHEM = 4.00                     # Exact 8.00 m across flat-to-flat!
RADIUS = APOTHEM / math.cos(math.pi / 8)  # 4.3296 m corner circumradius
FLOOR_Y = 0.90                     # 5 risers x 0.18 m
EAVE_Y = 3.95


def _oct_pts(r):
    """8 vertices of regular octagon with flat faces at +-X, +-Z, CCW in Blender (x, -z)."""
    # Angles in game (x, z) clockwise so CCW in Blender (x, -z): start at +67.5 deg (+Z/+X) going -45 deg
    pts = []
    for k in range(8):
        ang = math.radians(67.5 - k * 45.0)
        pts.append((math.cos(ang) * r, math.sin(ang) * r))
    return pts


def _oct_frustum(b, r0, y0, r1, y1, mat, solid=False):
    """Exact 8-sided frustum aligned with `_oct_pts` so roof hips land dead-centre on the 8 posts."""
    for part in b._parts(solid, True):
        m_use = mat if part is b.seen else b.first
        slot = part._slot(m_use)
        lo = [part._v(*bl((x, y0, z))) for x, z in _oct_pts(r0)]
        if r1 <= 1e-4:
            apex = part._v(*bl((0.0, y1, 0.0)))
            f_bot = part.bm.faces.new(lo[::-1])
            f_bot.material_index = slot
            for i in range(8):
                j = (i + 1) % 8
                f = part.bm.faces.new((lo[i], lo[j], apex))
                f.material_index = slot
        else:
            hi = [part._v(*bl((x, y1, z))) for x, z in _oct_pts(r1)]
            f_bot = part.bm.faces.new(lo[::-1])
            f_bot.material_index = slot
            f_top = part.bm.faces.new(hi)
            f_top.material_index = slot
            for i in range(8):
                j = (i + 1) % 8
                f = part.bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
                f.material_index = slot


def _spindle_rail(b, m, p0, p1, y_base):
    """Delicate Victorian spindle balustrade between two octagon corner posts."""
    x0, z0 = p0
    x1, z1 = p1
    b.beam((x0, y_base + 0.88, z0), (x1, y_base + 0.88, z1), 0.11, 0.08, m["trim"], solid=True)
    b.beam((x0, y_base + 0.14, z0), (x1, y_base + 0.14, z1), 0.09, 0.07, m["trim"])
    dist = math.hypot(x1 - x0, z1 - z0)
    n = max(4, int(dist / 0.22))
    for k in range(1, n):
        t = k / n
        b.box((x0 + (x1 - x0) * t, y_base + 0.51, z0 + (z1 - z0) * t), (0.045, 0.72, 0.045), m["trim"])


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.28 if role in ("brass", "lamp") else 0.87) for role, c in COLOURS.items()}
    b = Build("kit_bandstand")
    b.first = m["trim"]

    # --- Raised Octagonal Limestone Base (-0.40 .. +0.90 m) & Stained Wood Stage Deck ---
    b.slab(_oct_pts(RADIUS), -0.40, FLOOR_Y - 0.08, m["stone"], solid=True)
    b.slab(_oct_pts(RADIUS + 0.10), FLOOR_Y - 0.08, FLOOR_Y, m["stone_cap"], solid=True)
    b.slab(_oct_pts(RADIUS - 0.08), FLOOR_Y, FLOOR_Y + 0.028, m["deck"])

    # --- Five Wide Walkable Front Steps (+Z, z = +4.00 .. +5.40 m) aligned straight into front octagon posts ---
    for k in range(5):
        st = FLOOR_Y - k * 0.18
        b.box((0.0, st / 2, APOTHEM + k * 0.28 + 0.14), (2.86, st, 0.28), m["deck"], solid=True)
    for sx in (-1.56, 1.56):
        b.box((sx, 0.45, APOTHEM + 0.70), (0.28, 0.90, 1.40), m["stone"], solid=True)
        b.box((sx, 0.94, APOTHEM + 0.70), (0.34, 0.09, 1.48), m["stone_cap"])
        # Turned white newel post & handrail connecting straight into the front octagon post!
        b.box((sx, 0.94 + 0.42, APOTHEM + 1.32), (0.16, 0.84, 0.16), m["trim"], solid=True)
        b.box((sx, 0.94 + 0.88, APOTHEM + 1.32), (0.20, 0.12, 0.20), m["trim"])
        b.beam((sx, FLOOR_Y + 0.88, 3.78), (sx, 0.94 + 0.76, APOTHEM + 1.32), 0.09, 0.08, m["trim"])

    # --- Eight Slim Turned White Posts, Spindle Railing (7 sides open on +Z!), & Eaves Frieze ---
    post_pts = _oct_pts(RADIUS - 0.24)
    for idx, (px, pz) in enumerate(post_pts):
        # Square pedestal base + slim turned classical shaft + capital
        b.box((px, FLOOR_Y + 0.44, pz), (0.22, 0.88, 0.22), m["trim"], solid=True)
        b.seen.lathe((px, -pz), [(FLOOR_Y + 0.88, 0.095), (FLOOR_Y + 1.05, 0.072),
                                 (EAVE_Y - 0.36, 0.064), (EAVE_Y - 0.20, 0.098)], 10, m["trim"])
        b.hit((px, (FLOOR_Y + EAVE_Y) / 2, pz), (0.20, EAVE_Y - FLOOR_Y, 0.20))
        b.box((px, EAVE_Y - 0.10, pz), (0.24, 0.20, 0.24), m["trim"])

        # Connect neighboring posts with eaves beam + railing (skip index 7->0 which is the +Z front stair face!)
        nxt = post_pts[(idx + 1) % 8]
        # Eave header beam & ornamental frieze bar all 8 sides
        b.beam((px, EAVE_Y + 0.04, pz), (nxt[0], EAVE_Y + 0.04, nxt[1]), 0.18, 0.24, m["trim"], solid=True)
        b.beam((px, EAVE_Y - 0.22, pz), (nxt[0], EAVE_Y - 0.22, nxt[1]), 0.07, 0.07, m["trim_shadow"])
        # Check whether this edge is the South (+Z) front entrance edge (both z > +3.5)
        if not (pz > 3.2 and nxt[1] > 3.2):
            _spindle_rail(b, m, (px, pz), nxt, FLOOR_Y)

    # --- Warm Beadboard Ceiling Soffit & Central Hanging Vintage Globe Lamp ---
    b.slab(_oct_pts(RADIUS - 0.12), EAVE_Y - 0.02, EAVE_Y + 0.12, m["trim_shadow"])
    b.box((0.0, EAVE_Y - 0.34, 0.0), (0.06, 0.64, 0.06), m["brass"])
    b.seen.lathe((0.0, 0.0), [(EAVE_Y - 0.84, 0.0), (EAVE_Y - 0.74, 0.18), (EAVE_Y - 0.58, 0.20),
                              (EAVE_Y - 0.48, 0.08)], 10, m["lamp"])

    # --- Sweeping Bell-Cast Octagonal Roof (aligned dead-on with all 8 posts!) & Brass Finial ---
    # White octagonal eave cornice ring + 3-tier sweeping verdigris pagoda roof curve!
    _oct_frustum(b, RADIUS + 0.52, EAVE_Y - 0.02, RADIUS + 0.62, EAVE_Y + 0.14, m["trim"], solid=True)
    _oct_frustum(b, RADIUS + 0.68, EAVE_Y + 0.12, RADIUS * 0.72, EAVE_Y + 0.96, m["roof"], solid=True)
    _oct_frustum(b, RADIUS * 0.72, EAVE_Y + 0.96, RADIUS * 0.34, EAVE_Y + 2.02, m["roof"], solid=True)
    _oct_frustum(b, RADIUS * 0.34, EAVE_Y + 2.02, 0.0, EAVE_Y + 3.05, m["roof_dark"], solid=True)
    # Crisp roof hip rib trim lines down all 8 corners + gleaming brass ball-and-spire finial (7.85 m)
    for (px, pz) in _oct_pts(RADIUS + 0.68):
        p_mid = (px * 0.72 / (RADIUS + 0.68) * RADIUS, pz * 0.72 / (RADIUS + 0.68) * RADIUS)
        b.beam((px, EAVE_Y + 0.15, pz), (p_mid[0], EAVE_Y + 0.98, p_mid[1]), 0.06, 0.06, m["roof_dark"])
        b.beam((p_mid[0], EAVE_Y + 0.98, p_mid[1]), (0.0, EAVE_Y + 3.06, 0.0), 0.06, 0.06, m["roof_dark"])
    b.seen.lathe((0.0, 0.0), [(EAVE_Y + 2.95, 0.20), (EAVE_Y + 3.22, 0.24),
                              (EAVE_Y + 3.42, 0.08), (EAVE_Y + 3.90, 0.0)], 10, m["brass"])

    notes = (
        "Midwest kit octagonal park bandstand gazebo (8.00 m across flat-to-flat, 9.8 m roof eave "
        "span, brass finial 7.85 m). Raised 0.90 m limestone base drum and stained-oak stage floor "
        "reached by five walkable front steps (+Z) with newel posts, eight slim white turned posts "
        "and Victorian spindle balustrade closing 7 of 8 sides, central hanging brass globe lamp, "
        "and a sweeping bell-cast eight-sided verdigris roof aligned cleanly to the posts. Front "
        "stairs face +Z; zero on ground at centre. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_bandstand", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_bandstand", record["size_m"], shots=(("front", 28, 18), ("back", 208, 18)), middle=bl((0, 3.6, 0.0)))


if __name__ == "__main__":
    build()
