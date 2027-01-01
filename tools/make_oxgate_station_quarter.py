"""The station quarter, Oxgate. Run tools/make_region.py first, then this maker.
The downtown drawing gives Depot Street its end and the three buildings their plots.
The hotel faces north, the newspaper faces Cherry Street. A service lane off Mill
serves the parking behind the hotel and beside the press. All distances are metres.
"""
import importlib.util
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plan_oxgate_downtown as D  # noqa: E402

# The same square writer and checks as the freight row, with a private table.
spec = importlib.util.spec_from_file_location("station_hand", HERE / "make_oxgate_cereal.py")
W = importlib.util.module_from_spec(spec)
spec.loader.exec_module(W)
M = W.M
BREAK = W.BREAK
if BREAK in ("post", "lane", "lamps", "walk"):
    W.BREAK = "own"  # A made fault must never write a scene.
W.MODEL.update({
    "hotel": ("oxgate_hotel", 35.05, 15, None, 20, 5),
    "paper": ("oxgate_newspaper", 14.86, 37.3, None, 18.2, 4),
    "station": ("oxgate_union_station", 29.8, 20, None, 42.5, 6),
})
W.DOOR_X["paper"] = (-11, None)

class LitBuildings:
    """As at the stadium, only buildings have windows. Racks still go through dress()."""
    def __getattr__(self, name):
        return getattr(painter, name)

    def buildings(self, text):
        return [b for b in painter.buildings(text) if b[1] != "kit_bike_rack_painted"]


painter = W.oxgate_painted
W.oxgate_painted = LitBuildings()

DEPOT = dict(name="depot_street", kind="main_street", lanes=2, rank=1, speed=11,
             run=[[-7450, 7650], [-7330, 7650]])
# The train shed straddles a square edge, outside the reach of a single building pad.
# The faces fall away beyond the platform and the canopy, clear of the carriageway.
BASE = dict(name="oxgate_station_ground", kind="works", face=4, ways=["mill_street", "depot_street"],
            levels=[dict(how="set", y=30.1, line=[[-7427, 7593], [-7328, 7593],
                                                   [-7328, 7647], [-7427, 7647]])])

BUILDINGS = [
    ("UnionStation", "station", -7378, 7619.5, "s", "The ticket clerk and the porters keep the waiting hall open"),
    ("GrandStationHotel", "hotel", -7404, 7700, "n", "Travellers upstairs, the night clerk at the desk and a porter on the front step"),
    ("Newspaper", "paper", -7419, 7800, "s", "The press crew runs the night edition behind the public counter"),
]
A, C, L = M.ASPHALT, W.CONCRETE, M.WALK
PAINT = [
    ("StationWalk", -7439, 7639, -7330, 7643, L),
    ("StationCourt", -7439, 7628, -7426, 7639, C),
    ("EastCourt", -7330, 7628, -7316, 7639, C),
    ("PlatformGravel", -7437, 7587, -7319, 7594, W.GRAVEL),
    ("EastGarden", -7316, 7618, -7261, 7623, W.GRAVEL),
    ("EastFoot", -7316, 7635, -7261, 7639, L),
    ("Forecourt", -7405, 7636, -7350, 7639, C),
    ("WestBaggage", -7426, 7628, -7420, 7639, C),
    ("EastBaggage", -7336, 7628, -7330, 7639, C),
    ("PlatformApron", -7421, 7594, -7335, 7599.5, C),
    ("WestPath", -7426, 7594, -7421, 7628, L),
    ("EastPath", -7335, 7594, -7330, 7628, L),
    ("HotelWalk", -7439, 7657, -7330, 7661, L),
    ("HotelGarden", -7326, 7661, -7261, 7667, W.GRAVEL),
    ("SixthWalk", -7274, 7667, -7261, 7739, C),
    ("HotelEast", -7337, 7727, -7274, 7737, L),
    ("HotelTerrace", -7426, 7661, -7382, 7685, C),
    ("HotelDoor", -7408, 7661, -7400, 7685, L),
    ("HotelWalkEast", -7383, 7661, -7379, 7685, L),
    ("HotelSide", -7383, 7685, -7379, 7719, L),
    ("HotelBack", -7425, 7715, -7383, 7719, C),
    ("HotelLot", -7378, 7670, -7329, 7738, A),
    ("HotelEdge", -7378, 7661, -7337, 7670, C),
    ("HotelFoot", -7379, 7715, -7376, 7724, L),
    ("HotelParkingWalk", -7376, 7722, -7365, 7725, L),
    ("MillEntry", -7443, 7727, -7378, 7737, A),
    ("YardTurn", -7376, 7737, -7366, 7745, A),
    ("PressLane", -7376, 7738, -7366, 7828, A),
    ("PressYard", -7428, 7745, -7376, 7761, A),
    ("PressApron", -7439, 7761, -7428, 7766, C),
    ("NorthRoller", -7422, 7761, -7416, 7763, C),
    ("MillRoller", -7443, 7772, -7437, 7780, C),
    ("PressLot", -7397, 7761, -7376, 7828, A),
    ("PressWalk", -7399, 7761, -7397, 7839, L),
    ("CherryWalk", -7439, 7839, -7358, 7843, L),
    ("NewsTerrace", -7439, 7837, -7399, 7839, C),
    ("NewsStep", -7433, 7837, -7427, 7839, C),
    ("NewsFront", -7399, 7828, -7360, 7839, C),
    ("ServicePath", -7439, 7716, -7425, 7719, L),
]
# The bays are paint, with one stripe every 2.7 m. Keep the two aisles open.
CARS = []
BAYS = {}
for name, x, z, facing in [
        ("HotelNorth", -7364.8, 7673, "n"), ("HotelSouth", -7364.8, 7718, "s"),
        ("HotelEastNorth", -7334.8, 7673, "n"), ("HotelEastSouth", -7334.8, 7718, "s"),
        ("PressNorth", -7386, 7770, "n"), ("PressSouth", -7386, 7818, "s")]:
    BAYS[name] = x, z
    PAINT.extend([(name, x - 4.05, z - 2.7, x + 4.05, z + 2.7, M.LINE),
                  (name + "Edge", x - 4.05, z - 2.7, x + 4.05, z - 2.58, M.LINE)])
    for offset in (-2.7, 0, 2.7):
        CARS.append(("sedan", round(x + offset, 2), z, facing, (len(CARS) * 5 + 1) % 6))
TREES = [
    (-7432, 7575, 10), (-7416, 7582, 8), (-7389, 7570, 11), (-7370, 7583, 7),
    (-7346, 7572, 9), (-7330, 7585, 8), (-7321, 7610, 7), (-7320, 7632, 8),
    (-7433, 7691, 7), (-7431, 7704, 8), (-7375, 7665, 6), (-7342, 7665, 6),
    (-7325, 7681, 8), (-7328, 7701, 9), (-7347, 7742, 6),
    (-7310, 7574, 10), (-7293, 7584, 8), (-7259, 7570, 9), (-7265, 7592, 8),
    (-7302, 7608, 9), (-7294, 7613, 10), (-7265, 7629, 7),
    (-7284, 7685, 8), (-7283, 7699, 9), (-7319, 7710, 7), (-7290, 7720, 8),
    (-7358, 7776, 7), (-7357, 7795, 7), (-7357, 7810, 6), (-7356, 7835, 5),
]
LAMPS = [(-7427, 7637), (-7329, 7637), (-7425, 7596), (-7331, 7596),
         (-7438, 7570), (-7438, 7618), (-7438, 7679), (-7442.6, 7712),
         (-7442.6, 7789), (-7442.6, 7829), (-7423, 7664), (-7384, 7664),
         (-7331, 7662), (-7282, 7662), (-7257.4, 7679), (-7257.4, 7722),
         (-7375, 7705), (-7340, 7696), (-7339, 7724), (-7325, 7734),
         (-7426, 7742), (-7392, 7742), (-7362, 7771), (-7362, 7819), (-7394, 7835)]
PROPS = [("kit_bike_rack", -7424, 7623, "e"), ("kit_bike_rack", -7392, 7666, "n"),
         ("kit_bike_rack", -7394, 7833, "s")]
DRIVES = [[(-7443, 7732), (-7371, 7732)], [(-7371, 7732), (-7371, 7823)],
          [(-7371, 7753), (-7422, 7753)], [(-7371, 7710), (-7371, 7680)]]
P = dict(title="The station quarter, Oxgate", key="station", cols=(-74, -73), rows=(76, 77, 78),
         at=[(-74, 76), (-73, 76), (-74, 77), (-73, 77), (-74, 78)],
         ground=M.GRASS, streets=[], walks={}, lots=(D, ("hotel", "paper", "station")),
         buildings=BUILDINGS, paint=PAINT, props=PROPS, cars=CARS, lamps=LAMPS, trees=TREES,
         brush=[(-7310, 7595, -7293, 7600, 4), (-7282, 7624, -7271, 7631, 3),
                (-7315, 7690, -7304, 7696, 3), (-7293, 7704, -7281, 7710, 3),
                (-7421, 7577, -7409, 7584, 3), (-7379, 7576, -7374, 7583, 2)],
         drives=DRIVES, foot={
             (-74, 76): [(-25, 41), (49, 41)], (-73, 76): [(-49, 41), (-31, 41)],
             (-74, 77): [(-39, -41), (49, -41)], (-73, 77): [(-49, -41), (-34, -41)],
             (-74, 78): [(-39, 41), (42, 41)]})
W.PIECES, W.BUILT, W.ON, W.FAULT_IN = {14: P}, (14,), [14], 14
W.ROUTES = {}
SQUARES = W.squares()
cells = W.cells

PEOPLE = {
    "Depot north walk": [(-7425, 7641), (-7334, 7641)],
    "Depot south walk": [(-7436, 7659), (-7335, 7659)],
    "Grand Station Hotel": [(-7404, 7659), (-7404, 7690)],
    "Newspaper counter": [(-7430, 7841), (-7430, 7834)],
    "Cherry Street": [(-7438, 7841), (-7360, 7841)],
    "Mill Street to the press": [(-7441, 7663), (-7441, 7838)],
    "Hotel parking to the lobby": [(-7365, 7724), (-7378, 7724), (-7381, 7717),
                                   (-7381, 7663), (-7404, 7663), (-7404, 7690)],
    "Press parking to the counter": [(-7389, 7830), (-7398, 7830), (-7398, 7841),
                                     (-7430, 7841), (-7430, 7834)],
    "West baggage door": [(-7424, 7641), (-7424, 7631), (-7421, 7631)],
    "East baggage door": [(-7332, 7641), (-7332, 7631), (-7335, 7631)],
    "Mill roller door": [(-7441, 7776), (-7438, 7776)],
    "Yard roller door": [(-7419, 7753), (-7419, 7762)],
}
for offset in (-6, 0, 6):
    x = -7378 + offset
    PEOPLE["Station entrance %+d" % offset] = [(x, 7641), (x, 7634)]
for offset in (-12, 12):
    x = -7378 + offset
    PEOPLE["Platform arch %+d" % offset] = [(x, 7596), (x, 7625)]
# The middle arch lines up with both roof posts. Walk down the gap between
# the posts and the first bench, then turn into the hall.
PEOPLE["Platform arch +0"] = [(-7375, 7596), (-7375, 7617), (-7378, 7619), (-7378, 7625)]

# Start west of Mill, finish inside the last four metres of Depot.
DRIVE = [[-7475, 7651.75], [-7332, 7651.75]]
PAVING = [[-7479, 7643, -7330, 7657]]


def street_settings(at):
    # The station spans the seam at the east end, where only the Depot
    # way runs. Its own kerbs supply the pavement there.
    if at == (-73, 76):
        return {"pavement_ring": False, "paint_reach": 50}
    return {"street_mix": False, "lamps_out": ["n", "ne", "e", "se", "s", "sw", "w", "nw"]}


def check():
    region = json.loads((HERE.parent / "mods/base/maps/region.json").read_text())
    errors = []

    def require(test, name):
        print("  %s %s" % ("pass" if test else "FAIL", name))
        if not test:
            errors.append(name)

    street = next(s["line"] for s in D.street_list() if s["name"] == "Depot Street")
    mill = next(s["line"][0][0] for s in D.street_list() if s["name"] == "Mill Street")
    require(DEPOT in region["ways"] and DEPOT["run"] == [[mill, street[0][1]], street[-1]]
            and any(w["name"] == "mill_street" and w["run"][-1] == DEPOT["run"][0] for w in region["ways"]),
            "Depot joins Mill and ends at the forecourt")
    require(BASE in region["earthworks"], "the station has one level across the seam")
    # A pole at the back of the pavement has to clear both the way and
    # the street furniture keep-out. The game check counts its live light.
    posts = [] if BREAK == "lamps" else LAMPS
    for name, axis, edge, lo, hi in [
            ("Mill north", 0, -7450, 7550, 7650), ("Mill hotel", 0, -7450, 7650, 7750),
            ("Mill press", 0, -7450, 7750, 7850), ("Sixth", 0, -7250, 7650, 7750),
            ("Depot north west", 1, 7650, -7450, -7350), ("Depot north east", 1, 7650, -7350, -7328),
            ("Depot south west", 1, 7650, -7450, -7350), ("Depot south east", 1, 7650, -7350, -7330)]:
        sign = -1 if name.startswith("Depot north") or name == "Sixth" else 1
        require(any(lo < p[1 - axis] < hi and 7 <= sign * (p[axis] - edge) <= 15 for p in posts),
                name + " has a frontage lamp")
    sites = {at for at, _ in SQUARES.values()}

    for at in sorted(sites - {(-73, 76)}):
        settings = street_settings(at)
        if BREAK == "walk" and at == (-74, 78):
            settings["paint_reach"] = 50
        require(settings.get("pavement_ring", True) and settings.get("paint_reach", 39) <= 39,
                "%s has its grid sidewalk" % (at,))

    def site(x, z):
        return math.floor((x + 50) / 100), math.floor((z + 50) / 100)

    require(all(site(x, z) in sites for x, z in LAMPS + [t[:2] for t in TREES]),
            "every lamp and tree belongs to a new square")
    require(all(site(x, z) in sites for _, x, z, *_ in CARS + PROPS),
            "every car and rack belongs to a new square")
    require(all(site(x, z) in sites for _, a, b, c, d, _ in PAINT
                for x in (a, c - .01) for z in (b, d - .01)), "every paint rectangle fits the new squares")
    models = [W.MODEL[b[1]][0] for b in BUILDINGS] + [q[0] for q in PROPS]
    for g in set(models):
        require(W.oxgate_painted.fits(g, g + "_painted")[0], "finished painting fits " + g)
    houses = [W.box(W.MODEL[k][0] + "_painted", x, z, f) for _, k, x, z, f, _ in BUILDINGS]
    boxes = [W.box(g + "_painted", x, z, f) for g, x, z, f in PROPS]
    boxes += [(x - 1.1, z - 2.6, x + 1.1, z + 2.6) for _, x, z, _, _ in CARS]
    boxes += [(x - .4, z - .4, x + .4, z + .4) for x, z in LAMPS + [t[:2] for t in TREES]]
    if BREAK == "post":
        boxes.append((-7405, 7670, -7403, 7672))
    if BREAK == "lane":
        boxes.append((-7401, 7650, -7399, 7653))
    for name, line in PEOPLE.items():
        require(all(W.from_line(b, line) >= .5 for b in boxes), name)
    require(all(W.from_line(b, DRIVE) >= 1.6 for b in boxes + houses), "Depot is clear for a car")
    require(all(W.from_line(b, DEPOT["run"]) >= 7 for b in boxes + houses), "clear of the carriageway")
    require(all(W.from_line(b, line) >= (20 if b in houses else 8)
                for b in houses + boxes for line in (D.RAIL1, D.RAIL2)), "clear of the future railway")
    require(all(a <= x <= c and b <= z <= d for x, z in DRIVE for a, b, c, d in PAVING),
            "Depot is paved throughout")
    if errors or not W.check() or BREAK:
        return False
    for nm in SQUARES:
        path = Path(W.OUT) / (nm + ".tscn")
        scene = path.read_text().replace("A square of Oxgate's works (docs/towns/oxgate.md). Written by tools/make_oxgate_cereal.py",
                                        "Oxgate's station quarter (tools/plan_oxgate_downtown.py). Written by tools/make_oxgate_station_quarter.py")
        settings = street_settings(SQUARES[nm][0])
        scene = scene.replace('"pavement_ring": false, "paint_reach": 50, ', json.dumps(settings)[1:-1] + ", ")
        for name in BAYS:
            marker = '[node name="%s" type="Node3D" parent="Paint"]' % name
            scene = scene.replace(marker, marker + "\nstripes = 2.7")
        if any(g + ".glb" in scene for g in models):
            return False
        path.write_text(scene)
    routes = dict(squares={n: list(k) for n, (k, _) in SQUARES.items()}, people=PEOPLE,
                  trucks={"Depot Street from west of Mill": DRIVE}, drives=[[DRIVE[0], DRIVE[-1]]], paving=PAVING)
    (HERE / "oxgate_station_quarter_routes.json").write_text(json.dumps(routes, indent=2) + "\n")
    return True


if __name__ == "__main__":
    passed = check()
    print("OXGATE_STATION_QUARTER: " + ("PASS" if passed else "FAIL"))
    raise SystemExit(0 if passed else 1)
