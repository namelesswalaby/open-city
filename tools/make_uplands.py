"""Writes the block files for the uplands, the high country north of the town: open moor,
crags, a forestry plantation, the reservoir and the pieces of its dam, the summit with its
mast, and a viewpoint beside the road over the top.

Run:  python tools/make_uplands.py
The files it writes are ordinary data and can be edited by hand afterwards; this script
keeps the arithmetic on record, like make_blocks.py and make_districts.py.

None of these blocks has streets of its own: the roads up here are the map's (ROADS in
tools/make_map.py), and so is the shape of the land. The dam is an earth bank made by the
map's junction heights (see WATERS there): its crest is a row of junctions, the reservoir's
cells lie north of it and the bank's cells south. What is here is what stands on it.

These are what hill country has, as plain shapes: nothing here copies a real place or one
from another game.
"""
import json, os, random, re
import furnish

OUT = os.path.join(os.path.dirname(__file__), "..", "mods", "base", "blocks")
WHITE = "#d8d8d0"
CONCRETE = "#9c9a90"
STONE = "#7c7a70"
DARK_STONE = "#5e5c56"
WALL = "#77736a"                # a drystone wall
HEATHER = "#6c5e68"
BRACKEN = "#7c6a3a"
PEAT = "#4c4436"
EDGE = 43.0                     # where a block's own ground meets the road (50 m less half the road's width)


def save(name, block):
    furnish.fit(name, block)      # the furniture of its rooms, and everything stood on the floor (tools/furnish.py)
    assert len(block.get("paint", [])) <= 40, (name, len(block["paint"]))      # the ground shader takes 40 slabs a block
    ids = [b["id"] for b in block.get("buildings", [])]
    assert len(ids) == len(set(ids)), (name, [i for i in ids if ids.count(i) > 1])
    with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8", newline="\n") as f:
        text = json.dumps(block, indent=1).replace("\n   ", " ").replace("\n  ]", " ]").replace("\n  }", " }")
        f.write(re.sub(r"(?<=\S) +", " ", text) + "\n")
    print(name, len(block.get("buildings", [])), "buildings,", len(block.get("entities", [])), "things,", len(block.get("paint", [])), "paint")


def plain(ident, pos, size, color, **more):
    """A plain solid box: no windows, no roof, no door, and the ground under it left alone."""
    box = {"id": ident, "pos": [round(v, 2) for v in pos], "size": [round(v, 2) for v in size], "color": color,
           "windows": False, "detail": False, "pad": False}
    box.update(more)
    return box


def rocks(rng, count, small, big, colors, reach=38.0, clear=(), name="rock"):
    """Boulders: boxes sunk a little into the ground, no two alike, none where `clear` says
    (circles: x, z, radius)."""
    out = []
    spots = []
    for attempt in range(count * 30):
        if len(out) >= count:
            break
        x, z = rng.uniform(-reach, reach), rng.uniform(-reach, reach)
        w = rng.uniform(small, big)
        if any(math_dist(x, z, cx, cz) < r + w for cx, cz, r in clear) or any(math_dist(x, z, sx, sz) < sw + w + 1.5 for sx, sz, sw in spots):
            continue
        spots.append((x, z, w))
        d = w * rng.uniform(0.6, 1.1)
        h = w * rng.uniform(0.45, 0.95)
        sink = min(1.6, h * 0.35)
        out.append(plain("%s%d" % (name, len(out)), [x, -sink, z], [w, h + sink, d], rng.choice(colors), on_map=False))
    return out


def math_dist(x, z, cx, cz):
    return ((x - cx) ** 2 + (z - cz) ** 2) ** 0.5


def patches(rng, count, colors, small=8.0, big=22.0, reach=36.0):
    """Patches of other growth on open ground, drawn by the ground itself."""
    out = []
    for n in range(count):
        w, d = rng.uniform(small, big), rng.uniform(small, big)
        out.append({"pos": [round(rng.uniform(-reach, reach), 1), 0, round(rng.uniform(-reach, reach), 1)], "size": [round(w, 1), 0, round(d, 1)], "color": colors[n % len(colors)], "plant": True})
    return out


OPEN = {"roads": False, "road_speed": 13, "pavement_ring": False, "street_mix": False, "paint_reach": 50, "roadside": True}

# --- moor: heather, bracken and peat, a drystone wall, a few boulders and wind-bent pines ---
rng = random.Random(761)
moor = dict(OPEN, name="Moor", rough=5.0, ground_color="#6f6e4a", verge_color="#6f6e4a", map_color="#8a8a5c")
moor["paint"] = patches(rng, 26, [HEATHER, BRACKEN, HEATHER, PEAT, "#7a7a50", HEATHER, "#666a48"], 5.0, 15.0, 40.0)
moor["buildings"] = rocks(rng, 7, 1.2, 3.2, [STONE, DARK_STONE, "#868478"])
moor["buildings"].append(plain("wall", [0, 0, -30], [72, 1.1, 0.7], WALL, on_map=False))      # (cut into pieces that step down the slope)
moor["buildings"].append(plain("wall_end", [36.3, 0, -18], [0.7, 1.1, 24], WALL, on_map=False))
moor["scatter"] = [{"kind": "tree", "count": 4, "area": [-38, -24, 38, 38], "gap": 14, "height": [3, 5.5], "seed": 2,
                    "models": [{"model": "models/tree_pine.glb", "leaves": ["#3a5238", "#44583a"], "width": 1.3}]}]
moor["entities"] = []
save("moor", moor)

# --- crags: bare rock breaking out of a steep hillside, scree below it, a cairn ---
rng = random.Random(762)
crags = dict(OPEN, name="Crags", rough=7.0, ground_color="#67684f", verge_color="#67684f", map_color="#8c8a78")
crags["paint"] = patches(rng, 22, ["#75756a", "#7c7b70", HEATHER, "#6e6e62", "#5f6149"], 4.0, 11.0, 40.0)
outcrops = []
for n, (x, z, w, h, d) in enumerate([(-14, -8, 13, 9, 8), (6, 4, 9, 7, 11), (20, -16, 7, 5.5, 7), (-22, 18, 8, 6, 6), (-2, -22, 6, 11, 5), (14, 22, 10, 4.5, 6)]):
    # Each outcrop is two or three slabs leaning on each other, sunk well in so a slope never shows under one.
    outcrops.append(plain("crag%d" % n, [x, -3.0, z], [w, h + 3.0, d], rng.choice([STONE, "#84827a"])))
    outcrops.append(plain("crag%d_step" % n, [x + w * 0.35, -3.0, z + d * 0.45], [w * 0.6, h * 0.55 + 3.0, d * 0.7], DARK_STONE, on_map=False))
    if n % 2 == 0:
        outcrops.append(plain("crag%d_top" % n, [x - w * 0.2, h - 2.5, z - d * 0.1], [w * 0.45, h * 0.3 + 2.1, d * 0.5], "#8a887e", on_map=False, footing=False))
taken = [(x, z, max(w, d) * 0.8) for x, z, w, h, d in [(-14, -8, 13, 9, 8), (6, 4, 9, 7, 11), (20, -16, 7, 5.5, 7), (-22, 18, 8, 6, 6), (-2, -22, 6, 11, 5), (14, 22, 10, 4.5, 6)]]
crags["buildings"] = outcrops + rocks(rng, 12, 1.0, 3.6, [STONE, DARK_STONE, "#868478"], clear=taken)
for n in range(4):      # the cairn: a pile of four stones, each smaller than the one under it
    s = 1.8 - n * 0.4
    crags["buildings"].append(plain("cairn%d" % n, [30, n * 0.55 - 0.3, 30], [s, 0.6 + (0.3 if n == 0 else 0), s], "#8f8d83", on_map=False, footing=n == 0))
crags["scatter"] = [{"kind": "tree", "count": 2, "area": [-38, -38, 38, 38], "gap": 20, "height": [3, 4.5], "seed": 5,
                     "clear": [[x, z, r + 2] for x, z, r in taken],
                     "models": [{"model": "models/tree_pine.glb", "leaves": ["#3a5238"], "width": 1.3}]}]
crags["entities"] = []
save("crags", crags)

# --- forestry: a plantation of pines in a dark close stand, a ride cut through it, stacked timber ---
forestry = dict(OPEN, name="Forestry", rough=3.5, ground_color="#3f5136", verge_color="#4a5a3a", map_color="#3d5c3e")
forestry["paint"] = [
    {"pos": [0, 0, 8], "size": [84, 0, 7], "color": "#5e5a44"},        # the ride: a rutted track east to west
    {"pos": [0, 0, 6.6], "size": [84, 0, 0.8], "color": "#4a4636"},
    {"pos": [0, 0, 9.4], "size": [84, 0, 0.8], "color": "#4a4636"},
    {"pos": [-24, 0, 17], "size": [16, 0, 10], "color": "#5e5a44"},    # the landing, where timber is stacked
]
forestry["buildings"] = []
for n, (x, z) in enumerate([(-28, 17.5), (-20, 17.5)]):                  # stacks of logs, three rows high
    for row in range(3):
        forestry["buildings"].append(plain("logs%d_%d" % (n, row), [x, row * 0.8, z], [6.0, 0.8, 3.0 - row * 0.8], "#7a5a3a" if row % 2 == 0 else "#6b4c30",
                                           on_map=False, footing=row == 0))
forestry["buildings"].append(plain("stump0", [-12, 0, 19], [0.9, 0.5, 0.9], "#6b5038", on_map=False))
forestry["buildings"].append(plain("stump1", [-9, 0, 16], [0.8, 0.4, 0.8], "#6b5038", on_map=False))
forestry["scatter"] = [
    {"kind": "tree", "count": 60, "area": [-41, -41, 41, 2], "gap": 4.6, "height": [10, 15], "seed": 11,
     "models": [{"model": "models/tree_pine.glb", "leaves": ["#22452f", "#274c33", "#1f3f2c"]},
                {"model": "models/tree_pine.glb", "leaves": ["#274c33", "#2b5236"], "width": 0.9}]},
    {"kind": "tree", "count": 34, "area": [-41, 14, 41, 41], "gap": 4.6, "height": [9, 14], "seed": 12, "clear": [[-24, 17, 12]],
     "models": [{"model": "models/tree_pine.glb", "leaves": ["#22452f", "#274c33", "#1f3f2c"]}]},
]
forestry["entities"] = [{"id": "base:plank", "pos": [-15, 0.3, 21]}, {"id": "base:plank", "pos": [-14, 0.3, 22.2], "yaw": 30}, {"id": "base:barrel", "pos": [-31, 0.5, 22]}]
save("forestry", forestry)

# --- the reservoir: open water over a bare bed (the map's "waters" says how high it stands) ---
WET = dict(OPEN, road_speed=11, rough=0.0, nav=False, roadside=False, ground_color="#77735f", verge_color="#77735f", map_color="#77735f")
reservoir = dict(WET, name="Reservoir", rough=1.2)
save("reservoir", reservoir)

# The dam's crest is the south side of these two (the map never turns them): the road runs
# along it, and the bank falls away north into the water. A wall keeps cars out of it.
def parapet(z, name="parapet"):
    return [plain(name, [0, 0, z], [100, 1.0, 0.5], CONCRETE, on_map=False),
            plain(name + "_cope", [0, 1.0, z], [100, 0.15, 0.7], "#b0aea4", on_map=False, footing=False)]

reservoir_dam = dict(WET, name="Reservoir, behind the dam")
reservoir_dam["paint"] = [{"pos": [0, 0, 34], "size": [100, 0, 16], "color": "#8a887c"}]      # stone pitching on the wet face
reservoir_dam["buildings"] = parapet(EDGE - 0.6)
save("reservoir_dam", reservoir_dam)

# ...and the middle one has the draw-off tower, standing in the water, and the footbridge out
# to it. The bank here falls 20 m from the crest (z = 50) to the bed (z = -50). A building's
# height in a block file is measured from the ground where it stands, so anything that has
# to be level with the crest needs to know how far below the crest that ground is: face().
def face(z):
    """How far below the crest the wet face of the dam is, z metres from the block's middle
    (the map's ramp between two junctions 20 m apart in height; see _ramp() in core/city.gd)."""
    t = min(1.0, max(0.0, (z + 50 - 7) / 86.0))
    t = 1.0 - t
    q = 0.14
    r = t * t / (2 * q * (1 - q)) if t < q else (1 - (1 - t) ** 2 / (2 * q * (1 - q)) if t > 1 - q else (t - q * 0.5) / (1 - q))
    return 20.0 * r

tower = dict(WET, name="Reservoir, the draw-off tower")
tower["paint"] = list(reservoir_dam["paint"])
TOWER_Z = 6.0
DECK = 0.45                      # the footbridge's deck is this far above the crest
bridge_from, bridge_to = EDGE - 1.2, TOWER_Z + 3.0
mid = (bridge_from + bridge_to) / 2
length = bridge_from - bridge_to
# (the parapet has a gap for the bridge: two lengths instead of one)
tower["buildings"] = [
    plain("parapet_w", [-26.5, 0, EDGE - 0.6], [47, 1.0, 0.5], CONCRETE, on_map=False),
    plain("parapet_e", [26.5, 0, EDGE - 0.6], [47, 1.0, 0.5], CONCRETE, on_map=False),
    plain("tower", [0, -3.0, TOWER_Z], [7, 3.0 + face(TOWER_Z) + 6.5, 7], CONCRETE, pad=True),      # from under the bed to 6.5 m above the crest
    plain("tower_cap", [0, face(TOWER_Z) + 6.5, TOWER_Z], [8.2, 0.5, 8.2], "#6f6d66", on_map=False, footing=False),
    plain("tower_house", [0, face(TOWER_Z) + 7.0, TOWER_Z], [4.5, 2.6, 4.5], "#8a4a3a", on_map=False, footing=False),
    plain("bridge", [0, face(mid) + DECK - 0.4, mid], [2.4, 0.4, length], "#8f8d84", on_map=False, footing=False),
    plain("bridge_rail_w", [-1.15, face(mid) + DECK, mid], [0.1, 1.05, length], "#3f4a4f", on_map=False, footing=False),
    plain("bridge_rail_e", [1.15, face(mid) + DECK, mid], [0.1, 1.05, length], "#3f4a4f", on_map=False, footing=False),
    plain("bridge_step", [0, -0.6, EDGE - 0.7], [2.4, 0.6 + DECK * 0.5, 1.4], "#8f8d84", on_map=False),
]
for n, z in enumerate([bridge_to + length / 3, bridge_to + 2 * length / 3]):      # two piers under the bridge
    tower["buildings"].append(plain("pier%d" % n, [0, -2.0, z], [1.2, 2.0 + face(z) + DECK - 0.4, 1.2], CONCRETE, on_map=False))
save("reservoir_tower", tower)

# --- the dam's dry side: a grassed bank falling south from the crest ---
DRY = dict(OPEN, road_speed=11, rough=0.0, roadside=False, ground_color="#5f7a48", verge_color="#5f7a48", map_color="#7d9a5e")
bank = dict(DRY, name="Dam, the bank")
bank["paint"] = [
    {"pos": [0, 0, -14], "size": [100, 0, 2.2], "color": "#8f8a76"},      # a berm path a third of the way down
    {"pos": [0, 0, 16], "size": [100, 0, 2.2], "color": "#8f8a76"},       # and another
]
bank["buildings"] = parapet(-EDGE + 0.6)
save("dam_bank", bank)

# ...and the middle of it: the overflow, a concrete chute straight down the bank from a
# notch in the crest wall, and the valve house at the foot with its pipe run.
outfall = dict(DRY, name="Dam, the overflow and the valve house")
CHUTE_X, CHUTE_W = -20.0, 12.0
outfall["paint"] = [
    {"pos": [CHUTE_X, 0, 2], "size": [CHUTE_W, 0, 88], "color": "#a3a197"},
    {"pos": [CHUTE_X, 0, 2], "size": [CHUTE_W - 5, 0, 88], "color": "#6f7f84"},      # a little water always runs down it
    {"pos": [CHUTE_X, 0, 43], "size": [CHUTE_W + 8, 0, 9], "color": "#55676c"},      # the stilling pool at the foot
    {"pos": [-55 + 50 + 34, 0, -14], "size": [66, 0, 2.2], "color": "#8f8a76"},      # the berm paths, east of the chute
    {"pos": [-55 + 50 + 34, 0, 16], "size": [66, 0, 2.2], "color": "#8f8a76"},
    {"pos": [22, 0, 30], "size": [22, 0, 16], "color": "#8a887c"},                   # the valve house's yard
]
outfall["buildings"] = [
    plain("parapet_w", [-38, 0, -EDGE + 0.6], [24, 1.0, 0.5], CONCRETE, on_map=False),
    plain("parapet_e", [18, 0, -EDGE + 0.6], [64, 1.0, 0.5], CONCRETE, on_map=False),
    plain("weir", [CHUTE_X, 0, -EDGE + 0.6], [CHUTE_W, 0.35, 0.9], "#8a887c", on_map=False),      # the notch: a low sill the overflow runs over
    plain("chute_w", [CHUTE_X - CHUTE_W / 2, 0, 2], [0.5, 1.3, 86], CONCRETE, on_map=False),
    plain("chute_e", [CHUTE_X + CHUTE_W / 2, 0, 2], [0.5, 1.3, 86], CONCRETE, on_map=False),
    {"id": "valve_house", "pos": [22, 0, 30], "size": [11, 5.5, 7], "color": "#8a4a3a", "roof": "pitched", "roof_color": "#4a4f57", "door": "south", "window_spacing": 3.5},
    plain("pipe", [22, 0.3, 40.5], [1.4, 1.4, 14], "#3f5a4a", on_map=False, footing=False),
    plain("pipe_block", [22, 0, 46.5], [3, 2.2, 2], CONCRETE, on_map=False),
]
outfall["entities"] = [{"id": "base:barrel", "pos": [14.5, 0.5, 33]}, {"id": "base:crate", "pos": [29.5, 0.55, 33]}, {"id": "base:cone", "pos": [16, 0.3, 36]}]
save("dam_outfall", outfall)

# --- the summit: the highest ground on the map, level, with the mast and its compound ---
# The road loops round all four sides. The mast is a concrete shaft in three lifts with a
# gallery at each change, and a steel aerial on top: about 100 m in all.
summit = dict(OPEN, name="Summit", rough=0.0, road_speed=9, ground_color="#6c6b55", verge_color="#6c6b55", map_color="#8f8d78")
summit["paint"] = [
    {"pos": [0, 0, 0], "size": [44, 0, 44], "color": "#7f7d70"},         # the compound's gravel
    {"pos": [0, 0, 33], "size": [9, 0, 22], "color": "#4a4a4d"},         # the way in, from the south side
    {"pos": [24, 0, 33], "size": [30, 0, 12], "color": "#4a4a4d"},       # a few places to leave a car
] + [{"pos": [12 + n * 3.0, 0, 33], "size": [0.2, 0, 5.2], "color": WHITE} for n in range(9)]
summit["buildings"] = [
    plain("mast", [0, 0, 0], [7, 42, 7], CONCRETE, pad=True),
    plain("mast_gallery", [0, 42, 0], [10.5, 1.2, 10.5], "#77756e", footing=False, on_map=False),
    plain("mast_mid", [0, 43.2, 0], [4.6, 27, 4.6], "#a6a49a", footing=False, on_map=False),
    plain("mast_gallery2", [0, 70.2, 0], [7, 1.0, 7], "#77756e", footing=False, on_map=False),
    plain("mast_top", [0, 71.2, 0], [2.4, 12, 2.4], "#b0aea4", footing=False, on_map=False),
    plain("aerial", [0, 83.2, 0], [0.7, 9, 0.7], "#b5452f", footing=False, on_map=False),
    plain("aerial2", [0, 92.2, 0], [0.7, 8, 0.7], "#d8d8d0", footing=False, on_map=False),
    {"id": "station", "pos": [-12, 0, 8], "size": [10, 4.2, 14], "color": "#8f8d84", "roof": "flat", "door": "south", "window_spacing": 3.5},
    plain("generator", [11, 0, 10], [5, 2.4, 3], "#4f5a4a", on_map=False),
    plain("trig", [30, 0, -30], [0.7, 1.3, 0.7], "#c8c6ba", on_map=False),      # the pillar at the very top, outside the fence
]
for n in range(4):      # dishes on the first gallery, one a side
    dx, dz = [(0, 1), (1, 0), (0, -1), (-1, 0)][n]
    summit["buildings"].append(plain("dish%d" % n, [dx * 4.2, 44.2, dz * 4.2], [2.6 if dx == 0 else 0.5, 2.6, 2.6 if dz == 0 else 0.5], "#d0cec4", footing=False, on_map=False))
FENCE = "#565c5c"
half = 22.0
summit["buildings"] += [
    plain("fence_n", [0, 0, -half], [2 * half, 2.2, 0.12], FENCE, on_map=False),
    plain("fence_w", [-half, 0, 0], [0.12, 2.2, 2 * half], FENCE, on_map=False),
    plain("fence_e", [half, 0, 0], [0.12, 2.2, 2 * half], FENCE, on_map=False),
    plain("fence_sw", [-13.25, 0, half], [17.5, 2.2, 0.12], FENCE, on_map=False),
    plain("fence_se", [13.25, 0, half], [17.5, 2.2, 0.12], FENCE, on_map=False),      # (the gate between them stands open)
]
summit["street_things"] = [["base:bench", 30, -24, 180], ["base:bench", 34, -30, 270], ["base:sign", 6.5, 40, 0], ["base:bin", 9, 27, 0]]
summit["entities"] = [
    {"id": "base:pickup", "pos": [15, 0.35, 33], "yaw": 0, "color": "#c9c6b8"},
    {"id": "base:crate", "pos": [8, 0.55, 13]}, {"id": "base:barrel", "pos": [14.5, 0.5, 12.5]},
    {"id": "base:cone", "pos": [4, 0.3, 24]}, {"id": "base:cone", "pos": [-4, 0.3, 24]},
]
save("summit", summit)

# --- the viewpoint: a lay-by on the north side, where the road is, and the hillside below it ---
view = dict(OPEN, name="Viewpoint", rough=3.0, ground_color="#6f6e4a", verge_color="#6f6e4a", map_color="#8a8a5c")
view["paint"] = [
    {"pos": [0, 0, -35], "size": [62, 0, 13], "color": "#4a4a4d"},
] + [{"pos": [-24 + n * 3.0, 0, -31.5], "size": [0.2, 0, 5.4], "color": WHITE} for n in range(17)] + [
    {"pos": [0, 0, -24.5], "size": [40, 0, 5], "color": "#8f8a76"},      # a path along the wall
] + [p for p in patches(random.Random(763), 12, [HEATHER, BRACKEN, HEATHER, PEAT], reach=30) if p["pos"][2] - p["size"][2] / 2 > -18]
view["buildings"] = [
    plain("wall", [0, 0, -21.5], [44, 0.9, 0.7], WALL, on_map=False),
    plain("plinth", [0, 0, -23.5], [1.6, 1.0, 1.6], "#8f8d84", on_map=False),          # a table of what can be seen from here
    plain("plinth_top", [0, 1.0, -23.5], [1.9, 0.12, 1.9], "#b08d57", on_map=False, footing=False),
] + rocks(random.Random(764), 5, 1.2, 2.8, [STONE, DARK_STONE], reach=34, clear=[(0, -30, 34)])
view["street_things"] = [["base:bench", -10, -23.6, 0], ["base:bench", 10, -23.6, 0], ["base:bin", -18, -27, 0], ["base:sign", 31.5, -39, 180]]
view["entities"] = [
    {"id": "base:sedan", "pos": [-19.5, 0.35, -31.5], "yaw": 0, "color": "#2f4f6b"},
    {"id": "base:pickup", "pos": [7.5, 0.35, -31.5], "yaw": 180, "color": "#7a3b3b"},
    {"id": "base:trash_can", "pos": [20, 0.4, -26.5]},
]
view["scatter"] = [{"kind": "tree", "count": 3, "area": [-38, 0, 38, 38], "gap": 14, "height": [3, 5.5], "seed": 3,
                    "models": [{"model": "models/tree_pine.glb", "leaves": ["#3a5238", "#44583a"], "width": 1.3}]}]
save("viewpoint", view)
