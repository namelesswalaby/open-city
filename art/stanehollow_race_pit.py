"""Standing List Round 19 (3/4, Stanehollow): 1961 Old Hole Motor Club Tin Pit Shed & Starter's Box (`stanehollow_race_pit`).

Design sheet: `staging/gemini/design_stanehollow_race_pit.md`.
Canonical lore (`mods/base/lore/city.md:665-671`): Corrugated-tin 3-bay drive-in scrutineering &
pit shed with elevated timber-and-glass starter's/timekeeper's booth and exterior steel stairs
overlooking the Old Hole dirt oval.

Key dimensions:
  - Overall: ~15.40 m wide (13.20 m 3-bay shed x = -6.40..+6.80 m + west exterior stair to -7.80 m)
    x 9.40 m deep (z = -3.80..+5.40 m) x 7.50 m tall to rooftop PA loudspeaker mast.
  - Ground level: 3 open drive-in pit bays (+Z trackside, each 4.10 m wide x 3.30 m clear headroom),
    concrete pit slab, corrugated galvanized-tin walls & pitched shed roof, red-and-white crash guards,
    rear steel tool benches, oil drums, stacked spare tires, hanging shop lamps, and blank club fascia (`sign_panel`).
  - Upper level: elevated starter's/timekeeper's control booth over west bay (y = 4.20..6.65 m) with
    wrap-around glazing, protruding flagman's balcony with steel railing, blank lap/standings board
    (`sign_panel`), rooftop PA loudspeaker horns, and walkable west exterior steel stair with handrails.
  - Two parts: `stanehollow_race_pit` + `solid-colonly`.

Run with:  python3 art/build.py stanehollow_race_pit
Writes mods/base/models/stanehollow_race_pit.glb and art/data/stanehollow_race_pit.json.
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
    "concrete": "#86847d",      # oil-stained concrete pit bay floor slab
    "tin": "#8d959b",           # weathered corrugated galvanized-tin walls & shed roof
    "tin_rib": "#747c82",       # vertical corrugation & weathered panel seams
    "steel": "#32373d",         # dark salvaged quarry I-beam columns, stair stringers & railings
    "wood": "#7b6248",          # weathered timber starter's booth cladding & balcony deck
    "red": "#a83328",           # motor-club red accent fascia, bumper bands & oil drums
    "white": "#ebe8de",         # pit-pillar safety bands & club trim
    "blue": "#2d557a",          # workshop oil drums & tool chest
    "tire": "#222325",          # stacked spare dirt-track rubber tires
    "glass": "#8db0b8",         # panoramic race-control booth glazing
    "lamp": "#f6e5aa",          # bare shop lamps & booth ceiling light
    "sign_panel": "#f2ede0",    # blank club fascia banner & elevated lap/standings board
}

X0, X1 = -6.40, 6.80         # 13.20 m wide 3-bay tin pit shed (3 bays of 4.40 m c/c)
Z_BACK, Z_FRONT = -3.80, 3.80  # 7.60 m deep bays
H_BACK, H_FRONT = 3.55, 4.25   # shed roof slopes down toward -Z rear (trackside +Z high for clearance)


def add_shed_roof(b, x0, x1, z_back, y_back, z_front, y_front, thick, mat):
    """Pitched corrugated tin shed roof sloping from high +Z trackside down to -Z rear."""
    dz = z_front - z_back
    dy = y_front - y_back
    L = math.hypot(dz, dy)
    nz = -dy / L * thick
    ny = dz / L * thick
    pts = [(z_back, y_back), (z_front, y_front), (z_front + nz, y_front + ny), (z_back + nz, y_back + ny)]
    r0 = [b.seen._v(*bl((x0, py, pz))) for pz, py in pts]
    r1 = [b.seen._v(*bl((x1, py, pz))) for pz, py in pts]
    slot = b.seen._slot(mat)
    for i in range(4):
        j = (i + 1) % 4
        f = b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
        f.material_index = slot
    f0 = b.seen.bm.faces.new(list(reversed(r0)))
    f0.material_index = slot
    f1 = b.seen.bm.faces.new(r1)
    f1.material_index = slot


def add_side_trap(b, x, z_back, z_front, y_back, y_front, thick, mat):
    """Trapezoidal corrugated tin side wall matching the shed roof slope."""
    x0, x1 = x - thick * 0.5, x + thick * 0.5
    pts = [(z_back, 0.0), (z_front, 0.0), (z_front, y_front), (z_back, y_back)]
    r0 = [b.seen._v(*bl((x0, py, pz))) for pz, py in pts]
    r1 = [b.seen._v(*bl((x1, py, pz))) for pz, py in pts]
    slot = b.seen._slot(mat)
    f0 = b.seen.bm.faces.new(list(reversed(r0)))
    f0.material_index = slot
    f1 = b.seen.bm.faces.new(r1)
    f1.material_index = slot
    for i in range(4):
        j = (i + 1) % 4
        f = b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
        f.material_index = slot


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        rough = 0.20 if role in ("glass", "lamp") else (0.45 if role in ("tin", "tin_rib", "steel", "sign_panel") else 0.85)
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("stanehollow_race_pit", solid_name="solid-colonly")
    b.first = m["tin"]

    # --- 1. Concrete Pit Bay Slab & Corrugated-Tin Rear + End Walls ---
    b.box(((X0 + X1) * 0.5, 0.03, 0.0), (X1 - X0 + 0.40, 0.06, Z_FRONT - Z_BACK + 0.40), m["concrete"])
    b.hit(((X0 + X1) * 0.5, 0.03, 0.0), (X1 - X0 + 0.40, 0.06, Z_FRONT - Z_BACK + 0.40))

    # Rear corrugated-tin wall (-Z = -3.80, height H_BACK = 3.55 m) with vertical seam ribs.
    b.box(((X0 + X1) * 0.5, H_BACK * 0.5, Z_BACK), (X1 - X0, H_BACK, 0.16), m["tin"])
    b.hit(((X0 + X1) * 0.5, H_BACK * 0.5, Z_BACK), (X1 - X0, H_BACK, 0.22))
    for rx in (-5.6, -3.6, -1.6, 0.4, 2.4, 4.4, 6.0):
        b.box((rx, H_BACK * 0.5, Z_BACK - 0.09), (0.06, H_BACK - 0.08, 0.04), m["tin_rib"])

    # West (-X = -6.40) & East (+X = +6.80) trapezoidal corrugated-tin end walls.
    add_side_trap(b, X0, Z_BACK, Z_FRONT, H_BACK, H_FRONT, 0.16, m["tin"])
    add_side_trap(b, X1, Z_BACK, Z_FRONT, H_BACK, H_FRONT, 0.16, m["tin"])
    b.hit((X0, 2.00, 0.0), (0.22, 4.00, Z_FRONT - Z_BACK))
    b.hit((X1, 2.00, 0.0), (0.22, 4.00, Z_FRONT - Z_BACK))

    # --- 2. Open 3-Bay Trackside Front (+Z) Steel Columns, Striped Bumpers & Pit Roof ---
    # Four dark steel I-columns framing 3 unobstructed 4.10 m x 3.30 m drive-in bays!
    for px in (-6.32, -2.00, 2.40, 6.72):
        b.box((px, H_FRONT * 0.5, Z_FRONT - 0.08), (0.22, H_FRONT, 0.22), m["steel"])
        # Striped red-and-white pit-pillar bumper guard sleeves at fender height (y = 0.06..1.10 m).
        b.box((px, 0.32, Z_FRONT - 0.08), (0.28, 0.48, 0.28), m["red"])
        b.box((px, 0.80, Z_FRONT - 0.08), (0.28, 0.48, 0.28), m["white"])
        b.hit((px, H_FRONT * 0.5, Z_FRONT - 0.08), (0.30, H_FRONT, 0.30))
    # Front steel eave beam + red motor-club fascia trim.
    b.box(((X0 + X1) * 0.5, H_FRONT - 0.14, Z_FRONT - 0.06), (X1 - X0 + 0.16, 0.28, 0.24), m["steel"])
    b.box(((X0 + X1) * 0.5, H_FRONT + 0.02, Z_FRONT + 0.34), (X1 - X0 + 0.50, 0.22, 0.08), m["red"])

    # Main corrugated-tin pitched shed roof over all 3 pit bays.
    add_shed_roof(b, X0 - 0.25, X1 + 0.25, Z_BACK - 0.35, H_BACK - 0.04, Z_FRONT + 0.35, H_FRONT + 0.04, 0.12, m["tin"])
    b.hit(((X0 + X1) * 0.5, 3.95, 0.0), (X1 - X0, 0.24, Z_FRONT - Z_BACK))

    # Blank red-framed Motor Club fascia banner (`sign_panel`, 5.60 x 0.72 m) over bays 2-3 (+X).
    b.box((2.40, H_FRONT + 0.50, Z_FRONT + 0.36), (5.76, 0.84, 0.06), m["red"])
    b.box((2.40, H_FRONT + 0.50, Z_FRONT + 0.385), (5.60, 0.72, 0.04), m["sign_panel"])

    # --- 3. Elevated Timber & Glass Starter's / Timekeeper's Tower over West Bay (x = -6.20 .. -1.60) ---
    TX0, TX1 = -6.20, -1.60      # 4.60 m wide booth
    TZ0, TZ1 = -0.90, 3.60       # 4.50 m deep enclosed booth
    TB_Y = 4.25                  # booth deck floor elevation (cleanly seated atop west shed roof!)
    TB_TOP = 6.65
    # Heavy steel deck platform extending forward (+Z) to z = +5.15 m as the Flagman's Starter Balcony!
    b.box(((TX0 + TX1) * 0.5, TB_Y, 2.15), (TX1 - TX0 + 0.16, 0.18, 6.20), m["wood"])
    b.hit(((TX0 + TX1) * 0.5, TB_Y, 2.15), (TX1 - TX0 + 0.16, 0.18, 6.20))
    # Rear steel support stilts tying rear of elevated booth deck cleanly down to shed roof structure.
    for sx in (TX0 + 0.15, TX1 - 0.15):
        b.box((sx, 3.95, TZ0 + 0.10), (0.18, 0.65, 0.18), m["steel"])
    # Under-balcony diagonal steel struts bracing the protruding +Z flagman's deck back to front columns.
    for sx in (TX0 + 0.12, TX1 - 0.12):
        b.beam((sx, 3.30, Z_FRONT - 0.06), (sx, TB_Y - 0.06, 5.05), 0.12, 0.12, m["steel"])

    # Booth timber walls (lower dado y = 4.34..5.28, panoramic wrap-around glazing y = 5.28..6.35, header y = 6.35..6.65).
    b.box(((TX0 + TX1) * 0.5, 4.81, TZ1), (TX1 - TX0, 0.94, 0.16), m["wood"])      # front dado
    b.box(((TX0 + TX1) * 0.5, 5.82, TZ1), (TX1 - TX0 - 0.24, 1.08, 0.06), m["glass"])  # front panoramic glass
    b.box(((TX0 + TX1) * 0.5, 6.50, TZ1), (TX1 - TX0, 0.30, 0.16), m["wood"])      # front header
    b.box(((TX0 + TX1) * 0.5, 5.50, TZ0), (TX1 - TX0, 2.32, 0.16), m["wood"])      # rear solid timber wall
    # East wall (+X = -1.60) with side viewing window; West wall (-X = -6.20) with open stair landing doorway!
    b.box((TX1, 4.81, (TZ0 + TZ1) * 0.5), (0.16, 0.94, TZ1 - TZ0), m["wood"])
    b.box((TX1, 5.82, (TZ0 + TZ1) * 0.5), (0.06, 1.08, TZ1 - TZ0 - 0.30), m["glass"])
    b.box((TX1, 6.50, (TZ0 + TZ1) * 0.5), (0.16, 0.30, TZ1 - TZ0), m["wood"])
    # West wall with open 1.05 x 2.05 m door at z = +0.55 m off exterior stair landing.
    b.box((TX0, 5.50, -0.44), (0.16, 2.32, 0.92), m["wood"])
    b.box((TX0, 5.50, 2.34), (0.16, 2.32, 2.52), m["wood"])
    b.box((TX0, 6.50, 0.55), (0.16, 0.30, 1.10), m["wood"])
    # Corner window mullions & timekeeper's desk inside booth.
    for sx in (TX0, TX1):
        b.box((sx, 5.50, TZ1), (0.16, 2.32, 0.16), m["steel"])
    b.box(((TX0 + TX1) * 0.5, TB_Y + 0.48, TZ1 - 0.45), (3.80, 0.86, 0.68), m["wood"])

    # Booth shallow tin roof + rooftop twin PA loudspeaker horns on steel pole (to y = 7.50 m)!
    add_shed_roof(b, TX0 - 0.35, TX1 + 0.35, TZ0 - 0.35, TB_TOP - 0.08, TZ1 + 0.65, TB_TOP + 0.24, 0.12, m["tin"])
    # PA loudspeaker mast & dual megaphone horns facing the dirt oval!
    b.box((-3.90, 7.12, 2.40), (0.08, 0.85, 0.08), m["steel"])
    b.box((-4.22, 7.34, 2.58), (0.28, 0.24, 0.38), m["white"])
    b.box((-3.58, 7.34, 2.58), (0.28, 0.24, 0.38), m["white"])

    # Protruding Flagman's Starter Balcony railings (z = 3.60..5.15 m) & Blank Lap/Standings Board (`sign_panel`)!
    for rx in (TX0, -4.65, -3.15, TX1):
        b.box((rx, TB_Y + 0.58, 5.12), (0.06, 1.05, 0.06), m["steel"])
    b.box(((TX0 + TX1) * 0.5, TB_Y + 1.08, 5.12), (TX1 - TX0 + 0.08, 0.06, 0.06), m["steel"])
    b.box(((TX0 + TX1) * 0.5, TB_Y + 0.58, 5.12), (TX1 - TX0 + 0.08, 0.05, 0.05), m["steel"])
    for sx in (TX0, TX1):
        b.box((sx, TB_Y + 1.08, 4.36), (0.06, 0.06, 1.56), m["steel"])
        b.box((sx, TB_Y + 0.58, 4.36), (0.05, 0.05, 1.56), m["steel"])
    # Blank black-framed Lap / Standings Scoreboard mounted cleanly on front of starter's balcony!
    b.box(((TX0 + TX1) * 0.5, TB_Y + 0.55, 5.20), (2.74, 1.04, 0.06), m["steel"])
    b.box(((TX0 + TX1) * 0.5, TB_Y + 0.55, 5.225), (2.60, 0.92, 0.04), m["sign_panel"])

    # --- 4. Exterior Walkable Steel Stair Climbing West Wall to Starter's Booth Landing (y = 0 -> 4.25 m) ---
    SX = -7.05          # stair centerline outside west wall (x = -7.65 .. -6.45, width 1.20 m)
    # Upper landing outside west booth door (z = -0.10 .. +1.20, y = 4.25 m).
    b.box((SX, TB_Y, 0.55), (1.28, 0.14, 1.30), m["steel"])
    b.hit((SX, TB_Y, 0.55), (1.28, 0.14, 1.30))
    b.box((SX - 0.58, TB_Y * 0.5, -0.04), (0.12, TB_Y, 0.12), m["steel"])
    b.box((SX - 0.58, TB_Y * 0.5, 1.14), (0.12, TB_Y, 0.12), m["steel"])
    # Sloped stair flight climbing from foot (z = -3.95, y = 0.00) up to landing (z = -0.10, y = 4.25 -> 16 steps).
    N_STEPS = 16
    for i in range(N_STEPS):
        t = (i + 0.5) / N_STEPS
        sy = (i + 1) * (TB_Y / N_STEPS)
        sz = -3.95 + t * 3.85
        b.box((SX, sy - 0.04, sz), (1.16, 0.08, 0.26), m["steel"])
    # Sloped steel stringers & handrails + walkable ramp collider.
    for dx in (-0.58, 0.58):
        b.beam((SX + dx, 0.08, -3.95), (SX + dx, TB_Y - 0.04, -0.10), 0.08, 0.20, m["steel"])
    b.beam((SX - 0.58, 0.96, -3.95), (SX - 0.58, TB_Y + 0.96, -0.10), 0.05, 0.05, m["steel"])
    b.beam((SX - 0.58, TB_Y + 0.96, -0.10), (SX - 0.58, TB_Y + 0.96, 1.16), 0.05, 0.05, m["steel"])
    b.beam((SX - 0.58, TB_Y + 0.96, 1.16), (TX0, TB_Y + 0.96, 1.16), 0.05, 0.05, m["steel"])
    for pz, py0 in ((-3.90, 0.0), (-2.00, 2.12), (-0.10, TB_Y), (1.16, TB_Y)):
        b.box((SX - 0.58, py0 + 0.48, pz), (0.05, 0.96, 0.05), m["steel"])
    b.beam((SX, 0.04, -3.95), (SX, TB_Y - 0.04, -0.10), 1.18, 0.16, m["steel"], solid=True)

    # --- 5. Pit Bay Interior Dressing: Tool Benches, Oil Drums, Stacked Spare Tires & Shop Lamps ---
    for bx in (-4.20, 0.20, 4.60):
        # Heavy steel workshop bench along rear wall (clear of 5.8 m deep car bay!).
        b.box((bx, 0.48, -3.25), (2.40, 0.88, 0.76), m["steel"])
        b.box((bx - 0.65, 1.06, -3.32), (0.72, 0.34, 0.42), m["red"])    # mechanics tool chest
        # Hanging shop bay light fixture.
        b.box((bx, 3.65, 0.60), (0.05, 0.55, 0.05), m["steel"])
        b.box((bx, 3.32, 0.60), (0.44, 0.16, 0.44), m["lamp"])
    # Oil drums (blue & red) and stacked black dirt-track tires tucked neatly beside rear piers.
    for dx, col in ((-2.45, m["blue"]), (2.05, m["red"]), (6.10, m["blue"])):
        b.box((dx, 0.48, -3.15), (0.58, 0.90, 0.58), col)
    for tx, tz, n_tires in ((-5.80, -2.90, 3), (2.95, -3.10, 2), (6.05, -2.10, 3)):
        for k in range(n_tires):
            b.box((tx, 0.17 + k * 0.26, tz), (0.68, 0.24, 0.68), m["tire"])

    notes = (
        "Standing List Round 19 (3/4): 1961 Old Hole Motor Club Tin Pit Shed & Starter's Box "
        "(`stanehollow_race_pit`, 15.05 x 9.60 x 7.55 m, +Z trackside front, 2 parts `stanehollow_race_pit` "
        "+ `solid-colonly`, role `sign_panel`). Corrugated galvanized-tin 3-bay drive-in scrutineering/pit "
        "shed (4.10 x 3.30 m clear bays) with striped crash bumpers, rear tool benches, oil drums & stacked "
        "tires; topped by an elevated timber-and-glass starter's/timekeeper's booth with flagman's balcony, "
        "rooftop PA loudspeaker horns, walkable west exterior steel stair, and blank club/lap boards."
    )
    record = oc.export("stanehollow_race_pit", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("stanehollow_race_pit", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((-0.60, 3.10, 0.40)))


if __name__ == "__main__":
    build()
