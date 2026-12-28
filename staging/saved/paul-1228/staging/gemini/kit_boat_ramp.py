"""Oxgate Riverside Park Boat Ramp, Floating Dock & Trailer Lot (`kit_boat_ramp`).

Spec (`staging/gemini/PACK.md`, 17 December night, item 2; `docs/towns/oxgate.md` item 7):
- Footprint **about `40 x 30 m`** (`x = -20.0..+20.0`, `z = -15.0..+15.0`), origin `(0, 0, 0)` on the
  bank ground at the middle, **the water at `-Z`**.
- **Chosen**:
  * Bank ground & 8-rig gravel parking lot sit at `y = 0.00..0.04 m` (`z = -6.00..+14.80 m`, `solid=False`
    so `solid-colonly` contains strictly **the ramp, the dock, the gangway, and the post** as specified).
  * River shoreline is at `z = -6.00 m` (`y = +0.04 m`) and river waterline is at `z = -12.00 m`
    (`y = -0.817 m`), so the **`5.00 m` wide grooved concrete ramp** slopes into `-Z` at exact **`1 in 7`**
    (`8.13 deg`) from the shoreline header (`z = -6.00 m, y = +0.04 m`) through the waterline
    (`z = -12.00 m`) and **runs `3.00 m` under the waterline** (`z = -12.00..-15.00 m`, toe `y = -1.246 m`),
    with **low timber-faced rubbing rails** along both edges of the ramp.
  * Beside the ramp (`x = -10.30`) floats a **`1.80 m` wide floating dock** (`z = -15.00..-10.60 m`,
    deck top `y = -0.36 m` over moulded dark pontoons), hinged to the shoreline bank abutment
    (`z = -6.00 m, y = +0.04 m`) by a short **`4.80 m` (`1 in 12.0`) gangway** (`0.40 m` drop over
    open water, `z = -6.00..-10.80 m`) with `0.92 m` handrails on **both** sides.
  * East & north bank holds a **gravel lot for eight car-and-trailer rigs** (`8` marked `3.20 x 12.00 m`
    bays at `z = -5.60..+6.40 m` with timber shoreline wheel stops and an `8.40 m` `+Z` manoeuvring
    aisle) and a **steel pay post** (with blank `sign_panel` rules board) at the `+Z` lot entry.
- Collider (`solid-colonly`): the ramp (with its edge rubbing rails), the floating dock, the hinged
  gangway (deck & dual handrails), and the steel pay/sign post.
- At most `3,000` triangles; nothing thinner than `3 cm`.

Run with:  python3 art/build.py kit_boat_ramp
Writes mods/base/models/kit_boat_ramp.glb and art/data/kit_boat_ramp.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "lib")
if not os.path.isdir(LIB):
    LIB = os.path.join(os.path.dirname(os.path.dirname(HERE)), "art", "lib")
sys.path.insert(0, LIB)
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "gravel": "#918b7e",
    "gravel_bay": "#b5afa0",
    "bank_stone": "#706b61",
    "concrete": "#aca89e",
    "concrete_wet": "#77766e",
    "groove": "#8a867c",
    "rub_rail": "#5e4630",
    "dock_wood": "#8f6f4c",
    "float_dark": "#262a2e",
    "gangway_alu": "#9aa2a8",
    "timber_stop": "#5a432d",
    "pay_steel": "#353c42",
    "pay_yellow": "#d8a628",
    "sign_panel": "#f2ece0",
}

RX = -15.00        # Ramp centre X (spans -17.50 .. -12.50 => exact 5.00 m wide)
RW = 5.00
Z_TOP = -6.00      # Shoreline bank edge at z = -6.00 m, y = +0.04 m
Z_WL = -12.00      # Waterline at z = -12.00 m => y = +0.04 - 6.00/7 = -0.8171 m
Z_TOE = -15.00     # Submerged toe 3.00 m past waterline => y = -0.8171 - 3.00/7 = -1.2457 m
Y_TOP = 0.04
Y_WL = Y_TOP - (Z_TOP - Z_WL) / 7.0
Y_TOE = Y_WL - (Z_WL - Z_TOE) / 7.0


def ramp_y(z):
    return Y_TOP - (Z_TOP - z) / 7.0


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.42 if role in ("gangway_alu", "pay_steel") else 0.90)
         for role, c in COLOURS.items()}
    b = Build("kit_boat_ramp")
    b.first = m["concrete"]

    # --- 1. Gravel Lot for Eight Car-and-Trailer Rigs (12 m Bays) & Launch Turn-Apron (Visual-Only) ---
    # Main gravel pad on bank (`39.6 x 20.8 m`, x = -19.8..+19.8, z = -6.00..+14.80, y = 0.00..0.040 m)
    b.box((0.0, 0.020, 4.40), (39.60, 0.040, 20.80), m["gravel"])
    # Riprap stone shoreline revetment along z = -7.50..-6.00 from x = -9.20..+19.80
    b.slab([(-9.20, -7.50), (19.80, -7.50), (19.80, -6.00), (-9.20, -6.00)],
           -0.84, 0.038, m["bank_stone"],
           bottom_y=[-0.84, -0.84, -0.42, -0.42],
           top_y=[-0.76, -0.76, 0.038, 0.038])

    # Eight 3.20 x 12.00 m car-and-trailer bays (`x = -6.00..+19.60`, `z = -5.60..+6.40`)
    for i in range(9):
        bx = -6.00 + i * 3.20
        b.box((bx, 0.035, 0.40), (0.12, 0.040, 12.00), m["gravel_bay"])
        if i < 8:
            # Heavy treated-timber wheel-stop sleeper along shoreline end of each 12 m rig bay
            b.box((bx + 1.60, 0.12, -5.45), (2.40, 0.18, 0.22), m["timber_stop"])

    # Concrete ramp top transition header apron (`x = -17.80..-12.20, z = -6.00..-4.20`, top 0.045 m)
    b.box((RX, 0.0225, -5.10), (5.60, 0.045, 1.80), m["concrete"], solid=True)

    # --- 2. Grooved Concrete Boat Ramp (`5.00 m` wide, exact `1 in 7`, running `3.00 m` under waterline) ---
    # Upper dry ramp (`z = -12.00..-6.00`, `y = -0.817..+0.04 m`, solid=True)
    b.slab([(RX - RW / 2.0, Z_WL), (RX + RW / 2.0, Z_WL),
            (RX + RW / 2.0, Z_TOP), (RX - RW / 2.0, Z_TOP)],
           Y_WL - 0.45, Y_TOP, m["concrete"], solid=True,
           bottom_y=[Y_WL - 0.45, Y_WL - 0.45, Y_TOP - 0.45, Y_TOP - 0.45],
           top_y=[Y_WL, Y_WL, Y_TOP, Y_TOP])
    # Submerged 3.00 m wet ramp (`z = -15.00..-12.00`, `y = -1.246..-0.817 m`, solid=True)
    b.slab([(RX - RW / 2.0, Z_TOE), (RX + RW / 2.0, Z_TOE),
            (RX + RW / 2.0, Z_WL), (RX - RW / 2.0, Z_WL)],
           Y_TOE - 0.45, Y_WL, m["concrete_wet"], solid=True,
           bottom_y=[Y_TOE - 0.45, Y_TOE - 0.45, Y_WL - 0.45, Y_WL - 0.45],
           top_y=[Y_TOE, Y_TOE, Y_WL, Y_WL])

    # Transverse 4 cm traction ribs down the full 9.00 m sloped concrete ramp
    for k in range(14):
        gz = Z_TOE + 0.42 + k * 0.64
        gy = ramp_y(gz) + 0.02
        b.box((RX, gy, gz), (RW - 0.36, 0.04, 0.14), m["groove"])

    # Low timber-faced rubbing rails embedded flush along both edges of the concrete ramp (`solid=True`)
    for side in (-1, 1):
        rx0 = RX + side * (RW / 2.0 + 0.14)
        b.slab([(rx0 - 0.14, Z_TOE), (rx0 + 0.14, Z_TOE),
                (rx0 + 0.14, Z_TOP), (rx0 - 0.14, Z_TOP)],
               Y_TOE - 0.10, Y_TOP + 0.22, m["rub_rail"], solid=True,
               bottom_y=[Y_TOE - 0.10, Y_TOE - 0.10, Y_TOP - 0.10, Y_TOP - 0.10],
               top_y=[Y_TOE + 0.22, Y_TOE + 0.22, Y_TOP + 0.22, Y_TOP + 0.22])

    # --- 3. Floating Dock (`1.80 m` wide) & Short Hinged `1 in 12` Gangway Over Open Water ---
    DX, DW = -10.30, 1.80     # x = -11.20 .. -9.40 (clean clearance east of ramp rubbing rail)
    DOCK_Z0, DOCK_Z1 = -15.00, -10.60
    DOCK_TOP = -0.36          # 0.457 m freeboard above y = -0.817 m waterline
    # Moulded dark pontoon float drums beneath floating dock (`y = -0.88..-0.50 m`)
    for fz in (-14.10, -12.80, -11.50):
        b.box((DX, -0.69, fz), (1.64, 0.38, 1.15), m["float_dark"], solid=True)
    # Timber floating dock deck + dark rubber perimeter rub strake + 3 mooring cleats (`solid=True`)
    b.box((DX, DOCK_TOP - 0.07, (DOCK_Z0 + DOCK_Z1) / 2.0), (DW, 0.14, DOCK_Z1 - DOCK_Z0),
          m["dock_wood"], solid=True)
    b.box((DX - DW / 2.0 - 0.03, DOCK_TOP - 0.07, (DOCK_Z0 + DOCK_Z1) / 2.0),
          (0.06, 0.16, DOCK_Z1 - DOCK_Z0), m["float_dark"])
    for cz in (-14.40, -12.80, -11.20):
        b.box((DX - 0.74, DOCK_TOP + 0.05, cz), (0.14, 0.10, 0.32), m["pay_steel"])

    # Concrete shoreline hinge abutment (`z = -6.00..-4.40`, level `1.60 m` landing at `y = +0.045 m`, `solid=True`)
    b.box((DX, -0.18, -5.20), (1.84, 0.45, 1.60), m["concrete"], solid=True)
    # Hinged 1-in-12.0 gangway (`z = -6.00` @ `y = +0.04 m` out over water to `z = -10.80` @ `y = -0.36 m`: 0.40 m over 4.80 m!)
    GZ_LO, GZ_HI = -10.80, -6.00
    GY_LO, GY_HI = DOCK_TOP, 0.04
    b.slab([(DX - 0.78, GZ_LO), (DX + 0.78, GZ_LO),
            (DX + 0.78, GZ_HI), (DX - 0.78, GZ_HI)],
           GY_LO - 0.12, GY_HI, m["gangway_alu"], solid=True,
           bottom_y=[GY_LO - 0.12, GY_LO - 0.12, GY_HI - 0.12, GY_HI - 0.12],
           top_y=[GY_LO, GY_LO, GY_HI, GY_HI])
    # Steel hinge barrels at shoreline pin (`z = -6.00`) and roller transition plate on floating dock (`z = -10.80`)
    for hx in (DX - 0.52, DX + 0.52):
        b.box((hx, GY_HI + 0.035, GZ_HI), (0.16, 0.10, 0.22), m["pay_steel"])
    b.box((DX, DOCK_TOP + 0.02, GZ_LO - 0.18), (1.52, 0.04, 0.38), m["gangway_alu"])
    # Handrails on BOTH sides of the hinged gangway (`0.92 m` high, mid-rail & posts, `solid=True`)
    for side in (-1, 1):
        rx = DX + side * 0.73
        b.beam((rx, GY_LO + 0.92, GZ_LO), (rx, GY_HI + 0.92, GZ_HI), 0.06, 0.06, m["gangway_alu"])
        b.beam((rx, GY_LO + 0.46, GZ_LO), (rx, GY_HI + 0.46, GZ_HI), 0.05, 0.05, m["gangway_alu"])
        b.beam((rx, GY_LO + 0.46, GZ_LO), (rx, GY_HI + 0.46, GZ_HI), 0.06, 0.92, m["gangway_alu"],
               solid=True, seen=False)
        for t in (0.0, 0.25, 0.50, 0.75, 1.0):
            pz = GZ_LO + (GZ_HI - GZ_LO) * t
            py = GY_LO + (GY_HI - GY_LO) * t
            b.box((rx, py + 0.46, pz), (0.07, 0.92, 0.07), m["gangway_alu"])

    # --- 4. Steel Pay Post & Launch Rules Board at the Lot's +Z Entry (`solid=True`) ---
    PX, PZ = -6.40, 13.50
    b.box((PX, 0.0325, PZ), (1.70, 0.065, 0.70), m["concrete"], solid=True)
    # Heavy welded steel pay post kiosk (`x = -6.85`)
    b.box((PX - 0.45, 0.76, PZ), (0.32, 1.46, 0.28), m["pay_steel"], solid=True)
    b.box((PX - 0.45, 1.52, PZ + 0.03), (0.38, 0.08, 0.36), m["pay_steel"])
    b.box((PX - 0.45, 1.06, PZ + 0.15), (0.22, 0.34, 0.04), m["pay_yellow"])
    # Companion steel post with blank `sign_panel` launch-fee & trailer rules board (`x = -5.95`)
    b.box((PX + 0.45, 1.12, PZ), (0.10, 2.18, 0.10), m["pay_steel"], solid=True)
    b.box((PX + 0.45, 1.78, PZ), (1.04, 0.74, 0.07), m["pay_steel"], solid=True)
    b.box((PX + 0.45, 1.78, PZ + 0.05), (0.92, 0.62, 0.04), m["sign_panel"])

    notes = (
        "Oxgate Riverside Park Boat Ramp, Floating Dock & Trailer Lot (`kit_boat_ramp`, 40 x 30 m, "
        "water at -Z). Chosen: bank gravel lot at y = 0.00..0.04 m (z = -6.00..+14.80 m) and river "
        "waterline at z = -12.00 m (y = -0.817 m), giving a 5.00 m wide grooved concrete ramp sloping "
        "into -Z at exact 1 in 7 (z = -6.00..-15.00 m) and running 3.00 m under the waterline, with low "
        "timber-faced rubbing rails along both ramp edges; a 1.80 m wide floating dock on pontoons "
        "beside it (z = -15.00..-10.60 m), hinged to the shoreline bank abutment by a 4.80 m 1-in-12.0 "
        "gangway over open water with handrails on both sides; a gravel lot with eight 3.20 x 12.00 m "
        "car-and-trailer bays and timber wheel stops; and a steel pay post with blank `sign_panel` at "
        "the +Z lot entry. `solid-colonly` covers the ramp, floating dock, gangway, and pay/sign post."
    )
    record = oc.export("kit_boat_ramp", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_boat_ramp", record["size_m"], shots=(("front", 35, 24), ("back", 215, 24)), middle=bl((0.0, 0.4, 0.0)))
    return record


if __name__ == "__main__":
    build()
