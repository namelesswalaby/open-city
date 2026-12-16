"""Oxgate Downtown Riverfront (Detail Drawing 1, `tools/plan_oxgate_downtown.py` item 21,
label `river`): Boatyard Store in Converted River Warehouse (`oxgate_boatyard_store`, exact
40.0 x 27.9 m lot).

Same 3-storey steamboat-era stone & weathered-brick river warehouse silhouette (`38.6 x 26.8 m`,
ridge 16.6 m) as `oxgate_river_warehouse`, adapted into a working boat yard's store:
- Wide open ground-floor boat-bay doorway (5.4 x 4.2 m) on +Z with a fiberglass river runabout
  boat sitting on a steel boat trailer parked HALF-IN / HALF-OUT of the open bay!
- Walkable ground-floor marine-supply shop & counter beside the boat bay (open 2.2 x 2.5 m door),
- Long blank painted `sign_panel` fascia band across the front between the 1st and 2nd storeys,
- Stacked upper hoist doors & gable hoist beam preserved from the steamboat era!

Run with:  python3 art/build.py oxgate_boatyard_store
Writes mods/base/models/oxgate_boatyard_store.glb and art/data/oxgate_boatyard_store.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "stone": "#969084",
    "stone_light": "#b8b2a5",
    "brick": "#7e3d32",
    "brick_dark": "#5e2c24",
    "roof": "#3a3e44",
    "timber": "#593e28",
    "timber_dark": "#3f2b1c",
    "iron": "#26292d",
    "glass": "#24323b",
    "concrete": "#928e86",
    "floor": "#827e76",
    "boat_hull": "#f0eee8",
    "boat_stripe": "#224c78",
    "boat_deck": "#c9bca4",
    "trailer": "#343a40",
    "tire": "#1e2022",
    "sign_panel": "#f2ece0",
    "wood_counter": "#7a5838",
}

WX, WZ = 38.6, 26.8
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
T = 0.48
FY = 0.08
GF_H = 4.60
EAVES = 13.00
RISE = 3.60


def build():
    oc.reset()
    shiny = ("glass", "boat_hull", "boat_stripe")
    m = {role: oc.mat(role, c, rough=0.30 if role in shiny else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_boatyard_store")
    b.first = m["brick"]

    # --- 1. Concrete Floor & Walkable Ground-Floor Stone Shell (Open Boat Bay + Open Store Door!) ---
    b.box((0.0, (FY - 0.50) / 2.0, 0.0), (WX, FY + 0.50, WZ), m["concrete"], solid=True)
    b.box((0.0, FY + 0.02, 0.0), (WX - 2 * T, 0.04, WZ - 2 * T), m["floor"])
    # South (+Z) stone front wall: WIDE OPEN BOAT BAY (x = +3.5, 5.6 x 4.2 m), OPEN STORE DOOR (x = -8.5, 2.2 x 2.5 m), display windows!
    s_gaps = [(-14.5, 3.60, 0.85, 3.10), (-8.5, 2.20, FY, FY + 2.50), (-3.5, 3.20, 0.85, 3.10),
              (3.5, 5.60, FY, FY + 4.10), (14.0, 3.40, 0.85, 3.10)]
    b.wall("x", S - T / 2.0, W, E, GF_H, m["stone"], gaps=s_gaps, thick=T, bottom=FY)
    for wx, ww in ((-14.5, 3.60), (-3.5, 3.20), (14.0, 3.40)):
        b.box((wx, 1.975, S - T / 2.0), (ww, 2.25, 0.08), m["glass"])
        b.hit((wx, 1.975, S - T / 2.0), (ww, 2.25, 0.18))
    # Steel lintel beam over wide open boat bay
    b.box((3.5, FY + 4.20, S + 0.06), (6.40, 0.28, 0.34), m["iron"])
    # West, East, North ground walls
    b.box((W + T / 2.0, (FY + GF_H) / 2.0, 0.0), (T, GF_H - FY, WZ - 2 * T), m["stone"], solid=True)
    b.box((E - T / 2.0, (FY + GF_H) / 2.0, 0.0), (T, GF_H - FY, WZ - 2 * T), m["stone"], solid=True)
    b.box((0.0, (FY + GF_H) / 2.0, N + T / 2.0), (WX, GF_H - FY, T), m["stone"], solid=True)
    # Interior marine supply counter & rope/buoy shelving on West half
    b.box((-11.0, FY + 0.52, 2.0), (9.0, 1.04, 0.90), m["wood_counter"], solid=True)
    b.box((-16.0, FY + 1.00, 6.0), (1.10, 2.00, 8.0), m["wood_counter"], solid=True)

    # --- 2. Long Blank Painted `sign_panel` Band Across the Front Between 1F & 2F! ---
    b.box((0.0, 4.95, S + 0.16), (34.0, 1.25, 0.14), m["sign_panel"])

    # --- 3. Upper 2 Storeys (2F-3F, y = 4.60..13.0 m) + Low Gable Roof & Hoist Beam ---
    b.box((0.0, (GF_H + EAVES) / 2.0, 0.0), (WX, EAVES - GF_H, WZ), m["brick"], solid=True)
    b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["brick"], ridge="z", ends=m["brick"], solid=True)
    ov_x, ov_z = 0.55, 0.50
    y_tip = EAVES - RISE * (ov_x / (WX / 2.0))
    for sgn in (-1, 1):
        x_tip = sgn * (WX / 2.0 + ov_x)
        pts = [(0.0, N - ov_z), (x_tip, N - ov_z), (x_tip, S + ov_z), (0.0, S + ov_z)] if sgn == 1 else \
              [(x_tip, N - ov_z), (0.0, N - ov_z), (0.0, S + ov_z), (x_tip, S + ov_z)]
        tops = [EAVES + RISE + 0.24, y_tip + 0.24, y_tip + 0.24, EAVES + RISE + 0.24] if sgn == 1 else \
               [y_tip + 0.24, EAVES + RISE + 0.24, EAVES + RISE + 0.24, y_tip + 0.24]
        b.slab(pts, y_tip, EAVES + RISE + 0.24, m["roof"], solid=True, bottom_y=[t - 0.24 for t in tops], top_y=tops)
    # Stone quoins, upper small windows, upper hoist doors & gable hoist beam
    for sx in (W, E):
        for sz in (N, S):
            for qy in range(1, 13):
                qw = 0.72 if qy % 2 == 0 else 0.48
                b.box((sx + (0.04 if sx > 0 else -0.04), qy, sz + (0.04 if sz > 0 else -0.04)), (qw, 0.48, qw), m["stone_light"])
    for wx in (-15.0, -9.6, -4.4, 4.4, 9.6, 15.0):
        for wy in (7.10, 10.65):
            for sz, out in ((S, 1), (N, -1)):
                b.box((wx, wy, sz + out * 0.06), (1.35, 1.80, 0.12), m["glass"])
                b.box((wx, wy - 0.96, sz + out * 0.12), (1.58, 0.16, 0.22), m["stone_light"])
                b.box((wx, wy + 0.96, sz + out * 0.12), (1.58, 0.20, 0.22), m["stone_light"])
    for ly in (7.10, 10.45):
        b.box((0.0, ly, S + 0.08), (2.40, 2.60, 0.14), m["timber"])
        b.box((0.0, ly - 1.36, S + 0.14), (2.75, 0.18, 0.26), m["stone_light"])
    b.box((0.0, 14.85, S + 1.15), (0.34, 0.36, 2.60), m["timber_dark"])
    b.beam((0.0, 13.30, S + 0.10), (0.0, 14.75, S + 1.90), 0.22, 0.22, m["timber_dark"])
    b.box((0.0, 14.25, S + 2.15), (0.24, 0.65, 0.45), m["iron"])

    # --- 4. Fiberglass Boat on Steel Trailer Parked HALF-IN / HALF-OUT of the Open Boat Bay (x = +3.5, z = +10.2..+17.2)! ---
    BX, BZ = 3.50, 13.80  # bay doorway is at z = S = +13.40 -> stern inside (+10.2..+13.4), bow & trailer tongue outside (+13.4..+18.2)!
    # Steel boat trailer frame, A-frame tongue projecting South (+Z), twin axle wheels & jack wheel
    b.box((BX, 0.48, BZ), (2.10, 0.14, 6.40), m["trailer"], solid=True)
    b.beam((BX - 0.95, 0.48, BZ + 2.80), (BX, 0.48, BZ + 4.80), 0.12, 0.12, m["trailer"])
    b.beam((BX + 0.95, 0.48, BZ + 2.80), (BX, 0.48, BZ + 4.80), 0.12, 0.12, m["trailer"])
    b.box((BX, 0.24, BZ + 4.30), (0.10, 0.48, 0.10), m["trailer"])
    for tx in (BX - 1.18, BX + 1.18):
        for tz in (BZ - 0.65, BZ + 0.45):
            b.seen.disc((tx, -tz, 0.36), 0.36, 0.22, m["tire"], axis="x", sides=10)
    # 6.4 m white fiberglass runabout boat hull with navy blue sheer stripe, pointed bow (+Z), windshield & outboard motor (-Z)!
    hull_pts = [
        (BX - 1.05, BZ - 3.00), (BX + 1.05, BZ - 3.00),
        (BX + 1.15, BZ + 1.00), (BX, BZ + 3.40), (BX - 1.15, BZ + 1.00),
    ]
    b.slab(hull_pts, 0.56, 1.48, m["boat_hull"], solid=True,
           bottom_y=[0.56, 0.56, 0.62, 0.92, 0.62],
           top_y=[1.38, 1.38, 1.46, 1.56, 1.46])
    # Navy blue hull stripe & tan deck + wrap-around tinted windshield
    b.slab(hull_pts, 1.32, 1.50, m["boat_stripe"],
           bottom_y=[1.22, 1.22, 1.30, 1.42, 1.30],
           top_y=[1.38, 1.38, 1.46, 1.56, 1.46])
    b.box((BX, 1.52, BZ - 0.80), (1.80, 0.10, 3.60), m["boat_deck"])
    b.box((BX, 1.88, BZ + 0.65), (1.82, 0.62, 0.12), m["glass"])
    for wx in (BX - 0.88, BX + 0.88):
        b.box((wx, 1.88, BZ + 0.15), (0.10, 0.58, 1.05), m["glass"])
    # Black outboard motor hung on the transom (inside bay at z = BZ - 3.25)
    b.box((BX, 1.38, BZ - 3.25), (0.48, 1.20, 0.56), m["iron"])

    notes = (
        "Oxgate Downtown Riverfront: Boatyard Store (`oxgate_boatyard_store`, fits exact 40.0 x 27.9 m "
        "Water St lot in `tools/plan_oxgate_downtown.py` item 21 label `river`, +Z front). Same 3-storey "
        "stone & brick river warehouse shell as `oxgate_river_warehouse`, adapted with a wide open 5.6 x "
        "4.1 m ground-floor boat bay holding a 6.4 m white-and-navy fiberglass boat on a steel trailer "
        "parked half-in / half-out, walkable marine-supply shop beside it (open 2.2 x 2.5 m door), and "
        "a long blank painted `sign_panel` fascia band across the front. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_boatyard_store", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_boatyard_store", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 7.0, 0.0)))


if __name__ == "__main__":
    build()
