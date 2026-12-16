"""Carnival on the Mall's Far Lot (Item 570): Tilting Spinner Ride (~12 m across).

`kit_carnival_spinner`: trailer-mounted travelling carnival spinner ride (~12 m across, +Z to
midway) spinning riders in a ring of 10 open cars on a 12-degree tilting circular platform.
Separate `ring` part pivoted at its middle `(0.0, 2.25, 0.0)` game with `lean=12.0` so the game
rotates `ring` smoothly around its own local up axis. Front arched carnival fascia carries a
prominent blank `sign_panel` framed by warm carnival bulbs.

Collider (`solid-colonly`): trailer, outriggers/blocking, and the 12 m platform skirt.

Run with:  python3 art/build.py kit_carnival_spinner
Writes mods/base/models/kit_carnival_spinner.glb and art/data/kit_carnival_spinner.json.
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
    "trailer_navy": "#263b54",
    "skirt_red": "#be332b",
    "skirt_cream": "#eee6d4",
    "deck_plate": "#646a70",
    "steel_dark": "#2d3237",
    "timber_block": "#6f5236",
    "rubber": "#232527",
    "chrome": "#b2b8bf",
    "car_red": "#c8382e",
    "car_gold": "#e5b63c",
    "car_blue": "#2b7cb3",
    "car_teal": "#2a9688",
    "car_berry": "#9e3866",
    "bulb_warm": "#fff1b8",
    "sign_panel": "#f2eee2",
}

RING_Y = 2.25       # turntable centre pivot height (clears 0.88 m skirt cleanly at 12 deg tilt)
RING_R = 5.30       # 10.6 m spinning ring inside 12.0 m platform skirt
SKIRT_R = 6.00      # 12.0 m across platform skirt
TILT_DEG = 12.0     # tilted toward +Z midway (lean about Blender +X tips -Y front edge down!)


def build():
    oc.reset()
    shiny = ("chrome", "bulb_warm", "car_gold")
    m = {k: oc.mat(k, v, rough=0.32 if k in shiny else 0.86) for k, v in COLOURS.items()}
    b = Build("kit_carnival_spinner")
    b.first = m["trailer_navy"]

    # --- 1. Tandem-Axle Travelling Trailer Chassis Underneath Skirt (x = -5.6..+5.6) ---
    b.box((0.0, 0.72, 0.0), (11.20, 0.30, 2.40), m["trailer_navy"], solid=True)
    # Front fifth-wheel hitch tongue poking out east (+X = +5.6..+6.75)
    b.beam((5.60, 0.70, 0.60), (6.72, 0.56, 0.0), 0.14, 0.14, m["steel_dark"])
    b.beam((5.60, 0.70, -0.60), (6.72, 0.56, 0.0), 0.14, 0.14, m["steel_dark"])
    b.box((6.70, 0.28, 0.0), (0.18, 0.56, 0.18), m["steel_dark"], solid=True)
    # Tandem tyres at west end (x = -4.2, -5.3)
    for ax in (-4.20, -5.30):
        for side in (-1, 1):
            b.seen.disc(bl((ax, 0.44, side * 1.10)), 0.44, 0.32, m["rubber"], axis="y", sides=10)
            b.seen.disc(bl((ax, 0.44, side * 1.12)), 0.20, 0.34, m["chrome"], axis="y", sides=8)
    # Six folding perimeter jack pads on timber cribbing under the 12 m platform rim
    for k in range(6):
        ang = math.radians(30.0 + k * 60.0)
        jx, jz = (SKIRT_R - 0.35) * math.cos(ang), (SKIRT_R - 0.35) * math.sin(ang)
        b.box((jx, 0.12, jz), (0.68, 0.24, 0.68), m["timber_block"], solid=True)
        b.box((jx, 0.52, jz), (0.16, 0.64, 0.16), m["steel_dark"], solid=True)

    # --- 2. Circular 12.0 m Platform Skirt, Boarding Steps & Perimeter Safety Fence ---
    # 16-sided circular scalloped skirt (y = 0.04..0.88 m, R = 6.00 m -> exact 12.0 m diameter)
    b.seen.disc(bl((0.0, 0.46, 0.0)), SKIRT_R, 0.84, m["skirt_red"], axis="z", sides=16)
    b.seen.disc(bl((0.0, 0.86, 0.0)), SKIRT_R + 0.08, 0.08, m["deck_plate"], axis="z", sides=16)
    b.seen.disc(bl((0.0, 0.14, 0.0)), SKIRT_R + 0.04, 0.16, m["trailer_navy"], axis="z", sides=16)
    # Solid collider for the 12 m platform skirt (12-sided cylinder + trailer base)
    b.solid.disc(bl((0.0, 0.46, 0.0)), SKIRT_R, 0.90, b.first, axis="z", sides=12)

    # Alternating cream carnival stripes & bulb trim panels around the skirt edge
    for k in range(16):
        ang = math.radians(k * 22.5)
        px, pz = (SKIRT_R + 0.02) * math.cos(ang), (SKIRT_R + 0.02) * math.sin(ang)
        if k % 2 == 0:
            b.box((px, 0.50, pz), (0.36, 0.56, 0.36), m["skirt_cream"])
        b.box((px * 1.01, 0.82, pz * 1.01), (0.12, 0.10, 0.12), m["bulb_warm"])

    # Perimeter chrome fence around back & sides of platform (open in front z > +4.8 for boarding)
    fence_pts = []
    for k in range(15):
        ang = math.radians(115.0 + k * (310.0 / 14.0))
        fence_pts.append(((SKIRT_R - 0.12) * math.cos(ang), (SKIRT_R - 0.12) * math.sin(ang)))
    for i in range(len(fence_pts)):
        fx, fz = fence_pts[i]
        b.box((fx, 1.38, fz), (0.06, 0.96, 0.06), m["chrome"])
        if i + 1 < len(fence_pts):
            nx, nz = fence_pts[i + 1]
            b.beam((fx, 1.82, fz), (nx, 1.82, nz), 0.05, 0.05, m["chrome"])
            b.beam((fx, 1.38, fz), (nx, 1.38, nz), 0.04, 0.04, m["car_gold"])

    # Front boarding steps (+Z, z = +5.90..+6.80, width 2.60 m, dual chrome handrails)
    for i in range(4):
        sy = 0.88 - (i + 1) * 0.21
        sz = 5.95 + (i + 0.5) * 0.24
        b.box((0.0, sy / 2.0, sz), (2.60, max(0.08, sy), 0.26), m["deck_plate"], solid=True)
    for side in (-1, 1):
        b.beam((side * 1.24, 1.78, 5.90), (side * 1.24, 0.90, 6.92), 0.05, 0.05, m["chrome"])
        b.box((side * 1.24, 1.34, 5.92), (0.06, 0.90, 0.06), m["chrome"])
        b.box((side * 1.24, 0.46, 6.88), (0.06, 0.92, 0.06), m["chrome"])

    # --- 3. Central Hydraulic Tilt Pedestal & Twin Lift Rams ---
    b.seen.disc(bl((0.0, 1.48, 0.0)), 0.78, 1.36, m["steel_dark"], axis="z", sides=10)
    for side in (-1, 1):
        b.beam((side * 0.95, 0.90, -1.35), (side * 0.65, 2.05, -0.35), 0.16, 0.16, m["chrome"])

    # --- 4. Front Carnival Marquee Fascia Arch with Blank `sign_panel` (+Z Midway) ---
    # Two striped steel entrance pylons grounded outside the skirt at z = +5.95, x = +-2.80
    for side in (-1, 1):
        b.box((side * 2.80, 2.25, 5.95), (0.28, 4.50, 0.28), m["skirt_red"], solid=True)
        b.box((side * 2.80, 2.25, 6.10), (0.14, 4.20, 0.04), m["skirt_cream"])
    # Fascia marquee header beam (y = 3.55..4.65 m, clear above riders & tilted ring!)
    b.box((0.0, 4.10, 5.95), (6.20, 1.12, 0.26), m["trailer_navy"], solid=True)
    b.box((0.0, 4.68, 5.95), (6.46, 0.14, 0.34), m["car_gold"])
    b.box((0.0, 3.52, 5.95), (6.46, 0.12, 0.34), m["car_gold"])
    # Blank front ride `sign_panel` (5.20 x 0.84 m facing +Z midway)
    b.box((0.0, 4.10, 6.10), (5.20, 0.84, 0.04), m["sign_panel"])
    for k in range(11):
        bx = -2.80 + k * 0.56
        b.box((bx, 4.66, 6.14), (0.12, 0.12, 0.08), m["bulb_warm"])
        b.box((bx, 3.54, 6.14), (0.12, 0.12, 0.08), m["bulb_warm"])

    # --- 5. Separate Rotating `ring` Part (Pivot at Middle `(0.0, 2.25, 0.0)`, `lean=12.0`) ---
    # Geometry is authored level around (0, RING_Y, 0); `lean=TILT_DEG` tips the front (-Y Blender / +Z game)
    # downward toward the midway so rotating `ring` around its own up axis spins all 10 cars in-plane!
    ring_origin = bl((0.0, RING_Y, 0.0))
    ring = oc.Part("ring", origin=ring_origin, parent=b.seen, lean=TILT_DEG)

    # Central glowing carnival crown dome & turntable hub
    ring.disc(bl((0.0, RING_Y + 0.22, 0.0)), 1.35, 0.50, m["skirt_red"], axis="z", sides=12)
    ring.disc(bl((0.0, RING_Y + 0.62, 0.0)), 0.92, 0.36, m["car_gold"], axis="z", sides=12)
    ring.disc(bl((0.0, RING_Y + 0.92, 0.0)), 0.45, 0.28, m["bulb_warm"], axis="z", sides=8)
    # Circular steel turntable ring rim (R = 5.30 m)
    ring.disc(bl((0.0, RING_Y - 0.06, 0.0)), RING_R, 0.16, m["deck_plate"], axis="z", sides=20)
    ring.disc(bl((0.0, RING_Y - 0.06, 0.0)), RING_R + 0.10, 0.10, m["car_gold"], axis="z", sides=20)

    # 10 radial sweep arms & 10 open colourful carnival spinner cars around the ring
    car_mats = [m["car_red"], m["car_gold"], m["car_blue"], m["car_teal"], m["car_berry"]]
    n_cars = 10
    car_r = 4.15
    for i in range(n_cars):
        ang = i * (math.tau / n_cars)
        ca, sa = math.cos(ang), math.sin(ang)
        cx, cz = car_r * ca, car_r * sa
        # Radial tubular steel sweep arm from hub to car mount
        ring.beam(bl((0.0, RING_Y + 0.08, 0.0)), bl((cx, RING_Y + 0.08, cz)), 0.16, 0.14, m["skirt_cream"])
        # Warm rim light pod outboard of each car
        ring.box(bl((5.28 * ca, RING_Y + 0.10, 5.28 * sa)), (0.16, 0.16, 0.14), m["bulb_warm"])

        # Open carnival spinner car (oriented radially outward with high back shell, bench, chrome lap bar)
        cmat = car_mats[i % len(car_mats)]
        # Build car using oriented beams & radial offset blocks so every car faces tangentially/inward cleanly
        tx, tz = -sa, ca  # tangent vector along ring travel
        # Car floor tub (1.55 m along tangent x 1.05 m radial)
        ring.beam(
            bl((cx - tx * 0.72, RING_Y + 0.22, cz - tz * 0.72)),
            bl((cx + tx * 0.72, RING_Y + 0.22, cz + tz * 0.72)),
            1.02, 0.22, m["steel_dark"],
        )
        # Outer colourful high backrest cowling (rounded carnival shell along outer radius)
        ox, oz = cx + ca * 0.42, cz + sa * 0.42
        ring.beam(
            bl((ox - tx * 0.74, RING_Y + 0.72, oz - tz * 0.74)),
            bl((ox + tx * 0.74, RING_Y + 0.72, oz + tz * 0.74)),
            0.22, 0.86, cmat,
        )
        # Front & rear colourful car side wings
        for side in (-1, 1):
            wx, wz = cx + tx * (side * 0.68), cz + tz * (side * 0.68)
            ring.beam(
                bl((wx - ca * 0.44, RING_Y + 0.52, wz - sa * 0.44)),
                bl((wx + ca * 0.44, RING_Y + 0.52, wz + sa * 0.44)),
                0.14, 0.52, cmat,
            )
        # Cushioned bench seat & chrome safety lap bar across inner entry
        ring.beam(
            bl((cx + ca * 0.14 - tx * 0.58, RING_Y + 0.44, cz + sa * 0.14 - tz * 0.58)),
            bl((cx + ca * 0.14 + tx * 0.58, RING_Y + 0.44, cz + sa * 0.14 + tz * 0.58)),
            0.44, 0.16, m["skirt_cream"],
        )
        ix, iz = cx - ca * 0.22, cz - sa * 0.22
        ring.beam(
            bl((ix - tx * 0.62, RING_Y + 0.74, iz - tz * 0.62)),
            bl((ix + tx * 0.62, RING_Y + 0.74, iz + tz * 0.62)),
            0.055, 0.055, m["chrome"],
        )

    notes = (
        "Travelling carnival spinner ride (`kit_carnival_spinner`, ~12.0 m across, +Z to midway): "
        "tandem-axle trailer with 6 perimeter jacks on timber blocking supporting a circular 12.0 m "
        "scalloped red/cream platform skirt, boarding steps with dual handrails, perimeter chrome fence, "
        "and arched front marquee fascia with blank `sign_panel` and warm bulbs. Separate `ring` part "
        "pivoted at its middle `(0.0, 2.25, 0.0)` game with `lean=12.0` carries 10 radial sweep arms and "
        "10 open colourful spinner cars so the game can spin `ring` cleanly around its tilted axis. "
        "`solid-colonly` covers the trailer, blocking, platform skirt, and marquee pylons."
    )
    record = oc.export("kit_carnival_spinner", [b.seen, b.solid, ring], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_carnival_spinner", record["size_m"])
    return record


if __name__ == "__main__":
    build()
