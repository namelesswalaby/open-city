"""Parking Lot Kit: Shopping Cart Corral (`kit_cart_corral`, 2.70 x 5.40 m — one standard parking
bay's size; galvanized tubular steel rails, open +Z entry, overhead blank `sign_panel`, and nested carts).

Run with:  python3 art/build.py kit_cart_corral
Writes mods/base/models/kit_cart_corral.glb and art/data/kit_cart_corral.json.
Zero on ground at corral centre; open end faces +Z. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "steel_galv": "#9ea6ad",
    "steel_dark": "#454c54",
    "bumper_red": "#b5362f",
    "sign_panel": "#ede7da",
    "cart_handle": "#2b5982",
}

WX, WZ = 2.70, 5.40


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.32 if role == "steel_galv" else 0.75) for role, c in COLOURS.items()}
    b = Build("kit_cart_corral")
    b.first = m["steel_galv"]

    # Base steel runner skids along West (-1.30) & East (+1.30) + rear (-2.65)
    for sx in (-1, 1):
        x = sx * (WX / 2.0 - 0.05)
        b.box((x, 0.04, 0.0), (0.10, 0.08, WZ), m["steel_dark"], solid=True)
        # 4 vertical galvanized posts per side
        for pz in (-2.60, -0.90, 0.90, 2.60):
            b.box((x, 0.56, pz), (0.07, 1.12, 0.07), m["steel_galv"], solid=True)
        # Top, middle & red bumper rails along both sides
        b.box((x, 1.08, 0.0), (0.07, 0.07, WZ - 0.10), m["steel_galv"], solid=True)
        b.box((x, 0.58, 0.0), (0.06, 0.06, WZ - 0.10), m["steel_galv"])
        b.box((x, 0.28, 0.0), (0.09, 0.12, WZ - 0.16), m["bumper_red"])
    # Rear stop rail at -Z (-2.60)
    b.box((0.0, 0.58, -2.60), (WX - 0.12, 0.08, 0.08), m["steel_galv"], solid=True)
    b.box((0.0, 1.08, -2.60), (WX - 0.12, 0.08, 0.08), m["steel_galv"], solid=True)

    # Tall rear sign arch (z = -2.60, rising to 2.45 m) + blank `sign_panel`
    for sx in (-1, 1):
        b.box((sx * (WX / 2.0 - 0.05), 1.75, -2.60), (0.07, 1.38, 0.07), m["steel_galv"], solid=True)
    b.box((0.0, 2.38, -2.60), (WX, 0.08, 0.08), m["steel_galv"])
    b.box((0.0, 2.15, -2.56), (1.80, 0.48, 0.06), m["sign_panel"])

    # Nested row of 4 shopping carts parked neatly inside the back half (z = -2.2..-0.4)
    for k in range(4):
        cz = -1.95 + k * 0.42
        # Lower steel tubular chassis & 4 caster wheels
        b.box((0.0, 0.18, cz), (0.56, 0.05, 0.78), m["steel_dark"])
        for wx in (-0.24, 0.24):
            for wz in (-0.30, 0.30):
                b.box((wx, 0.07, cz + wz), (0.05, 0.14, 0.08), m["steel_dark"])
            # Rear angled tubular leg up to handle
            b.beam((wx, 0.18, cz + 0.32), (wx, 0.98, cz + 0.40), 0.04, 0.04, m["steel_galv"])
        # Elevated wire-basket hull (floating cleanly above lower chassis) + upper rim
        b.box((0.0, 0.68, cz - 0.02), (0.60, 0.38, 0.76), m["steel_galv"])
        # Blue ergonomic push handle bar across rear uprights
        b.box((0.0, 0.99, cz + 0.40), (0.64, 0.055, 0.055), m["cart_handle"])
    # Solid collider-only bounding core for the nested cart stack (invisible in render)
    b.hit((0.0, 0.50, -1.32), (0.72, 1.00, 2.20))

    notes = (
        "Parking Lot Kit: Shopping Cart Corral (`kit_cart_corral`, exact 2.70 x 5.40 m = one parking "
        "bay, 2.45 m tall at rear sign arch). Galvanized steel tubular rails with red bumper strips, "
        "open +Z front entry, blank overhead `sign_panel`, and a nested row of 4 shopping carts inside. "
        "Zero on ground at centre. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_cart_corral", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_cart_corral", record["size_m"], shots=(("front", 35, 22), ("back", 215, 22)), middle=bl((0.0, 1.0, 0.0)))


if __name__ == "__main__":
    build()
