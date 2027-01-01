"""Oxgate's power substation, detail drawing 4 (plan_oxgate_quarter.py, item 17).

Build the region first. The street is a ground-level way with two kerbs and
pavements. The houses opposite already have their own street layout. The
turning at the west end is for the line crew until the road can continue.
Run this file to write the scenes and routes, or use --break=lot, post, lane,
street or cell to check a fault without writing anything.
"""
import importlib.util
import json
import math
from pathlib import Path


import plan_oxgate_quarter as quarter

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "mods" / "base"
spec = importlib.util.spec_from_file_location("substation_hand", HERE / "make_oxgate_cereal.py")
hand = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hand)
M = hand.M
BREAK = hand.BREAK
MODEL = "oxgate_substation_painted"
BAYS = "kit_bay_rows_6_painted"
CENTRE = (-7400, 8714.5)
STREET = {"name": "oxgate_viaduct_street", "kind": "main_street", "look": "main_street",
          "lanes": 2, "speed": 11, "rank": 1, "run": [[-7450, 8750], [-7350, 8750], [-7250, 8750]]}

# The switch house has a flush steel door. The yard's east gate leaf is open.
PEOPLE = {
    "north pavement": [(-7440, 8741), (-7260, 8741)],
    "south pavement": [(-7440, 8759), (-7260, 8759)],
    "switch house": [(-7378.4, 8741), (-7378.4, 8738.92)],
    "transformer gate": [(-7406, 8741), (-7406, 8733)],
}
DRIVES = [[(x, 8750), (x + 100, 8750)] for x in (-7450, -7350)]
PAINT = [
    ("Turning", -7449, 8720, -7432, 8739, M.ASPHALT),
    ("TurnEdge", -7449, 8719.7, -7432, 8720, M.LINE),
    ("GateApron", -7411, 8738.4, -7403, 8739, hand.GRAVEL),
    ("SwitchStep", -7381, 8738.4, -7376, 8739, hand.CONCRETE),
    ("ServiceWalk", -7369, 8735, -7342, 8739, M.WALK),
    ("Lot", -7343, 8696, -7303, 8737, M.ASPHALT),
    ("In", -7343, 8737, -7333, 8739, M.ASPHALT),
    ("Out", -7313, 8737, -7303, 8739, M.ASPHALT),
    ("LotWalk", -7333, 8737, -7313, 8739, M.WALK),
    ("Gravel", -7343, 8687, -7303, 8696, hand.GRAVEL),
    ("Planting", -7299, 8681, -7263, 8716, hand.WEEDS),
    ("HedgeBed", -7362, 8670, -7343, 8728, hand.WEEDS),
    ("BackBank", -7439, 8664, -7373, 8682, hand.WEEDS),
]
TREES = [
    (-7437, 8690, 7), (-7436, 8709, 5), (-7431, 8669, 9), (-7419, 8674, 6),
    (-7398, 8666, 9), (-7387, 8677, 7), (-7375, 8666, 8), (-7364, 8691, 7),
    (-7358, 8714, 6), (-7355, 8674, 9), (-7348, 8698, 5), (-7348, 8721, 6),
    (-7331, 8671, 9), (-7315, 8679, 6), (-7301, 8665, 9), (-7285, 8674, 7),
    (-7295, 8694, 9), (-7281, 8707, 7), (-7266, 8690, 9), (-7264, 8714, 6),
    (-7293, 8725, 5), (-7275, 8727, 6),
]
# Lot posts stand behind the way's 11 m pavement and its 0.5 m clearance.
LAMPS = [(-7434, 8718), (-7431, 8737), (-7428, 8686), (-7368, 8737), (-7362, 8728), (-7352, 8737),
         (-7345, 8706), (-7330, 8736), (-7316, 8736), (-7301, 8706),
         (-7299, 8737), (-7277, 8737)]
CARS = [(kind, -7323 + (slot - 2.5) * 2.7, z, facing, colour)
        for kind, slot, z, facing, colour in [
            ("pickup", 0, 8711.4, "n", 3), ("sedan", 2, 8711.4, "s", 1),
            ("van", 5, 8711.4, "n", 2), ("sedan", 1, 8716.6, "s", 5),
            ("pickup", 3, 8716.6, "n", 0), ("sedan", 4, 8716.6, "s", 4)]]
P = {
    "title": "Viaduct Street, Oxgate", "key": "substation", "cols": (-74, -73), "rows": (87,),
    "ground": M.GRASS, "streets": [], "walks": {}, "lots": (quarter, ("switchhouse",)),
    "buildings": [("Substation", "power", *CENTRE, "s", "the line crew, keeping both works supplied")],
    "props": [(BAYS, -7323, 8714, "s")], "paint": PAINT, "trees": TREES, "brush": [],
    "lamps": LAMPS, "cars": CARS, "drives": DRIVES,
}
hand.MODEL["power"] = (MODEL, 13, None, None, 30, 0)
hand.BAYS = BAYS
hand.PIECES, hand.BUILT, hand.ON, hand.FAULT_IN = {14: P}, (14,), [14], 14
hand.ROUTES = {}
SQUARES = hand.squares()
cells = hand.cells


def write():
    for name in SQUARES:
        path = BASE / "blocks" / (name + ".tscn")
        scene = path.read_text()
        # Keep the normal pavement ring. The way draws its own kerbs, and its
        # clearance excludes the automatic posts on this edge.
        more = {"roads": False, "lamps_out": ["n", "ne", "e", "se", "s", "sw", "w", "nw"],
                "paths": {"pavement": [[-49, 0, 41], [49, 0, 41]]}}
        lines = scene.splitlines()
        for i, line in enumerate(lines):
            if line.startswith("more = "):
                more["scatter"] = json.loads(line[7:])["scatter"]
                lines[i] = "more = " + json.dumps(more)
            if line.startswith("metadata/_about"):
                lines[i] = 'metadata/_about = "Written by tools/make_oxgate_substation.py from the quarter plan."'
        if name == "oxgate_substation_74_87":
            # The painting already has a lamp above the steel door.
            lines += ['', '[node name="DoorLight" type="Node3D" parent="Lamps"]',
                      M.put("s", 21.6, 38.85, 2.85), 'script = ExtResource("lamp")', 'post = false']
        path.write_text("\n".join(lines) + "\n")
    route = {"squares": {name: at for name, (at, _) in SQUARES.items()},
             "lamps": {name: len(hand.square(name)["lamps"]) + int(at[0] == -74)
                       for name, (at, _) in SQUARES.items()},
             "people": PEOPLE, "drives": DRIVES,
             "trucks": {"from Sixth to the turning": [[x, 8748.25] for x in range(-7240, -7448, -1)]},
             "paving": [[-7450, 8743, -7150, 8757]]}
    text = json.dumps(route, separators=(",", ":")).replace('],"', '],\n"')
    (HERE / "oxgate_substation_routes.json").write_text(text + "\n")


def check():
    region = json.loads((BASE / "maps" / "region.json").read_text())
    errors = []

    def require(ok, label):
        print("  %s  %s" % ("pass" if ok else "FAIL", label))
        if not ok:
            errors.append(label)

    require(STREET in region["ways"] and BREAK != "street", "Viaduct Street from the foot to Sixth")
    require([[-72, 88], [-64, 88]] in region["roads"] and [[-72, 88], [-72, 93]] in region["roads"],
            "the two standing arms at Sixth")
    plan = quarter.layout()
    lot = {q["label"]: q["poly"] for q in plan["lots"] + plan["buildings"]}
    x, z = CENTRE
    if BREAK == "lot":
        x += 8
    bounds = hand.box(MODEL, x, z, "s")
    require(all(bounds[0] <= a + .4 and bounds[2] >= a - .4 and bounds[1] <= b + .4 and bounds[3] >= b - .4
                for label in ("substation", "switchhouse") for a, b in lot[label])
            and bounds[3] <= 8739, "the yard and switch house fit the quarter drawing")
    require(hand.from_line(bounds, quarter.F.RAIL) >= 20 and STREET["run"][0][0] >= quarter.F.viaduct()["east_foot"],
            "clear of the railway and the viaduct")
    require(all(q[4] <= 8739 for q in PAINT), "paint stops at the pavement")
    require(all(name.endswith("_painted") for name in (MODEL, BAYS)), "painted models")
    require(all(math.dist((x, z), (a, b)) >= 5 for i, (x, z, _) in enumerate(TREES)
                for a, b, _ in TREES[:i]), "room between trees")
    posts = LAMPS + ([(-7378.4, 8740)] if BREAK == "post" else [])
    require(all(hand.from_line((x, z, x, z), path) > .5 for x, z in posts for path in PEOPLE.values()),
            "clear approaches to the gate and door")
    require(all(z < 8738.5 for _, z in LAMPS), "lamps outside the way clearance")
    require(all(0 < len(hand.square(name)["lamps"]) for name in SQUARES), "both squares lit")
    # Run the shared maker's checks even on main. Prevent any write on a fault.
    if errors or BREAK in ("post", "lot", "street"):
        hand.BREAK = "own"
    good = hand.check() and not errors
    if good and not BREAK:
        write()
    return good and not BREAK


if __name__ == "__main__":
    passed = check()
    print("OXGATE_SUBSTATION: " + ("PASS" if passed else "FAIL"))
    raise SystemExit(0 if passed else 1)
