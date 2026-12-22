"""Oxgate downtown river viaduct: Main Street's 381.0 m high-level bridge over the 28.0 m gorge.

Measured in game axes (+X east toward Water Street, +Y up, +Z south):
  * Span: 381.0 m long (x = -190.50 .. +190.50 m), roadway surface at y = 28.00 m above water
    datum (y = 0.00 m), clearing the flat riverside park landing (y = 2.00 m) by 26.00 m.
  * Asymmetric small-town cross-section (21.90 m wide, z = -10.65 .. +11.25 m):
      - 14.00 m two-lane asphalt carriageway (z = -7.00 .. +7.00 m) with double centre stripe,
        expansion joints, and an off-centre resurfacing patch on the east river span.
      - 3.20 m north sidewalk (z = -10.20 .. -7.00 m, y = 28.16 m) with a cantilevered mid-river
        scenic overlook bay and stone bench over pier -54.0 m.
      - 3.80 m south promenade sidewalk (z = +7.00 .. +10.80 m, y = 28.16 m) with a 3.00 m clear
        entry opening to the top of the 158-step bluff stair near the east abutment
        (x = +184.50 .. +187.50 m) and a cantilevered lift boarding balcony above the landing
        (x = +89.50 .. +94.50 m) with a 2.20 m clear walkthrough portal on its south face.
  * Superstructure & 11 site-fitted twin-column piers:
      - Four painted steel longitudinal plate girders with floor crossbeams, deeper haunched arch
        ribs across the 40.0 m main shipping channel (x = -94.0 .. -54.0 m), and full concrete
        soffit keeping the landing below dry in rain.
      - 4 river piers with coursed limestone plinths, pointed upstream (-Z) cutwaters, and a
        painted flood-stage gauge on pier -54.0 m; 3 park piers including an octagonal limestone
        step-around plinth at the river-walk pier (x = +19.5 m); 2 east bluff piers, 2 west bluff
        piers, and distinct east and west limestone-faced abutments.
      - Staggered municipal steel lamp standards along north and south parapets.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "asphalt": "#47484a",
    "asphalt_patch": "#3a3b3d",
    "stripe_yellow": "#d1a73b",
    "paving": "#aba79e",
    "concrete": "#98948b",
    "concrete_dark": "#76726a",
    "limestone": "#c6bda8",
    "limestone_dark": "#9d9482",
    "steel": "#3d4d47",
    "steel_dark": "#293531",
    "rail_iron": "#2b3033",
    "lamp_post": "#2f3a36",
    "lamp": "#f3e4b2",
    "gauge_white": "#e5e2d9",
    "gauge_red": "#a33b32",
    "plaque_brass": "#9a7b3e",
}

LX = 381.00
W_END, E_END = -190.50, 190.50
DECK_Y = 28.00
WALK_Y = 28.16
SOFFIT_Y = 27.72
GIRD_BOT = 25.88


def _parapet_run(b, m, x0, x1, z_mid, thick=0.45):
    """Panelled concrete bridge parapet with limestone coping and dark iron top handrail."""
    if x1 - x0 < 0.08:
        return
    cx, ln = (x0 + x1) / 2.0, x1 - x0
    # Solid lower concrete kerb & panelled wall (y = 28.16 .. 29.02 m)
    b.box((cx, 28.57, z_mid), (ln, 0.82, thick), m["concrete"], solid=True)
    b.box((cx, 29.02, z_mid), (ln, 0.08, thick + 0.06), m["limestone"], solid=True)
    # Iron handrail bar above coping (y = 29.26 m) with stanchions every ~3.2 m
    b.box((cx, 29.26, z_mid), (ln, 0.06, 0.08), m["rail_iron"], solid=True)
    n_posts = max(2, int(ln / 3.2) + 1)
    for i in range(n_posts):
        px = x0 + 0.12 + (ln - 0.24) * i / max(1, n_posts - 1)
        b.box((px, 29.15, z_mid), (0.08, 0.22, 0.09), m["rail_iron"])
    # Recessed dark relief panels on outer and inner faces every ~6 m
    n_pan = max(1, int(ln / 6.2))
    step = ln / n_pan
    for i in range(n_pan):
        px = x0 + (i + 0.5) * step
        if step > 1.4:
            b.box((px, 28.60, z_mid), (step - 0.85, 0.44, thick + 0.03), m["concrete_dark"])


def _lamp_standard(b, m, x, z_base, inward_sign):
    """WPA tapered steel bridge lamp post with overhanging warm lantern globe."""
    # Stone and concrete pilaster block integrated into parapet
    b.box((x, 28.64, z_base), (0.68, 1.00, 0.62), m["limestone"], solid=True)
    # Tapered steel column (y = 29.14 .. 32.55 m)
    b.box((x, 29.55, z_base), (0.22, 0.82, 0.22), m["lamp_post"])
    b.box((x, 31.25, z_base), (0.14, 2.60, 0.14), m["lamp_post"])
    # Bracket arm reaching inward toward carriageway edge
    arm_z = z_base + inward_sign * 0.65
    b.box((x, 32.50, (z_base + arm_z) / 2.0), (0.11, 0.11, 1.42), m["lamp_post"])
    b.beam((x, 31.95, z_base + inward_sign * 0.06), (x, 32.46, z_base + inward_sign * 0.85), 0.08, 0.08, m["lamp_post"])
    # Hooded lantern head & warm glowing lens
    pend_z = z_base + inward_sign * 1.25
    b.box((x, 32.36, pend_z), (0.42, 0.14, 0.42), m["lamp_post"])
    b.box((x, 32.16, pend_z), (0.30, 0.28, 0.30), m["lamp"])


def _pier_bent(b, m, x, y_foot, kind, cap_y=GIRD_BOT):
    """Twin-column concrete gorge pier bent with crosshead, tie strut, and water/park base."""
    # Pier cap crosshead beam under girders (y = cap_y - 1.05 .. cap_y)
    b.box((x, cap_y - 0.52, 0.25), (2.40, 1.05, 19.60), m["concrete"], solid=True)
    b.box((x, cap_y - 1.12, 0.25), (2.05, 0.22, 18.20), m["concrete_dark"])

    col_top = cap_y - 1.05
    col_zs = (-6.10, 6.50)

    if kind == "river":
        # Full-width coursed limestone water plinth (y = -4.50 .. +3.30 m) with upstream (-Z) cutwater nose!
        plinth_top = 3.30
        b.box((x, (y_foot + plinth_top) / 2.0, 0.20), (3.10, plinth_top - y_foot, 16.80), m["limestone_dark"], solid=True)
        b.box((x, plinth_top + 0.14, 0.20), (3.30, 0.28, 17.10), m["limestone"], solid=True)
        # Pointed upstream (-Z north) ice-breaker cutwater wedge
        cut_outline = [
            (x - 1.55, -8.20),
            (x, -10.85),
            (x + 1.55, -8.20),
        ]
        b.slab(cut_outline, y_foot, plinth_top + 0.10, m["limestone_dark"], solid=True)
        # Chamfered downstream (+Z south) tail buttress
        tail_outline = [
            (x + 1.55, 8.60),
            (x + 0.85, 9.95),
            (x - 0.85, 9.95),
            (x - 1.55, 8.60),
        ]
        b.slab(tail_outline, y_foot, plinth_top + 0.10, m["limestone_dark"], solid=True)
        col_bot = plinth_top + 0.28
    else:
        col_bot = y_foot

    col_h = col_top - col_bot
    for cz in col_zs:
        # Tapered concrete shaft in two lifts for subtle architectural batter
        mid_y = col_bot + col_h * 0.48
        b.box((x, (col_bot + mid_y) / 2.0, cz), (2.35, mid_y - col_bot, 2.55), m["concrete_dark"], solid=True)
        b.box((x, (mid_y + col_top) / 2.0, cz), (2.05, col_top - mid_y, 2.25), m["concrete"], solid=True)

    # Intermediate horizontal tie strut on tall piers
    if col_h > 13.0:
        tie_y = 13.80
        if tie_y > col_bot + 3.0:
            b.box((x, tie_y, 0.20), (1.45, 1.15, 11.20), m["concrete"], solid=True)

    # Site-specific human details on distinct piers (no two alike!)
    if kind == "river_walk":
        # Octagonal limestone fender kerb bench around the river-walk pier up to park grade
        oct_pts = [
            (x - 2.30, -8.30), (x + 2.30, -8.30),
            (x + 3.10, -7.20), (x + 3.10, 8.80),
            (x + 2.30, 9.90), (x - 2.30, 9.90),
            (x - 3.10, 8.80), (x - 3.10, -7.20),
        ]
        b.slab(oct_pts, y_foot, 2.58, m["limestone"], solid=True)
        b.slab(oct_pts, 2.58, 2.74, m["limestone_dark"], solid=True)
    elif kind == "park_mid":
        # Park bulletin board and sheltered under-bridge lantern mounted on south column at landing level
        b.box((x + 1.22, 3.65, 6.50), (0.14, 1.25, 1.50), m["steel_dark"], solid=True)
        b.box((x + 1.30, 3.65, 6.50), (0.04, 1.00, 1.26), m["gauge_white"])
        b.box((x + 1.26, 4.95, 6.50), (0.28, 0.22, 0.36), m["lamp"])


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        rough = 0.28 if role == "lamp" else (0.48 if "steel" in role or "iron" in role or "brass" in role else 0.88)
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("oxgate_gorge_bridge")
    b.first = m["concrete"]

    # --- 1. Main 381.0 m Roadway Slab & Full Under-Bridge Rain Soffit (x = -184.5 .. +184.5 m) ---
    SPAN_L = 369.00  # between inner abutment faces (-184.50 .. +184.50 m); abutments add 6.0 m each = 381.0 m!
    b.box((0.0, 27.86, 0.0), (SPAN_L, 0.28, 14.20), m["asphalt"], solid=True)
    # Full-width concrete deck slab under road & sidewalks (y = 27.64 .. 27.86 m) keeping landing dry
    b.box((0.0, 27.74, 0.30), (SPAN_L, 0.22, 21.30), m["concrete"], solid=True)

    # Double yellow centre roadway line & off-centre weathered asphalt repair patch on east river span
    for sz in (-0.14, 0.14):
        b.box((0.0, 28.012, sz), (LX - 1.0, 0.02, 0.11), m["stripe_yellow"])
    b.box((32.50, 28.008, -3.10), (19.50, 0.018, 3.10), m["asphalt_patch"])
    b.box((-71.00, 28.008, 3.35), (13.00, 0.018, 2.85), m["asphalt_patch"])

    # Transverse steel deck expansion joints every ~61.5 m
    for jx in (-123.0, -61.5, 0.0, 61.5, 123.0):
        b.box((jx, 28.014, 0.0), (0.18, 0.02, 14.00), m["steel_dark"])

    # --- 2. North (-Z) and South (+Z) Raised Sidewalks (y = 28.16 m) ---
    # North sidewalk: z = -10.65 .. -7.00 m (clear walk 3.20 m)
    b.box((0.0, 28.00, -8.825), (LX, 0.32, 3.65), m["paving"], solid=True)
    b.box((0.0, 28.02, -7.08), (LX, 0.34, 0.20), m["limestone"], solid=True)  # north granite kerb
    # South promenade sidewalk: z = +7.00 .. +11.25 m (clear walk 3.80 m)
    b.box((0.0, 28.00, 9.125), (LX, 0.32, 4.25), m["paving"], solid=True)
    b.box((0.0, 28.02, 7.08), (LX, 0.34, 0.20), m["limestone"], solid=True)   # south granite kerb

    # --- 3. Parapets, Scenic Overlook Bay (North), Lift Balcony & Stair Portal (South) ---
    # North parapet (z = -10.425 m), interrupted at x = -56.0 .. -52.0 m for cantilevered river overlook!
    _parapet_run(b, m, W_END, -56.00, -10.425)
    _parapet_run(b, m, -52.00, E_END, -10.425)

    # North mid-river cantilevered scenic overlook bay over Pier -54.0 m (z = -11.75 .. -10.20 m)
    b.box((-54.00, 28.00, -11.00), (4.40, 0.32, 1.55), m["paving"], solid=True)
    for bx in (-55.60, -54.00, -52.40):
        b.beam((bx, 27.20, -9.80), (bx, 27.84, -11.65), 0.24, 0.32, m["steel_dark"])
    _parapet_run(b, m, -56.20, -51.80, -11.55, thick=0.40)
    b.box((-56.00, 28.60, -10.95), (0.40, 0.96, 1.25), m["limestone"], solid=True)
    b.box((-52.00, 28.60, -10.95), (0.40, 0.96, 1.25), m["limestone"], solid=True)
    # Stone overlook bench & brass river orientation plaque inside bay
    b.box((-54.00, 28.38, -11.02), (1.90, 0.44, 0.48), m["limestone"], solid=True)
    b.box((-54.00, 29.07, -11.55), (0.85, 0.05, 0.28), m["plaque_brass"])

    # South parapet (z = +11.025 m), with TWO clear walkable portals:
    #   Portal A: Tall lift boarding balcony at x = +89.50 .. +94.50 m
    #   Portal B: Top of 158-step gorge stair at x = +184.50 .. +187.50 m
    _parapet_run(b, m, W_END, 89.50, 11.025)
    _parapet_run(b, m, 94.50, 184.50, 11.025)
    _parapet_run(b, m, 187.50, E_END, 11.025)

    # Portal A: Cantilevered lift threshold balcony (x = +89.50 .. +94.50 m, z = +10.80 .. +12.35 m)
    # Walkable floor at y = 28.16 m with clear 2.20 m south doorway (x = +90.90 .. +93.10 m)!
    b.box((92.00, 28.00, 11.58), (5.20, 0.32, 1.60), m["paving"], solid=True)
    for bx in (89.80, 92.00, 94.20):
        b.beam((bx, 27.10, 10.20), (bx, 27.84, 12.25), 0.26, 0.34, m["steel_dark"])
    # Side guard walls of balcony + flanking south cheek walls leaving 2.20 m clear central lift doorway!
    b.box((89.62, 28.62, 11.58), (0.44, 0.96, 1.56), m["limestone"], solid=True)
    b.box((94.38, 28.62, 11.58), (0.44, 0.96, 1.56), m["limestone"], solid=True)
    _parapet_run(b, m, 89.50, 90.90, 12.16, thick=0.38)
    _parapet_run(b, m, 93.10, 94.50, 12.16, thick=0.38)
    # Limestone threshold bollards with warm guide lamps framing the 2.20 m lift doorway
    for px in (90.72, 93.28):
        b.box((px, 28.74, 12.16), (0.42, 1.18, 0.44), m["limestone"], solid=True)
        b.box((px, 29.42, 12.16), (0.24, 0.22, 0.24), m["lamp"])

    # Portal B: Limestone entry pylons framing the 3.00 m clear stair head opening (x = +184.50 .. +187.50 m)
    for px in (184.22, 187.78):
        b.box((px, 28.82, 11.05), (0.56, 1.34, 0.58), m["limestone"], solid=True)
        b.box((px, 29.58, 11.05), (0.28, 0.26, 0.28), m["lamp"])

    # --- 4. Longitudinal Steel Plate Girders, Floor Beams & Haunched Shipping-Channel Arch ---
    for gz in (-8.30, -2.75, 2.75, 8.80):
        b.box((0.0, (GIRD_BOT + SOFFIT_Y) / 2.0, gz), (SPAN_L, SOFFIT_Y - GIRD_BOT, 0.36), m["steel"])
        b.box((0.0, GIRD_BOT + 0.10, gz), (SPAN_L, 0.20, 0.64), m["steel_dark"])

    # Transverse floor crossbeams & sidewalk cantilever brackets every 6.15 m (60 bays = 369 m)
    N_BAYS = 60
    for i in range(N_BAYS + 1):
        bx = -184.50 + i * (SPAN_L / N_BAYS)
        b.box((bx, 26.85, 0.25), (0.24, 1.50, 17.40), m["steel_dark"])
        if i % 2 == 0:
            b.beam((bx, 26.35, -8.30), (bx, 27.64, -10.45), 0.20, 0.24, m["steel_dark"])
            b.beam((bx, 26.35, 8.80), (bx, 27.64, 11.05), 0.20, 0.24, m["steel_dark"])

    # Deeper haunched steel arch-girder ribs spanning the 40.0 m main river shipping channel (-94 .. -54 m)
    haunch_segs = [
        (-94.0, -86.0, 24.35, 25.15),
        (-86.0, -78.0, 25.15, 25.68),
        (-78.0, -70.0, 25.68, 25.68),
        (-70.0, -62.0, 25.68, 25.15),
        (-62.0, -54.0, 25.15, 24.35),
    ]
    for x0, x1, y0, y1 in haunch_segs:
        for gz in (-8.30, -2.75, 2.75, 8.80):
            b.beam((x0, y0, gz), (x1, y1, gz), 0.44, 0.56, m["steel_dark"])
            # Vertical web stiffeners down to haunch chord
            xm, ym = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            b.box((xm, (ym + GIRD_BOT) / 2.0, gz), (x1 - x0 - 0.15, max(0.24, GIRD_BOT - ym), 0.30), m["steel"])

    # --- 5. East and West Limestone-Faced Abutments (distinct, non-mirrored!) ---
    # West country-side abutment (x = -190.50 .. -184.50 m, bluff footing to y = +7.50 m)
    b.box((-187.50, (7.50 + 27.86) / 2.0, 0.30), (6.00, 20.36, 21.90), m["limestone_dark"], solid=True)
    b.box((-187.50, 27.93, 0.0), (6.00, 0.16, 14.00), m["asphalt"], solid=True)
    # Flared west retaining wing walls & south-west electrical feeder cabinet (asymmetric detail)
    b.box((-188.80, 20.00, -11.45), (3.40, 16.50, 1.10), m["limestone"], solid=True)
    b.box((-188.80, 20.00, 12.05), (3.40, 16.50, 1.10), m["limestone"], solid=True)
    b.box((-189.20, 28.75, 11.95), (1.10, 1.25, 0.72), m["steel_dark"], solid=True)

    # East downtown Water Street abutment (x = +184.50 .. +190.50 m, bluff footing to y = +12.50 m)
    b.box((187.50, (12.50 + 27.86) / 2.0, 0.30), (6.00, 15.36, 21.90), m["limestone"], solid=True)
    b.box((187.50, 27.93, 0.0), (6.00, 0.16, 14.00), m["asphalt"], solid=True)
    # Stepped civic downtown limestone pilasters & north retaining bastion
    b.box((188.50, 21.50, -11.60), (4.00, 15.50, 1.40), m["limestone_dark"], solid=True)
    b.box((189.40, 22.00, 11.95), (2.20, 13.50, 1.20), m["limestone_dark"], solid=True)

    # --- 6. Eleven Site-Fitted Twin-Column Pier Bents Across the 381 m Gorge ---
    piers = [
        (-171.00, 3.50, "bank", GIRD_BOT),
        (-151.50, -1.50, "bank", GIRD_BOT),
        (-131.00, -4.50, "river", GIRD_BOT),
        (-94.00, -4.50, "river", 24.35),        # west main shipping channel haunch pier
        (-54.00, -4.50, "river", 24.35),        # east main shipping channel haunch pier (40 m span)
        (-16.00, -4.50, "river", GIRD_BOT),
        (19.50, -2.50, "river_walk", GIRD_BOT), # river-walk pier with step-around limestone fender
        (58.00, -2.50, "park_mid", GIRD_BOT),   # landing plaza pier with park board & under-bridge lamp
        (96.50, -2.50, "park", GIRD_BOT),       # inner landing pier beside lift & stair foot
        (128.50, 2.50, "bank", GIRD_BOT),
        (160.00, 10.50, "bank", GIRD_BOT),
    ]
    for px, y_foot, kind, cap_y in piers:
        _pier_bent(b, m, px, y_foot, kind, cap_y=cap_y)

    # Painted flood-stage river gauge board on east face of main channel pier (-54.0 m)
    b.box((-52.38, 5.20, 6.50), (0.08, 3.60, 0.42), m["gauge_white"])
    for k in range(6):
        b.box((-52.33, 3.70 + k * 0.60, 6.50), (0.04, 0.16, 0.36), m["gauge_red"])

    # --- 7. Staggered Bridge Lamp Standards (non-mirrored offsets on North vs South) ---
    for lx in (-168.0, -106.0, -44.0, 18.0, 80.0, 142.0):
        _lamp_standard(b, m, lx, -10.42, 1.0)
    for lx in (-137.0, -75.0, -13.0, 49.0, 115.0, 173.0):
        _lamp_standard(b, m, lx, 11.02, -1.0)

    notes = (
        "Main Street downtown gorge bridge (381.0 m long along X, roadway top y = 28.00 m above "
        "water datum y = 0.00 m, 26.00 m over the y = 2.00 m riverside park landing). Asymmetric "
        "21.90 m deck: 14.00 m two-lane carriageway, 3.20 m north sidewalk with cantilevered "
        "scenic overlook bay at x = -54.0 m, and 3.80 m south promenade with a 3.00 m clear "
        "gorge-stair opening at x = +186.0 m and a cantilevered lift balcony with a 2.20 m clear "
        "walkthrough portal at x = +92.0 m. Four painted steel plate girders (haunched across the "
        "40.0 m main river channel), rain-tight soffit, 11 site-fitted twin-column piers with "
        "upstream cutwaters and octagonal river-walk fender, non-mirrored limestone abutments, "
        "and staggered municipal lamps. Solid shape: solid-colonly."
    )
    record = oc.export("oxgate_gorge_bridge", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(
        "oxgate_gorge_bridge",
        (305.0, 34.0, 37.0),
        shots=(("front", 54, 15), ("back", 234, 15)),
        middle=bl((0.0, 15.0, 0.0)),
    )


if __name__ == "__main__":
    build()
