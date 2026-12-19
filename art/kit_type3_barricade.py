"""Playtest Kit (3/6, <= 150 tris, 1 part `kit_type3_barricade`):
MUTCD Type 3 road-closure barricade (`kit_type3_barricade`) for the East End closed motorway stub (NOW item 647).

Reference & Dimensions:
  - Source: FHWA MUTCD 11th Edition, Section 6K.02 & Figure 6K-1 ("Type 1, 2, and 3 Barricades").
  - Width: 8 ft (2.44 m, x = -1.22..+1.22 m; standard road-closure width >= 4 ft minimum).
  - Overall height: 5 ft (1.52 m, y = 0.00..1.52 m; exact MUTCD Type 3 minimum height).
  - Three horizontal rails: each 8 in (0.203 m) tall x 0.036 m thick, carrying 45-degree alternating
    reflective highway-orange and white diagonal stripes on both front (+Z) and back (-Z) faces.
  - Frame: two galvanized square steel uprights at x = +/-0.86 m bolted to two 1.22 m (4 ft)
    perpendicular steel skid feet resting flush at y = 0.00 m.
  - Origin on ground at center (0, 0, 0); +Z faces oncoming traffic.

Run with:  python3 art/build.py kit_type3_barricade
Writes mods/base/models/kit_type3_barricade.glb and art/data/kit_type3_barricade.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import bl

COLOURS = {
    "orange": "#eb5e12",      # MUTCD highway safety orange retroreflective stripe
    "white": "#f2f0e8",       # MUTCD white retroreflective stripe
    "edge": "#d8d4ca",        # rail edge trim (top/bottom/ends)
    "steel": "#8e969d",       # perforated galvanized steel square uprights & skid feet
}

WIDTH = 2.44        # 8 ft (MUTCD §6K.02 road-closure Type 3 width)
HEIGHT = 1.52       # 5 ft (MUTCD §6K.02 minimum Type 3 height)
RAIL_H = 0.203      # 8 in (MUTCD §6K.02 rail height 8-12 in)
RAIL_T = 0.036      # >= 3 cm rail board thickness


def box(part, c, s, mat):
    part.box(bl(c), (s[0], s[2], s[1]), mat)


_SHARED = {}


def _v(part, pt):
    """One vertex for each point of a part, shared by every face that meets there (2026-12-19:
    fresh vertices per quad let the builder's normal pass turn each quad its own way: model_holes
    found 30 flipped faces)."""
    key = (id(part), round(pt[0], 5), round(pt[1], 5), round(pt[2], 5))
    if key not in _SHARED:
        _SHARED[key] = part._v(*bl(pt))
    return _SHARED[key]


def quad(part, pts_godot, mat):
    slot = part._slot(mat)
    verts = [_v(part, pt) for pt in pts_godot]
    f = part.bm.faces.new(verts)
    f.material_index = slot
    return f


def add_striped_rail(part, y0, y1, z0, z1, m_orange, m_white, m_edge):
    """32-triangle striped Type 3 barricade rail: 6 alternating 45-deg stripes on +Z and -Z faces + 4 edge quads."""
    x_min, x_max = -WIDTH * 0.5, WIDTH * 0.5
    h = y1 - y0
    # 5 interior diagonal split lines (sloping downward to the right at 45 deg: top x_t, bottom x_t + h).
    splits_top = [-0.92, -0.51, -0.10, 0.31, 0.72]
    # Build 6 stripe quads from left to right.
    top_xs = [x_min] + splits_top + [x_max]
    bot_xs = [x_min] + [x + h for x in splits_top] + [x_max]

    for i in range(6):
        mat = m_orange if (i % 2 == 0) else m_white
        xt0, xt1 = top_xs[i], top_xs[i + 1]
        xb0, xb1 = bot_xs[i], bot_xs[i + 1]
        # Front face (+Z = z1): outward normal +Z (CCW in Godot -> bl() preserves outward winding).
        quad(part, [(xb0, y0, z1), (xb1, y0, z1), (xt1, y1, z1), (xt0, y1, z1)], mat)
        # Back face (-Z = z0): outward normal -Z.
        quad(part, [(xb1, y0, z0), (xb0, y0, z0), (xt0, y1, z0), (xt1, y1, z0)], mat)

    # Top, bottom, left, right rail edge faces (8 tris total).
    quad(part, [(x_min, y1, z1), (x_max, y1, z1), (x_max, y1, z0), (x_min, y1, z0)], m_edge)
    quad(part, [(x_min, y0, z0), (x_max, y0, z0), (x_max, y0, z1), (x_min, y0, z1)], m_edge)
    quad(part, [(x_min, y0, z0), (x_min, y0, z1), (x_min, y1, z1), (x_min, y1, z0)], m_edge)
    quad(part, [(x_max, y0, z1), (x_max, y0, z0), (x_max, y1, z0), (x_max, y1, z1)], m_edge)


def build():
    oc.reset()
    _SHARED.clear()
    m = {
        "orange": oc.mat("orange", COLOURS["orange"], rough=0.35),
        "white": oc.mat("white", COLOURS["white"], rough=0.35),
        "edge": oc.mat("edge", COLOURS["edge"], rough=0.60),
        "steel": oc.mat("steel", COLOURS["steel"], rough=0.48),
    }

    p = oc.Part("kit_type3_barricade", origin=bl((0.0, 0.0, 0.0)))

    # Two steel uprights & two perpendicular 1.22 m (4 ft) skid feet (4 boxes = 48 tris).
    for sx in (-1.0, 1.0):
        px = sx * 0.86
        box(p, (px, 0.028, 0.0), (0.064, 0.056, 1.22), m["steel"])       # horizontal skid foot
        box(p, (px, HEIGHT * 0.5, 0.0), (0.056, HEIGHT, 0.056), m["steel"])  # 5 ft square steel upright

    # Three horizontal MUTCD 8 in (0.203 m) rails bolted to the +Z face of the uprights (3 x 32 = 96 tris).
    z_back = 0.028
    z_front = z_back + RAIL_T
    for y_bot in (0.36, 0.80, 1.24):
        add_striped_rail(p, y_bot, y_bot + RAIL_H, z_back, z_front, m["orange"], m["white"], m["edge"])

    notes = (
        "Playtest Kit (3/6): MUTCD Type 3 road-closure barricade (`kit_type3_barricade`, 2.44 x 1.22 x 1.52 m, "
        "+Z traffic face, 1 part, <= 150 tris). Built to FHWA MUTCD 11th Ed. §6K.02 & Fig. 6K-1: 8 ft (2.44 m) "
        "wide, 5 ft (1.52 m) tall, three 8 in (0.203 m) horizontal rails with 45-degree alternating orange and "
        "white stripes on both front and back faces, mounted on two galvanized steel legs and 4 ft skid feet."
    )
    record = oc.export("kit_type3_barricade", [p], notes=notes)
    oc.preview("kit_type3_barricade", record["size_m"],
               shots=(("front", 28, 12), ("back", 208, 12)),
               middle=bl((0.0, 0.76, 0.0)))


if __name__ == "__main__":
    build()
