"""Oxgate Victorian Quarter Kit (Detail Drawing 4, `tools/plan_oxgate_quarter.py` item 2):
Outside 3-Storey Steel Fire Stair (`kit_fire_stair` — ONE SEEN PART, NO COLLIDER).

To stand against the side of a converted Victorian house that is now flats ("more doorbells,
a fire stair on"). `2.20 m` wide projection (`x = -1.10..+1.10`, house wall face at `-X`),
`5.80 m` long along Z, rising through three storeys with open-grate landings at `y = 3.30 m`
(2F), `6.60 m` (3F), and `9.70 m` (attic/top), painted dark-iron steel stringers, treads,
support columns, diagonal cross-bracing, and safety guardrails (every bar >= 0.04 m!).
Strict street-thing rule: ONE seen part ONLY, NO `-colonly` collider part!

Run with:  python3 art/build.py kit_fire_stair
Writes mods/base/models/kit_fire_stair.glb and art/data/kit_fire_stair.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "steel": "#2e3338",
    "steel_grate": "#444b52",
    "rust": "#593b2e",
}


def add_rail(b, p0, p1, mat, h=1.02):
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    b.beam((x0, y0 + h, z0), (x1, y1 + h, z1), 0.05, 0.05, mat)
    b.beam((x0, y0 + h * 0.52, z0), (x1, y1 + h * 0.52, z1), 0.04, 0.04, mat)
    for t in (0.0, 0.5, 1.0):
        b.box((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + h / 2.0, z0 + (z1 - z0) * t), (0.05, h, 0.05), mat)


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.86) for role, c in COLOURS.items()}
    b = Build("kit_fire_stair", solid_name=None)
    b.first = m["steel"]

    # Footprint: 2.20 m wide (x = -1.10..+1.10, -X mounts against house wall) x 5.80 m long (z = -2.90..+2.90)
    # 4 corner steel H-columns rising from ground (y=0) to top guardrail (y=10.8 m)
    H_TOP = 9.70
    for cx in (-1.02, 1.02):
        for cz in (-2.82, 2.82):
            b.box((cx, (H_TOP + 1.05) / 2.0, cz), (0.12, H_TOP + 1.05, 0.12), m["steel"])
    # Wall mounting brackets on house face (-X = -1.10) at each landing level
    for ly in (3.30, 6.60, 9.70):
        for cz in (-2.60, 2.60):
            b.box((-1.10, ly - 0.12, cz), (0.24, 0.24, 0.16), m["rust"])

    # --- 3 Landings (y = 3.30 m, 6.60 m, 9.70 m) + Alternating Switchback Flights! ---
    # Flight 1 (ground -> 2F): outer side x = +0.52, z = +1.70 (y=0.0) up to z = -1.70 (y=3.30) -> Landing 1 at North (z = -2.85..-1.65)
    # Flight 2 (2F -> 3F): inner side x = -0.52, z = -1.65 (y=3.30) up to z = +1.65 (y=6.60) -> Landing 2 at South (z = +1.65..+2.85)
    # Flight 3 (3F -> attic): outer side x = +0.52, z = +1.65 (y=6.60) up to z = -1.65 (y=9.70) -> Landing 3 at North (z = -2.85..-1.65)
    landings = [
        (3.30, -2.25, 1.25),  # 2F landing at North end
        (6.60, 2.25, 1.25),   # 3F landing at South end
        (9.70, -2.25, 1.25),  # Top landing at North end
    ]
    for ly, lcz, ld in landings:
        b.box((0.0, ly - 0.06, lcz), (2.16, 0.12, ld), m["steel_grate"])
        # Perimeter beams & outer guardrails around landing
        z_out = lcz + (-ld / 2.0 if lcz < 0 else ld / 2.0)
        add_rail(b, (-1.04, ly, z_out), (1.04, ly, z_out), m["steel"])
        add_rail(b, (1.04, ly, lcz - ld / 2.0), (1.04, ly, lcz + ld / 2.0), m["steel"])
        # House-side landing gap open for doorway, short stub guard on far half
        add_rail(b, (-1.04, ly, z_out), (-1.04, ly, lcz), m["steel"])

    flights = [
        (0.52, 0.00, 1.75, 3.30, -1.65),
        (-0.52, 3.30, -1.65, 6.60, 1.65),
        (0.52, 6.60, 1.65, 9.70, -1.65),
    ]
    for fx, y0, z0, y1, z1 in flights:
        # Twin steel stringer channels flanking flight (1.00 m clear flight width)
        for dx in (-0.48, 0.48):
            b.beam((fx + dx, y0 + 0.08, z0), (fx + dx, y1 + 0.08, z1), 0.06, 0.22, m["steel"])
        # 12 visible steel step treads (>= 0.05 m thick!)
        n_steps = 12
        for s in range(n_steps):
            t = (s + 0.5) / n_steps
            sy = y0 + (y1 - y0) * t
            sz = z0 + (z1 - z0) * t
            b.box((fx, sy, sz), (0.94, 0.05, 0.28), m["steel_grate"])
        # Sloped handrails along both sides of each flight
        add_rail(b, (fx + 0.48, y0, z0), (fx + 0.48, y1, z1), m["steel"])
        add_rail(b, (fx - 0.48, y0, z0), (fx - 0.48, y1, z1), m["steel"])

    # Diagonal structural X-bracing on the outer (+X) open steel frame for authentic Victorian ironwork silhouette
    for y_lo, y_hi in ((0.2, 3.2), (3.4, 6.5), (6.7, 9.6)):
        b.beam((1.02, y_lo, -2.80), (1.02, y_hi, 2.80), 0.05, 0.05, m["rust"])

    notes = (
        "Oxgate Victorian Quarter Kit: Outside 3-Storey Steel Fire Stair (`kit_fire_stair`, 2.20 m "
        "wide projection x 5.80 m long x 10.75 m tall, house-mounting face -X, ONE SEEN PART, NO "
        "COLLIDER — builder adds collider). Painted dark-iron steel frame with 3 open-grate floor "
        "landings (y = 3.30, 6.60, 9.70 m), switchback stair flights with treads, stringers, guardrails, "
        "and diagonal bracing (all members >= 0.04 m)."
    )
    record = oc.export("kit_fire_stair", [b.seen], notes=notes)
    oc.preview("kit_fire_stair", record["size_m"], shots=(("front", 35, 18), ("back", 215, 18)), middle=bl((0.0, 5.2, 0.0)))


if __name__ == "__main__":
    build()
