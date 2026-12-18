"""The Branches, West 1 Signs (Item 544): reusable PS2-era architectural sign set for West 1.

Run with:  python3 art/build.py branches_signs
Writes mods/base/models/branches_signs.glb, art/data/branches_signs.json, and previews.

Five separate named parts, each with its own local origin centred on its back face (z = 0.0)
against the wall, facing +Z, with NO collision mesh:
  1. `sign_garden_entrance`   (3.40 x 0.92 m): large WEST 1 over smaller GARDEN (above 4 m opening)
  2. `sign_south_exit`        (1.90 x 0.98 m): straight-ahead CLINIC (first turn) & SCHOOL (next
                                               garden) over left-pointing NORTH CROSSING
  3. `sign_elevator_west_1`   (1.50 x 0.72 m): large 1 beside WEST 1 / GARDEN
  4. `sign_elevator_station`  (1.50 x 0.72 m): matching large 0 beside WEST 1 / STATION (level below)
  5. `sign_apartment_plaque`  (0.38 x 0.18 m): private entry plaque with twin slim brass V-leaves
                                               and sample lettering test address W1-01-01

Palette: deep green `#254a43`, warm ivory `#ffebbd`, fine brass edge `#bd944c`.
Lettering uses `art/lib/strokes.py`; edit `SIGNS` below to change wording or numbers.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import bl
import strokes

COLOURS = {
    "sign_green": "#254a43",
    "sign_ivory": "#ffebbd",
    "sign_brass": "#bd944c",
}

# Editable wording and numbers for the West 1 sign set (item 544)
SIGNS = {
    "garden_entrance": {
        "title": "WEST 1",
        "subtitle": "GARDEN",
        "size": (3.40, 0.92, 0.036),
    },
    "south_exit": {
        "ahead_first": "CLINIC",
        "ahead_next": "SCHOOL",
        "left_label": "NORTH CROSSING",
        "size": (1.96, 1.02, 0.034),
    },
    "elevator_west_1": {
        "level": "1",
        "court": "WEST 1",
        "place": "GARDEN",
        "size": (1.50, 0.72, 0.032),
    },
    "elevator_station": {
        "level": "0",                # level below 1 (uses slashed 0; avoids S/5 ambiguity in strokes.py)
        "court": "WEST 1",
        "place": "STATION",
        "size": (1.50, 0.72, 0.032),
    },
    "apartment_plaque": {
        "address": "W1-01-01",       # sample court-floor-home address for lettering test only
        "size": (0.38, 0.18, 0.016),
    },
    "south_exit_blank": {
        "size": (3.40, 0.92, 0.036), # same size and brass frame as sign_garden_entrance, blank face
    },
    "apt_plaque_blank": {
        "size": (0.25, 0.12, 0.016), # small apartment door plaque, brass V-leaf emblem & frame, blank face
    },
}


class SignBuilder:
    """Thin game-axis helper bound to one named `oc.Part` so `strokes.paint` writes into that
    exact part with scaled letter relief (back at local z = 0.0, front facing +Z, no collider)."""

    def __init__(self, name, origin_game, relief=0.016):
        self.ox, self.oy, self.oz = origin_game
        self.part = oc.Part(name, origin=bl(origin_game))
        self.relief = relief

    def _world(self, p):
        return bl((self.ox + p[0], self.oy + p[1], self.oz + p[2]))

    def box(self, c, s, material, solid=False, seen=True, faces=None):
        # Clamp stroke endpoint box thickness cleanly to `self.relief` when called by strokes.paint
        dz = min(s[2], self.relief) if abs(s[2] - 0.03) < 1e-6 else s[2]
        self.part.box(self._world(c), (s[0], dz, s[1]), material, faces=faces)

    def beam(self, a, b_pt, width, height, material, solid=False, seen=True):
        w = min(width, self.relief) if abs(width - 0.03) < 1e-6 else width
        h = min(height, self.relief) if abs(height - 0.03) < 1e-6 else height
        self.part.beam(self._world(a), self._world(b_pt), w, h, material)


def _board(sb, m, w, h, d, rim_w=0.024, rim_proj=0.008):
    """Deep-green sign board (back strictly flush at local z = 0.0) framed by a fine brass edge."""
    sb.box((0.0, 0.0, d / 2.0), (w, h, d), m["sign_green"])
    # Brass edge starts 2 mm forward of the back wall so there is zero back-face z-fighting
    z_back = 0.002
    z_front = d + rim_proj
    rz = (z_back + z_front) / 2.0
    rd = z_front - z_back
    # Fine brass perimeter edge frame (clean non-overlapping corners)
    sb.box((0.0, h / 2.0 - rim_w / 2.0, rz), (w, rim_w, rd), m["sign_brass"])
    sb.box((0.0, -h / 2.0 + rim_w / 2.0, rz), (w, rim_w, rd), m["sign_brass"])
    sb.box((-w / 2.0 + rim_w / 2.0, 0.0, rz), (rim_w, h - rim_w * 2.0, rd), m["sign_brass"])
    sb.box((w / 2.0 - rim_w / 2.0, 0.0, rz), (rim_w, h - rim_w * 2.0, rd), m["sign_brass"])


def _paint_left(sb, mat, text, left_x, cy, cz, unit, stroke):
    """Paint `text` left-aligned starting at `left_x` on the +Z sign face."""
    w = strokes.wide(text, unit)
    strokes.paint(sb, mat, text, (left_x + w / 2.0, cy, cz), (1, 0), unit, stroke)


def _arrow_up(sb, mat, cx, cy, cz, size=0.17, thick=0.028):
    """Simple solid upward (straight-ahead) wayfinding arrow facing +Z."""
    half = size / 2.0
    # Vertical shaft
    sb.box((cx, cy - half * 0.12, cz), (thick, size * 0.76, sb.relief), mat)
    # Crisp solid chevron head meeting cleanly at tip
    tip = (cx, cy + half, cz)
    sb.beam(tip, (cx - half * 0.68, cy + half * 0.14, cz), sb.relief, thick, mat)
    sb.beam(tip, (cx + half * 0.68, cy + half * 0.14, cz), sb.relief, thick, mat)
    # Solid filled inner triangle so the arrowhead reads cleanly as one solid arrow at 10 m
    sb.box((cx, cy + half * 0.44, cz), (half * 0.56, half * 0.34, sb.relief), mat)
    sb.box((cx, cy + half * 0.72, cz), (half * 0.24, half * 0.24, sb.relief), mat)


def _arrow_left(sb, mat, cx, cy, cz, size=0.17, thick=0.028):
    """Simple solid leftward wayfinding arrow facing +Z."""
    half = size / 2.0
    # Horizontal shaft
    sb.box((cx + half * 0.12, cy, cz), (size * 0.76, thick, sb.relief), mat)
    # Crisp solid chevron head pointing -X (reader's left)
    tip = (cx - half, cy, cz)
    sb.beam(tip, (cx - half * 0.14, cy + half * 0.68, cz), sb.relief, thick, mat)
    sb.beam(tip, (cx - half * 0.14, cy - half * 0.68, cz), sb.relief, thick, mat)
    # Solid filled inner triangle
    sb.box((cx - half * 0.44, cy, cz), (half * 0.34, half * 0.56, sb.relief), mat)
    sb.box((cx - half * 0.72, cy, cz), (half * 0.24, half * 0.24, sb.relief), mat)


def _brass_v_leaves(sb, mat, cx, cy, cz, span=0.072, height=0.044):
    """Two slim brass leaves opening upward like a V — reserved exclusively for private entries."""
    # Tiny brass stem base at bottom vertex of the V
    sb.box((cx, cy - height * 0.46, cz), (0.008, 0.009, sb.relief), mat)
    for sx in (-1, 1):
        # Tapered slim leaf blade opening outward/upward at ~38 deg from vertical
        p0 = (cx + sx * 0.004, cy - height * 0.38, cz)
        p1 = (cx + sx * span * 0.52, cy + height * 0.08, cz)
        p2 = (cx + sx * span * 0.92, cy + height * 0.46, cz)
        sb.part.beam(sb._world(p0), sb._world(p1), sb.relief, 0.007, mat, end_width=sb.relief, end_height=0.014)
        sb.part.beam(sb._world(p1), sb._world(p2), sb.relief, 0.014, mat, end_width=sb.relief, end_height=0.004)


def build_garden_entrance(m, origin):
    cfg = SIGNS["garden_entrance"]
    w, h, d = cfg["size"]
    sb = SignBuilder("sign_garden_entrance", origin, relief=0.018)
    _board(sb, m, w, h, d, rim_w=0.028, rim_proj=0.010)
    z_face = d + 0.009
    # Large WEST 1 over smaller GARDEN (generous scale for mounting above a 4 m opening)
    u_top = strokes.fit(cfg["title"], w - 0.50, 0.062)
    strokes.paint(sb, m["sign_ivory"], cfg["title"], (0.0, 0.16, z_face), (1, 0), u_top, u_top * 0.88)
    # Fine brass hairline rule between court name and garden label
    sb.box((0.0, -0.075, d + 0.004), (w - 0.56, 0.012, 0.008), m["sign_brass"])
    u_sub = strokes.fit(cfg["subtitle"], w - 0.80, 0.030)
    strokes.paint(sb, m["sign_ivory"], cfg["subtitle"], (0.0, -0.25, z_face), (1, 0), u_sub, u_sub * 0.92)
    return sb.part


def build_south_exit(m, origin):
    cfg = SIGNS["south_exit"]
    w, h, d = cfg["size"]
    sb = SignBuilder("sign_south_exit", origin, relief=0.016)
    _board(sb, m, w, h, d, rim_w=0.024, rim_proj=0.009)
    z_face = d + 0.008

    # Straight-ahead destinations at top (CLINIC turns off first, SCHOOL opens onto next garden),
    # separated by a fine brass divider from left-pointing NORTH CROSSING below.
    arrow_x = -w / 2.0 + 0.21
    text_x = -w / 2.0 + 0.39
    avail = w / 2.0 - text_x - 0.12
    unit = strokes.fit(cfg["left_label"], avail, 0.023)
    st = unit * 0.92

    # Row 1: straight ahead -> CLINIC (first turn-off)
    _arrow_up(sb, m["sign_ivory"], arrow_x, 0.31, z_face, size=0.165, thick=0.028)
    _paint_left(sb, m["sign_ivory"], cfg["ahead_first"], text_x, 0.31, z_face, unit, st)
    # Row 2: straight ahead -> SCHOOL (next garden)
    _arrow_up(sb, m["sign_ivory"], arrow_x, 0.05, z_face, size=0.165, thick=0.028)
    _paint_left(sb, m["sign_ivory"], cfg["ahead_next"], text_x, 0.05, z_face, unit, st)
    # Fine brass separator rule between straight-ahead group and left-turn junction
    sb.box((0.0, -0.11, d + 0.004), (w - 0.22, 0.012, 0.008), m["sign_brass"])
    # Row 3: left -> NORTH CROSSING
    _arrow_left(sb, m["sign_ivory"], arrow_x, -0.29, z_face, size=0.165, thick=0.028)
    _paint_left(sb, m["sign_ivory"], cfg["left_label"], text_x, -0.29, z_face, unit, st)
    return sb.part


def build_elevator_landing(name, cfg_key, m, origin):
    cfg = SIGNS[cfg_key]
    w, h, d = cfg["size"]
    sb = SignBuilder(name, origin, relief=0.016)
    _board(sb, m, w, h, d, rim_w=0.022, rim_proj=0.008)
    z_face = d + 0.008

    # Oversized level code (`1` or `S`) on left beside vertical brass divider and right text stack
    u_lvl = 0.070
    strokes.paint(sb, m["sign_ivory"], cfg["level"], (-0.47, 0.0, z_face), (1, 0), u_lvl, u_lvl * 0.85)
    sb.box((-0.21, 0.0, d + 0.004), (0.014, h - 0.16, 0.008), m["sign_brass"])

    text_x = -0.10
    avail = w / 2.0 - text_x - 0.10
    u_top = strokes.fit(cfg["court"], avail, 0.031)
    u_bot = strokes.fit(cfg["place"], avail, 0.025)
    _paint_left(sb, m["sign_ivory"], cfg["court"], text_x, 0.145, z_face, u_top, u_top * 0.90)
    _paint_left(sb, m["sign_ivory"], cfg["place"], text_x, -0.145, z_face, u_bot, u_bot * 0.92)
    return sb.part


def build_apartment_plaque(m, origin):
    cfg = SIGNS["apartment_plaque"]
    w, h, d = cfg["size"]
    sb = SignBuilder("sign_apartment_plaque", origin, relief=0.006)
    _board(sb, m, w, h, d, rim_w=0.009, rim_proj=0.004)
    z_face = d + 0.003

    # Two slim brass leaves opening like a V (private entry emblem only) above sample address
    _brass_v_leaves(sb, m["sign_brass"], 0.0, 0.038, z_face, span=0.068, height=0.042)
    u_addr = strokes.fit(cfg["address"], w - 0.065, 0.0076)
    strokes.paint(sb, m["sign_ivory"], cfg["address"], (0.0, -0.034, z_face), (1, 0), u_addr, u_addr * 1.05)
    return sb.part


def build_south_exit_blank(m, origin):
    """Blank exit sign (`SouthExit`) for the south walk: exact size & brass frame of GardenEntrance."""
    w, h, d = SIGNS["south_exit_blank"]["size"]
    sb = SignBuilder("SouthExit", origin, relief=0.018)
    _board(sb, m, w, h, d, rim_w=0.028, rim_proj=0.010)
    return sb.part


def build_apt_plaque_blank(m, origin):
    """Blank apartment door plaque (`AptPlaque`, 0.25 x 0.12 m): brass frame & twin V-leaf emblem."""
    w, h, d = SIGNS["apt_plaque_blank"]["size"]
    sb = SignBuilder("AptPlaque", origin, relief=0.005)
    _board(sb, m, w, h, d, rim_w=0.008, rim_proj=0.004)
    z_face = d + 0.003
    _brass_v_leaves(sb, m["sign_brass"], 0.0, 0.025, z_face, span=0.048, height=0.028)
    return sb.part


def build():
    oc.reset()
    m = {
        "sign_green": oc.mat("sign_green", COLOURS["sign_green"], rough=0.74),
        "sign_ivory": oc.mat("sign_ivory", COLOURS["sign_ivory"], rough=0.46),
        "sign_brass": oc.mat("sign_brass", COLOURS["sign_brass"], rough=0.34),
    }

    # Arrange all 7 separate named parts neatly on the z = 0.0 wall plane (each with its own local
    # origin centred on its back face, facing +Z, zero overlap, NO collision parts).
    parts = [
        build_garden_entrance(m, (-1.10, 2.35, 0.0)),
        build_south_exit(m, (1.85, 2.35, 0.0)),
        build_elevator_landing("sign_elevator_west_1", "elevator_west_1", m, (-1.65, 1.15, 0.0)),
        build_elevator_landing("sign_elevator_station", "elevator_station", m, (0.15, 1.15, 0.0)),
        build_apartment_plaque(m, (1.45, 1.45, 0.0)),
        build_south_exit_blank(m, (-1.10, 3.55, 0.0)),
        build_apt_plaque_blank(m, (1.45, 1.10, 0.0)),
    ]

    notes = (
        "The Branches, West 1 Signs (Items 544 & 577): seven separate named wall-mounted PS2-era sign "
        "parts in deep green (#254a43), warm ivory (#ffebbd) and fine brass edge (#bd944c) using "
        "`art/lib/strokes.py` (no collision; each part origin centred on back face at z = 0.0, "
        "facing +Z). Existing five West 1 parts: `sign_garden_entrance` (3.40 x 0.92 m), "
        "`sign_south_exit` (1.96 x 1.02 m), `sign_elevator_west_1` (1.50 x 0.72 m), "
        "`sign_elevator_station` (1.50 x 0.72 m), `sign_apartment_plaque` (0.38 x 0.18 m). "
        "Added blank parts: `SouthExit` (3.40 x 0.92 m, GardenEntrance size/frame, blank face) "
        "and `AptPlaque` (0.25 x 0.12 m, brass frame & twin V-leaf emblem, blank face)."
    )
    record = oc.export("branches_signs", parts, notes=notes)
    oc.preview("branches_signs", record["size_m"], shots=(("front", 8, 4), ("back", 188, 4)), middle=bl((0.1, 2.35, 0.0)))


if __name__ == "__main__":
    build()
