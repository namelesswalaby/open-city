"""Oxgate Riverside Park (Detail Drawing 1, `tools/plan_oxgate_downtown.py` item 5):
1930s Art-Deco Concrete Bandshell (`oxgate_bandshell`).

WPA/1930s pale cream-concrete concentric-ribbed acoustic quarter-dome bandshell (~16.4 m wide
arch proscenium rising to 9.4 m) over a raised concrete & oak stage (1.08 m high = 6 x 0.18 m
steps at BOTH West and East ends with steel handrails), and a small concrete players' dressing /
green room behind (-Z, walkable via open side/back doors). Front faces +Z toward the park lawn.

Run with:  python3 art/build.py oxgate_bandshell
Writes mods/base/models/oxgate_bandshell.glb and art/data/oxgate_bandshell.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#e4dfd2",
    "concrete_shade": "#c8c2b3",
    "concrete_base": "#9b968c",
    "shell_inner": "#f2ede1",
    "stage_wood": "#8a6642",
    "trim_teal": "#3d6b6e",
    "roof": "#52575c",
    "steel": "#31363b",
    "door": "#523826",
    "sign_panel": "#f4efe2",
}

STAGE_Y = 1.08  # 6 x 0.18 m risers!
N_SEG = 14      # smooth semicircular ribs


def add_arch_ring(b, radius, z0, z1, thick, mat_out, mat_in):
    """Build one stepped concentric semicircular concrete shell ring spanning y >= STAGE_Y."""
    for i in range(N_SEG):
        a0 = math.pi * i / N_SEG
        a1 = math.pi * (i + 1) / N_SEG
        r_in = radius
        r_out = radius + thick
        # Build convex prism wedge for this arch segment
        x0i, y0i = -r_in * math.cos(a0), STAGE_Y + r_in * math.sin(a0)
        x1i, y1i = -r_in * math.cos(a1), STAGE_Y + r_in * math.sin(a1)
        x0o, y0o = -r_out * math.cos(a0), STAGE_Y + r_out * math.sin(a0)
        x1o, y1o = -r_out * math.cos(a1), STAGE_Y + r_out * math.sin(a1)
        # Emit explicit 8-vertex quad prism on b.seen & b.solid!
        for part, mat in ((b.seen, mat_out), (b.solid, None)):
            if part is None:
                continue
            v_f = [part._v(x0i, -z1, y0i), part._v(x1i, -z1, y1i), part._v(x1o, -z1, y1o), part._v(x0o, -z1, y0o)]
            v_b = [part._v(x0i, -z0, y0i), part._v(x1i, -z0, y1i), part._v(x1o, -z0, y1o), part._v(x0o, -z0, y0o)]
            faces = [
                (v_f[0], v_f[1], v_f[2], v_f[3], mat_out),      # front (+Z) lip
                (v_b[3], v_b[2], v_b[1], v_b[0], mat_out),      # back (-Z) lip
                (v_f[3], v_f[2], v_b[2], v_b[3], mat_out),      # outer shell
                (v_b[0], v_b[1], v_f[1], v_f[0], mat_in),       # inner acoustic ceiling
                (v_b[0], v_f[0], v_f[3], v_b[3], mat_out),      # side 0
                (v_f[1], v_b[1], v_b[2], v_f[2], mat_out),      # side 1
            ]
            for a, c, d, e, fm in faces:
                try:
                    f = part.bm.faces.new((a, c, d, e))
                    if mat is not None and fm is not None:
                        f.material_index = part._slot(fm)
                    f.smooth = False
                except ValueError:
                    pass


def add_handrail(b, p0, p1, mat, h=0.92):
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    b.beam((x0, y0 + h, z0), (x1, y1 + h, z1), 0.05, 0.05, mat)
    b.beam((x0, y0 + h * 0.5, z0), (x1, y1 + h * 0.5, z1), 0.04, 0.04, mat)
    for t in (0.0, 0.5, 1.0):
        b.box((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + h / 2.0, z0 + (z1 - z0) * t), (0.06, h, 0.06), mat)


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_bandshell")
    b.first = m["concrete"]

    # --- 1. Raised Concrete & Oak Stage Deck (16.8 m wide x 11.0 m deep, y = 1.08 m) ---
    # Extended forward to z = +6.60 so both side stairs arrive onto clear 1.95 m landings strictly forward of the pylons (z <= +4.65)!
    b.box((0.0, (STAGE_Y - 0.45) / 2.0, 1.10), (16.80, STAGE_Y + 0.45, 11.00), m["concrete_base"], solid=True)
    # Beveled front stage apron projecting toward lawn (+Z = +6.60..+7.70)
    apron_pts = [(-8.40, 6.60), (8.40, 6.60), (6.40, 7.70), (-6.40, 7.70)]
    b.slab(apron_pts, -0.45, STAGE_Y, m["concrete_base"], solid=True)
    # Warm oak stage floor surface covering stage & both clear front side landings
    b.box((0.0, STAGE_Y + 0.02, 1.15), (15.80, 0.04, 10.20), m["stage_wood"])
    # Art-Deco teal horizontal accent band across front concrete stage riser
    b.box((0.0, 0.62, 7.72), (12.60, 0.22, 0.08), m["trim_teal"])
    # Blank front stage medallion / plaque (`sign_panel`)
    b.box((0.0, 0.62, 7.78), (3.80, 0.42, 0.06), m["sign_panel"])

    # --- 2. Steps (6 x 0.18 m) with Dual Steel Handrails at BOTH West (-X) and East (+X) Ends! ---
    # Placed at z = +4.70..+6.60 (center +5.65, strictly forward of pylons at z <= +4.65) for unobstructed access onto the stage!
    for sgn in (-1, 1):
        base_x = sgn * 8.40
        for k in range(6):
            sy = STAGE_Y - (k + 1) * 0.18
            if sy > 0.01:
                sx = base_x + sgn * (0.20 + k * 0.34)
                b.box((sx, sy / 2.0, 5.65), (0.36, sy, 1.90), m["concrete_shade"], solid=True)
        for hz in (4.78, 6.52):
            add_handrail(b, (base_x, STAGE_Y, hz), (base_x + sgn * 2.04, 0.04, hz), m["steel"])

    # --- 3. Concentric Stepped Art-Deco Concrete Quarter-Dome Acoustic Shell (16.4 m wide -> 9.4 m tall!) ---
    # 5 stepped telescopic semicircular concrete rings overlapping cleanly so the quarter-dome is watertight!
    rings = [
        (7.70, 2.80, 4.60, 0.58),   # front proscenium arch: outer dia 16.56 m, top y = 9.36 m!
        (6.65, 1.10, 2.95, 1.18),   # outer r = 7.83 > 7.70 -> seals cleanly behind front arch!
        (5.55, -0.55, 1.25, 1.22),  # outer r = 6.77 > 6.65
        (4.40, -2.15, -0.40, 1.28), # outer r = 5.68 > 5.55
        (3.25, -3.70, -2.00, 1.28), # outer r = 4.53 > 4.40
    ]
    for r, z0, z1, th in rings:
        add_arch_ring(b, r, z0, z1, th, m["concrete"], m["shell_inner"])
    # Art-Deco vertical flanking pylon wings framing the front proscenium arch (x = ±8.45, z = +2.75..+4.65),
    # grounded solidly down to -0.45 m so their outer 0.60 m past the ±8.40 stage deck never overhangs bare ground!
    for sgn in (-1, 1):
        b.box((sgn * 8.45, (-0.45 + STAGE_Y + 4.60) / 2.0, 3.70), (1.10, STAGE_Y + 4.60 + 0.45, 1.90), m["concrete_shade"], solid=True)
        b.box((sgn * 8.45, STAGE_Y + 4.75, 3.70), (1.28, 0.24, 2.08), m["trim_teal"])

    # --- 4. Small Players' Dressing / Green Room Behind the Bandshell (-Z = -8.4..-3.7) ---
    GX, GD, GH = 10.40, 4.70, 3.80
    GCZ = -6.05
    GT = 0.34
    b.box((0.0, (STAGE_Y - 0.45) / 2.0, GCZ), (GX, STAGE_Y + 0.45, GD), m["concrete_base"], solid=True)
    # Full-width enclosed front wall at z = -3.70 (seals both front corners & acts as acoustic backwall with open backstage door!)
    b.wall("x", -3.70 - GT / 2.0, -GX / 2.0, GX / 2.0, STAGE_Y + GH, m["shell_inner"],
           gaps=[(0.0, 1.50, STAGE_Y, STAGE_Y + 2.25)], thick=GT, bottom=STAGE_Y)
    # Rear wall with open players' door (-Z = -8.40) + side walls
    b.wall("x", -8.40 + GT / 2.0, -GX / 2.0, GX / 2.0, STAGE_Y + GH, m["concrete"],
           gaps=[(0.0, 1.40, STAGE_Y, STAGE_Y + 2.20)], thick=GT, bottom=STAGE_Y)
    for sx in (-GX / 2.0 + GT / 2.0, GX / 2.0 - GT / 2.0):
        b.box((sx, STAGE_Y + GH / 2.0, GCZ), (GT, GH, GD), m["concrete"], solid=True)
    # Flat green-room roof spanning tightly over all four walls & front corners with teal Art-Deco coping
    b.box((0.0, STAGE_Y + GH + 0.16, GCZ), (GX + 0.30, 0.32, GD + 0.30), m["roof"], solid=True)
    b.box((0.0, STAGE_Y + GH + 0.36, GCZ), (GX + 0.40, 0.14, GD + 0.40), m["trim_teal"])
    # Rear players' steps down from backstage door with steel handrails on BOTH sides!
    for k in range(6):
        sy = STAGE_Y - (k + 1) * 0.18
        if sy > 0.01:
            b.box((0.0, sy / 2.0, -8.40 - (0.20 + k * 0.34)), (2.00, sy, 0.36), m["concrete_shade"], solid=True)
    for hx in (-0.92, 0.92):
        add_handrail(b, (hx, STAGE_Y, -8.40), (hx, 0.04, -10.44), m["steel"])

    notes = (
        "Oxgate Riverside Park: 1930s Art-Deco Concrete Bandshell (`oxgate_bandshell`, 16.5 m wide "
        "quarter-dome proscenium rising to 9.36 m, front +Z toward park lawn). Concentric stepped "
        "concrete acoustic shell with teal trim, raised 1.08 m oak-and-concrete stage with unobstructed "
        "1.95 m front-wing landings and 6 x 0.18 m side steps + dual steel handrails at BOTH ends "
        "(strictly forward of proscenium pylons), blank front `sign_panel`, and fully enclosed walkable "
        "players' green room behind (-Z) with backstage door and rear steps with handrails on both sides. "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_bandshell", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_bandshell", record["size_m"], shots=(("front", 28, 16), ("back", 208, 18)), middle=bl((0.0, 4.5, 0.0)))


if __name__ == "__main__":
    build()
