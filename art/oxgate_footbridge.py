"""Oxgate Landmark: Steel Railroad Footbridge (85.00 m long x 4.00 m wide, deck 7.00 m above
ground), with pedestrian switchback stairs AND ADA 1-in-12 wheelchair switchback ramps with
flat landings at both ends.

Run with:  python3 art/build.py oxgate_footbridge
Writes mods/base/models/oxgate_footbridge.glb and art/data/oxgate_footbridge.json.

A Midwest steel through-truss pedestrian overpass crossing Oxgate's railroad corridor:
  * Main Span: 85.00 m long along X (-42.50 .. +42.50), 4.00 m clear deck width (-2.00 .. +2.00),
    walking deck top strictly at y = 7.00 m (underside 6.55 m over a 33 m central track span).
  * Structure: riveted steel Warren through-truss girders (y = 7.00 .. 10.20 m) with overhead
    portal bracing, four X-braced steel pier bents on concrete pedestals, safety mesh guardrails,
    and pedestrian overhead lamp standards.
  * At EACH end (-42.50 and +42.50):
      - North side (-Z): two-flight steel switchback staircase (2.20 m wide, 40 walkable steps,
        mid-landing at y = 3.50 m) with handrails.
      - South side (+Z): four-pass folded ADA 1-in-12 wheelchair switchback ramp (2.00 m clear
        width, 8 sloped runs of 10.50 m x 0.875 m rise = exact 1:12 slope, 2.00 m flat rest
        landings between every run, and 2.0 x 4.2 m turnaround landings) arriving flush at y = 0.0
        while keeping the entire 35 m central rail corridor completely clear underneath.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south. Zero on ground at centre.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "steel": "#3b4c57",
    "steel_dark": "#27333b",
    "deck": "#7d7b74",
    "concrete": "#95938b",
    "handrail": "#adb5ba",
    "hazard": "#d4a42c",
    "lamp": "#f2e5b8",
    "dark": "#1b1d1f",
}

LX, WZ = 85.00, 4.00
W, E = -LX / 2, LX / 2             # -42.50 .. +42.50
DECK_Y = 7.00                      # Walking surface strictly 7.00 m above ground!
TRUSS_H = 3.20
TOP_Y = DECK_Y + TRUSS_H           # 10.20 m


def _rail_seg(b, m, p0, p1, posts=True):
    """Sloped or flat steel pedestrian guardrail (top rail 1.05 m, mid rail 0.55 m, curb 0.12 m)."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    b.beam((x0, y0 + 1.05, z0), (x1, y1 + 1.05, z1), 0.08, 0.08, m["handrail"])
    b.beam((x0, y0 + 0.55, z0), (x1, y1 + 0.55, z1), 0.06, 0.06, m["steel"])
    b.beam((x0, y0 + 0.10, z0), (x1, y1 + 0.10, z1), 0.08, 0.14, m["steel_dark"])
    if posts:
        n = max(2, int(max(abs(x1 - x0), abs(z1 - z0)) / 2.2) + 1)
        for k in range(n):
            t = k / max(1, n - 1)
            px = x0 + (x1 - x0) * t
            py = y0 + (y1 - y0) * t
            pz = z0 + (z1 - z0) * t
            b.box((px, py + 0.54, pz), (0.07, 1.08, 0.07), m["steel"])


def _ramp_slab(b, m, x0, x1, z_min, z_max, y_at_x0, y_at_x1, thick=0.22):
    """Walkable sloped or flat concrete/steel ramp slab (exact x0 < x1, z_min < z_max)."""
    if x0 > x1:
        x0, x1 = x1, x0
        y_at_x0, y_at_x1 = y_at_x1, y_at_x0
    outline = [(x0, z_max), (x1, z_max), (x1, z_min), (x0, z_min)]
    tops = [y_at_x0, y_at_x1, y_at_x1, y_at_x0]
    bots = [y - thick for y in tops]
    b.slab(outline, 0.0, 0.0, m["deck"], solid=True, top_y=tops, bottom_y=bots)


def _support_post(b, m, x, z, y_top):
    """Steel support column grounded on a concrete pier footing up to underside y_top."""
    if y_top < 0.28:
        return
    b.box((x, 0.08, z), (0.48, 0.86, 0.48), m["concrete"], solid=True)
    if y_top > 0.52:
        b.box((x, (0.50 + y_top) / 2, z), (0.20, y_top - 0.50, 0.20), m["steel_dark"], solid=True)


def _build_end_access(b, m, side):
    """Build BOTH the 2-flight switchback stairs (-Z) AND the 4-pass ADA 1:12 ramp (+Z) at side (-1 or +1)."""
    # Map local coordinate u (inward from bridge end x = side * 42.50 -> side * (42.50 - u))
    def gx(u):
        return side * (42.50 - u)

    # --- 1) Upper Transition Landing Platform at y = 7.00 m (u = -2.00 .. 0.0, z = -4.20 .. +4.10) ---
    # Open portal from main bridge (z = -2.0..+2.0 at u = 0), turning left (-Z) to stairs or right (+Z) to ADA ramp!
    _ramp_slab(b, m, gx(-2.00), gx(0.0), -4.20, 4.10, DECK_Y, DECK_Y, thick=0.26)
    _rail_seg(b, m, (gx(-2.00), DECK_Y, -4.20), (gx(-2.00), DECK_Y, 4.10))
    _rail_seg(b, m, (gx(-2.00), DECK_Y, -4.20), (gx(0.0), DECK_Y, -4.20))
    _rail_seg(b, m, (gx(-2.00), DECK_Y, 4.10), (gx(0.0), DECK_Y, 4.10))
    _support_post(b, m, gx(-1.85), 3.90, DECK_Y - 0.24)
    _support_post(b, m, gx(-1.85), -4.00, DECK_Y - 0.24)
    _support_post(b, m, gx(-1.85), 0.0, DECK_Y - 0.24)

    # --- 2) North-Side (-Z) Two-Flight Switchback Steel Stairs (2.20 m wide, 40 walkable steps!) ---
    # Flight 1: launches directly from u = 0.0 -> 6.0 (6.00 m run, y = 7.00 -> 3.50), z = -4.20 .. -2.00
    N_STEPS = 20
    for k in range(N_STEPS):
        u0 = k * 0.30
        u1 = u0 + 0.30
        y_top = DECK_Y - (k + 1) * (3.50 / N_STEPS)
        xm = (gx(u0) + gx(u1)) / 2
        b.box((xm, y_top - 0.10, -3.10), (0.31, 0.20, 2.20), m["deck"], solid=True)
    # Sloped stair stringers & handrails on Flight 1
    for sz in (-4.18, -2.02):
        b.beam((gx(0.0), DECK_Y - 0.14, sz), (gx(6.00), 3.50 - 0.14, sz), 0.12, 0.28, m["steel"])
        _rail_seg(b, m, (gx(0.0), DECK_Y, sz), (gx(6.00), 3.50, sz))
    # Mid-Landing at y = 3.50 m (u = 6.00 .. 8.20, z = -6.60 .. -2.00)
    _ramp_slab(b, m, gx(6.00), gx(8.20), -6.60, -2.00, 3.50, 3.50, thick=0.24)
    _rail_seg(b, m, (gx(8.20), 3.50, -6.60), (gx(8.20), 3.50, -2.00))
    _rail_seg(b, m, (gx(6.00), 3.50, -2.00), (gx(8.20), 3.50, -2.00))
    _rail_seg(b, m, (gx(6.00), 3.50, -6.60), (gx(8.20), 3.50, -6.60))
    _support_post(b, m, gx(8.00), -2.20, 3.26)
    _support_post(b, m, gx(8.00), -6.40, 3.26)
    _support_post(b, m, gx(6.10), -4.30, 3.26)
    # Flight 2: u = 6.00 -> 0.0 returning outward (y = 3.50 -> 0.00, 20 steps), z = -6.60 .. -4.40
    for k in range(N_STEPS):
        u0 = 6.00 - k * 0.30
        u1 = u0 - 0.30
        y_top = 3.50 - (k + 1) * (3.50 / N_STEPS)
        if y_top < 0.05:
            y_top = 0.05
        xm = (gx(u0) + gx(u1)) / 2
        b.box((xm, y_top - 0.10, -5.50), (0.31, 0.20, 2.20), m["deck"], solid=True)
    for sz in (-6.58, -4.42):
        b.beam((gx(6.00), 3.50 - 0.14, sz), (gx(0.0), 0.02, sz), 0.12, 0.28, m["steel"])
        _rail_seg(b, m, (gx(6.00), 3.50, sz), (gx(0.0), 0.05, sz))
    # Concrete stair base pad at grade (u = -1.60 .. 0.20, z = -6.60 .. -4.40)
    b.box(((gx(-1.60) + gx(0.20)) / 2, -0.10, -5.50), (1.90, 0.28, 2.30), m["concrete"], solid=True)

    # --- 3) South-Side (+Z) Four-Pass ADA 1-in-12 Wheelchair Switchback Ramp with Flat Landings ---
    # Exact 1:12 slope: 8 sloped segments of 10.50 m run x 0.875 m rise, with 2.00 m flat rest landings!
    # Local u runs from 0.0 (at x = +-42.50) inward to 23.00 (at x = +-19.50 -> clear 35 m center rail span!)
    lanes = [
        # (z0, z1, y_at_u0, y_at_u105, y_at_u125, y_at_u230)
        (2.10, 4.10, 7.000, 6.125, 6.125, 5.250),   # Pass 1: inward u = 0 -> 23 (7.000 -> 5.250)
        (4.30, 6.30, 3.500, 4.375, 4.375, 5.250),   # Pass 2: outward u = 23 -> 0 (5.250 -> 3.500)
        (6.50, 8.50, 3.500, 2.625, 2.625, 1.750),   # Pass 3: inward u = 0 -> 23 (3.500 -> 1.750)
        (8.70, 10.70, 0.000, 0.875, 0.875, 1.750),  # Pass 4: outward u = 23 -> 0 (1.750 -> 0.000!)
    ]
    for idx, (z0, z1, ya, yb, yc, yd) in enumerate(lanes):
        # Sloped run A (u = 0.0 .. 10.50), Flat rest landing (u = 10.50 .. 12.50), Sloped run B (u = 12.50 .. 23.00)
        _ramp_slab(b, m, gx(0.0), gx(10.50), z0, z1, ya, yb)
        _ramp_slab(b, m, gx(10.50), gx(12.50), z0, z1, yb, yc)
        _ramp_slab(b, m, gx(12.50), gx(23.00), z0, z1, yc, yd)
        # Continuous steel guardrails along BOTH sides of each ramp lane
        for sz in (z0 + 0.05, z1 - 0.05):
            _rail_seg(b, m, (gx(0.0), ya, sz), (gx(10.50), yb, sz))
            _rail_seg(b, m, (gx(10.50), yb, sz), (gx(12.50), yc, sz))
            _rail_seg(b, m, (gx(12.50), yc, sz), (gx(23.00), yd, sz))
        # Steel support posts at mid-rest landing & ends
        for u_p, y_p in ((0.20, ya), (11.50, yb), (22.80, yd)):
            _support_post(b, m, gx(u_p), (z0 + z1) / 2, y_p - 0.22)

    # Three Flat Wheelchair Turnaround Landings (2.00 x 4.20 m each!)
    # Turn A (u = 23.0 .. 25.0, connects Pass 1 -> Pass 2 at y = 5.250)
    _ramp_slab(b, m, gx(23.0), gx(25.0), 2.10, 6.30, 5.250, 5.250)
    _rail_seg(b, m, (gx(25.0), 5.250, 2.10), (gx(25.0), 5.250, 6.30))
    _rail_seg(b, m, (gx(23.0), 5.250, 2.10), (gx(25.0), 5.250, 2.10))
    _rail_seg(b, m, (gx(23.0), 5.250, 6.30), (gx(25.0), 5.250, 6.30))
    _support_post(b, m, gx(24.80), 2.30, 5.03)
    _support_post(b, m, gx(24.80), 6.10, 5.03)

    # Turn B (u = -2.0 .. 0.0, connects Pass 2 -> Pass 3 at y = 3.500)
    _ramp_slab(b, m, gx(-2.0), gx(0.0), 4.30, 8.50, 3.500, 3.500)
    _rail_seg(b, m, (gx(-2.0), 3.500, 4.30), (gx(-2.0), 3.500, 8.50))
    _rail_seg(b, m, (gx(-2.0), 3.500, 4.30), (gx(0.0), 3.500, 4.30))
    _rail_seg(b, m, (gx(-2.0), 3.500, 8.50), (gx(0.0), 3.500, 8.50))
    _support_post(b, m, gx(-1.80), 4.50, 3.28)
    _support_post(b, m, gx(-1.80), 8.30, 3.28)

    # Turn C (u = 23.0 .. 25.0, connects Pass 3 -> Pass 4 at y = 1.750)
    _ramp_slab(b, m, gx(23.0), gx(25.0), 6.50, 10.70, 1.750, 1.750)
    _rail_seg(b, m, (gx(25.0), 1.750, 6.50), (gx(25.0), 1.750, 10.70))
    _rail_seg(b, m, (gx(23.0), 1.750, 6.50), (gx(25.0), 1.750, 6.50))
    _rail_seg(b, m, (gx(23.0), 1.750, 10.70), (gx(25.0), 1.750, 10.70))
    _support_post(b, m, gx(24.80), 6.70, 1.53)
    _support_post(b, m, gx(24.80), 10.50, 1.53)

    # Ground-level concrete entry apron at foot of Pass 4 (y = 0.00, u = -2.0 .. 0.0, z = 8.70 .. 10.70)
    b.box(((gx(-2.0) + gx(0.0)) / 2, -0.08, 9.70), (2.10, 0.22, 2.20), m["concrete"], solid=True)


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.30 if role in ("handrail", "lamp") else 0.86) for role, c in COLOURS.items()}
    b = Build("oxgate_footbridge")
    b.first = m["steel"]

    # --- Main 85.00 x 4.00 m Elevated Footbridge Deck (walking top strictly at y = 7.00 m!) ---
    b.box((0.0, DECK_Y - 0.14, 0.0), (LX, 0.28, WZ), m["deck"], solid=True)
    # Main bottom longitudinal steel plate girders (y = 6.55 .. 7.00 m) + yellow track clearance stripe!
    for sgn in (-1, 1):
        zf = sgn * (WZ / 2 + 0.10)
        b.box((0.0, DECK_Y - 0.22, zf), (LX, 0.46, 0.24), m["steel_dark"], solid=True)
        b.box((0.0, DECK_Y - 0.34, sgn * (WZ / 2 + 0.23)), (32.00, 0.16, 0.04), m["hazard"])
        # Top steel truss chord (y = 10.20 m) & continuous pedestrian handrail (y = 8.05 m)
        b.box((0.0, TOP_Y, zf), (LX, 0.24, 0.24), m["steel"])
        b.box((0.0, DECK_Y + 1.05, sgn * (WZ / 2 - 0.06)), (LX, 0.08, 0.08), m["handrail"])
        b.box((0.0, DECK_Y + 0.55, sgn * (WZ / 2 - 0.06)), (LX, 0.06, 0.06), m["steel"])

    # --- Riveted Steel Warren Through-Truss Webs (17 x 5.00 m bays = EXACT 85.00 m!) ---
    BAY_N = 17
    BAY_W = LX / BAY_N             # 5.00 m
    for k in range(BAY_N + 1):
        px = W + k * BAY_W
        for sgn in (-1, 1):
            zf = sgn * (WZ / 2 + 0.10)
            b.box((px, (DECK_Y + TOP_Y) / 2, zf), (0.20, TRUSS_H, 0.20), m["steel"])
            if k < BAY_N:
                x0, x1 = px, px + BAY_W
                if k % 2 == 0:
                    b.beam((x0, DECK_Y, zf), (x1, TOP_Y, zf), 0.14, 0.14, m["steel"])
                else:
                    b.beam((x0, TOP_Y, zf), (x1, DECK_Y, zf), 0.14, 0.14, m["steel"])
        # Overhead portal sway-brace crossbeams tying the two trusses together every 5 m
        b.box((px, TOP_Y, 0.0), (0.20, 0.22, WZ + 0.30), m["steel"])
        if k % 2 == 0:
            b.box((px, TOP_Y - 0.22, 0.0), (0.36, 0.12, 0.36), m["lamp"])     # overhead bridge lamps!

    # --- Four Braced Steel Pier Bents Supporting the 85 m Span (33 m clear center rail span!) ---
    for px in (-42.20, -16.50, 16.50, 42.20):
        b.box((px, DECK_Y - 0.56, 0.0), (0.58, 0.36, WZ + 0.60), m["steel_dark"], solid=True)
        for sgn in (-1, 1):
            b.box((px, 0.16, sgn * 2.15), (0.96, 1.24, 0.96), m["concrete"], solid=True)
            b.beam((px, 0.72, sgn * 2.15), (px, DECK_Y - 0.50, sgn * 1.90), 0.36, 0.36, m["steel"], solid=True)
        b.box((px, 3.60, 0.0), (0.22, 0.22, 4.00), m["steel"])
        b.beam((px, 0.95, -2.08), (px, 3.60, 1.98), 0.12, 0.12, m["steel_dark"])
        b.beam((px, 0.95, 2.08), (px, 3.60, -1.98), 0.12, 0.12, m["steel_dark"])
        b.beam((px, 3.60, -1.98), (px, 6.35, 1.88), 0.12, 0.12, m["steel_dark"])
        b.beam((px, 3.60, 1.98), (px, 6.35, -1.88), 0.12, 0.12, m["steel_dark"])

    # --- Build Walkable Stairs (-Z) and ADA 1-in-12 Wheelchair Ramps (+Z) at BOTH Ends! ---
    _build_end_access(b, m, -1)
    _build_end_access(b, m, 1)

    notes = (
        "Oxgate Steel Railroad Footbridge (85.00 m span along X by 4.00 m deck width; walking deck "
        "strictly 7.00 m above ground with 6.55 m clearance over a 33 m central track span). Riveted "
        "steel Warren through-truss girders with overhead portal bracing and bridge lights on four "
        "X-braced steel pier bents. At BOTH ends: a two-flight 2.20 m wide steel switchback staircase "
        "(-Z, 40 steps, mid-landing at 3.50 m) AND a four-pass 2.00 m wide ADA 1-in-12 wheelchair "
        "switchback ramp (+Z, 8 exact 1:12 runs of 10.50 m x 0.875 m rise separated by flat 2.0 m "
        "rest and turnaround landings). Zero on ground at centre. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("oxgate_footbridge", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_footbridge", record["size_m"], shots=(("front", 28, 22), ("back", 208, 22)), middle=bl((0, 5.2, 2.0)))


if __name__ == "__main__":
    build()
