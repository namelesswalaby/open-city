"""Oxgate's arena and the old coke works, west of Sixth Street.

The arena and parking follow plan_oxgate_quarter.py. The plaza is on
Main's occupied row, so only the entrance apron is built. The fenced site
occupies the middle of the lot in plan_oxgate_town.py. The gate faces the
survey crew's gravel approach from Sixth. No street cuts through the site.

Run tools/make_region.py first, then this maker. --break=cell, street, lot,
overlap or route must fail without writing scenes or routes.
"""
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plan_oxgate_quarter as quarter  # noqa: E402
import plan_oxgate_town as town  # noqa: E402

# Keep the cereal maker's scene writer and checks private to these two sites.
spec = importlib.util.spec_from_file_location("sixth_hand", HERE / "make_oxgate_cereal.py")
W = importlib.util.module_from_spec(spec)
spec.loader.exec_module(W)
M, BREAK = W.M, W.BREAK
if BREAK in ("lot", "route"):
    W.BREAK = "sixth"
W.MODEL.update({
    "arena": ("oxgate_arena_painted", 26.8, 36.2, None, 44, 16),
    "site": ("oxgate_coke_site_painted", 9, None, None, 77.1, 0),
})
W.BAYS = "kit_bay_row_single_12_painted"
RACK = "kit_bike_rack_painted"
W.RAIL = [quarter.F.RAIL]
W.ROUTES = {}


class Windows:
    """The cleared ground, bicycle racks and bay markings have no windows."""
    def __init__(self, painter):
        self.painter = painter

    def __getattr__(self, name):
        return getattr(self.painter, name)

    def buildings(self, text):
        return [b for b in self.painter.buildings(text)
                if b[1] not in (W.MODEL["site"][0], RACK, W.BAYS)]


W.oxgate_painted = Windows(W.oxgate_painted)
COURT = [[-73, 81], [-72, 81]]
WALNUT = [[-73, 82], [-72, 82]]
PARKING = (-7385, 8161, -7261, 8239)
ARENA = {
    "title": "Beepis Arena, Oxgate", "key": "sixth", "cols": (-74, -73), "rows": (81, 82),
    "ground": M.GRASS, "streets": [COURT, WALNUT], "walks": {"e": -7250},
    "lots": (quarter, ("arena",)),
    "buildings": [("Arena", "arena", -7306, 8100, "n",
                   "The city rents the floor for games and dances. Beepis pays for the name over the doors.")],
    "paint": [
        ("Entry", -7330, 8057, -7282, 8064, W.CONCRETE),
        ("WestDoor", -7358, 8071, -7350, 8077, M.WALK),
        ("EastDoor", -7263, 8071, -7261, 8077, M.WALK),
        ("WestWalk", -7362, 8057, -7358, 8143, M.WALK),
        ("CyclePad", -7358, 8080, -7353, 8098, W.CONCRETE),
        ("Loading", -7332, 8138, -7280, 8143, W.CONCRETE),
        ("WalnutWalk", -7343, 8157, -7261, 8161, M.WALK),
        ("Parking", *PARKING, M.ASPHALT),
        ("WestMouth", -7341, 8157, -7329, 8161, M.ASPHALT),
        ("EastMouth", -7284, 8157, -7272, 8161, M.ASPHALT),
        ("LotWalk", -7352, 8157, -7348, 8239, M.WALK),
        ("SouthWalk", -7348, 8235, -7261, 8239, M.WALK),
        ("CourtTurn", -7364, 8050, -7350, 8057, M.ASPHALT),
        ("WalnutTurn", -7364, 8144, -7350, 8157, M.ASPHALT),
    ],
    "props": [(RACK, -7356, z, "e") for z in (8083, 8089, 8095)]
             + [(W.BAYS, x, z, "s") for x in (-7305, -7368)
                for z in (8178, 8183.4, 8201, 8206.4, 8224)],
    "cars": [("sedan", -7317.15, 8178, "s", 1), ("pickup", -7298.25, 8183.4, "n", 5),
             ("van", -7306.35, 8201, "s", 2), ("sedan", -7292.85, 8224, "n", 0),
             ("sedan", -7374.75, 8206.4, "n", 3), ("pickup", -7361.25, 8178, "s", 4)],
    "lamps": [(-7333, 8060), (-7278, 8060),
              (-7364, 8085), (-7364, 8135), (-7345, 8178), (-7285, 8204),
              (-7345, 8226), (-7372, 8232), (-7384, 8193)],
    "trees": [(-7379, 8070, 10),
              (-7371, 8100, 8), (-7381, 8115, 11), (-7370, 8138, 7),
              (-7393, 8173, 9), (-7402, 8205, 10), (-7392, 8229, 8)],
    "brush": [],
    "drives": [[(-7340, z), (-7260, z)] for z in (8052, 8152)],
}
SITE = {
    "title": "The old coke works, Oxgate", "key": "sixth", "cols": (-74, -73), "rows": (84, 85, 86),
    "ground": "Color(0.34, 0.36, 0.24, 1)", "streets": [], "walks": {"e": -7250},
    "lots": (quarter, ()),
    "buildings": [("CokeWorks", "site", -7350, 8500, "s",
                   "The ovens are gone. The survey crew checks the wells behind the locked gate.")],
    "paint": [
        ("NorthCinders", -7422, 8390, -7284, 8447, W.WEEDS),
        ("SouthCinders", -7426, 8553, -7280, 8615, W.WEEDS),
        ("GateApron", -7364, 8547.1, -7336, 8575, W.GRAVEL),
        ("SurveyDrive", -7336, 8558, -7261, 8571, W.GRAVEL),
        ("SurveyMouth", -7261, 8556, -7257, 8573, W.GRAVEL),
        ("Shoulder", -7379, 8575, -7326, 8582, W.GRAVEL),
        ("Plinth", -7389, 8606, -7367, 8616, W.CONCRETE),
    ],
    "props": [], "cars": [],
    "lamps": [(-7360, 8555), (-7330, 8576), (-7270, 8553)],
    "trees": [(-7390, 8371, 9), (-7381, 8377, 6), (-7362, 8380, 8),
              (-7318, 8375, 10), (-7296, 8394, 8), (-7282, 8418, 7),
              (-7416, 8401, 6), (-7403, 8437, 5), (-7331, 8425, 6),
              (-7284, 8595, 8), (-7296, 8613, 10), (-7307, 8601, 7),
              (-7374, 8628, 6), (-7400, 8617, 10), (-7421, 8595, 8),
              (-7406, 8571, 6), (-7394, 8587, 9), (-7311, 8632, 7)],
    "brush": [], "drives": [[(-7260, 8564), (-7330, 8564)]],
}
# Sixth already has its east pavement. Leave both junctions clear on the west.
street_lamps = W.street_lamps
W.street_lamps = lambda p: [q for q in street_lamps(p) if all(abs(q[1] - z) > 12 for z in (8050, 8150, 8250, 8350, 8650))]
W.PIECES, W.ON, W.BUILT, W.FAULT_IN = {30: ARENA, 31: SITE}, [30, 31], (30, 31), 30
SQUARES = W.squares()
cells, roads = W.cells, W.roads


def earthworks():
    """Keep the floors level across seams. The faces stop inside the vacant lots."""
    return [
        {"name": "oxgate_arena_floor", "kind": "works", "bare": True, "face": 2,
         "levels": [{"how": "set", "y": 30.6, "line": town.box(-7354, 8058, -7258, 8142)}]},
        {"name": "oxgate_coke_ground", "kind": "works", "bare": True, "face": 4,
         "levels": [{"how": "set", "y": 30.5, "line": town.box(-7433, 8447, -7267, 8553)}]},
    ]


PEOPLE = {
    "West side door": [(-7360, 8074), (-7344, 8074)],
    "East side door": [(-7259, 8074), (-7268, 8074)],
    "Locked survey gate": [(-7350, 8564), (-7350, 8545.2)],
}
for offset in (-16, -8, 0, 8, 16):
    x = -7306 + offset
    PEOPLE["Lobby door %d" % (offset // 8 + 3)] = [(x, 8058), (x, 8072)]
for offset in (-22, -6, 6, 22):
    x = -7306 + offset
    PEOPLE["Rear service door %d" % offset] = [(x, 8142), (x, 8138.8)]

PAVING = [(-7357, z - 7, -7243, z + 7) for z in (8050, 8150)]
CARS = {name: [[x, z] for x in range(-7341, -7256)] for name, z in
        (("Court Street", 8052), ("Walnut Street", 8152))}


def check():
    errors = []
    drawing = quarter.layout()
    lots = {q["label"]: q["poly"] for q in drawing["buildings"] + drawing["lots"]}
    site = next(poly for name, _, poly in town.PLACES if name == "Coke works site")
    arena = W.box(W.MODEL["arena"][0], *ARENA["buildings"][0][2:5])
    coke = W.box(W.MODEL["site"][0], *SITE["buildings"][0][2:5])
    for name, box, poly in (("arena", arena, lots["arena"]),
                            ("parking", PARKING, lots["arenaparking"]), ("coke works", coke, site)):
        bounds = (*map(min, zip(*poly)), *map(max, zip(*poly)))
        if BREAK == "lot" or any(box[k] < bounds[k] - .65 or box[k+2] > bounds[k+2] + .65 for k in (0, 1)):
            errors.append(name + " outside its lot")
    expected = [(-7306 + dx, 8063.8) for dx in (-16, -8, 0, 8, 16)]
    expected += [(-7306 + dx, 8138) for dx in (-22, -6, 6, 22)]
    expected += [(-7350, 8074), (-7262, 8074), (-7350, 8544.5)]
    paths = list(PEOPLE.values())
    if BREAK == "route":
        paths.pop()
    if len(paths) != len(expected) or any(min(W.from_line((x, z, x, z), line) for line in paths) > 1.0
                                          for x, z in expected):
        errors.append("missing door approach")
    for piece in (ARENA, SITE):
        for model, x, z, facing in piece["props"]:
            if not model.endswith("_painted"):
                errors.append(model + " is unfinished")
            if model == W.BAYS:
                row = W.box(model, x, z, facing)
                if not all(PARKING[k] <= row[k] and row[k + 2] <= PARKING[k + 2] for k in (0, 1)):
                    errors.append("bay row outside parking")
        for name, x0, z0, x1, z1, _ in piece["paint"]:
            if any((int((x + 50) // 100), int((z + 50) // 100)) not in [at for at, _ in SQUARES.values()]
                   for x in (x0, x1 - .01) for z in (z0, z1 - .01)):
                errors.append(name + " outside the squares")
    if any(not any(a <= x <= c and b <= z <= d for a, b, c, d in PAVING)
           for line in CARS.values() for x, z in line):
        errors.append("car off the street")
    for name, line in PEOPLE.items():
        for x, z in line:
            if (int((x + 50) // 100), int((z + 50) // 100)) not in [at for at, _ in SQUARES.values()]:
                errors.append(name + " outside the squares")
    if errors:
        print(*errors, sep="\n")
        return False
    region = json.loads((HERE.parent / "mods/base/maps/region.json").read_text())
    if not all(e in region["earthworks"] for e in json.loads(json.dumps(earthworks()))):
        print("missing level ground for the buildings")
        return False
    return W.check()


def write():
    for nm in SQUARES:
        path = Path(W.OUT, nm + ".tscn")
        text = path.read_text().replace("A square of Oxgate's works (docs/towns/oxgate.md). Written by tools/make_oxgate_cereal.py",
                                        "Sixth Street, Oxgate. Written by tools/make_oxgate_sixth_street.py")
        if "name=\"Arena\"" in text:
            text += """
[node name="Beepis" type="Label3D" parent="Buildings"]
transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, -6, 7.15, -37.71)
metadata/pad = false
pixel_size = 0.023
shaded = true
double_sided = false
modulate = Color(0.61, 0.09, 0.07, 1)
outline_size = 0
font_size = 96
text = "BEEPIS ARENA"
"""
        path.write_text(text)
    routes = {
        "_about": "Written by tools/make_oxgate_sixth_street.py. World metres.",
        "squares": {nm: list(at) for nm, (at, _) in SQUARES.items()},
        "roads": roads(), "people": PEOPLE, "drives": ARENA["drives"] + SITE["drives"],
        "cars": CARS, "paving": PAVING,
    }
    (HERE / "oxgate_sixth_street_routes.json").write_text(
        json.dumps(routes, separators=(",", ":")).replace('],"', '],\n"') + "\n")


if __name__ == "__main__":
    ok = check()
    if ok and not BREAK:
        write()
    print("OXGATE_SIXTH_STREET: " + ("PASS" if ok else "FAIL"))
    sys.exit(0 if ok else 1)
