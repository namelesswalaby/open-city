"""Writes the block files for the airport: a tree belt, hangars, a car park, the terminal
with its control tower, the apron, taxiways, the runway and the grass beside it.

Run:  python tools/make_airport.py
Unlike the town's blocks these are not turned by the map: each is drawn as it lies, north
(-Z) towards the airport road, south (+Z) towards the runway. Laid side by side they join
up: the fence between the road side and the air side runs along z = AIRLINE through the
whole northern row, the taxiway runs along z = TAXI through the next row, and the runway
runs through the middle of the row after that.

Three things in these files are for big places made of many blocks:
  "paint_reach": 50      the block's ground colour and paint reach its very edge (a block's
                         own ground normally stops 39 m from its middle);
  "far_paint": true      its big slabs of paint are part of the far view, so the runway is
                         seen from across the map;
  "compound": "airport"  the game fences every side of the block that does not face
                         another block of the same compound ("compound_open" names sides
                         to leave unfenced).
The files it writes are ordinary data and can be edited by hand afterwards; this script
keeps the arithmetic on record, like make_blocks.py, make_civic.py and make_districts.py.

A small airfield as plain shapes: nothing here copies a real airport or one from another game.
"""
import json, os, random, re
import furnish

OUT = os.path.join(os.path.dirname(__file__), "..", "mods", "base", "blocks")
WHITE = "#d8d8d0"
YELLOW = "#d9b23a"
TARMAC = "#3f3f44"
RUNWAY = "#303035"
TAXIWAY = "#47474c"
CONCRETE = "#8f8f89"
GRASS = "#6a8a4c"
FENCE = "#6f7478"
CARS = ["#7a3b3b", "#2f4f6b", "#c9c6b8", "#3d6b4a", "#56606b", "#8f7a2f", "#2b2f3a", "#a85a2a"]
AIRLINE = 20            # the fence between the road side and the air side, in the northern row
TAXI = 30               # the middle of the taxiway, in the row south of that
TAXI_HALF = 10
RUNWAY_HALF = 23
LINK_HALF = 10          # the short taxiways that join the taxiway to the runway


def save(name, block):
    furnish.fit(name, block)      # the furniture of its rooms, and everything stood on the floor (tools/furnish.py)
    assert len(block.get("paint", [])) <= 40, (name, len(block["paint"]))      # the ground shader takes 40 slabs a block
    ids = [b["id"] for b in block.get("buildings", [])]
    assert len(ids) == len(set(ids)), (name, [i for i in ids if ids.count(i) > 1])
    with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8", newline="\n") as f:
        text = json.dumps(block, indent=1).replace("\n   ", " ").replace("\n  ]", " ]").replace("\n  }", " }")
        f.write(re.sub(r"(?<=\S) +", " ", text) + "\n")
    print(name, len(block.get("buildings", [])), "buildings,", len(block.get("entities", [])), "things,", len(block.get("paint", [])), "paint")


def plain(name, x, y, z, w, h, d, color, **more):
    """A plain box: no windows, no roof, not on a pad of its own."""
    out = {"id": name, "pos": [x, y, z], "size": [w, h, d], "color": color, "windows": False, "detail": False, "pad": False}
    if y > 0:
        out["footing"] = False
    out.update(more)
    return out


def post(name, x, z, height, color, thick=0.3):
    return plain(name, x, 0, z, thick, height, thick, color)


def fence(name, x0, x1, z):
    return plain(name, (x0 + x1) * 0.5, 0, z, x1 - x0, 2.6, 0.3, FENCE, compound_run=True)      # (cut back where the airport ends: see core/city.gd)


def car(x, z, yaw=0, kind="base:sedan", color=None):
    return {"id": kind, "pos": [x, 0.35, z], "yaw": yaw, "asleep": False, "color": color or random.choice(CARS)}


def plane(x, z, yaw=0, color="#e6e2d6"):
    return {"id": "base:plane", "pos": [x, 0.3, z], "yaw": yaw, "asleep": False, "color": color}


def slab(x, z, w, d, color):
    return {"pos": [round(x, 2), 0, round(z, 2)], "size": [round(w, 2), 0, round(d, 2)], "color": color}


def block(name, ground, **more):
    out = {"name": name, "level": True, "roads": False, "pavement_ring": False, "paint_reach": 50, "far_paint": True,
           "compound": "airport", "ground_color": ground, "verge_color": GRASS, "paint": [], "buildings": [], "entities": []}
    out.update(more)
    return out


def windsock(b, x, z):
    b["buildings"].append(post("sock_pole", x, z, 6.5, "#d8d8d0", 0.25))
    b["buildings"].append(plain("sock", x + 1.3, 5.7, z, 2.4, 0.7, 0.7, "#e0762a"))


# --- The northern row: road side to the north, air side to the south of the fence. ---

# The tree belt: screens the airfield from the airport road.
belt = block("Airport Tree Belt", GRASS, compound_open=["north"])
belt["paint"] = [slab(0, 35, 100, 30, CONCRETE)]                      # the edge of the apron, air side
belt["buildings"] = [fence("air_fence", -50, 50, AIRLINE)]
belt["scatter"] = [{"kind": "tree", "count": 34, "area": [-48, -40, 48, 15], "gap": 6, "height": [7, 12], "seed": 71,
                    "models": ["models/tree_pine.glb", "models/tree_poplar.glb", "models/tree_oak.glb"]}]
save("air_belt", belt)

# Hangars: two big sheds open to the apron, a yard and a gate between them.
random.seed(72)
hangars = block("Hangars", CONCRETE, compound_open=["north"])
hangars["paint"] = [
    slab(0, -33, 100, 34, GRASS),                                       # the road side: grass...
    slab(0, -33, 9, 34, TARMAC),                                        # ...a drive in from the road to the gate...
    slab(-23, -25, 37, 13, TARMAC), slab(23, -25, 37, 13, TARMAC),      # ...and a yard in front of each shed
    slab(0, 2, 10, 36, TARMAC),                                         # between the sheds
    slab(0, 20, 9, 0.5, YELLOW),                                        # the gate line
]
for sx in (-1, 1):
    for i in range(7):
        hangars["paint"].append(slab(sx * (8 + i * 4.5), -27.5, 0.2, 7, WHITE))
tools = [{"id": "base:crate", "pos": [-14, 0.5, -15]}, {"id": "base:crate", "pos": [-12.6, 0.5, -15.2]}, {"id": "base:crate", "pos": [-13.4, 1.5, -15]},
         {"id": "base:shelf", "pos": [-17.4, 0.9, -6], "yaw": 90}, {"id": "base:shelf", "pos": [-17.4, 0.9, -1], "yaw": 90},
         {"id": "base:shelf", "pos": [-17.4, 0.9, 4], "yaw": 90}, {"id": "base:counter", "pos": [12, 0.5, -15.5]},
         {"id": "base:barrel", "pos": [16, 0.6, -15]}, {"id": "base:barrel", "pos": [16.9, 0.6, -14.2]}, {"id": "base:tire", "pos": [15, 0.3, -11]},
         {"id": "base:crate", "pos": [16, 0.5, 8]}]
for n, sx in enumerate((-1, 1)):
    hangars["buildings"].append({
        "id": "hangar_%s" % "we"[n], "pos": [sx * 23, 0, 2], "size": [36, 11, 36], "color": ["#a9b3ba", "#b9b4a4"][n], "facade": "base:sheet",
        "roof": "flat", "front": "none", "enterable": True, "floor_color": "#7d7d78", "clutter": False,
        "openings": [
            {"wall": "south", "center": 0, "width": 28, "height": 8},                    # the great door, to the apron
            {"wall": "north", "center": -sx * 12, "width": 1.5, "height": 2.3},          # the way in from the yard
        ],
        "interior": tools,
        "lights": {"rooms": [[sx * 14.4, -14.4, 3.4]], "room_reach": 6},      # a lamp hung in the store, which has no ceiling of its own
        "walls": [      # a store in the back corner away from the yard door
            {"from": [sx * 17.75, -11], "to": [sx * 11, -11], "doors": [{"at": 3.4, "width": 1.3}], "height": 3.4, "color": "#c8c4b6"},
            {"from": [sx * 11, -17.75], "to": [sx * 11, -11], "height": 3.4, "color": "#c8c4b6"},
        ]})
    hangars["buildings"].append(plain("door_track_%s" % "we"[n], sx * 23, 8.6, 20.3, 34, 0.9, 0.5, "#55595e"))
    hangars["buildings"].append(fence("air_fence_%s" % "we"[n], 41 if sx > 0 else -50, 50 if sx > 0 else -41, AIRLINE))
    hangars["buildings"].append(plain("office_%s" % "we"[n], sx * 34, 0, -19, 10, 3.2, 6, "#c9c2b0", windows=True, roof="flat"))
hangars["buildings"] += [
    plain("tank_a", -40, 0, -37, 4, 4.5, 4, "#c8c8c0"), plain("tank_b", -34.5, 0, -37, 4, 4.5, 4, "#c8c8c0"),      # fuel, behind a low wall
    plain("bund", -37.2, 0, -33.6, 13, 1.0, 0.4, "#8a8478"),
    post("gate_post_w", -4.8, AIRLINE, 3.0, FENCE, 0.5), post("gate_post_e", 4.8, AIRLINE, 3.0, FENCE, 0.5),
]
hangars["entities"] = [
    car(-12.5, -27.5, 0), car(-21.5, -27.5, 180, "base:pickup"), car(-30.5, -27.5, 0), car(17, -27.5, 0, "base:van"), car(26, -27.5, 180),
    car(21, 34, 90, "base:van", "#d8d8d0"), car(-20, 36, 90, "base:pickup", "#d9b23a"),
    {"id": "base:cone", "pos": [-9, 0.3, 24]}, {"id": "base:cone", "pos": [9, 0.3, 24]}, {"id": "base:cone", "pos": [-37, 0.3, 24]}, {"id": "base:cone", "pos": [37, 0.3, 24]},
    {"id": "base:barrel", "pos": [6.5, 0.6, 14]}, {"id": "base:barrel", "pos": [6.5, 0.6, 15.2]}, {"id": "base:dumpster", "pos": [-6.5, 0.7, -12]},
    {"id": "base:crate", "pos": [40, 0.5, 26]}, {"id": "base:crate", "pos": [41.4, 0.5, 26.3]},
    # Light aircraft: one in each shed, nose to the great door, and one out on the concrete.
    plane(-23, 6, 0), plane(17, 4, 0, "#d9b23a"), plane(33, 31, 0, "#9fb6c8"),
]
hangars["lamps"] = [[-6, -30], [0, -12], [-45, 24], [45, 24]]
save("hangars", hangars)

# The car park: in from the airport road, and a lane along the front that runs on past the terminal.
random.seed(73)
park = block("Airport Car Park", TARMAC, compound_open=["north"])
park["paint"] = [slab(-29, -39, 42, 22, GRASS), slab(29, -39, 42, 22, GRASS),      # grass either side of the way in
                 slab(0, 35, 100, 30, CONCRETE)]                                  # the apron, beyond the fence
for i in range(25):
    park["paint"].append(slab(-42 + i * 3.5, 1, 0.2, 26, WHITE))                 # bay lines, right through two double rows...
park["paint"].append(slab(0, 1, 100, 6, TARMAC))                                 # ...and the aisle between them painted back over
park["paint"].append(slab(0, -9, 84, 0.2, WHITE))
park["paint"].append(slab(0, 11, 84, 0.2, WHITE))
park["buildings"] = [
    fence("air_fence", -50, 50, AIRLINE),
    plain("pay_hut", 6, 0, -31, 2.4, 2.6, 2.4, "#d6d2c6", windows=True, roof="flat"),
    post("barrier_post", 3.6, -31, 1.1, "#c94a3a", 0.3), plain("barrier_arm", 0.4, 1.0, -31, 6.4, 0.15, 0.15, "#d8d8d0"),
    plain("sign_board", -40, 3.2, -24, 7, 1.6, 0.3, "#2f4f6b"), post("sign_post_a", -42.5, -24, 3.2, "#55555a", 0.25), post("sign_post_b", -37.5, -24, 3.2, "#55555a", 0.25),
]
rows = [(-11.5, 0), (-6.5, 180), (8.5, 0), (13.5, 180)]
taken = set()
while len(park["entities"]) < 19:
    row = random.randrange(4)
    bay = random.randrange(24)
    if (row, bay) in taken:
        continue
    taken.add((row, bay))
    kind = random.choice(["base:sedan", "base:sedan", "base:sedan", "base:pickup", "base:van"])
    park["entities"].append(car(-40.25 + bay * 3.5, rows[row][0], rows[row][1], kind))
park["entities"] += [{"id": "base:trash_can", "pos": [9, 0.4, -29]}, {"id": "base:bench", "pos": [-30, 0.25, -17], "yaw": 0}]
park["lamps"] = [[-36, -16], [-12, -16], [12, -16], [36, -16], [-24, 1], [24, 1], [-36, 17], [0, 17], [36, 17]]
save("air_carpark", park)

# The terminal: one long hall between the road and the apron, and the control tower.
random.seed(74)
terminal = block("Airport Terminal", CONCRETE, compound_open=["north"])
terminal["paint"] = [
    slab(0, -38.5, 100, 23, GRASS),                                     # lawn between the road and the set-down lane
    slab(0, -22, 100, 10, TARMAC),                                      # the set-down lane, joined to the car parks either side
    slab(0, -22, 100, 0.2, WHITE),
    slab(0, -13.5, 100, 7, "#a9a59a"),                                  # the pavement in front of the doors
    slab(-12, -13.5, 5, 7, "#c9b037"), slab(12, -13.5, 5, 7, "#c9b037"),      # a mat before each door
    slab(-20, 26, 0.4, 12, YELLOW), slab(20, 26, 0.4, 12, YELLOW),      # the walk out to the stands
    slab(-20, 32, 6, 0.4, YELLOW), slab(20, 32, 6, 0.4, YELLOW),
]
seats = []
for sx in (-27, -20, -6, 6, 20, 27):
    for sz in (4, 8):
        seats.append({"id": "base:bench", "pos": [sx, 0.25, sz]})
desks = [{"id": "base:counter", "pos": [sx, 0.5, -9]} for sx in (-29, -25, -21, -17, 17, 21, 25, 29)]
terminal["buildings"] = [
    {"id": "hall", "pos": [0, 0, 5], "size": [76, 9, 30], "color": "#d6d2c6", "facade": "base:curtain", "roof": "flat", "front": "none",
     "enterable": True, "floor_color": "#b9b4a6", "clutter": False,
     "openings": [
         {"wall": "north", "center": -12, "width": 4, "height": 2.8}, {"wall": "north", "center": 12, "width": 4, "height": 2.8},
         {"wall": "north", "center": 0, "width": 14, "height": 3.4, "sill": 0.8, "glass": "base:glass_pane"},
         {"wall": "north", "center": -24.5, "width": 12, "height": 3.4, "sill": 0.8, "glass": "base:glass_pane"},
         {"wall": "north", "center": 24.5, "width": 12, "height": 3.4, "sill": 0.8, "glass": "base:glass_pane"},
         {"wall": "south", "center": -20, "width": 3, "height": 2.6}, {"wall": "south", "center": 20, "width": 3, "height": 2.6},      # the gates
         {"wall": "south", "center": 0, "width": 30, "height": 4.2, "sill": 0.8, "glass": "base:glass_pane"},
         {"wall": "south", "center": -27, "width": 8, "height": 4.2, "sill": 0.8, "glass": "base:glass_pane"},
         {"wall": "south", "center": 27, "width": 8, "height": 4.2, "sill": 0.8, "glass": "base:glass_pane"},
     ],
     "walls": [      # two rooms at each end: offices to the west, the baggage room and a store to the east
         {"from": [-32.5, -14.75], "to": [-32.5, 14.75], "doors": [{"at": 7.75, "width": 1.6, "height": 2.4}, {"at": 21.75, "width": 1.6, "height": 2.4}], "height": 4.0},
         {"from": [-37.75, 0], "to": [-32.5, 0], "height": 4.0},
         {"from": [32.5, -14.75], "to": [32.5, 14.75], "doors": [{"at": 7.75, "width": 1.6, "height": 2.4}, {"at": 21.75, "width": 2.4, "height": 2.4}], "height": 4.0},
         {"from": [32.5, 0], "to": [37.75, 0], "height": 4.0},
     ],
     "interior": seats + desks + [
         {"id": "base:shelf", "pos": [-3, 0.9, -11]}, {"id": "base:shelf", "pos": [0, 0.9, -11]}, {"id": "base:shelf", "pos": [3, 0.9, -11]},      # the kiosk
         {"id": "base:counter", "pos": [0, 0.5, -7.5]},
         {"id": "base:trash_can", "pos": [-15, 0.4, -12]}, {"id": "base:trash_can", "pos": [15, 0.4, -12]},
         {"id": "base:crate", "pos": [35.6, 0.5, 11]}, {"id": "base:crate", "pos": [35.6, 0.5, 9.6]}, {"id": "base:crate", "pos": [35.8, 0.5, 4]},      # the baggage room
         {"id": "base:shelf", "pos": [37.2, 0.9, -7], "yaw": 90}, {"id": "base:barrel", "pos": [34, 0.6, -13.5]},                      # the store
         {"id": "base:counter", "pos": [-35.4, 0.5, -10]}, {"id": "base:shelf", "pos": [-37.2, 0.9, -5], "yaw": 90},                   # an office
         {"id": "base:counter", "pos": [-35.4, 0.5, 10]}, {"id": "base:bench", "pos": [-35.4, 0.25, 3]},                               # another
     ]},
    plain("porch", 0, 4.6, -13.5, 62, 0.5, 6.5, "#c8ccd0"),
    fence("air_fence_w", -50, -38, AIRLINE), fence("air_fence_e", 38, 50, AIRLINE),
    plain("tower_shaft", 34, 0, 34, 5, 22, 5, "#c9c2b0"),
    plain("tower_cab", 34, 22, 34, 8.5, 3.6, 8.5, "#2f4a5a"),
    plain("tower_roof", 34, 25.6, 34, 9.5, 0.5, 9.5, "#d8d8d0"),
    plain("tower_mast", 34, 26.1, 34, 0.25, 5, 0.25, "#c94a3a"),
    plain("name_board", 0, 9.0, -10.2, 26, 1.8, 0.4, "#2f4f6b"),
    post("flag_a", -44, -36, 9, "#d8d8d0", 0.2), post("flag_b", -40, -36, 9, "#d8d8d0", 0.2), post("flag_c", -36, -36, 9, "#d8d8d0", 0.2),
    plain("flag_a_cloth", -42.9, 7.6, -36, 2.0, 1.2, 0.08, "#c94a3a"), plain("flag_b_cloth", -38.9, 7.6, -36, 2.0, 1.2, 0.08, "#2f4f6b"),
    plain("flag_c_cloth", -34.9, 7.6, -36, 2.0, 1.2, 0.08, "#d9b23a"),
]
for n, sx in enumerate((-29, -10, 10, 29)):
    terminal["buildings"].append(post("porch_post_%d" % n, sx, -16.2, 4.6, "#c8ccd0", 0.4))
terminal["entities"] = [
    car(-30, -19.5, 90), car(4, -19.5, 90, "base:van", "#d9b23a"), car(26, -24.5, -90),
    {"id": "base:bench", "pos": [-22, 0.25, -11.5]}, {"id": "base:bench", "pos": [22, 0.25, -11.5]}, {"id": "base:trash_can", "pos": [-17, 0.4, -11.5]},
    {"id": "base:trash_can", "pos": [17, 0.4, -11.5]},
    {"id": "base:crate", "pos": [-24, 0.5, 23]}, {"id": "base:crate", "pos": [-25.3, 0.5, 23.2]}, {"id": "base:crate", "pos": [-24.6, 1.5, 23]},
    {"id": "base:cone", "pos": [-17, 0.3, 33]}, {"id": "base:cone", "pos": [-23, 0.3, 33]}, {"id": "base:cone", "pos": [17, 0.3, 33]}, {"id": "base:cone", "pos": [23, 0.3, 33]},
    car(2, 30, 90, "base:pickup", "#d8d8d0"),
]
terminal["lamps"] = [[-40, -18.5], [-20, -18.5], [20, -18.5], [40, -18.5], [-44, 24], [0, 24], [26, 24]]      # clear of the porch roof
terminal["scatter"] = [{"kind": "tree", "count": 6, "area": [-28, -40, 46, -30], "gap": 9, "height": [5, 8], "seed": 74, "models": ["models/tree_oak.glb"]}]
save("air_terminal", terminal)


# --- The second row: the apron and the taxiway. ---
def taxi_paint(b):
    b["paint"].append(slab(0, TAXI, 100, TAXI_HALF * 2, TAXIWAY))
    b["paint"].append(slab(0, TAXI, 100, 0.4, YELLOW))


def link_north_half(b):
    """The short taxiway on towards the runway, as far as this block's southern edge."""
    b["paint"].append(slab(0, 45, LINK_HALF * 2, 10, TAXIWAY))
    b["paint"].append(slab(0, 40, 0.4, 20, YELLOW))


random.seed(75)
apron = block("Apron", CONCRETE)
for sx in (-25, 25):                                                    # two stands: a line in from the taxiway, a bar to stop at, a box to keep clear
    apron["paint"] += [slab(sx, -2, 0.4, 44, YELLOW), slab(sx, -24, 7, 0.5, YELLOW),
                       slab(sx - 13, -8, 0.3, 30, WHITE), slab(sx + 13, -8, 0.3, 30, WHITE), slab(sx, -23, 26.3, 0.3, WHITE)]
apron["paint"] += [slab(0, -41, 100, 0.3, WHITE), slab(0, -34, 100, 0.3, WHITE)]      # the service road along the back of the stands
taxi_paint(apron)
apron["buildings"] = [
    post("mast", 0, -28, 18, "#8a8f94", 0.5), plain("mast_lights", 0, 18, -28, 4, 0.8, 1.2, "#d8d8d0"),
    plain("steps", -11, 0, -18, 2.2, 2.4, 5, "#d8d8d0"),                # a set of boarding steps
    plain("cart_a", 9, 0, -20, 1.6, 1.1, 2.6, "#c94a3a"), plain("cart_b", 9, 0, -16.8, 1.6, 1.1, 2.6, "#c94a3a"), plain("cart_c", 9, 0, -13.6, 1.6, 1.1, 2.6, "#c94a3a"),
]
apron["entities"] = [
    car(-38, -37.5, 90, "base:van", "#d8d8d0"), car(30, -37.5, -90, "base:pickup", "#d9b23a"),
    {"id": "base:cone", "pos": [-13, 0.3, 8]}, {"id": "base:cone", "pos": [-37, 0.3, 8]}, {"id": "base:cone", "pos": [13, 0.3, 8]}, {"id": "base:cone", "pos": [37, 0.3, 8]},
    {"id": "base:barrel", "pos": [2, 0.6, -27]}, {"id": "base:crate", "pos": [-2, 0.5, -26.5]}, {"id": "base:barrier", "pos": [0, 0.5, -31]},
]
apron["lamps"] = [[-48, -30], [48, -30]]
save("apron", apron)

taxiway = block("Taxiway", GRASS)
taxi_paint(taxiway)
taxiway["buildings"] = [
    plain("radar_hut", -20, 0, -20, 7, 3.2, 5, "#c9c2b0", roof="flat"),
    plain("radar_tower", -20, 3.2, -20, 1.2, 10, 1.2, "#8a8f94"),
    plain("radar_dish", -20, 13.2, -20, 7, 2.6, 0.6, "#d8d8d0"),
    plain("beacon", 24, 0, -30, 1.0, 7, 1.0, "#c94a3a"), plain("beacon_lamp", 24, 7, -30, 1.4, 0.8, 1.4, "#e8e0a0"),
]
windsock(taxiway, 30, 5)
save("taxiway", taxiway)

link = block("Taxiway Link", GRASS)
taxi_paint(link)
link_north_half(link)
windsock(link, -30, 0)
save("taxiway_link", link)


# --- The third row: the runway. ---
def runway_paint(b, x0=-50, x1=50):
    b["paint"].append(slab((x0 + x1) * 0.5, 0, x1 - x0, RUNWAY_HALF * 2, RUNWAY))
    for sz in (-1, 1):
        b["paint"].append(slab((x0 + x1) * 0.5, sz * (RUNWAY_HALF - 1.5), x1 - x0, 0.9, WHITE))


def centre_dashes(b, at=(-25, 25)):
    for x in at:
        b["paint"].append(slab(x, 0, 30, 0.9, WHITE))


def link_south_half(b):
    """The short taxiway in from this block's northern edge to the runway, and the line to hold at."""
    b["paint"].append(slab(0, -(50 + RUNWAY_HALF) * 0.5, LINK_HALF * 2, 50 - RUNWAY_HALF, TAXIWAY))
    b["paint"].append(slab(0, -(50 + RUNWAY_HALF) * 0.5, 0.4, 50 - RUNWAY_HALF, YELLOW))
    b["paint"].append(slab(0, -34, LINK_HALF * 2, 0.8, YELLOW))


SEGMENTS = {      # a figure as the bars of a seven-bar display: (across, up, wide, tall), in units of half a figure
    "a": (0, 1, 1, 0), "g": (0, 0, 1, 0), "d": (0, -1, 1, 0),
    "b": (1, 0.5, 0, 0.5), "c": (1, -0.5, 0, 0.5), "f": (-1, 0.5, 0, 0.5), "e": (-1, -0.5, 0, 0.5),
}
FIGURES = {"0": "abcdef", "2": "abged", "7": "abc", "9": "abcdfg"}


def figure(b, char, x, z, up):
    """Paints one figure of the runway's number, 14 m tall, its top towards `up` (+1 east, -1 west)."""
    half_w, half_h, stroke = 3.0, 7.0, 1.7
    for s in FIGURES[char]:
        across, rise, wide, tall = SEGMENTS[s]
        if tall == 0:       # a bar across the figure: at its top, middle or foot
            u, v, size_u, size_v = 0.0, rise * (half_h - stroke * 0.5), half_w * 2, stroke
        else:               # an upright bar: half the figure's height, on one side
            u, v, size_u, size_v = across * (half_w - stroke * 0.5), rise * half_h, stroke, half_h
        # A pilot coming in with the figure's top ahead has its right-hand side to the south when heading east.
        b["paint"].append(slab(x + up * v, z + up * u, size_v, size_u, WHITE))


def runway_end(name, number, up):
    """The end of the runway on the west (up = +1: read heading east) or the east (up = -1)."""
    b = block(name, GRASS)
    lo, hi = (-38, 50) if up > 0 else (-50, 38)
    runway_paint(b, lo, hi)
    for i in range(8):                                                  # the threshold: eight bars
        z = (-17.5 + i * 5) if i < 4 else (2.5 + (i - 4) * 5)
        b["paint"].append(slab(-up * 21, z, 22, 1.9, WHITE))
    figure(b, number[0], up * 2, -up * 5, up)
    figure(b, number[1], up * 2, up * 5, up)
    centre_dashes(b, (up * 35,))
    link_south_half(b)
    for n, z in enumerate((-18, -9, 0, 9, 18)):                         # lights on posts in the grass beyond the end
        b["buildings"].append(plain("approach_%d" % n, -up * 39.6, 0, z, 0.3, 1.2, 0.3, "#e0762a"))
    save(name, b)


runway = block("Runway", GRASS)
runway_paint(runway)
centre_dashes(runway)
save("runway", runway)

runway_link = block("Runway Link", GRASS)
runway_paint(runway_link)
centre_dashes(runway_link)
link_south_half(runway_link)
save("runway_link", runway_link)

runway_end("runway_west", "09", 1)
runway_end("runway_east", "27", -1)

# --- The fourth row: grass, and a track along the fence. ---
airfield = block("Airfield", GRASS)
airfield["paint"] = [slab(0, 35, 100, 4, "#8a7a5c"), slab(0, -44, 100, 12, "#74924f")]
save("airfield", airfield)
