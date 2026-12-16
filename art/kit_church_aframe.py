"""Oxgate Edge / Newer Town Church (Item 552 / 553): 1964 Laminated Timber A-Frame Church
(`kit_church_aframe`, 17.5 x 27.7 m footprint, roof reaching ground on both sides).

Iconic 1964 Midwest A-frame church: laminated timber (`glulam`) A-frame bents, steep dark-shingle
roof sweeping all the way down to low stone foundation curbs at x = +/-7.4 m, dramatic full-height
slope-following mullioned glass gable front (+Z, matching sloped glass colliders), free-standing
steel bell frame beside the front lawn, blank roadside sign board (`sign_panel`) on two posts at
the road edge, walkable nave with light-oak pews and chancel, 2 front steps (0.36 m) with nosing-
parallel steel handrails to open front door (measured clear 2.16 x 2.43 m), AND an East 1:12 ramp
(4.32 m run) with full-perimeter guarded top landing and dual steel handrails to an open East
dormer side door (measured clear 2.12 x 2.41 m).

Run with:  python3 art/build.py kit_church_aframe
Writes mods/base/models/kit_church_aframe.glb and art/data/kit_church_aframe.json.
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
    "glulam": "#9c6b3d",
    "glulam_dark": "#754d29",
    "roof": "#3a3e44",
    "roof_trim": "#292c30",
    "stone": "#969086",
    "concrete": "#b2aea4",
    "glass": "#2b475e",
    "glass_amber": "#d49838",
    "glass_blue": "#36688c",
    "wood_floor": "#a6855c",
    "pew": "#8a663e",
    "carpet": "#3f6356",
    "steel": "#2a2e33",
    "bronze": "#7a6035",
    "brass": "#cfa63e",
    "sign_panel": "#f2ece0",
    "door": "#6e4727",
}

# Main A-frame nave: 14.8 m base width (x = -7.4..+7.4), 24.4 m length (z = -12.6..+11.8)
# Plus front plaza, steel bell frame (x = -6.6, z = +13.4) & roadside sign (x = +5.4, z = +14.2)
# Plus East 1:12 ramp vestibule (x = +7.4..+7.95, z = +4.2..+10.2) -> total ~16.0 x 29.5 m!
HW = 7.40
N, S = -12.60, 11.80
NL = S - N
FLOOR_Y = 0.36
CURB_TOP = 0.56
PEAK_Y = 14.20


def add_handrail(b, p0, p1, mat, h=0.91):
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    b.beam((x0, y0 + h, z0), (x1, y1 + h, z1), 0.05, 0.05, mat)
    b.beam((x0, y0 + h * 0.5, z0), (x1, y1 + h * 0.5, z1), 0.04, 0.04, mat)
    dist = math.hypot(x1 - x0, z1 - z0)
    steps = max(2, int(round(dist / 1.8)) + 1)
    for i in range(steps):
        t = i / (steps - 1)
        b.box((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + h / 2.0, z0 + (z1 - z0) * t),
              (0.06, h, 0.06), mat)


def build():
    oc.reset()
    shiny = ("glass", "glass_amber", "glass_blue", "brass", "bronze")
    m = {role: oc.mat(role, c, rough=0.30 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_church_aframe")
    b.first = m["roof"]

    # --- 1. Concrete Foundation Slab, Low Ground-Edge Curbs & Oak/Carpet Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, (N + S) / 2.0), (HW * 2.0 + 0.30, FLOOR_Y + 0.45, NL + 0.30), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.02, (N + S) / 2.0), (HW * 2.0 - 0.80, 0.04, NL - 0.60), m["wood_floor"])
    b.box((0.0, FLOOR_Y + 0.045, 0.20), (2.10, 0.03, NL - 2.40), m["carpet"])
    # Low stone dwarf curb along West & East roof touchdowns (broken on East at z = +6.4..+8.4 for side door!)
    b.box((-HW + 0.16, CURB_TOP / 2.0, (N + S) / 2.0), (0.36, CURB_TOP, NL + 0.20), m["stone"], solid=True)
    b.box((HW - 0.16, CURB_TOP / 2.0, (-12.70 + 6.20) / 2.0), (0.36, CURB_TOP, 18.90), m["stone"], solid=True)
    b.box((HW - 0.16, CURB_TOP / 2.0, (8.60 + 11.90) / 2.0), (0.36, CURB_TOP, 3.30), m["stone"], solid=True)

    # --- 2. Steep A-Frame Roof Slopes Reaching the Ground (with Side Door Dormer Cutout on East) ---
    ov_z = 0.75
    # Full West roof slope (-X: x = -HW-0.25 at y=0.22 up to x = 0.0 at y=PEAK_Y)
    pts_w = [(-HW - 0.25, N - ov_z), (0.0, N - ov_z), (0.0, S + ov_z), (-HW - 0.25, S + ov_z)]
    b.slab(pts_w, 0.10, PEAK_Y + 0.26, m["roof"], solid=True,
           bottom_y=[0.10, PEAK_Y - 0.06, PEAK_Y - 0.06, 0.10],
           top_y=[0.42, PEAK_Y + 0.26, PEAK_Y + 0.26, 0.42])

    # East roof slope split cleanly around the side-ramp dormer entrance (z = +6.20..+8.60)!
    # Segment 1: z = N - ov_z .. +6.20; Segment 2: z = +8.60 .. S + ov_z; Upper bridge over dormer: x = 0..5.2
    for z0, z1 in ((N - ov_z, 6.20), (8.60, S + ov_z)):
        pts_e = [(0.0, z0), (HW + 0.25, z0), (HW + 0.25, z1), (0.0, z1)]
        b.slab(pts_e, 0.10, PEAK_Y + 0.26, m["roof"], solid=True,
               bottom_y=[PEAK_Y - 0.06, 0.10, 0.10, PEAK_Y - 0.06],
               top_y=[PEAK_Y + 0.26, 0.42, 0.42, PEAK_Y + 0.26])
    # Upper roof above dormer extends all the way down to x = 6.26 so it meets the flat dormer roof (y = 2.99) with ZERO slot!
    x_dorm_end = 6.26
    y_dorm = PEAK_Y - (PEAK_Y - 0.22) * (x_dorm_end / (HW + 0.25))
    pts_d = [(0.0, 6.20), (x_dorm_end, 6.20), (x_dorm_end, 8.60), (0.0, 8.60)]
    b.slab(pts_d, y_dorm - 0.14, PEAK_Y + 0.26, m["roof"], solid=True,
           bottom_y=[PEAK_Y - 0.06, y_dorm - 0.14, y_dorm - 0.14, PEAK_Y - 0.06],
           top_y=[PEAK_Y + 0.26, y_dorm + 0.22, y_dorm + 0.22, PEAK_Y + 0.26])
    # Flat dormer porch roof & side cheeks over East open side door (z = +6.20..+8.60, clear 2.12 x 2.41 m)
    b.box((6.70, FLOOR_Y + 2.52, 7.40), (2.00, 0.22, 2.50), m["roof_trim"], solid=True)
    for dz in (6.25, 8.55):
        b.box((6.55, FLOOR_Y + 1.25, dz), (2.20, 2.50, 0.18), m["glulam"], solid=True)
    # Ridge cap beam
    b.box((0.0, PEAK_Y + 0.28, (N + S) / 2.0), (0.34, 0.20, NL + 2 * ov_z + 0.10), m["roof_trim"])

    # --- 3. Exposed Laminated Timber (`glulam`) A-Frame Bents (Inside & Projecting Feet) ---
    for bz in (-12.2, -8.2, -4.2, -0.2, 3.8, 7.8, 11.4):
        for sgn in (-1, 1):
            if sgn == 1 and abs(bz - 7.8) < 0.5:
                continue  # clear East side dormer door!
            b.beam((sgn * (HW - 0.20), 0.35, bz), (0.0, PEAK_Y - 0.15, bz), 0.28, 0.36, m["glulam"])
            # Concrete abutment pier at ground touchdown
            b.box((sgn * (HW + 0.25), 0.42, bz), (0.68, 0.84, 0.50), m["concrete"], solid=True)

    # --- 4. Dramatic Full-Height Glass Gable Front (+Z = +11.8) ---
    # Glulam outer front A-frame portal
    for sgn in (-1, 1):
        b.beam((sgn * (HW + 0.15), 0.25, S + 0.12), (0.0, PEAK_Y + 0.10, S + 0.12), 0.32, 0.42, m["glulam_dark"])
    # Exact trapezoidal/triangular glass curtain wall following the A-frame slope (zero corner gaps!)
    def half_span(y):
        return max(0.0, HW * (1.0 - (y - 0.30) / (PEAK_Y - 0.30)))

    def glass_trapezoid(x0_l, x0_r, y0, x1_l, x1_r, y1, gmat):
        # Build front & back faces on BOTH seen (S ± 0.03) and solid (S ± 0.08) so colliders fit the sloped A-frame exactly!
        pts_g = [(x0_l, y0), (x0_r, y0)]
        if abs(x1_r - x1_l) > 0.04:
            pts_g.extend([(x1_r, y1), (x1_l, y1)])
        else:
            pts_g.append(((x1_l + x1_r) / 2.0, y1))
        for part, dz, pmat in ((b.seen, 0.03, gmat), (b.solid, 0.08, b.first)):
            slot = part._slot(pmat)
            vf = [part._v(*bl((gx, gy, S + dz))) for gx, gy in pts_g]
            vb = [part._v(*bl((gx, gy, S - dz))) for gx, gy in pts_g]
            for verts in (vf, vb[::-1]):
                f = part.bm.faces.new(verts)
                f.material_index = slot
                f.smooth = False
            n = len(pts_g)
            for idx in range(n):
                j = (idx + 1) % n
                f = part.bm.faces.new((vf[idx], vb[idx], vb[j], vf[j]))
                f.material_index = slot
                f.smooth = False

    # Full-slope glass bands above front doorway (y = 2.86 .. PEAK_Y = 14.20 m)
    bands = [
        (2.86, 5.20, m["glass"]),
        (5.20, 7.60, m["glass_blue"]),
        (7.60, 10.00, m["glass"]),
        (10.00, 12.00, m["glass_amber"]),
        (12.00, PEAK_Y, m["glass_amber"]),
    ]
    for y0, y1, gmat in bands:
        hs0 = half_span(y0)
        hs1 = half_span(y1)
        glass_trapezoid(-hs0, hs0, y0, -hs1, hs1, y1, gmat)
        # Horizontal glulam transom
        wt = max(0.40, hs0 * 2.0)
        b.box((0.0, y0, S + 0.04), (wt, 0.14, 0.18), m["glulam_dark"])
    # Lower side glass trapezoids flanking open front double doorway (clear 2.16 x 2.43 m!)
    hs_bot = half_span(FLOOR_Y)
    hs_top = half_span(2.86)
    glass_trapezoid(-hs_bot, -1.15, FLOOR_Y, -hs_top, -1.15, 2.86, m["glass"])
    glass_trapezoid(1.15, hs_bot, FLOOR_Y, 1.15, hs_top, 2.86, m["glass"])
    for sgn in (-1, 1):
        b.box((sgn * 1.15, (FLOOR_Y + 2.86) / 2.0, S + 0.04), (0.14, 2.52, 0.22), m["glulam_dark"], solid=True)
        # Swung-open glass/wood entry doors inside
        b.box((sgn * 1.04, FLOOR_Y + 1.24, S - 0.56), (0.08, 2.46, 1.04), m["door"])
    # Vertical mullions spanning up to the A-frame roof slope
    for mx in (-4.4, -2.2, 0.0, 2.2, 4.4):
        y_top = 0.30 + (PEAK_Y - 0.30) * (1.0 - abs(mx) / HW) - 0.15
        y_bot = 2.86 if abs(mx) < 1.2 else FLOOR_Y
        if y_top > y_bot + 0.3:
            b.box((mx, (y_bot + y_top) / 2.0, S + 0.04), (0.10, y_top - y_bot, 0.16), m["glulam_dark"])
    # Projecting mid-century flat timber entry canopy (+Z = +11.8..+13.4)
    b.box((0.0, 2.98, S + 0.85), (4.60, 0.24, 1.70), m["glulam"], solid=True)
    for cx in (-2.00, 2.00):
        b.box((cx, (FLOOR_Y + 2.90) / 2.0, S + 1.50), (0.14, 2.54, 0.14), m["steel"], solid=True)

    # --- 5. Rear Solid Timber & Stone Gable Wall (-Z = -12.6, sealed cleanly to grade!) ---
    b.box((0.0, (CURB_TOP - 0.20) / 2.0, N + 0.24), (HW * 2.0 + 0.10, CURB_TOP + 0.24, 0.52), m["stone"], solid=True)
    b.gable((0.0, CURB_TOP, N + 0.24), (HW * 2.0, 0.48), PEAK_Y - CURB_TOP, m["glulam"], ridge="z", ends=m["glulam"], solid=True)
    # Tall narrow vertical stained-glass lancet slit behind altar
    b.box((0.0, 6.20, N - 0.02), (0.85, 9.60, 0.08), m["glass_amber"])

    # --- 6. Front Steps (+Z) & East (+X) 1:12 Ramp CLEAR of Foundation Abutment Piers ---
    # Front plaza landing (y = 0.36, z = +11.8..+13.4) + step (y = 0.18, nose +13.81) with nosing-parallel 0.91 m rails
    b.box((0.0, FLOOR_Y / 2.0, S + 0.80), (4.60, FLOOR_Y, 1.60), m["concrete"], solid=True)
    b.box((0.0, 0.09, S + 1.80), (4.60, 0.18, 0.42), m["concrete"], solid=True)
    for hx in (-2.15, 2.15):
        add_handrail(b, (hx, FLOOR_Y, S + 0.30), (hx, FLOOR_Y, S + 1.60), m["steel"])
        add_handrail(b, (hx, FLOOR_Y, S + 1.60), (hx, 0.18, S + 2.01), m["steel"])

    # East (+X) 1:12 ramp placed cleanly OUTSIDE East abutment piers (pier max x = HW + 0.59 = +7.99):
    b.box((HW + 1.05, FLOOR_Y / 2.0, 7.40), (2.20, FLOOR_Y, 2.40), m["concrete"], solid=True)
    r_x0, r_x1 = HW + 0.68, HW + 2.08  # +8.08..+9.48 (clear 1.40 m wide, zero pier overlap!)
    r_z0, r_z1 = 1.88, 6.20            # 4.32 m run for 0.36 m rise = exact 1:12!
    pts_r = [(r_x0, r_z0), (r_x1, r_z0), (r_x1, r_z1), (r_x0, r_z1)]
    b.slab(pts_r, -0.15, FLOOR_Y, m["concrete"], solid=True,
           bottom_y=[-0.15, -0.15, -0.15, -0.15],
           top_y=[0.02, 0.02, FLOOR_Y, FLOOR_Y])
    b.box(((r_x0 + r_x1) / 2.0, -0.05, r_z0 - 0.70), (1.50, 0.14, 1.40), m["concrete"], solid=True)
    add_handrail(b, (r_x1 - 0.08, 0.02, r_z0), (r_x1 - 0.08, FLOOR_Y, r_z1), m["steel"])
    add_handrail(b, (r_x0 + 0.08, 0.02, r_z0), (r_x0 + 0.08, FLOOR_Y, r_z1), m["steel"])
    add_handrail(b, (HW + 0.04, FLOOR_Y, r_z1), (r_x0 + 0.08, FLOOR_Y, r_z1), m["steel"])
    add_handrail(b, (r_x1 - 0.08, FLOOR_Y, r_z1), (r_x1 - 0.08, FLOOR_Y, 8.54), m["steel"])
    add_handrail(b, (HW + 0.04, FLOOR_Y, 8.54), (r_x1 - 0.08, FLOOR_Y, 8.54), m["steel"])

    # --- 7. Free-Standing 1964 Steel Bell Frame (West front lawn) & Roadside Sign Board ---
    BX, BZ = -6.60, 13.40
    b.box((BX, 0.16, BZ), (1.80, 0.32, 1.40), m["concrete"], solid=True)
    # Tapered dark steel twin uprights + crossbars + hanging bronze bell + top cross
    b.beam((BX - 0.68, 0.30, BZ), (BX - 0.34, 9.20, BZ), 0.16, 0.16, m["steel"], solid=True)
    b.beam((BX + 0.68, 0.30, BZ), (BX + 0.34, 9.20, BZ), 0.16, 0.16, m["steel"], solid=True)
    for cy in (2.8, 5.4, 7.6, 9.1):
        cw = 1.36 - (cy / 9.2) * 0.66
        b.box((BX, cy, BZ), (cw, 0.14, 0.14), m["steel"])
    # Hanging bronze bell under top crossbar (y = 8.1..8.9)
    b.seen.lathe((BX, -BZ), [(8.10, 0.42), (8.35, 0.34), (8.68, 0.24), (8.88, 0.14), (9.00, 0.06)], 10, m["bronze"])
    # Steel cross finial on top of bell frame (9.2..10.9 m)
    b.box((BX, 10.05, BZ), (0.12, 1.70, 0.12), m["steel"])
    b.box((BX, 10.35, BZ), (0.96, 0.12, 0.12), m["steel"])

    # Blank roadside sign board (`sign_panel`) on two timber/steel posts at road edge (+Z)
    SX, SZ = 5.40, 14.20
    for px in (SX - 0.95, SX + 0.95):
        b.box((px, 1.15, SZ), (0.14, 2.30, 0.14), m["glulam_dark"], solid=True)
    b.box((SX, 1.65, SZ), (2.10, 1.16, 0.16), m["glulam"], solid=True)
    b.box((SX, 1.65, SZ + 0.09), (1.84, 0.94, 0.04), m["sign_panel"])
    b.box((SX, 2.28, SZ), (2.28, 0.10, 0.28), m["roof_trim"])

    # --- 8. Walkable Nave Interior: 8 Rows of Light-Oak Pews & Modernist Chancel ---
    for row in range(8):
        pz = -6.20 + row * 1.85
        for px in (-3.25, 3.25):
            b.box((px, FLOOR_Y + 0.44, pz), (3.80, 0.08, 0.46), m["pew"], solid=True)
            b.box((px, FLOOR_Y + 0.84, pz + 0.20), (3.80, 0.44, 0.08), m["pew"], solid=True)
    # 2-step timber chancel platform (z = -12.0..-8.2)
    CH_Y = FLOOR_Y + 0.36
    b.box((0.0, FLOOR_Y + 0.18, -10.20), (11.20, 0.36, 3.80), m["wood_floor"], solid=True)
    b.box((0.0, FLOOR_Y + 0.09, -8.10), (5.20, 0.18, 0.42), m["wood_floor"], solid=True)
    b.box((0.0, CH_Y + 0.50, -10.80), (2.40, 1.00, 0.95), m["glulam"], solid=True)
    b.box((0.0, CH_Y + 4.40, -11.90), (0.18, 4.60, 0.12), m["brass"])
    b.box((0.0, CH_Y + 5.20, -11.90), (2.20, 0.18, 0.12), m["brass"])

    notes = (
        "Oxgate Edge / Newer Town Church: 1964 Laminated Timber A-Frame (`kit_church_aframe`, "
        "~17 x 28 m footprint, roof reaching ground on both sides, peak 14.48 m, front +Z). "
        "Exposed glulam bents, flush slope-following stained-glass gable front (zero open corner "
        "triangles), watertight East dormer porch roof, sealed stone base along rear wall, "
        "free-standing 10.9 m steel bell frame with hanging bronze bell, blank roadside sign board "
        "(`sign_panel`) on two posts, walkable nave with light-oak pews and chancel. Accessible "
        "via 2 front steps (0.36 m) with steel handrails at (0.0, 0.36, +11.80, measured clear door "
        "2.16 x 2.43 m) AND an East 1:12 ramp (4.32 m run, dual steel handrails, clear outside all "
        "foundation piers) to an open East dormer side door (+7.40, 0.36, +7.40, measured clear door "
        "2.12 x 2.41 m). Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_church_aframe", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_church_aframe", record["size_m"], shots=(("front", 30, 18), ("back", 210, 20)), middle=bl((0.0, 6.5, 0.0)))


if __name__ == "__main__":
    build()
