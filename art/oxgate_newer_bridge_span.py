"""Oxgate newer 615 m river bridge: 30.00 m repeating steel plate-girder and cycle-path deck span.

Measured in game axes (length along X = -15.00 .. +15.00 m, +Y up, +Z south):
  * The bridge is eighteen of these, three 20.00 m spans (art/oxgate_newer_bridge_span_20.py, which
    calls build() here) and the two 7.50 m land abutments: 615.0 m, from x -1397.5 to x -782.5 on
    z 4750. West to east (x of each joint, which is also where a pier stands):
      - west abutment -1397.5 .. -1390, tipped 1 in 25 with the approach it starts;
      - five 30 m spans up 1 in 25 to -1240;
      - level at 11.00 m over the water from -1240 to -960: two 20 m spans to -1200, then eight 30 m
        spans. The grade changes are at joints, and no pier stands in the middle of the river;
      - five 30 m spans and a 20 m span down 1 in 25 to -790;
      - east abutment -790 .. -782.5, level.
  * Zero (0, 0, 0) sits on the roadway crown at the span's middle; the three welded slate-blue
    steel plate girders extend strictly to y = -2.00 m, giving an exact 9.00 m clear towboat
    channel beneath the 11.00 m high spans. The girders stop 0.06 m short of each end, so where
    the grade changes one span's do not run into the next's.
  * Exact 14.50 m asymmetric cross-section (z = -7.25 .. +7.25 m):
      - North parapet (0.50 m), north shoulder (1.50 m), two 3.50 m traffic lanes (7.00 m),
        south shoulder (1.50 m), concrete traffic separator barrier (0.50 m), green shared walk
        and cycle path (3.00 m), and south tall cyclist guardrail parapet (0.50 m).
      - Off-centre dual-arm shift-route lamp post mounted on the separator barrier at x = +4.50 m
        lighting both the roadway and the 3.00 m green path, plus weathered asphalt patch and
        girder stiffeners. Solid collider: solid-colonly.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "asphalt": "#48494c",
    "asphalt_patch": "#3c3d40",
    "shoulder": "#5a5b5e",
    "path_green": "#216856",
    "stripe_yellow": "#d2a83c",
    "stripe_white": "#dedbd2",
    "concrete": "#9d9990",
    "concrete_dark": "#7b776f",
    "steel_slate": "#41525c",
    "steel_dark": "#2d3a42",
    "rail_dark": "#262b2e",
    "lamp_metal": "#4e585e",
    "lamp": "#f4e5b4",
}

GIRD_GAP = 0.06      # the girders end this far short of the deck's ends
GIRD_BOT = -2.00     # exact 2.00 m superstructure depth -> 11.0 m - 2.0 m = 9.0 m towboat clearance!
SOFFIT_Y = -0.24


def build(name="oxgate_newer_bridge_span", LX=30.00, bays=10, patch=(-3.80, 8.60), drains=(-8.20, 6.80), lamp_x=4.50, notes=None):
    """One span LX metres long. bays: how many posts and path dashes, evenly spaced, half a space from each end, so
    that spans of any length go on evenly from one to the next."""
    pitch = LX / bays
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        rough = 0.26 if role == "lamp" else (0.46 if "steel" in role or "rail" in role or "metal" in role else 0.88)
        m[role] = oc.mat(role, col, rough=rough)

    b = Build(name)
    b.first = m["concrete"]

    # --- 1. Composite Concrete Structural Deck Slab (y = -0.24 .. -0.02 m) ---
    b.box((0.0, -0.13, 0.0), (LX, 0.22, 14.50), m["concrete"], solid=True)

    # --- 2. Asymmetric 14.50 m Roadway, Shoulders & Green Walk-and-Cycle Path (y = 0.00 m) ---
    b.box((0.0, -0.01, -6.00), (LX, 0.04, 1.50), m["shoulder"], solid=True)
    b.box((0.0, -0.01, -1.75), (LX, 0.04, 7.00), m["asphalt"], solid=True)
    b.box((0.0, -0.01, 2.50), (LX, 0.04, 1.50), m["shoulder"], solid=True)
    b.box((0.0, 0.00, 5.25), (LX, 0.05, 3.00), m["path_green"], solid=True)

    # Off-centre weathered wheel-track patch in eastbound lorry lane (human wear)
    b.box((patch[0], 0.013, 0.10), (patch[1], 0.012, 2.40), m["asphalt_patch"])

    # Roadway double-yellow centre stripe (z = -1.75 m) & white shoulder fog lines (-5.22, +1.72 m)
    for dz in (-0.12, 0.12):
        b.box((0.0, 0.016, -1.75 + dz), (LX, 0.015, 0.10), m["stripe_yellow"])
    for wz in (-5.22, 1.72):
        b.box((0.0, 0.016, wz), (LX, 0.015, 0.10), m["stripe_white"])
    # Dashed white walk and cycle divider along z = +5.25 m (a dash about every 3 m)
    for i in range(bays):
        cx = -LX / 2.0 + (i + 0.5) * pitch
        b.box((cx, 0.028, 5.25), (1.35, 0.015, 0.08), m["stripe_white"])

    # --- 3. Parapets & Middle Separator Barrier (quarter-offset stanchions for seamless tiling) ---
    # North outer parapet (z = -7.25 .. -6.75 m): 0.84 m concrete + 1.14 m steel rail
    b.box((0.0, 0.42, -7.00), (LX, 0.84, 0.50), m["concrete"], solid=True)
    b.box((0.0, 1.11, -7.00), (LX, 0.07, 0.10), m["rail_dark"], solid=True)
    for i in range(bays):
        px = -LX / 2.0 + (i + 0.5) * pitch
        b.box((px, 0.96, -7.00), (0.09, 0.24, 0.09), m["rail_dark"])

    # Middle traffic-to-path concrete barrier (z = +3.25 .. +3.75 m, 0.92 m high)
    b.box((0.0, 0.46, 3.50), (LX, 0.92, 0.50), m["concrete"], solid=True)

    # South outer walk-and-cycle parapet (z = +6.75 .. +7.25 m): 0.58 m concrete + 1.28 m two-bar rail
    b.box((0.0, 0.29, 7.00), (LX, 0.58, 0.50), m["concrete"], solid=True)
    b.box((0.0, 1.25, 7.00), (LX, 0.065, 0.09), m["rail_dark"], solid=True)
    b.box((0.0, 0.92, 7.00), (LX, 0.05, 0.06), m["steel_slate"])
    for i in range(bays):
        px = -LX / 2.0 + (i + 0.5) * pitch
        b.box((px, 0.91, 7.00), (0.08, 0.68, 0.08), m["rail_dark"])

    # --- 4. Three 2.00 m Deep Slate-Blue Welded Steel Plate Girders (z = -5.10, -0.20, +4.90 m) ---
    GIRDER_ZS = (-5.10, -0.20, 4.90)
    web_h = SOFFIT_Y - GIRD_BOT   # 1.76 m
    web_ym = (SOFFIT_Y + GIRD_BOT) / 2.0
    for gz in GIRDER_ZS:
        b.box((0.0, web_ym, gz), (LX - 2.0 * GIRD_GAP, web_h, 0.22), m["steel_slate"], solid=True)
        b.box((0.0, GIRD_BOT + 0.07, gz), (LX - 2.0 * GIRD_GAP, 0.14, 0.58), m["steel_dark"])     # bottom flange
        b.box((0.0, SOFFIT_Y - 0.06, gz), (LX - 2.0 * GIRD_GAP, 0.12, 0.52), m["steel_dark"])     # top flange

    # Vertical web stiffeners, transverse K-frame diaphragms, and deck cantilever brackets every 5.0 m
    STIFF_XS = [-LX / 2.0 + 2.50 + 5.00 * i for i in range(int(round(LX / 5.0)))]
    for sx in STIFF_XS:
        for gz in GIRDER_ZS:
            b.box((sx, web_ym, gz), (0.14, web_h - 0.12, 0.50), m["steel_dark"])
        # Transverse floor crossbeam & diagonal K-braces between girders
        b.box((sx, SOFFIT_Y - 0.22, -0.10), (0.18, 0.34, 10.20), m["steel_dark"])
        b.box((sx, GIRD_BOT + 0.18, -0.10), (0.16, 0.14, 10.00), m["steel_dark"])
        b.beam((sx, GIRD_BOT + 0.22, -5.00), (sx, SOFFIT_Y - 0.26, -2.65), 0.11, 0.11, m["steel_slate"])
        b.beam((sx, SOFFIT_Y - 0.26, -2.65), (sx, GIRD_BOT + 0.22, -0.30), 0.11, 0.11, m["steel_slate"])
        b.beam((sx, GIRD_BOT + 0.22, -0.10), (sx, SOFFIT_Y - 0.26, 2.40), 0.11, 0.11, m["steel_slate"])
        b.beam((sx, SOFFIT_Y - 0.26, 2.40), (sx, GIRD_BOT + 0.22, 4.80), 0.11, 0.11, m["steel_slate"])
        # Outer deck cantilever brackets supporting north parapet and south walk edge
        b.beam((sx, GIRD_BOT + 0.55, -5.10), (sx, SOFFIT_Y - 0.08, -7.05), 0.16, 0.20, m["steel_dark"])
        b.beam((sx, GIRD_BOT + 0.55, 4.90), (sx, SOFFIT_Y - 0.08, 7.05), 0.16, 0.20, m["steel_dark"])

    # Two north-shoulder storm scupper drain pipes (off-centre)
    for dx in drains:
        b.box((dx, -1.05, -6.45), (0.12, 1.65, 0.12), m["steel_dark"])

    # --- 5. Asymmetric Dual-Arm Shift-Route Lamp Standard on Separator Barrier ---
    lx, lz = lamp_x, 3.50
    b.box((lx, 0.98, lz), (0.34, 0.14, 0.36), m["lamp_metal"])
    b.box((lx, 3.70, lz), (0.16, 5.36, 0.16), m["lamp_metal"], solid=True)
    # High roadway cobra arm reaching north (-Z) over traffic lanes (to z = +1.15 m, y = 6.32 m)
    b.beam((lx, 6.18, lz), (lx, 6.46, 1.25), 0.11, 0.11, m["lamp_metal"])
    b.box((lx, 6.44, 1.05), (0.34, 0.12, 0.68), m["lamp_metal"])
    b.box((lx, 6.36, 1.05), (0.26, 0.07, 0.52), m["lamp"])
    # Lower pedestrian and cycle arm reaching south (+Z) over green walk (to z = +4.75 m, y = 4.15 m)
    b.beam((lx, 4.02, lz), (lx, 4.22, 4.65), 0.09, 0.09, m["lamp_metal"])
    b.box((lx, 4.20, 4.78), (0.28, 0.10, 0.42), m["lamp_metal"])
    b.box((lx, 4.12, 4.78), (0.22, 0.08, 0.32), m["lamp"])

    notes = notes or (
        "Repeating 30.00 m deck and steel plate-girder span for the 615.0 m newer river bridge "
        "(30.00 x 14.50 m, roadway crown at y = 0.00 m, girder soffit strictly at y = -2.00 m to "
        "maintain 9.00 m towboat clearance under the 11.00 m channel spans). Eighteen of these with three "
        "20.00 m spans: five up from x -1390 at 1 in 25, eight of the level ten from -1240 to -960 (after "
        "two 20 m ones), five down to -810. Asymmetric 14.50 m "
        "section: 10.00 m north roadway and shoulders, 0.50 m concrete separator barrier with "
        "off-centre dual-arm roadway and path lamp at x = +4.50 m, 3.00 m south green walk-and-"
        "cycle deck, outer steel-topped parapets, and three slate-blue welded steel plate girders "
        "with K-frame diaphragms. Solid shape: solid-colonly."
    )
    record = oc.export(name, [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(
        name,
        (max(LX + 4.5, 28.0), 15.0, 10.0),
        shots=(("front", 42, 18), ("back", 222, 18)),
        middle=bl((0.0, 1.4, 0.0)),
    )


if __name__ == "__main__":
    build()
