"""Oxgate County Fairgrounds (Section I, item 37): 1950s Arched Steel Exhibit Hall
(`oxgate_exhibit_hall`, exact 30.0 x 50.0 m footprint).

Iconic 1950s county-fair bowstring / Quonset arched corrugated-steel exhibit hall (`30.0 x 50.0 m`,
side knee-walls 3.2 m, arched barrel-vault roof peaking at 11.4 m):
- Big open double sliding doors at BOTH North (-Z) and South (+Z) ends (5.6 x 4.4 m clear!),
- Blank county-fair `sign_panel` prominently mounted over the front (+Z) entrance,
- Walkable concrete exhibition floor straight through from end to end, furnished with rows of
  the youth livestock club / flea-market exhibit tables draped in cream, blue, and red fair cloths,
  leaving wide walkable aisles everywhere!

Run with:  python3 art/build.py oxgate_exhibit_hall
Writes mods/base/models/oxgate_exhibit_hall.glb and art/data/oxgate_exhibit_hall.json.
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
    "steel_arch": "#bcc3c8",
    "steel_rib": "#8d959c",
    "concrete": "#9d9a92",
    "floor": "#aba79f",
    "wall_base": "#c8c4b8",
    "trim_blue": "#2b5478",
    "door": "#3d464f",
    "glass": "#283c4c",
    "table_cream": "#ebe5d8",
    "table_blue": "#36648b",
    "table_red": "#9e3832",
    "table_leg": "#35393e",
    "sign_panel": "#f4efe2",
}

WX, WZ = 30.0, 50.0
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
T = 0.36
FY = 0.08
KNEE_Y = 3.20
ARCH_H = 8.20     # arched crown peaks at 11.40 m!
N_SEG = 12


def arch_pt(idx):
    """Point along the 30 m wide semi-elliptical Quonset barrel arch (idx = 0..N_SEG)."""
    ang = math.pi * idx / N_SEG
    return (-15.0 * math.cos(ang), KNEE_Y + ARCH_H * math.sin(ang))


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.34 if role == "glass" else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_exhibit_hall")
    b.first = m["steel_arch"]

    # --- 1. Concrete Foundation & Walkable Exhibit Hall Floor ---
    b.box((0.0, (FY - 0.45) / 2.0, 0.0), (WX, FY + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FY + 0.02, 0.0), (WX - 2 * T, 0.04, WZ - 2 * T), m["floor"])

    # --- 2. Low Concrete/Block Side Knee Walls (y = 0.08..3.20 m) ---
    for sx in (W + T / 2.0, E - T / 2.0):
        b.box((sx, (FY + KNEE_Y) / 2.0, 0.0), (T, KNEE_Y - FY, WZ), m["wall_base"], solid=True)

    # --- 3. 1950s Arched Corrugated-Steel Barrel-Vault Roof Shell (12-segment prism arch!) ---
    for i in range(N_SEG):
        x0, y0 = arch_pt(i)
        x1, y1 = arch_pt(i + 1)
        # Normal outward offset for 0.34 m roof shell thickness
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L  # outward normal (since arch runs left-to-right, dx>0 -> ny>0!)
        th = 0.34
        for part, mat in ((b.seen, m["steel_arch"]), (b.solid, None)):
            if part is None:
                continue
            v_f = [part._v(x0, -S, y0), part._v(x1, -S, y1), part._v(x1 + nx * th, -S, y1 + ny * th), part._v(x0 + nx * th, -S, y0 + ny * th)]
            v_b = [part._v(x0, -N, y0), part._v(x1, -N, y1), part._v(x1 + nx * th, -N, y1 + ny * th), part._v(x0 + nx * th, -N, y0 + ny * th)]
            for quad in (
                (v_f[0], v_f[1], v_f[2], v_f[3]),
                (v_b[3], v_b[2], v_b[1], v_b[0]),
                (v_f[3], v_f[2], v_b[2], v_b[3]),
                (v_b[0], v_b[1], v_f[1], v_f[0]),
            ):
                try:
                    f = part.bm.faces.new(quad)
                    if mat is not None:
                        f.material_index = part._slot(mat)
                    f.smooth = False
                except ValueError:
                    pass
    # External steel arch rib bands every 10 m along Z so the Quonset ribs read crisply from 105 m above!
    for rz in (-20.0, -10.0, 0.0, 10.0, 20.0):
        for i in range(N_SEG):
            x0, y0 = arch_pt(i)
            x1, y1 = arch_pt(i + 1)
            b.beam((x0, y0 + 0.36, rz), (x1, y1 + 0.36, rz), 0.24, 0.24, m["steel_rib"])
    # 5 rooftop round rotary turbine ventilators along arch crown (y = 11.75 m)
    for vz in (-16.0, -8.0, 0.0, 8.0, 16.0):
        b.seen.lathe((0.0, -vz), [(11.65, 0.55), (12.35, 0.65), (12.65, 0.20)], 8, m["trim_blue"])

    # --- 4. North (-Z) & South (+Z) Arched End Walls with BIG OPEN DOORS (5.6 x 4.4 m) at BOTH Ends! ---
    DOOR_W, DOOR_H = 5.60, 4.40
    for sz, out in ((S, 1), (N, -1)):
        # Lower end wall (y = 0.08..4.60) with wide open double doorway centered at x = 0.0!
        b.wall("x", sz - out * (T / 2.0), W, E, 4.60, m["wall_base"],
               gaps=[(0.0, DOOR_W, FY, FY + DOOR_H), (-9.5, 4.20, 1.20, 3.20), (9.5, 4.20, 1.20, 3.20)],
               thick=T, bottom=FY)
        for wx in (-9.5, 9.5):
            b.box((wx, 2.20, sz - out * (T / 2.0)), (4.20, 2.00, 0.08), m["glass"])
            b.hit((wx, 2.20, sz - out * (T / 2.0)), (4.20, 2.00, 0.18))
        # Rolled/slid-aside big double doors flanking open portal
        for sgn in (-1, 1):
            b.box((sgn * (DOOR_W / 2.0 + 1.45), FY + DOOR_H / 2.0, sz + out * 0.12), (2.80, DOOR_H, 0.14), m["door"])
        b.box((0.0, FY + DOOR_H + 0.18, sz + out * 0.16), (11.8, 0.24, 0.24), m["trim_blue"])
        # Smooth exact-arch upper gable infill polygon flush inside the 12-segment Quonset arch (y = 4.60..11.40 m!)
        arch_verts = [arch_pt(i) for i in range(N_SEG + 1) if arch_pt(i)[1] >= 4.55]
        poly_2d = [(-14.70, 4.55)] + arch_verts + [(14.70, 4.55)]
        z_a, z_b = (sz - T, sz) if out == 1 else (sz, sz + T)
        for part, mat in ((b.seen, m["steel_arch"]), (b.solid, None)):
            if part is None:
                continue
            vf = [part._v(px, -z_b, py) for px, py in poly_2d]
            vb = [part._v(px, -z_a, py) for px, py in poly_2d]
            for face_v in (vf, vb[::-1]):
                try:
                    f = part.bm.faces.new(face_v)
                    if mat is not None:
                        f.material_index = part._slot(mat)
                    f.smooth = False
                except ValueError:
                    pass
        # Upper arched transom windows on both ends
        b.box((0.0, 8.80, sz + out * 0.08), (11.0, 1.60, 0.14), m["glass"])

    # Prominent Blank Fairground `sign_panel` Mounted Over the Front (+Z) Entrance!
    b.box((0.0, 6.20, S + 0.20), (14.4, 2.00, 0.18), m["trim_blue"])
    b.box((0.0, 6.20, S + 0.30), (13.4, 1.60, 0.06), m["sign_panel"])

    # --- 5. Walkable Interior: Rows of Draped Youth Livestock Club & Flea-Market Exhibit Tables! ---
    # 3 longitudinal aisles clear: center aisle x = -2.2..+2.2 (4.4 m clear straight between doors!),
    # plus side aisles at x = ±11.2! Tables arranged in 4 neat longitudinal rows (x = -9.0, -4.6, +4.6, +9.0)!
    cloths = (m["table_cream"], m["table_blue"], m["table_red"])
    for r_idx, tx in enumerate((-9.2, -4.6, 4.6, 9.2)):
        for k in range(6):
            tz = -17.5 + k * 7.0
            cm = cloths[(r_idx + k) % 3]
            # Draped 4.6 m exhibition table (1.0 m wide x 0.80 m tall)
            b.box((tx, FY + 0.42, tz), (1.05, 0.78, 4.60), cm, solid=True)
            b.box((tx, FY + 0.82, tz), (1.12, 0.06, 4.68), m["table_cream"])

    notes = (
        "Oxgate County Fairgrounds: 1950s Arched Steel Exhibit Hall (`oxgate_exhibit_hall`, exact "
        "30.0 x 50.0 m, +Z front, arch crown 11.4 m). Corrugated Quonset barrel-vault steel shell "
        "with external rib bands & 5 ridge turbine vents, wide open double doors (5.6 x 4.4 m) at "
        "BOTH ends, prominent blank `sign_panel` over front (+Z) door, and walkable exhibition floor "
        "inside lined with 24 draped youth livestock club / flea-market tables. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_exhibit_hall", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_exhibit_hall", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 5.5, 0.0)))


if __name__ == "__main__":
    build()
