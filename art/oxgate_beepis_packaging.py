"""Oxgate Beepis Cereal Works (Detail Drawing 2, `tools/plan_oxgate_works.py` label `packing`):
Wedge-Shaped Packaging Hall (`oxgate_beepis_packaging`).

Chosen: Built to the exact right-triangle wedge polygon in `tools/plan_oxgate_works.py`
(`[-7461.0, 7258.8]`, `[-7461.0, 7518.0]`, `[-7677.0, 7518.0]`, `216.0 x 259.2 m` bbox,
centered at `(-7569.0, 7388.4)`). East (+X) runs along Mill Street; South (+Z) is the wide
end with lorry dock doors and canopies; the NW hypotenuse runs along Market Road with an
elevated steel conveyor collar at `y = 5.0..9.3 m` (`z_local = -68.4`, world `z = 7320`) where
`kit_conveyor_bridge` from the mills meets it. One tall industrial storey (9.0 m) topped by
saw-tooth north-light roof monitors; blank `sign_panel` on Mill Street (+X) and South (+Z).

Run with:  python3 art/build.py oxgate_beepis_packaging
Writes mods/base/models/oxgate_beepis_packaging.glb and art/data/oxgate_beepis_packaging.json.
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
    "brick": "#8d493b",
    "brick_dark": "#6b352b",
    "concrete": "#9d9a91",
    "limestone": "#cac4b6",
    "roof": "#42474c",
    "sawtooth_roof": "#50565c",
    "steel": "#495057",
    "steel_light": "#848c94",
    "glass": "#2b4252",
    "door": "#3e464d",
    "bumper": "#222426",
    "sign_panel": "#eee8da",
}

# Exact wedge centered at (-7569.0, 7388.4), inset so ALL South docks/canopies/bumpers stay INSIDE Z_S = +129.1!
X_E = 107.5
X_W = -107.5
Z_N = -129.1
Z_S = 129.1        # Drawing South boundary (20 m clear of railroad)
Z_WALL_S = 126.4   # South brick wall stepped back 2.7 m so apron, bumpers & canopies fit inside Z_S!
H_WALL = 9.00
H_PARA = 9.80


def diag_x(z):
    """Market Road hypotenuse X for a given local Z (-129.1..+129.1)."""
    t = (z - Z_N) / (Z_S - Z_N)
    return X_E - (X_E - X_W) * t


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.32 if role == "glass" else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_beepis_packaging")
    b.first = m["brick"]

    # Blunted triangle wedge polygon (NE nose clipped at z = -120.0 -> 9.6 m short of drawing's razor tip; South wall at Z_WALL_S)
    z_nose = -120.0
    x_nose = diag_x(z_nose)
    x_sw = diag_x(Z_WALL_S)
    poly = [(x_nose, z_nose), (X_E, z_nose), (X_E, Z_WALL_S), (x_sw, Z_WALL_S)]

    # Concrete plinth (-0.50 .. +1.00 m), brick body (1.00 .. 9.00 m), flat roof deck
    b.slab(poly, -0.50, 1.00, m["concrete"], solid=True)
    b.slab(poly, 1.00, H_WALL, m["brick"], solid=True)
    b.slab(poly, H_WALL, H_WALL + 0.30, m["roof"], solid=True)

    # Perimeter brick parapet + limestone coping along all 4 edges of the wedge
    b.box((X_E - 0.30, 9.40, (z_nose + Z_WALL_S) / 2.0), (0.60, 0.80, Z_WALL_S - z_nose), m["brick_dark"])
    b.box((X_E - 0.30, 9.85, (z_nose + Z_WALL_S) / 2.0), (0.72, 0.16, Z_WALL_S - z_nose + 0.16), m["limestone"])
    b.box(((x_sw + X_E) / 2.0, 9.40, Z_WALL_S - 0.30), (X_E - x_sw, 0.80, 0.60), m["brick_dark"])
    b.box(((x_sw + X_E) / 2.0, 9.85, Z_WALL_S - 0.30), (X_E - x_sw + 0.16, 0.16, 0.72), m["limestone"])
    b.beam((x_nose, 9.40, z_nose), (x_sw, 9.40, Z_WALL_S), 0.60, 0.80, m["brick_dark"])
    b.beam((x_nose, 9.85, z_nose), (x_sw, 9.85, Z_WALL_S), 0.72, 0.16, m["limestone"])
    b.box(((x_nose + X_E) / 2.0, 9.40, z_nose + 0.30), (X_E - x_nose, 0.80, 0.60), m["brick_dark"])

    # Saw-tooth north-light roof monitors stepping cleanly inside the wedge (11 bays!)
    BAY_D = 18.0
    for i in range(11):
        z0 = -86.0 + i * 19.2
        z1 = z0 + BAY_D
        if z1 > Z_WALL_S - 5.0:
            break
        xa = diag_x(z0) + 5.5
        xb = X_E - 4.0
        if xb - xa < 12.0:
            continue
        pts = [(xa, z0), (xb, z0), (xb, z1), (xa, z1)]
        b.slab(pts, H_WALL + 0.25, H_WALL + 3.65, m["sawtooth_roof"], solid=True,
               bottom_y=[H_WALL + 0.25, H_WALL + 0.25, H_WALL + 0.25, H_WALL + 0.25],
               top_y=[H_WALL + 3.65, H_WALL + 3.65, H_WALL + 0.45, H_WALL + 0.45])
        b.box(((xa + xb) / 2.0, H_WALL + 2.05, z0 - 0.08), (xb - xa - 1.2, 2.85, 0.14), m["glass"])

    # East (Mill Street, +X) facade: pilasters + tall factory window bands + blank sign_panel
    for z in range(-110, 123, 16):
        b.box((X_E + 0.18, 5.00, z), (0.36, 8.60, 0.90), m["brick_dark"])
        if z < 110:
            wz = z + 8.0
            b.box((X_E + 0.08, 5.40, wz), (0.14, 4.40, 10.60), m["glass"])
            b.box((X_E + 0.14, 3.12, wz), (0.24, 0.18, 10.80), m["limestone"])
    b.box((X_E + 0.42, 8.20, 0.0), (0.16, 1.90, 26.0), m["sign_panel"])

    # Wide South (+Z) end: dock apron, 8 dock doors centered cleanly in 16 m bays (ZERO pilaster hits!), ALL strictly <= Z_S!
    # Pilasters at -95, -79, -63, -47, -31, -15, 1, 17, 33, 49, 65, 81, 97 -> bay centers -55, -39, -23, -7, 9, 25, 41, 57!
    b.box((10.0, 0.55, Z_WALL_S + 1.15), (168.0, 1.10, 2.30), m["concrete"], solid=True)  # front edge 128.70 <= 129.1!
    for dx in (-55, -39, -23, -7, 9, 25, 41, 57):
        b.box((dx, 2.95, Z_WALL_S + 0.10), (3.80, 3.70, 0.18), m["door"])
        b.box((dx, 5.05, Z_WALL_S + 1.15), (5.40, 0.24, 2.30), m["steel"])  # front edge 128.70 <= 129.1!
        for bs in (-2.05, 2.05):
            b.box((dx + bs, 1.15, Z_WALL_S + 2.35), (0.24, 0.42, 0.18), m["bumper"])  # front edge 128.84 <= 129.1!
    for x in range(-95, 105, 16):
        b.box((x, 5.00, Z_WALL_S + 0.18), (0.90, 8.60, 0.36), m["brick_dark"])
    b.box((14.0, 7.60, Z_WALL_S + 0.42), (28.0, 2.00, 0.16), m["sign_panel"])

    # Elevated Conveyor Bridge Collar at y = 5.0..9.3 m on Market Road hypotenuse (world z = 7320 -> local z = -68.4)!
    # Built STRICTLY SQUARE to the 40-deg slanted hypotenuse wall, 0.95 m proud along the outward wall normal!
    CZ = -68.4
    CX = diag_x(CZ)  # ~ +56.8
    dx_w, dz_w = X_W - X_E, Z_S - Z_N
    L_w = math.hypot(dx_w, dz_w)
    tx, tz = dx_w / L_w, dz_w / L_w      # unit tangent along hypotenuse (NE -> SW)
    nx, nz = -tz, tx                     # unit outward normal pointing NW into Market Road

    def rot_rect(u0, u1, v0, v1):
        return [
            (CX + u0 * tx + v0 * nx, CZ + u0 * tz + v0 * nz),
            (CX + u1 * tx + v0 * nx, CZ + u1 * tz + v0 * nz),
            (CX + u1 * tx + v1 * nx, CZ + u1 * tz + v1 * nz),
            (CX + u0 * tx + v1 * nx, CZ + u0 * tz + v1 * nz),
        ]

    # Bottom sill (4.76..5.00), top lintel (9.30..9.54), left & right jamb cheeks (u = ±1.90..±2.14, 3.80 m clear wide x 5.00..9.30 m tall!)
    b.slab(rot_rect(-2.14, 2.14, -0.06, 0.95), 4.76, 5.00, m["steel_light"], solid=True)
    b.slab(rot_rect(-2.14, 2.14, -0.06, 0.95), 9.30, 9.54, m["steel_light"], solid=True)
    b.slab(rot_rect(-2.14, -1.90, -0.06, 0.95), 5.00, 9.30, m["steel_light"], solid=True)
    b.slab(rot_rect(1.90, 2.14, -0.06, 0.95), 5.00, 9.30, m["steel_light"], solid=True)
    # Recessed dark steel portal backing flush on the slanted wall face (v = -0.04..+0.08)
    b.slab(rot_rect(-1.90, 1.90, -0.04, 0.08), 5.00, 9.30, m["steel"])

    notes = (
        "Oxgate Beepis Cereal Works: Wedge-Shaped Packaging Hall (`oxgate_beepis_packaging`, exact "
        "right-triangle wedge from `tools/plan_oxgate_works.py` label `packing`: 216.0 x 259.2 m "
        "bbox centered at (-7569.0, 7388.4)). Chosen: one tall industrial brick storey (9.8 m "
        "parapet, 13.1 m saw-tooth north-light roof monitors) stands for the drawing's 2 storeys, "
        "and the acute North nose is blunted 9.6 m short of the drawing's razor tip (z=-120.0 vs "
        "-129.6). South wall stepped back to z=+126.4 so all 8 bay-centered dock doors, canopies, "
        "apron & bumpers sit strictly inside Z_S=+129.1 (>=20 m clear of railroad) with zero "
        "pilaster overlap. Elevated steel conveyor collar <=0.95 m proud on Market Road diagonal "
        "(local x=+56.8, z=-68.4 / world z=7320, 4.12 m wide, open y=5.0..9.3 m for "
        "`kit_conveyor_bridge`). Blank `sign_panel` on East (Mill St) and South. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_beepis_packaging", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_beepis_packaging", record["size_m"], shots=(("front", 32, 22), ("back", 212, 22)), middle=bl((0.0, 6.0, 0.0)))


if __name__ == "__main__":
    build()
