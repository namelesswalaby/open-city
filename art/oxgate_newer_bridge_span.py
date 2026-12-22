"""Oxgate newer 615 m river bridge: 30.00 m repeating steel plate-girder and cycle-path deck span.

Measured in game axes (length along X = -15.00 .. +15.00 m, +Y up, +Z south):
  * Twenty repeating 30.00 m spans (seven 1-in-25 west approach spans, six level high channel spans
    at 11.00 m over the water, seven 1-in-25 east approach spans) plus the two 7.50 m land
    abutments form the exact 615.0 m crossing.
  * Zero (0, 0, 0) sits on the roadway crown at the span's middle; the three welded slate-blue
    steel plate girders extend strictly to y = -2.00 m, giving an exact 9.00 m clear towboat
    channel beneath the 11.00 m high spans.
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

LX = 30.00
HX = LX / 2.0        # 15.00 m
GIRD_BOT = -2.00     # exact 2.00 m superstructure depth -> 11.0 m - 2.0 m = 9.0 m towboat clearance!
SOFFIT_Y = -0.24


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        rough = 0.26 if role == "lamp" else (0.46 if "steel" in role or "rail" in role or "metal" in role else 0.88)
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("oxgate_newer_bridge_span")
    b.first = m["concrete"]

    # --- 1. Composite Concrete Structural Deck Slab (x = -15.00 .. +15.00 m, y = -0.24 .. -0.02 m) ---
    b.box((0.0, -0.13, 0.0), (LX, 0.22, 14.50), m["concrete"], solid=True)

    # --- 2. Asymmetric 14.50 m Roadway, Shoulders & Green Walk-and-Cycle Path (y = 0.00 m) ---
    b.box((0.0, -0.01, -6.00), (LX, 0.04, 1.50), m["shoulder"], solid=True)
    b.box((0.0, -0.01, -1.75), (LX, 0.04, 7.00), m["asphalt"], solid=True)
    b.box((0.0, -0.01, 2.50), (LX, 0.04, 1.50), m["shoulder"], solid=True)
    b.box((0.0, 0.00, 5.25), (LX, 0.05, 3.00), m["path_green"], solid=True)

    # Off-centre weathered wheel-track patch in eastbound lorry lane (human wear)
    b.box((-3.80, 0.013, 0.10), (8.60, 0.012, 2.40), m["asphalt_patch"])

    # Roadway double-yellow centre stripe (z = -1.75 m) & white shoulder fog lines (-5.22, +1.72 m)
    for dz in (-0.12, 0.12):
        b.box((0.0, 0.016, -1.75 + dz), (LX, 0.015, 0.10), m["stripe_yellow"])
    for wz in (-5.22, 1.72):
        b.box((0.0, 0.016, wz), (LX, 0.015, 0.10), m["stripe_white"])
    # Dashed white walk and cycle divider along z = +5.25 m (10 dashes every 3.0 m)
    for i in range(10):
        cx = -13.50 + i * 3.00
        b.box((cx, 0.028, 5.25), (1.35, 0.015, 0.08), m["stripe_white"])

    # --- 3. Parapets & Middle Separator Barrier (quarter-offset stanchions for seamless tiling) ---
    # North outer parapet (z = -7.25 .. -6.75 m): 0.84 m concrete + 1.14 m steel rail
    b.box((0.0, 0.42, -7.00), (LX, 0.84, 0.50), m["concrete"], solid=True)
    b.box((0.0, 1.11, -7.00), (LX, 0.07, 0.10), m["rail_dark"], solid=True)
    for i in range(10):
        px = -13.50 + i * 3.00
        b.box((px, 0.96, -7.00), (0.09, 0.24, 0.09), m["rail_dark"])

    # Middle traffic-to-path concrete barrier (z = +3.25 .. +3.75 m, 0.92 m high)
    b.box((0.0, 0.46, 3.50), (LX, 0.92, 0.50), m["concrete"], solid=True)

    # South outer walk-and-cycle parapet (z = +6.75 .. +7.25 m): 0.58 m concrete + 1.28 m two-bar rail
    b.box((0.0, 0.29, 7.00), (LX, 0.58, 0.50), m["concrete"], solid=True)
    b.box((0.0, 1.25, 7.00), (LX, 0.065, 0.09), m["rail_dark"], solid=True)
    b.box((0.0, 0.92, 7.00), (LX, 0.05, 0.06), m["steel_slate"])
    for i in range(10):
        px = -13.50 + i * 3.00
        b.box((px, 0.91, 7.00), (0.08, 0.68, 0.08), m["rail_dark"])

    # --- 4. Three 2.00 m Deep Slate-Blue Welded Steel Plate Girders (z = -5.10, -0.20, +4.90 m) ---
    GIRDER_ZS = (-5.10, -0.20, 4.90)
    web_h = SOFFIT_Y - GIRD_BOT   # 1.76 m
    web_ym = (SOFFIT_Y + GIRD_BOT) / 2.0
    for gz in GIRDER_ZS:
        b.box((0.0, web_ym, gz), (LX, web_h, 0.22), m["steel_slate"], solid=True)
        b.box((0.0, GIRD_BOT + 0.07, gz), (LX, 0.14, 0.58), m["steel_dark"])     # bottom flange
        b.box((0.0, SOFFIT_Y - 0.06, gz), (LX, 0.12, 0.52), m["steel_dark"])     # top flange

    # Vertical web stiffeners, transverse K-frame diaphragms, and deck cantilever brackets every 5.0 m
    STIFF_XS = (-12.50, -7.50, -2.50, 2.50, 7.50, 12.50)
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

    # Two north-shoulder storm scupper drain pipes (x = -8.20 and +6.80 m, off-centre)
    for dx in (-8.20, 6.80):
        b.box((dx, -1.05, -6.45), (0.12, 1.65, 0.12), m["steel_dark"])

    # --- 5. Asymmetric Dual-Arm Shift-Route Lamp Standard on Separator Barrier (x = +4.50 m) ---
    lx, lz = 4.50, 3.50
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

    notes = (
        "Repeating 30.00 m deck and steel plate-girder span for the 615.0 m newer river bridge "
        "(30.00 x 14.50 m, roadway crown at y = 0.00 m, girder soffit strictly at y = -2.00 m to "
        "maintain 9.00 m towboat clearance under the 11.00 m channel spans). Asymmetric 14.50 m "
        "section: 10.00 m north roadway and shoulders, 0.50 m concrete separator barrier with "
        "off-centre dual-arm roadway and path lamp at x = +4.50 m, 3.00 m south green walk-and-"
        "cycle deck, outer steel-topped parapets, and three slate-blue welded steel plate girders "
        "with K-frame diaphragms. Solid shape: solid-colonly."
    )
    record = oc.export("oxgate_newer_bridge_span", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(
        "oxgate_newer_bridge_span",
        (34.5, 15.0, 10.0),
        shots=(("front", 42, 18), ("back", 222, 18)),
        middle=bl((0.0, 1.4, 0.0)),
    )


if __name__ == "__main__":
    build()
