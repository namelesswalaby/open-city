"""Midwest Kit: municipal steel water tower on six X-braced legs with central riser,
wrap-around catwalk, ladder and ground valve house.

Run with:  python3 art/build.py kit_water_tower
Writes mods/base/models/kit_water_tower.glb and art/data/kit_water_tower.json.

A classic American Midwest town water tower (~11.8 m across at base piers, 28.5 m tall):
  * Six battered steel legs anchored on poured-concrete piers (-0.50 .. +0.85 m), tied by
    three horizontal strut rings and diagonal X cross-bracing in every bay.
  * Central insulated frost-proof riser pipe (1.44 m diameter) rising from a ground-level
    concrete valve/pump house (2.4 x 2.4 x 2.3 m, steel door facing +Z) into the curved
    hemispherical bottom of the tank.
  * Pale sky-blue painted steel drum (8.5 m diameter, y = 18.4 .. 24.4 m) with a blank
    municipal navy stripe band (works in any town), wrap-around steel catwalk and handrail
    at y = 18.3 m, climbing ladder from the front-right leg to the conical roof, and a red
    aviation beacon at 28.4 m.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (valve house door
faces +Z). Zero on the ground at grade in the centre of the leg ring.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "tank": "#cad7df",
    "tank_shade": "#a6b6c2",
    "stripe": "#244263",
    "steel": "#7e8a93",
    "steel_dark": "#4d555c",
    "concrete": "#9a978e",
    "concrete_dark": "#76736b",
    "door": "#37424a",
    "beacon": "#d9342b",
    "dark": "#1f2225",
}

N_LEGS = 6
R_BASE = 5.20                      # leg foot radius at concrete pier top (y = 0.80)
R_TOP = 4.20                       # leg head radius at balcony ring (y = 18.30)
Y_PIER = 0.80
Y_BALCONY = 18.30
TANK_R = 4.25
TANK_TOP = 24.40
ROOF_PEAK = 27.60


def leg_pt(idx, y):
    """Game (x, y, z) point along leg `idx` at height `y`."""
    a = math.tau * idx / N_LEGS + math.pi / 6.0
    t = max(0.0, min(1.0, (y - Y_PIER) / (Y_BALCONY - Y_PIER)))
    r = R_BASE + (R_TOP - R_BASE) * t
    return (math.cos(a) * r, y, math.sin(a) * r)


def build():
    oc.reset()
    shiny = ("tank", "stripe", "steel", "beacon")
    m = {role: oc.mat(role, c, rough=0.38 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_water_tower")
    b.first = m["tank"]

    def cyl(gx, gz, profile, sides, mat, solid=True):
        b.seen.lathe((gx, -gz), profile, sides, mat)
        if solid:
            b.solid.lathe((gx, -gz), profile, sides, b.first)

    # --- Ground-level central concrete pad & valve/pump house (2.4 x 2.4 x 2.3 m, door on +Z) ---
    b.box((0.0, -0.22, 0.0), (3.2, 0.52, 3.2), m["concrete_dark"], solid=True)
    b.box((0.0, 1.15, 0.0), (2.4, 2.30, 2.4), m["concrete"], solid=True)
    b.box((0.0, 2.36, 0.0), (2.6, 0.14, 2.6), m["concrete_dark"], solid=True)
    # Recessed steel maintenance door on +Z face (1.0 x 2.05 m)
    b.box((0.0, 1.05, 1.21), (1.00, 2.05, 0.06), m["door"])
    b.box((0.36, 1.02, 1.26), (0.06, 0.16, 0.06), m["steel_dark"])
    # Small side louver vents on valve house
    for sx in (-1.21, 1.21):
        b.box((sx, 1.80, 0.0), (0.04, 0.42, 0.68), m["steel_dark"])

    # --- Central insulated frost-proof steel riser pipe from valve house roof into tank bowl ---
    cyl(0.0, 0.0, [
        (2.30, 0.72), (16.20, 0.72),
    ], 16, m["tank_shade"], solid=True)
    # Flanged steel collar rings on the riser pipe
    for ry in (6.2, 12.2, 15.6):
        cyl(0.0, 0.0, [(ry - 0.08, 0.80), (ry + 0.08, 0.80)], 16, m["steel_dark"], solid=False)

    # --- Six concrete foundation piers (-0.50 .. +0.85 m) & battered steel legs ---
    for i in range(N_LEGS):
        px, _, pz = leg_pt(i, Y_PIER)
        # Sloped pyramidal concrete footing pier extending 0.50 m below grade
        b.seen.prism((px, -pz, -0.50, 1.45, 1.45), (px, -pz, Y_PIER + 0.05, 1.02, 1.02), m["concrete"])
        b.solid.prism((px, -pz, -0.50, 1.45, 1.45), (px, -pz, Y_PIER + 0.05, 1.02, 1.02), b.first)
        # Base steel anchor plate
        b.box((px, Y_PIER + 0.09, pz), (0.68, 0.08, 0.68), m["steel_dark"])
        # Main steel tubular/box leg up to balcony ring
        p0 = leg_pt(i, Y_PIER + 0.08)
        p1 = leg_pt(i, Y_BALCONY)
        b.beam(p0, p1, 0.36, 0.36, m["steel"], solid=True)

    # --- Three horizontal strut rings & diagonal X cross-bracing between legs ---
    tiers = (Y_PIER + 0.30, 6.60, 12.40, Y_BALCONY - 0.15)
    for t_idx in range(1, len(tiers)):
        y_hi = tiers[t_idx]
        y_lo = tiers[t_idx - 1]
        for i in range(N_LEGS):
            j = (i + 1) % N_LEGS
            # Horizontal ring strut at y_hi
            a_hi, b_hi = leg_pt(i, y_hi), leg_pt(j, y_hi)
            b.beam(a_hi, b_hi, 0.18, 0.22, m["steel"])
            # Diagonal X-brace rods in this bay
            a_lo, b_lo = leg_pt(i, y_lo), leg_pt(j, y_lo)
            b.beam(a_lo, b_hi, 0.08, 0.08, m["steel_dark"])
            b.beam(b_lo, a_hi, 0.08, 0.08, m["steel_dark"])
        # Radial tie struts from legs to central riser at y = 6.6 and 12.4
        if t_idx in (1, 2):
            for i in range(N_LEGS):
                p_leg = leg_pt(i, y_hi)
                b.beam((0.0, y_hi, 0.0), p_leg, 0.12, 0.12, m["steel_dark"])

    # --- Elevated steel water tank (hemispherical bottom + vertical drum + conical roof) ---
    tank_profile = [
        (15.60, 0.72),
        (15.95, 1.85),
        (16.55, 2.95),
        (17.35, 3.80),
        (18.30, TANK_R),
        (TANK_TOP, TANK_R),
        (TANK_TOP + 0.10, TANK_R + 0.22),
        (ROOF_PEAK, 0.42),
        (ROOF_PEAK + 0.45, 0.42),
        (ROOF_PEAK + 0.72, 0.0),
    ]
    cyl(0.0, 0.0, tank_profile, 24, m["tank"], solid=True)

    # Blank municipal navy accent stripe band around the tank drum (mid-belly, clean horizontal band)
    cyl(0.0, 0.0, [(20.75, TANK_R + 0.025), (22.05, TANK_R + 0.025)], 24, m["stripe"], solid=False)
    for sy in (20.68, 22.12):
        cyl(0.0, 0.0, [(sy - 0.04, TANK_R + 0.035), (sy + 0.04, TANK_R + 0.035)], 24, m["tank_shade"], solid=False)

    # Aviation obstruction beacon on a short finial mast at the very peak
    b.box((0.0, ROOF_PEAK + 0.85, 0.0), (0.08, 0.45, 0.08), m["steel_dark"])
    b.box((0.0, ROOF_PEAK + 1.15, 0.0), (0.24, 0.28, 0.24), m["beacon"])

    # --- Wrap-around steel balcony catwalk & guardrail ring at y = 18.30 m ---
    BAL_R = TANK_R + 0.78
    # Catwalk floor deck ring (lathed annular disc sitting flush on the leg heads)
    cyl(0.0, 0.0, [(Y_BALCONY - 0.16, BAL_R), (Y_BALCONY, BAL_R)], 24, m["steel"], solid=True)
    # Guardrail posts and double perimeter handrails round the catwalk
    n_posts = 18
    for k in range(n_posts):
        a0 = math.tau * k / n_posts
        a1 = math.tau * (k + 1) / n_posts
        x0, z0 = math.cos(a0) * (BAL_R - 0.05), math.sin(a0) * (BAL_R - 0.05)
        x1, z1 = math.cos(a1) * (BAL_R - 0.05), math.sin(a1) * (BAL_R - 0.05)
        b.box((x0, Y_BALCONY + 0.55, z0), (0.07, 1.10, 0.07), m["steel_dark"])
        b.beam((x0, Y_BALCONY + 1.08, z0), (x1, Y_BALCONY + 1.08, z1), 0.06, 0.06, m["steel_dark"])
        b.beam((x0, Y_BALCONY + 0.58, z0), (x1, Y_BALCONY + 0.58, z1), 0.05, 0.05, m["steel_dark"])

    # --- Climbing ladder along front-right leg (leg 0) and up the tank side to the roof ---
    # Leg 0 sits at angle 30 deg (+X, +Z front-right)
    a_lad = math.pi / 6.0
    nx, nz = math.cos(a_lad), math.sin(a_lad)
    tx, tz = -math.sin(a_lad), math.cos(a_lad)
    # Lower ladder parallel to leg 0 (starts at y = 2.6 m above grade for safety, climbs to balcony)
    for side in (-0.20, 0.20):
        p0 = leg_pt(0, 2.60)
        p1 = leg_pt(0, Y_BALCONY + 0.05)
        q0 = (p0[0] + nx * 0.26 + tx * side, p0[1], p0[2] + nz * 0.26 + tz * side)
        q1 = (p1[0] + nx * 0.26 + tx * side, p1[1], p1[2] + nz * 0.26 + tz * side)
        b.beam(q0, q1, 0.05, 0.05, m["steel_dark"])
    for k in range(28):
        ry = 2.80 + k * (Y_BALCONY - 2.80) / 27
        pl = leg_pt(0, ry)
        q0 = (pl[0] + nx * 0.26 - tx * 0.20, ry, pl[2] + nz * 0.26 - tz * 0.20)
        q1 = (pl[0] + nx * 0.26 + tx * 0.20, ry, pl[2] + nz * 0.26 + tz * 0.20)
        b.beam(q0, q1, 0.04, 0.04, m["steel_dark"])
    # Upper vertical ladder from balcony up tank wall to roof edge
    r_up = TANK_R + 0.22
    for side in (-0.20, 0.20):
        b.beam(
            (nx * r_up + tx * side, Y_BALCONY, nz * r_up + tz * side),
            (nx * r_up + tx * side, TANK_TOP + 0.25, nz * r_up + tz * side),
            0.05, 0.05, m["steel_dark"],
        )
    for k in range(13):
        ry = Y_BALCONY + 0.40 + k * 0.48
        b.beam(
            (nx * r_up - tx * 0.20, ry, nz * r_up - tz * 0.20),
            (nx * r_up + tx * 0.20, ry, nz * r_up + tz * 0.20),
            0.04, 0.04, m["steel_dark"],
        )

    notes = (
        "Midwest kit municipal steel water tower (~11.6 x 11.6 m base piers, 28.9 m peak height): "
        "six battered steel legs on poured-concrete footings with three strut rings and diagonal "
        "X-bracing, central insulated riser from a ground-level concrete valve house (door on +Z), "
        "pale sky-blue steel drum with blank navy stripe band, wrap-around balcony catwalk and "
        "guardrail, leg-to-roof climbing ladder, conical steel roof and red aviation beacon. "
        "Zero on ground at leg-ring centre. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_water_tower", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_water_tower", record["size_m"], shots=(("front", 30, 14), ("back", 210, 14)), middle=bl((0, 14.0, 0.0)))


if __name__ == "__main__":
    build()
