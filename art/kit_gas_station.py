"""Midwest Kit: gas station convenience store with tall drive-through fuel canopy and pump islands.

Run with:  python3 art/build.py kit_gas_station
Writes mods/base/models/kit_gas_station.glb and art/data/kit_gas_station.json.

A classic American Midwest town/highway gas station (~18.0 m wide x 17.0 m deep, 5.7 m canopy
height, 100% original off-white, teal and marigold livery — no real fuel brands):
  * Rear convenience store (14.4 x 6.2 m, parapet 4.15 m) with buff brick wainscoting, wide
    storefront glass, open walk-in front doorway (2.0 x 2.25 m), outdoor bagged-ice chest,
    side air/vac kiosk, rooftop HVAC unit, and walkable tiled interior (cashier counter, two
    snack aisles, rear cooler wall).
  * Tall forecourt fuel canopy (14.0 x 6.4 m, 4.60 m clear underside height for trucks) with
    under-canopy soffit light panels (`lamp_canopy`), four steel columns on two raised concrete
    pump islands, four double-sided fuel dispensers, yellow steel crash bollards, and trash/wash
    bins.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (canopy & store front
face +Z). Zero on the ground at grade in the centre of the forecourt.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#9c9a93",
    "concrete_pad": "#7c7b77",
    "brick": "#9d6c4d",
    "wall": "#edeae1",
    "brand_teal": "#1f5966",
    "brand_amber": "#e39a24",
    "roof": "#494d50",
    "glass": "#24343d",
    "frame": "#2b2f33",
    "tile": "#dcd7cb",
    "counter": "#3b4c54",
    "shelf": "#6b655c",
    "goods_a": "#c44536",
    "goods_b": "#d8a02e",
    "goods_c": "#3b7a57",
    "steel": "#879096",
    "bollard": "#e3b622",
    "ice_blue": "#3a78a8",
    "lamp_canopy": "#fff6df",
    "dark": "#1d2022",
}


def build():
    oc.reset()
    shiny = ("glass", "brand_teal", "brand_amber", "steel", "ice_blue", "lamp_canopy")
    m = {role: oc.mat(role, c, rough=0.32 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_gas_station")
    b.first = m["wall"]

    # --- Forecourt concrete pad (-0.45 .. 0.04 m) ---
    # X: -9.0 .. +9.0 (18.0 m), Z: -8.2 .. +8.8 (17.0 m)
    b.box((0.0, -0.205, 0.30), (18.0, 0.49, 17.0), m["concrete_pad"], solid=True)

    # --- Convenience Store (rear: X = -7.2 .. +7.2, Z = -7.6 .. -1.4, H = 4.15 m) ---
    SX0, SX1 = -7.2, 7.2
    SZ0, SZ1 = -7.6, -1.4
    SW, SD = SX1 - SX0, SZ1 - SZ0
    SCZ = (SZ0 + SZ1) / 2
    SH = 4.15
    T = 0.28
    # Slightly raised front concrete store sidewalk apron (z = -1.4 .. +0.2, y = 0.14)
    b.box((0.0, 0.07, -0.60), (SW + 1.2, 0.14, 1.80), m["concrete"], solid=True)
    # Tiled interior floor flush with sidewalk (y = 0.14)
    b.box((0.0, 0.07, SCZ), (SW, 0.14, SD), m["tile"], solid=True)

    # Storefront south wall (+Z = -1.4): open walk-in 2.0 x 2.25 m doorway + two wide storefront glass bays
    front_gaps = [
        (0.0, 2.00, 0.14, 2.40),
        (-3.95, 4.10, 0.85, 2.65),
        (3.95, 4.10, 0.85, 2.65),
    ]
    b.wall("x", SZ1 - T / 2, SX0, SX1, SH, m["wall"], gaps=front_gaps, thick=T, bottom=0.14)
    # Storefront aluminium glazing mullions & solid glass panes
    for wx in (-3.95, 3.95):
        b.box((wx, 1.75, SZ1 - T / 2), (4.10, 1.80, 0.05), m["glass"])
        b.hit((wx, 1.75, SZ1 - T / 2), (4.10, 1.80, 0.12))
        for mx in (wx - 2.05, wx - 0.68, wx + 0.68, wx + 2.05):
            b.box((mx, 1.75, SZ1 - 0.04), (0.07, 1.84, 0.10), m["frame"])
        for my in (0.86, 2.64):
            b.box((wx, my, SZ1 - 0.04), (4.16, 0.08, 0.10), m["frame"])
    # Open doorway aluminium frame + transom
    for dx in (-1.04, 1.04):
        b.box((dx, 1.32, SZ1 - 0.04), (0.09, 2.36, 0.12), m["frame"])
    b.box((0.0, 2.52, SZ1 - 0.04), (2.16, 0.24, 0.12), m["frame"])

    # Back wall (-Z = -7.6) with rear service door + east/west solid walls
    b.wall("x", SZ0 + T / 2, SX0, SX1, SH, m["wall"], gaps=[(4.5, 1.10, 0.14, 2.25)], thick=T, bottom=0.14)
    b.box((4.5, 1.20, SZ0 + T / 2), (1.10, 2.12, 0.10), m["frame"], solid=True)
    b.wall("z", SX0 + T / 2, SZ0 + T, SZ1 - T, SH, m["wall"], thick=T, bottom=0.14)
    b.wall("z", SX1 - T / 2, SZ0 + T, SZ1 - T, SH, m["wall"], gaps=[(SCZ, 2.40, 1.15, 2.55)], thick=T, bottom=0.14)
    b.box((SX1 - T / 2, 1.85, SCZ), (0.05, 1.40, 2.40), m["glass"])
    b.hit((SX1 - T / 2, 1.85, SCZ), (0.12, 1.40, 2.40))

    # Buff brick wainscoting around store perimeter (broken cleanly across front & rear doorways)
    for x0, x1 in ((SX0, -1.10), (1.10, SX1)):
        b.box(((x0 + x1) / 2, 0.50, SZ1 + 0.02), (x1 - x0, 0.72, 0.06), m["brick"])
    for x0, x1 in ((SX0, 3.88), (5.12, SX1)):
        b.box(((x0 + x1) / 2, 0.62, SZ0 - 0.02), (x1 - x0, 0.96, 0.06), m["brick"])
    for sx in (SX0 - 0.02, SX1 + 0.02):
        b.box((sx, 0.62, SCZ), (0.06, 0.96, SD + 0.06), m["brick"])

    # Flat store roof + teal & marigold parapet fascia band + rooftop HVAC unit
    b.box((0.0, SH - 0.35, SCZ), (SW - 0.2, 0.24, SD - 0.2), m["roof"], solid=True)
    # Continuous teal + amber fascia wrap along all 4 upper parapet faces
    b.box((0.0, SH - 0.32, SZ1 + 0.05), (SW + 0.20, 0.72, 0.10), m["brand_teal"])
    b.box((0.0, SH - 0.58, SZ1 + 0.08), (SW + 0.22, 0.16, 0.06), m["brand_amber"])
    b.box((0.0, SH - 0.32, SZ0 - 0.05), (SW + 0.20, 0.72, 0.10), m["brand_teal"])
    for sx in (SX0 - 0.05, SX1 + 0.05):
        b.box((sx, SH - 0.32, SCZ), (0.10, 0.72, SD + 0.20), m["brand_teal"])
        b.box((sx + (0.03 if sx > 0 else -0.03), SH - 0.58, SCZ), (0.06, 0.16, SD + 0.22), m["brand_amber"])
    # Overhanging store entrance awning strip above the front glass
    b.box((0.0, 2.86, SZ1 + 0.42), (SW + 0.10, 0.16, 0.85), m["brand_teal"], solid=True)
    # Rooftop HVAC condenser box
    b.box((-3.8, SH + 0.32, SCZ - 0.6), (1.8, 0.95, 1.4), m["steel"], solid=True)
    b.box((-3.8, SH + 0.82, SCZ - 0.6), (1.2, 0.08, 1.0), m["dark"])

    # --- Walkable store interior: cashier counter, two snack gondolas, rear cooler wall ---
    # Cashier counter on west-front corner (clear of front doorway!)
    b.box((-4.6, 0.64, -3.2), (3.0, 1.00, 0.75), m["counter"], solid=True)
    b.box((-4.6, 1.17, -3.2), (3.1, 0.06, 0.82), m["wall"])
    # Two snack shelving gondolas in east-central floor
    for gx in (1.2, 4.1):
        b.box((gx, 0.96, -4.4), (0.82, 1.64, 3.2), m["shelf"], solid=True)
        for k, col in enumerate(("goods_a", "goods_b", "goods_c")):
            b.box((gx, 0.55 + k * 0.45, -4.4), (0.88, 0.26, 2.9), m[col])
    # Rear cold-drink glass cooler bank along back wall (-Z)
    b.box((-1.0, 1.24, SZ0 + 0.58), (8.4, 2.20, 0.68), m["frame"], solid=True)
    for k in range(6):
        b.box((-4.5 + k * 1.4, 1.32, SZ0 + 0.93), (1.16, 1.65, 0.04), m["glass"])

    # --- Outdoor store props: bagged-ICE merchandiser chest & east air/vac kiosk ---
    b.box((-2.25, 0.92, SZ1 + 0.46), (1.65, 1.56, 0.80), m["wall"], solid=True)
    b.box((-2.25, 1.38, SZ1 + 0.88), (1.45, 0.38, 0.04), m["ice_blue"])
    b.box((-2.25, 0.72, SZ1 + 0.88), (1.42, 0.78, 0.04), m["steel"])
    # Air/Vac kiosk standing on concrete curb east of store
    b.box((SX1 + 0.65, 0.75, -2.5), (0.62, 1.50, 0.52), m["brand_teal"], solid=True)
    b.box((SX1 + 0.65, 1.22, -2.23), (0.44, 0.36, 0.04), m["brand_amber"])

    # --- Tall drive-through forecourt fuel canopy (14.0 x 6.4 m, clear underside 4.60 m) ---
    CAN_W, CAN_D = 14.0, 6.4
    CAN_Z = 4.90                   # canopy centre Z (z = 1.70 .. 8.10)
    CAN_BOT = 4.60                 # 4.60 m clearance for semis and box trucks
    CAN_TOP = 5.65
    # Main canopy box with recessed white soffit and wrap-around teal/amber fascia stripes
    b.box((0.0, (CAN_BOT + CAN_TOP) / 2, CAN_Z), (CAN_W, CAN_TOP - CAN_BOT, CAN_D), m["wall"], solid=True)
    # Continuous brand teal upper band & marigold amber lower band around all 4 canopy edges
    for zf in (CAN_Z + CAN_D / 2 + 0.03, CAN_Z - CAN_D / 2 - 0.03):
        b.box((0.0, CAN_TOP - 0.24, zf), (CAN_W + 0.10, 0.42, 0.06), m["brand_teal"])
        b.box((0.0, CAN_BOT + 0.22, zf), (CAN_W + 0.10, 0.18, 0.06), m["brand_amber"])
    for xf in (-CAN_W / 2 - 0.03, CAN_W / 2 + 0.03):
        b.box((xf, CAN_TOP - 0.24, CAN_Z), (0.06, 0.42, CAN_D + 0.10), m["brand_teal"])
        b.box((xf, CAN_BOT + 0.22, CAN_Z), (0.06, 0.18, CAN_D + 0.10), m["brand_amber"])
    # Six glowing under-canopy LED soffit panels
    for lx in (-4.4, 0.0, 4.4):
        for lz in (CAN_Z - 1.55, CAN_Z + 1.55):
            b.box((lx, CAN_BOT - 0.02, lz), (1.35, 0.05, 0.65), m["lamp_canopy"])

    # --- Two raised concrete pump islands (at x = -3.6 and x = +3.6, running along Z) ---
    # Cars drive cleanly along Z (or X!) past both islands: wide 5.2 m central lane between them!
    for ix in (-3.6, 3.6):
        # Concrete pump island curb (1.4 m wide x 5.8 m long x 0.18 m high)
        b.box((ix, 0.09, CAN_Z), (1.40, 0.18, 5.80), m["concrete"], solid=True)
        # Two white-cladded steel canopy columns per island (at z = CAN_Z - 1.70 and CAN_Z + 1.70)
        for cz in (CAN_Z - 1.70, CAN_Z + 1.70):
            b.box((ix, (0.18 + CAN_BOT) / 2, cz), (0.42, CAN_BOT - 0.18, 0.42), m["wall"], solid=True)
            b.box((ix, 0.56, cz), (0.48, 0.76, 0.48), m["brand_teal"])
        # Two double-sided fuel pumps per island (at z = CAN_Z - 0.72 and CAN_Z + 0.72)
        for pz in (CAN_Z - 0.72, CAN_Z + 0.72):
            # Pump base cabinet + upper dispenser head + side stanchions
            b.box((ix, 0.68, pz), (0.62, 1.00, 0.92), m["wall"], solid=True)
            b.box((ix, 1.62, pz), (0.64, 0.72, 0.96), m["brand_teal"], solid=True)
            b.box((ix, 2.02, pz), (0.66, 0.12, 0.98), m["brand_amber"])
            # Display screens & grade buttons on both drive faces (+X and -X)
            for sgn in (-1, 1):
                b.box((ix + sgn * 0.33, 1.62, pz), (0.04, 0.46, 0.66), m["dark"])
                b.box((ix + sgn * 0.33, 1.24, pz), (0.04, 0.18, 0.58), m["steel"])
            # Rubber hoses looping down the ends of each dispenser
            for hz in (-0.49, 0.49):
                b.box((ix, 1.15, pz + hz), (0.10, 0.85, 0.06), m["dark"])
        # Yellow steel protective crash bollards and clear-spaced trash/wash bins at island tips
        for sgn in (-1, 1):
            bz = CAN_Z + sgn * 2.68
            for bx in (-0.42, 0.42):
                b.box((ix + bx, 0.66, bz), (0.14, 0.96, 0.14), m["bollard"], solid=True)
            b.box((ix, 0.58, CAN_Z + sgn * 2.26), (0.42, 0.80, 0.42), m["frame"], solid=True)

    notes = (
        "Midwest kit gas station (~18.0 x 17.0 m forecourt, 5.65 m canopy): rear convenience store "
        "(14.4 x 6.2 m, buff brick wainscoting, wide storefront glass, walk-in 2.0 x 2.25 m doorway, "
        "tiled interior with counter, snack aisles and rear coolers, outdoor ice chest and air/vac) "
        "plus a tall 14.0 x 6.4 m drive-through fuel canopy (4.60 m clear height, `lamp_canopy` "
        "soffit lights, four columns on two pump islands, four fuel dispensers and yellow bollards). "
        "Original off-white/teal/amber livery. Front faces +Z; zero on ground at forecourt centre. "
        "Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_gas_station", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_gas_station", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0, 2.5, 0.6)))


if __name__ == "__main__":
    build()
