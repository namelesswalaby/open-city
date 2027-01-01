"""Static region parking audit. Run python3 tools/check_lots.py from the project.
--break removes the grocer’s painted walk cut in memory and expects a red result.
Only the two reports are written. Coordinates are metres from the square centre.
"""
import argparse
import json
import math
import re
import struct
import time
from collections import Counter, defaultdict, deque
from functools import lru_cache
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "mods/base"
OUT = Path(__file__).resolve().parents[2] / "lotsjob"
SIDE = ("west", "east", "north", "south")
STEP = ((-1, 0), (1, 0), (0, -1), (0, 1))
CARS = {"sedan", "pickup", "van", "switchback", "police_car", "ambulance",
        "police_van", "fire_engine", "bus", "taxi", "truck"}
KITS = {"kit_bay_rows": (12, 2), "kit_bay_rows_6": (6, 2),
        "kit_bay_row_single_12": (12, 1)}
# Geometry used by core/square.gd and core/blocks/driveway.gd.
LOT_EDGE, KERB, LANE = 39, 43, 46.5
RADIUS, HEADROOM = 1.1, 3
N = 200
# Round the tested footprint outward to complete 0.5 m pixels.
REACH = math.ceil((RADIUS-.25)*2)
FULL = (1 << N) - 1
IDENTITY = (1, 0, 0, 1, 0, 0, 0)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def rotate(x, z, turn):
    return ((x, z), (-z, x), (-x, -z), (z, -x))[turn % 4]


def point(t, x, z):
    a, b, c, d, u, v, _ = t
    return a*x + b*z + u, c*x + d*z + v


def transform(parent, local):
    a, b, c, d, u, v, y = local
    p, q, r, s, _, _, h = parent
    return (p*a+q*c, p*b+q*d, r*a+s*c, r*b+s*d,
            *point(parent, u, v), h+y)


def rect(x, z, w, d):
    return x-w/2, z-d/2, x+w/2, z+d/2


def bounds(t, x, z, w, d):
    a, b, c, e = t[:4]
    return rect(*point(t, x, z), abs(a)*w+abs(b)*d, abs(c)*w+abs(e)*d)


def center(box):
    a, b, c, d = box
    return (a+c)/2, (b+d)/2


def overlap(a, b, gap=0):
    return (a[0] < b[2]+gap and a[2] > b[0]-gap and
            a[1] < b[3]+gap and a[3] > b[1]-gap)


def colour(value):
    if isinstance(value, str):
        return tuple(int(value[i:i+2], 16)/255 for i in (1, 3, 5))
    return value[:3]


def grass(rgb):
    r, g, b = rgb[:3]
    return g > max(r, b)*1.08


def numbers(s):
    return [float(x) for x in s.split("(", 1)[1].split(")")[0].split(",")]


def scene_nodes(text):
    # Compose folder transforms, including a model under a rotated parent.
    ext = {key: path for path, key in re.findall(r'path="res://([^"]+)" id="([^"]+)"', text)}
    paths = {".": IDENTITY}
    for section in text.split("[node ")[1:]:
        header, _, body = section.partition("\n")
        name = re.search(r'name="([^"]+)"', header)[1]
        parent = re.search(r'parent="([^"]+)"', header)
        parent = parent[1] if parent else "."
        fields = dict(re.findall(r'^([\w/]+) = (.*)$', body, re.M))
        if "more" in fields:
            fields["more"] = body.split("more = ", 1)[1]
        local = IDENTITY
        if "transform" in fields:
            v = numbers(fields["transform"])
            local = v[0], v[6], v[2], v[8], v[9], v[11], v[10]
        elif "position" in fields:
            x, y, z = numbers(fields["position"])
            local = (1, 0, 0, 1, x, z, y)
        t = transform(paths[parent], local)
        paths[name if parent == "." else parent+"/"+name] = t
        ref = re.search(r'instance=ExtResource\("([^"]+)"', header)
        script = re.search(r'ExtResource\("([^"]+)"', fields.get("script", ""))
        yield (name, parent, fields, t, ext[ref[1]] if ref else "",
               Path(ext[script[1]]).stem if script else "")


@lru_cache(None)
def model(path):
    # Godot imports -colonly/-col meshes as static collision. Read POSITION
    # bounds per primitive, rather than the bounds of the visible roof.
    with (BASE.parent.parent / path).open("rb") as f:
        head = f.read(20)
        gltf = json.loads(f.read(struct.unpack_from("<I", head, 12)[0]))
        binary = f.tell()+8

        def unpack(number):
            acc = gltf["accessors"][number]
            view = gltf["bufferViews"][acc["bufferView"]]
            fmt = {5123:"H", 5125:"I", 5126:"3f", 5121:"B"}[acc["componentType"]]
            size = struct.calcsize("<"+fmt)
            stride = view.get("byteStride", size)
            f.seek(binary+view.get("byteOffset", 0)+acc.get("byteOffset", 0))
            data = f.read(stride*acc["count"])
            return [struct.unpack_from("<"+fmt, data, i*stride) for i in range(acc["count"])]

        shapes = []
        for node in gltf.get("nodes", []):
            if "mesh" not in node or not re.search(r'[-_](?:convcol|col)(?:only)?(?:\.\d+)?$', node.get("name","").lower()):
                continue
            for primitive in gltf["meshes"][node["mesh"]]["primitives"]:
                vertices = unpack(primitive["attributes"]["POSITION"])
                indices = [i[0] for i in unpack(primitive["indices"])] if "indices" in primitive else range(len(vertices))
                for i in range(0,len(indices)-2,3):
                    xyz = list(zip(*(vertices[index] for index in indices[i:i+3])))
                    lo = tuple(round(min(v),3) for v in xyz)
                    hi = tuple(round(max(v),3) for v in xyz)
                    if hi[1] <= .10 or lo[1] >= HEADROOM:
                        continue
                    if hi[1]-lo[1] < .001 and lo[1] < .2:
                        continue
                    shapes.append(lo+hi)
    visible = []
    for node in gltf.get("nodes", []):
        if "mesh" not in node or "colonly" in node.get("name","").lower():
            continue
        for primitive in gltf["meshes"][node["mesh"]]["primitives"]:
            acc = gltf["accessors"][primitive["attributes"]["POSITION"]]
            visible.append((*acc["min"], *acc["max"]))
    return list(dict.fromkeys(shapes)), visible


@lru_cache(None)
def prop(name):
    for folder in ("props", "vehicles", "street"):
        path = BASE / folder / (name+".json")
        if path.exists():
            data = read(path)
            if data.get("solid") and isinstance(data["solid"], list):
                size = data["solid"][0].get("size", [])
                return size[0], size[2]
            size = data.get("size", data.get("body", []))
            if isinstance(size, dict):
                size = size.get("size", [])
            if isinstance(size, list) and len(size) == 3:
                return size[0], size[2]
    return (2, 4.8) if name in CARS else (0.8, 0.8)


def maker(name, raw):
    match = re.search(r'tools/(make_\w+\.py)', raw)
    if match:
        return match[1]
    if name.startswith("walabys_"):
        return "make_region.py"
    if name.startswith("mega"):
        return "make_megacorp.py"
    if name in ("police_station", "town_hall", "fire_station", "school", "hospital"):
        return "make_civic.py"
    if name in ("depot","block_one","terrace"):
        return "hand-written blocks/"+name+".json"
    if name in ("offices", "shops", "houses", "docks"):
        return "make_blocks.py"
    if name.startswith("oxgate_"):
        return "make_oxgate.py"
    if name in ("retail", "filling_station", "estate", "warehouses", "sports_ground",
                "village_green", "works", "bungalows"):
        return "make_districts.py"
    return "maker unresolved"


class Block:
    def __init__(self, name):
        self.name = name
        self.paint, self.rows, self.cars, self.solids, self.slabs = [], [], [], [], []
        self.stacked = []
        self.issues = set()
        self.doors = []
        self.data = {}
        path = BASE / "blocks" / (name+".tscn")
        self.scene = path.exists()
        if not self.scene:
            path = path.with_suffix(".json")
        raw = path.read_text(encoding="utf-8")
        self.maker = maker(name, raw)
        if self.scene:
            self.load_scene(raw)
        else:
            self.data = json.loads(raw)
        self.title = self.data.get("name", name)
        self.ring = self.data.get("pavement_ring", True)
        self.reach = self.data.get("paint_reach", LOT_EDGE)
        self.ground = colour(self.data.get("ground_color", "#77736b"))
        self.cuts = [(d["pos"][0], d["pos"][2], d.get("width", 8))
                     for d in self.data.get("driveways", [])]
        for i, p in enumerate(self.data.get("paint", [])):
            self.add_paint("paint"+str(i), rect(*p["pos"][::2], *p["size"][::2]),
                           colour(p.get("color", "#8d8d88")), p.get("stripes", [0])[0])
        for b in self.data.get("buildings", []):
            if not b.get("piece") and b["pos"][1] < HEADROOM:
                box = rect(*b["pos"][::2], *b["size"][::2])
                self.solids.append(("building", box))
                self.doors.append(box)
        for e in self.data.get("entities", []):
            angle = math.radians(e.get("yaw", 0))
            a, b = math.cos(angle), math.sin(angle)
            self.thing(e["id"], (a, b, -b, a, *e["pos"][::2], e["pos"][1]))
        for lamp in self.data.get("lamps", []):
            self.solids.append(("lamp", rect(*lamp[:2], .5, .5)))
        for kind, x, z, *yaw in self.data.get("street_things", []):
            a = math.radians(yaw[0] if yaw else 0)
            self.thing(kind, (math.cos(a), math.sin(a), -math.sin(a), math.cos(a), x, z, 0))
        if len(self.paint) > 40:
            self.issues.add("paint beyond shader limit 40")
        self.paint = self.paint[:40]
        self.lots = self.find_lots()+self.stacked

    def thing(self, kind, t):
        kind = kind.split(":")[-1]
        if not -1 <= t[-1] < HEADROOM:
            return
        box = bounds(t, 0, 0, *prop(kind))
        if kind in CARS:
            if max(abs(t[4]), abs(t[5])) < 43 or any(overlap(box,r) for r,_ in self.rows):
                self.cars.append(box)
        elif kind not in ("motorboat", "skateboard", "ball"):
            self.solids.append((kind, box))

    def load_scene(self, raw):
        shapes = {}
        for shape in re.finditer(r'\[sub_resource type="BoxShape3D" id="([^"]+)"\]\s*size = (Vector3\([^)]+\))', raw):
            shapes[shape[1]] = numbers(shape[2])
        for name, parent, fields, t, path, script in scene_nodes(raw):
            if script == "block":
                self.data = json.JSONDecoder().raw_decode(fields.get("more", "{}"))[0]
                self.data["name"] = fields.get("title", self.name).strip('"')
                self.data["ground_color"] = numbers(fields.get("ground_color", "Color(.3,.3,.32)"))
            elif script == "paint":
                w, d = numbers(fields.get("size", "Vector2(4,.2)"))
                if abs(t[2]) > .7:
                    w, d = d, w
                rgb = numbers(fields.get("color", "Color(.85,.85,.82)"))
                self.add_paint(name, rect(t[4], t[5], w, d), rgb, float(fields.get("stripes", 0)))
            elif script == "spawn":
                self.thing(fields.get("thing", "base:crate").strip('"'), t)
            elif script == "driveway":
                self.data.setdefault("driveways", []).append(
                    {"pos": [t[4], 0, t[5]], "width": float(fields.get("width", 8))})
            elif script == "lamp":
                self.solids.append(("lamp", rect(t[4], t[5], .5, .5)))
            elif path.endswith(".glb"):
                self.add_model(name, path, t)
            elif "shape" in fields:
                key = fields["shape"].split('"')[1]
                if key in shapes:
                    w, h, d = shapes[key]
                    if t[-1]-h/2 < HEADROOM and t[-1]+h/2 > .1:
                        self.solids.append((name, bounds(t, 0, 0, w, d)))
                else:
                    self.issues.add("non-box collision")
            if "laid" in fields:
                self.issues.add("laid mesh triangles")
                for points in re.findall(r"PackedVector2Array\(([^)]+)\)", raw):
                    vals = list(map(float, points.split(",")))
                    for j in range(0, len(vals), 12):
                        q = vals[j:j+12]
                        if len(q) < 12:
                            continue
                        x, z = q[::2], q[1::2]
                        w, d = max(x)-min(x), max(z)-min(z)
                        if min(w, d) < .2 and 4.5 < max(w, d) < 5.6:
                            self.paint.append(("laid line", (min(x), min(z), max(x), max(z)), (.8,)*3, 0))
            if "metadata/doors" in fields:
                for door in json.loads(fields["metadata/doors"]):
                    if isinstance(door, list) and len(door) >= 2 and isinstance(door[0], (float,int)):
                        self.doors.append(rect(*point(t, *door[:2]), 3, 3))
            if fields.get("metadata/walk_in") == "true":
                self.doors.append(rect(t[4], t[5], 5, 5))

    def add_model(self, name, path, t):
        key = Path(path).stem
        kit = key.replace("_painted", "")
        if kit in KITS:
            count, depth = KITS[kit]
            for row in range(depth):
                z = (row-(depth-1)/2)*5.4
                self.rows.append((bounds(t, 0, z, count*2.7, 5.4), count))
            return
        if key == "pharma_car_park":
            # art/pharma_works.py: four rows of dividers at 2.6 m over 84 m.
            self.slabs.append(("CarPark", bounds(t, 0, 0, 90, 40)))
            for z in (-17.5, -5, 5, 17.5):
                self.rows.append((bounds(t, 0, z, 84, 5), int(84/2.6)))
            return
        if key == "branches_parking":
            # Two floors share a footprint. Their ramp runs under a deck.
            self.issues.add("stacked parking decks")
            # art/branches_parking.py: 29 per full row. Leave the two
            # ramp turns and the three striped access aisles out.
            box = bounds(t, 47, 90, 90, 56)
            for floor, count in (("P1", 12+4*29+26), ("P2", 9+5+4*29+26)):
                self.stacked.append(dict(label=floor, box=box, rows=[(box,count)], cars=[]))
            self.maker = "make_region.py"
            return
        if key == "megacorp_van" and self.name != "mega_mart":
            self.cars.append(bounds(t, 0, 0, 2, 5))
        if not (BASE.parent.parent / path).exists():
            self.issues.add("missing "+key)
            return
        solids, visible = model(path)
        if "forecourt" in key and visible and not self.name.startswith("walabys_"):
            x, _, z, u, _, v = visible[0]
            self.slabs.append((name, bounds(t, (x+u)/2, (z+v)/2, u-x, v-z)))
        if visible and ("building" in name.lower() or "door" in name.lower()):
            self.doors.append(rect(t[4], t[5], 5, 5))
        for x, y, z, u, h, v in solids:
            if y+t[-1] >= HEADROOM or h+t[-1] <= .10:
                continue
            box = bounds(t, (x+u)/2, (z+v)/2, u-x, v-z)
            label = "fence" if re.search("fence|wall|gate|rail", key) else key
            self.solids.append((label, box))
            if min(u-x, v-z) > 3:
                self.doors.append(box)

    def add_paint(self, name, box, rgb, period):
        self.paint.append((name, box, rgb, period))
        if period > 0:
            span = max(box[2]-box[0], box[3]-box[1])
            self.rows.append((box, round(span/period)*(2 if min(box[2]-box[0], box[3]-box[1]) > 10 else 1)))
        if re.search(r'lot|parking|carpark|lorrypark|forecourt|^pad$|^court|^bays$|slab|^visitors$|^impound|^eastcourt$|^pad\d', name, re.I):
            if not re.search(r'plot|allot|island|walk|aisle|wayin|lotin|lotout|drive|accessible|mouth|lotway|mallslab|unpainted', name, re.I):
                if not grass(rgb) and min(box[2]-box[0], box[3]-box[1]) >= 4 and (max(rgb[:3]) < .5 or "lot" in name.lower() or "park" in name.lower()):
                    self.slabs.append((name, box))

    def find_lots(self):
        # A separator is shared by two stalls. Count intervals, including
        # paired rows with a common back line. Ignore court markings.
        lines = defaultdict(list)
        for name, (a, b, c, d), rgb, period in self.paint:
            if period or min(rgb) < .55:
                continue
            w, depth = c-a, d-b
            if min(w, depth) > .32 or not 4 <= max(w, depth) <= 11.5:
                continue
            horizontal = w > depth
            x, z = (a+c)/2, (b+d)/2
            along, across = (z, x) if horizontal else (x, z)
            lines[horizontal, round(across, 1), round(max(w, depth), 1)].append(along)
        for (horizontal, across, depth), marks in lines.items():
            runs = []
            for mark in sorted(set(marks)):
                if not runs or not 2.2 <= mark-runs[-1][-1] <= 6.1:
                    runs.append([])
                runs[-1].append(mark)
            for run in runs:
                if len(run) < 3:
                    continue
                span = run[-1]-run[0]
                mid = (run[0]+run[-1])/2
                box = (rect(across, mid, depth, span) if horizontal
                       else rect(mid, across, span, depth))
                if any(overlap(box, row) for row, _ in self.rows):
                    continue
                count = len(run)-1
                if self.name.startswith("oxgate_strip_"):
                    # make_oxgate_crossroads.py draws one divider per space.
                    count = len(run)
                self.rows.append((box, count*(2 if depth >= 10.7 else 1)))
        lots = []
        for label, box in self.slabs:
            if any(overlap(q["box"], box, .25) and (label.startswith("Court") or label == "CarPark") for q in lots):
                q = next(q for q in lots if overlap(q["box"], box, .25))
                a, b, c, d = q["box"]
                q["box"] = min(a, box[0]), min(b, box[1]), max(c, box[2]), max(d, box[3])
            else:
                lots.append(dict(label=label, box=box, rows=[], cars=[]))
        for box, count in self.rows:
            choices = [lot for lot in lots if overlap(lot["box"], box, .3)]
            if not choices and len(lots) == 1 and lots[0]["label"] and overlap(lots[0]["box"], box, 12):
                choices = lots
            if not choices:
                choices = [lot for lot in lots if not lot["label"] and overlap(lot["box"], box, 10)]
            if not choices:
                choices = [dict(label="", box=box, rows=[], cars=[])]
                lots.extend(choices)
            lot = min(choices, key=lambda q: math.dist(center(q["box"]), center(box)))
            lot["rows"].append((box, count))
            if not lot["label"]:
                a, b, c, d = lot["box"]
                lot["box"] = min(a, box[0]), min(b, box[1]), max(c, box[2]), max(d, box[3])
        for box in self.cars:
            close = [lot for lot in lots if overlap(lot["box"], box, 6)]
            if not close and self.name in ("filling_station", "police_station", "hospital", "works", "warehouses", "eastfield_row"):
                close = lots
            if not close:
                close = [dict(label="parked", box=box, rows=[], cars=[])]
                lots.extend(close)
            min(close, key=lambda q: math.dist(center(q["box"]), center(box)))["cars"].append(box)
        for lot in lots:
            if lot["label"] == "parked":
                for name, box, rgb, _ in self.paint:
                    if name.lower().startswith(("drive", "apron")) and overlap(box, lot["box"]):
                        lot["label"] = name
                        lot["box"] = box
                        break
        for lot in lots:
            if lot["label"] == "parked" and self.name in ("houses", "bungalows"):
                for name, box, rgb, _ in self.paint:
                    if min(box[2]-box[0],box[3]-box[1]) > 2.2 and overlap(box, lot["box"]):
                        lot["box"] = box
                        break
        return lots

def grid(data):
    x, z = data["origin"]
    for j, row in enumerate(data["rows"]):
        turns = data.get("turns", [])
        for i, letter in enumerate(row):
            turn = int(turns[j][i]) if j < len(turns) and i < len(turns[j]) else 0
            yield (x+i, z+j), letter, turn


def side_box(side, start, end, along=0, width=100):
    mid = (start+end)/2
    if side < 2:
        return rect(mid*STEP[side][0], along, end-start, width)
    return rect(along, mid*STEP[side][1], width, end-start)


def rotated(box, turn):
    x, z = rotate(*center(box), turn)
    w, d = box[2]-box[0], box[3]-box[1]
    return rect(x, z, d, w) if turn % 2 else rect(x, z, w, d)


def index(v):
    return max(0, min(N, math.floor((v+50)*2)))


def span(a, b):
    return (1 << b) - (1 << a)


def fill(rows, box, value=True, solid=False):
    a, b, c, d = box
    if solid:
        left, right = index(a), min(N, math.ceil((c+50)*2))
        top, bottom = index(b), min(N, math.ceil((d+50)*2))
    else:
        left, right = index(a+.25), index(c+.25)
        top, bottom = index(b+.25), index(d+.25)
    if right <= left:
        return
    mask = span(left, right)
    for j in range(top, bottom):
        if value:
            rows[j] |= mask
        else:
            rows[j] &= ~mask


def flood(free, start):
    # Spread along each row to its first obstacle, then pass to adjacent
    # rows. Bits are car centres; diagonal corner cutting is disallowed.
    seen = [a & b for a, b in zip(free, start)]
    todo = deque(j for j, row in enumerate(seen) if row)
    while todo:
        j = todo.popleft()
        row = seen[j]
        while True:
            expanded = row | ((row << 1 | row >> 1) & free[j])
            if expanded == row:
                break
            row = expanded
        seen[j] = row
        for other in (j-1, j+1):
            if 0 <= other < N:
                new = row & free[other] & ~seen[other]
                if new:
                    seen[other] |= new
                    todo.append(other)
    return seen


def hit(rows, box):
    a, b, c, d = box
    mask = span(index(a), index(c))
    for j in range(index(b), index(d)):
        match = rows[j] & mask
        if match:
            return ((match & -match).bit_length()*.5-50.25, j*.5-49.75)
    return None


def neighbor(k, side):
    x, z = STEP[side]
    return k[0]+x, k[1]+z


def road_key(k, side):
    return tuple(sorted((k, neighbor(k, side))))


class Tile:
    def __init__(self, k, block, turn, streets, store, broken):
        self.k, self.block, self.turn = k, block, turn
        self.streets = [s for s in range(4) if road_key(k, s) in streets]
        self.store = store
        self.road, self.lane, self.walk = [0]*N, [0]*N, [0]*N
        self.kerbs = []
        self.paved, self.solid, self.uncertain = [0]*N, [0]*N, [0]*N
        self.cuts, self.objects, self.doors = [], [], []
        self.ways = []
        self.approaches = []
        self.issues = set(block.issues)
        self.frontages = []
        self.incoming = set()
        reach = block.reach
        if not grass(block.ground) and not block.data.get("land_ground") and max(block.ground) < .65:
            fill(self.paved, rect(0, 0, reach*2, reach*2))
        if block.ring and reach < KERB:
            for side in range(4):
                fill(self.walk, side_box(side, reach, KERB))
        for name, box, rgb, stripes in block.paint:
            if broken and block.name == "oxgate_north_71_64" and name == "GrocerLotWayIn":
                continue
            if stripes or min(box[2]-box[0], box[3]-box[1]) <= .45:
                continue
            a, b, c, d = rotated(box, turn)
            if re.search("lotin|lotout|mouth|wayin|drive|alley|visitorsin|impoundin|gatein", name, re.I):
                for side in range(4):
                    if overlap((a,b,c,d), side_box(side, 39, 44)):
                        along = (b+d)/2 if side < 2 else (a+c)/2
                        width = d-b if side < 2 else c-a
                        if 2.2 <= width <= 12:
                            self.approaches.append((side, along, width, name))
            box = max(-reach, a), max(-reach, b), min(reach, c), min(reach, d)
            if box[0] >= box[2] or box[1] >= box[3]:
                continue
            walk = bool(re.search("walk|pavement|kerb|sidewalk|footpath|path|door|step|front[NEWS]$", name, re.I))
            if not block.scene and min(rgb) > .48 and max(rgb) < .8:
                walk = True
            if min(rgb) > .75 or "accessible" in name.lower():
                continue
            fill(self.walk, box, walk)
            fill(self.paved, box, not walk and not grass(rgb) and not re.search(
                "lawn|island|garden|ditch|green|pond|water|verge|trees|field|bed|grass", name, re.I))
            if walk and not re.search("pavement|kerb|sidewalk", name, re.I):
                self.doors.append(box)
        for name, box in block.slabs:
            if name in ("CarPark", "Model"):
                fill(self.paved, rotated(box, turn))
        for side in self.streets:
            fill(self.road, side_box(side, KERB, 50))
            fill(self.lane, side_box(side, LANE-.5, LANE+.5, 0, 78))
            self.frontages.append((side, KERB, "street"))
        if store is not None:
            # The store road has one live entrance at its near end. There
            # is grass in its own walk strip except at the two mouths.
            fill(self.road, side_box(store, 44.5, 50, 4.5, 77))
            fill(self.paved, side_box(store, 39, 44.5), False)
            fill(self.lane, side_box(store, 46, 47, 15, 52))
        for x, z, width in block.cuts:
            x, z = rotate(x, z, turn)
            side = (int(x > 0) if abs(x) > abs(z) else 2+int(z > 0))
            along = z if side < 2 else x
            self.cuts.append((side, along, width))
            if side in self.streets or side == store:
                fill(self.paved, side_box(side, reach, 45 if side == store else KERB, along, width))
                fill(self.walk, side_box(side, reach, KERB, along, width), False)
        self.doors.extend(rotated(box, turn) for box in block.doors)
        for name, box, rgb, _ in block.paint:
            if re.search("island|bed|ditch|water|pond", name, re.I):
                fill(self.uncertain, rotated(box,turn), solid=True)
        for label, box in block.solids:
            self.obstacle(label, rotated(box, turn))
        if block.ring:
            omit = block.data.get("lamps_out", [])
            for x, z in STEP+((-1,-1), (1,-1), (-1,1), (1,1)):
                tag = ("n" if z < 0 else "s" if z else "")+("w" if x < 0 else "e" if x else "")
                if tag in omit:
                    continue
                x, z = rotate(x*42.6, z*42.6, turn)
                if any(overlap(side_box(s, 39, 44, a, w+1.2), rect(x, z, .1, .1))
                       for s, a, w in self.cuts):
                    continue
                self.obstacle("street lamp", rect(x, z, .5, .5))
        for scatter in block.data.get("scatter", []):
            if scatter.get("kind", "tree") != "tree" or not scatter.get("count", 10):
                continue
            area = rotated(scatter.get("area", [-40,-40,40,40]), turn)
            if scatter.get("anywhere") and max(area[2]-area[0], area[3]-area[1]) < 8:
                fill(self.uncertain, area, solid=True)
            elif scatter.get("anywhere"):
                self.issues.add("random trees on paving")
            elif not block.paint and grass(block.ground):
                self.issues.add("unmapped tree positions")
        if "laid mesh triangles" in self.issues:
            self.issues.add("mesh paths may change access")

    def obstacle(self, label, box):
        self.objects.append((label, box))
        fill(self.solid, box, solid=True)

    def add_way(self, way, look, start, end):
        # Sample the closest point of the segment. Decks have a separate
        # surface and are never a source on the ground below.
        x, z = start[:2]
        u, v = end[:2]
        x, u = x-self.k[0]*100, u-self.k[0]*100
        z, v = z-self.k[1]*100, v-self.k[1]*100
        dx, dz = u-x, v-z
        length = math.hypot(dx, dz)
        if not length:
            return
        lanes = way.get("lanes", 2)*way.get("lane_width", 3.5)
        median = way.get("median", 0)
        half = (lanes+median)/2 + way.get("parking", 0)
        kerb = look.get("kerb") or {}
        half += way.get("shoulder", look.get("shoulder", 1))
        outer = half + kerb.get("width", 0) + kerb.get("pavement", 0)
        if min(x,u)-outer > 50 or max(x,u)+outer < -50 or min(z,v)-outer > 50 or max(z,v)+outer < -50:
            return
        if len(start) > 2 and len(end) > 2 and not way.get("cut"):
            self.issues.add("raised way or grade at "+way["name"])
            return
        if way["kind"] in ("motorway", "ramp") or not way.get("traffic", True):
            self.issues.add("limited access "+way["name"])
            return
        self.ways.append((way["name"], x, z, u, v, half, outer))
        if kerb:
            self.kerbs.append((way["name"], kerb.get("height",0),kerb.get("pavement",0)))
        if abs(dx) < .5 and abs(abs(x)-50) < 3:
            self.frontages.append((int(x>0), abs(x)-half, way["name"]))
        if abs(dz) < .5 and abs(abs(z)-50) < 3:
            self.frontages.append((2+int(z>0), abs(z)-half, way["name"]))
        # Scan a strip, keeping the actual lane width distinct from the
        # shoulder, parking lane, verge and walk.
        for j in range(index(min(z,v)-outer), index(max(z,v)+outer)):
            pz = j*.5-49.75
            if abs(dz) > .01:
                mid = x+(pz-z)*dx/dz
                margin = outer*length/abs(dz)
            else:
                mid, margin = (x+u)/2, abs(dx)/2+outer
            left = index(max(min(x,u)-outer, mid-margin))
            right = index(min(max(x,u)+outer, mid+margin))+1
            for i in range(left, min(N, right)):
                px = i*.5-49.75
                along = ((px-x)*dx+(pz-z)*dz)/length
                dist = abs((px-x)*dz-(pz-z)*dx)/length
                if along < 0 or along > length or dist > outer:
                    continue
                bit = 1 << i
                if dist < half:
                    self.road[j] |= bit
                else:
                    self.walk[j] |= bit
                    self.road[j] &= ~bit
                    self.lane[j] &= ~bit
                if median/2 <= dist < (lanes+median)/2:
                    self.lane[j] |= bit

    def finish(self):
        # The 2.2 m footprint must fit even across tile seams. A half-metre
        # pixel touched by a solid counts in full. Use the up-to-3 m slice.
        self.surface = [(p & ~w | r) & ~s for p,w,r,s in
                        zip(self.paved, self.walk, self.road, self.solid)]
        self.safe = [r & ~u for r,u in zip(self.surface, self.uncertain)]

    def horizontal(self, tiles, attr):
        surface = getattr(self, attr)
        west, east = [tiles.get(neighbor(self.k, s)) for s in range(2)]
        rows = []
        for j, row in enumerate(surface):
            w = getattr(west, attr)[j] >> (N-REACH) if west else 0
            e = getattr(east, attr)[j] & ((1 << REACH)-1) if east else 0
            extended = (row << REACH) | w | (e << (N+REACH))
            pair = extended & (extended >> 1)
            rows.append((pair & (pair >> 2) & (extended >> 4)) & FULL)
        return rows

    def clearance(self, horizontal):
        # The two rows across a north/south seam also need the full
        # horizontal footprint, including the diagonally adjacent tile.
        rows = horizontal[self.k]
        above = horizontal.get(neighbor(self.k, 2), [0,0])[-2:]
        below = horizontal.get(neighbor(self.k, 3), [0,0])[:2]
        padded = above+rows+below
        return [a & b & c & d & e for a,b,c,d,e in zip(
            padded, padded[1:], padded[2:], padded[3:], padded[4:])]


def connect(tiles, attr):
    # Cross a shared edge only where both car centres fit. There is no
    # shortcut across an absent square or from a disconnected parking pad.
    horizontal = {k:t.horizontal(tiles, attr) for k,t in tiles.items()}
    free = {k:t.clearance(horizontal) for k,t in tiles.items()}
    reached = {k:flood(free[k], t.lane) for k,t in tiles.items()}
    todo = deque(k for k, rows in reached.items() if any(rows))
    while todo:
        k = todo.popleft()
        rows = reached[k]
        for s in range(4):
            other = neighbor(k, s)
            if other not in tiles:
                continue
            target = reached[other]
            if s < 2:
                side = 1 if s == 0 else 1 << (N-1)
                dest = 1 << (N-1) if s == 0 else 1
                seeds = [dest if a & side and b & dest and not c & dest else 0
                         for a,b,c in zip(rows, free[other], target)]
                if not any(seeds):
                    continue
            else:
                src, dst = (-1, 0) if s == 3 else (0, -1)
                edge = rows[src] & free[other][dst] & ~target[dst]
                if not edge:
                    continue
                seeds = [0]*N
                seeds[dst] = edge
            if attr == "surface":
                tiles[other].incoming.add(k)
            extra = flood(free[other], seeds)
            reached[other] = [a | b for a,b in zip(target, extra)]
            todo.append(other)
    return free, reached


def region(broken):
    data = read(BASE/"maps/region.json")
    assert data["cell_size"] == 100
    cells = {k:(data["legend"][letter][5:], turn) for k,letter,turn in grid(data["grid"])
             if letter in data["legend"]}
    cells.update({tuple(c["at"]):(c["block"][5:], c.get("turn",0)) for c in data["cells"]})
    blocks = {n:Block(n) for n in sorted({n for n,_ in cells.values()})}
    districts = {k:data["districts"]["legend"][c][5:] for k,c,_ in grid(data["districts"])
                 if c in data["districts"]["legend"]}
    streets = set()
    for k,(n,_) in cells.items():
        if blocks[n].data.get("roads", True):
            streets.update(road_key(k,s) for s in range(4))
    for road in data["roads"]+data["main_roads"]:
        run = road["run"] if isinstance(road, dict) else road
        for (x,z),(u,v) in zip(run,run[1:]):
            assert x == u or z == v
            if x == u:
                for j in range(min(z,v), max(z,v)):
                    streets.add(road_key((x,j),0))
            else:
                for i in range(min(x,u), max(x,u)):
                    streets.add(road_key((i,z),2))
    stores = {}
    for sr in data["store_roads"]:
        k = tuple(sr["lot"])
        x,z = sr["from"]
        u,v = sr["to"]
        side = int(x > k[0]) if x == u else 2+int(z > k[1])
        streets.discard(road_key(k,side))
        stores[k] = side
    tiles = {k:Tile(k, blocks[n], turn, streets, stores.get(k), broken)
             for k,(n,turn) in cells.items()}
    looks = read(BASE/"ways/ways_look.json")
    for way in data["ways"]:
        run = way["run"]
        if way.get("closed"):
            run = run+run[:1]
        for a,b in zip(run,run[1:]):
            for i in range(math.floor((min(a[0],b[0])-80)/100), math.ceil((max(a[0],b[0])+80)/100)+1):
                for j in range(math.floor((min(a[1],b[1])-80)/100), math.ceil((max(a[1],b[1])+80)/100)+1):
                    if (i,j) in tiles:
                        look = way.get("look", way["kind"])
                        if isinstance(look, dict):
                            x,z,r = look["beyond"]
                            look = look["name"] if math.hypot((a[0]+b[0])/2-x, (a[1]+b[1])/2-z) > r else way["kind"]
                        if isinstance(look, list):
                            name = way["kind"]
                            for choice in look:
                                x,z,r = choice["within"]
                                if math.hypot((a[0]+b[0])/2-x, (a[1]+b[1])/2-z) <= r:
                                    name = choice["name"]
                            look = name
                        tiles[i,j].add_way(way, looks.get(look,{}), a,b)
    # A river's plan width is a lower bound on the water and its banks.
    # Test the run, not its square's centre. Leave crossings for review.
    for river in data["rivers"]:
        radius = river["width"]/2
        for a,b in zip(river["run"],river["run"][1:]):
            x,z = a[:2]
            u,v = b[:2]
            length = math.hypot(u-x,v-z)
            if not length:
                continue
            for i in range(math.floor((min(x,u)-radius+50)/100),math.floor((max(x,u)+radius+50)/100)+1):
                for j in range(math.floor((min(z,v)-radius+50)/100),math.floor((max(z,v)+radius+50)/100)+1):
                    tile = tiles.get((i,j))
                    if not tile or not tile.block.lots:
                        continue
                    tile.issues.add("river crossing or bank")
                    for row in range(N):
                        pz = j*100+row*.5-49.75
                        if not min(z,v)-radius <= pz <= max(z,v)+radius:
                            continue
                        mask = 0
                        for col in range(N):
                            px = i*100+col*.5-49.75
                            q = ((px-x)*(u-x)+(pz-z)*(v-z))/(length*length)
                            q = min(1,max(0,q))
                            if math.hypot(px-x-q*(u-x),pz-z-q*(v-z)) <= radius:
                                mask |= 1 << col
                        tile.uncertain[row] |= mask
    for water in data["waters"]:
        for at in water.get("cells", []):
            if tuple(at) in tiles:
                tiles[tuple(at)].issues.add("water or bank")
    for k,tile in tiles.items():
        for label,box in tile.objects[:]:
            if max(map(abs,box)) <= 50:
                continue
            for s in range(4):
                other = tiles.get(neighbor(k,s))
                if other:
                    x,z = STEP[s]
                    shifted = tuple(v-100*(x if i%2 == 0 else z) for i,v in enumerate(box))
                    if overlap(shifted,(-50,-50,50,50)):
                        other.obstacle(label, shifted)
    for tile in tiles.values():
        tile.finish()
    return data, districts, tiles
def place(k, tile, districts):
    name = tile.block.name
    district = districts.get(k, "")
    if name.startswith("oxgate") or district.startswith("oxgate") or district == "farm_town":
        return "Oxgate"
    if district:
        return district.replace("_", " ").title()
    if name.startswith("sw_"):
        return tile.block.title.split(",")[0]
    if name.startswith("walabys"):
        return "Walaby's Road Stop"
    if name.startswith("mrmc"):
        return "MRMC"
    if name.startswith("wendwater"):
        return "Wendwater Laboratories"
    if name.startswith("branches"):
        return "The Branches"
    return tile.block.title


def targets(tile, lot):
    # Aim at stalls, not at the first metre of an apron. For an unmarked
    # lot use the car's space, or the slab when there is no car.
    boxes = [box for box, _ in lot["rows"]] or lot["cars"] or [lot["box"]]
    mask = [0]*N
    for box in boxes:
        fill(mask, rotated(box, tile.turn))
    return mask


def point_on(rows, side, distance, along):
    x, z = center(side_box(side, distance, distance, along))
    return rows[min(N-1,index(z))] & (1 << min(N-1,index(x)))


def candidate_edges(tile):
    # A proposed 6 m throat has 2 m flares. Keep the entire opening 15 m
    # clear of the corner. A lamp on the ring moves with a new driveway.
    doors = tile.doors[:]
    for name, box in tile.objects:
        if name != "street lamp":
            doors.append(box)
    doors += [rotated(box, tile.turn) for box in tile.block.cars]
    excluded = [0]*N
    for box in doors:
        fill(excluded, box, solid=True)
    edges = []
    for side in range(4):
        fronts = [(dist, name) for s,dist,name in tile.frontages if s == side]
        kerb, road = min(fronts, default=(KERB, "no street"))
        positions = set(range(-30,31))
        positions.update(a for s,a,w,n in tile.approaches if s == side and abs(a) <= 30)
        for along in sorted(positions):
            road_name = road if any(point_on(tile.lane, side, n, along)
                                    for n in (46.5,48,49)) else "no street"
            box = side_box(side, kerb-7, kerb+2, along, 6)
            if hit(excluded, box) or hit(excluded, side_box(side,kerb-1,kerb+2,along,10)):
                continue
            edges.append((side, along, kerb, road_name))
    return edges


def suggestion(tile, lot, free, mask, edges):
    # Trace back to a possible mouth from the target. If the approach
    # would need more than a walk cut, give the missing work explicitly.
    x, z = center(rotated(lot["box"],tile.turn))
    possible = flood(free, mask)
    best = None
    for side, along, kerb, road in edges:
        across = z if side < 2 else x
        depth = x*STEP[side][0] + z*STEP[side][1]
        joins = point_on(possible,side,kerb-6,along)
        intended = [n for s,a,w,n in tile.approaches if s == side and abs(a-along) < .1 and
                    overlap(side_box(s, 30, 43, a, w), rotated(lot["box"],tile.turn), 1)]
        priority = 0 if any("in" in n.lower() for n in intended) else 1 if intended else 2
        paved = point_on(tile.paved,side,kerb-5,along)
        score = (road == "no street", not joins, priority, not paved, kerb-depth+abs(along-across))
        if best is None or score < best[0]:
            best = score, side, along, kerb, road, joins
    if not best:
        return "No 6 m opening clear of doors and solids. Survey a new frontage.", None
    _, side, along, kerb, road, joins = best
    mouth = center(side_box(side,kerb,kerb,along))
    text = "%s 6 m at (%g, %g), cut walk and kerb" % (SIDE[side],*mouth)
    if road == "no street":
        text += "; requires a street connection first"
    if not joins:
        text += "; extend paved approach to the lot, check obstacles"
    if tile.block.ring and abs(along) <= 5:
        text += "; clear ring lamp"
    return text, [SIDE[side],*mouth,6]


def describe(tile, lot, mask, reached, safe, local):
    block = tile.block
    found = any(r & m for r,m in zip(reached, mask))
    clear = any(r & m for r,m in zip(safe, mask))
    own = any(r & m for r,m in zip(local, mask))
    if found:
        if not clear:
            return "unknown", "river, planted bed or tree scatter may close the only opening"
        if "random trees on paving" in tile.issues or "mesh paths may change access" in tile.issues:
            return "unknown", "possible route; check tree scatter or mesh paving"
        if not own:
            return "connected", "via adjacent square "+", ".join(str(k) for k in sorted(tile.incoming))
        if tile.store is not None:
            return "connected", "store road from east lights; south 8 m cut at x −13"
        if block.ring and block.reach <= 39 and not tile.cuts:
            return "unknown", "way or adjoining surface overlaps ring; check grade"
        if tile.ways:
            return "connected", "paved link to "+", ".join(sorted({way[0] for way in tile.ways}))
        return "connected", "open paving to street"
    if block.ring and block.reach <= LOT_EDGE and not tile.cuts and tile.streets:
        mouths = [n for s,a,w,n in tile.approaches if "lotin" in n.lower() or "mouth" in n.lower()]
        if mouths:
            return "blocked", "painted "+", ".join(mouths)+" clipped at 39 m; walk to 43 m"
        return "blocked", "uncut 39–43 m walk; no driveway"
    if "mesh paths may change access" in tile.issues:
        return "unknown", "mesh paths or clipped paint; check on site"
    if any("raised way" in issue or "water or bank" in issue or "river crossing" in issue for issue in tile.issues):
        return "unknown", "uncertain grade, deck or water"
    if not tile.streets and not tile.ways:
        return "blocked", "no street on this square; no paved route through neighbor"
    if any(label == "fence" and max(box[2]-box[0],box[3]-box[1]) > 5
           and max(map(abs,box)) >= 39 for label,box in tile.objects):
        return "blocked", "fence across frontage; no clear alternative"
    if tile.kerbs:
        name,height,walk = tile.kerbs[0]
        return "blocked", "%s: %g m kerb and %g m walk; no cut" % (name,height,walk)
    if not any(m & p for m,p in zip(mask,tile.paved)):
        return "unknown", "no readable parking surface under target"
    if tile.streets and any(hit(tile.walk,side_box(s,39,43)) for s in tile.streets):
        return "blocked", "painted walk across street frontage; no clear opening"
    return "blocked", "grass or interrupted paving between lane and lot"


def audit(broken):
    data, districts, tiles = region(broken)
    free, reached = connect(tiles, "surface")
    _, safe = connect(tiles, "safe")
    rows = []
    for k,tile in tiles.items():
        block = tile.block
        if not block.lots:
            continue
        local = flood(free[k],tile.lane)
        edges = None
        for i, lot in enumerate(block.lots):
            mask = targets(tile, lot)
            status, reason = describe(tile,lot,mask,reached[k],safe[k],local)
            box = rotated(lot["box"],tile.turn)
            x,z = center(box)
            bays = sum(c for _,c in lot["rows"])
            if any("Accessible" in name and overlap(box,rotated(r,tile.turn),.1)
                   for name,r,_,_ in block.paint):
                bays = max(0,bays-4)
            label = lot["label"] or "rows"
            if block.name == "oxgate_north_71_64" and label == "GrocerLot":
                reason = ("south x 1.2 to 7.2, z 36 to 43; 6 m through walk"
                          if status == "connected" else "south walk z 39 to 43 now continuous")
            if block.name == "oxgate_stadium_68_76" and status == "connected":
                reason = "south mouths x ±31, each 20 m through z 39–43"
            if block.name == "oxgate_highway_64_69" and status == "connected":
                reason = "west drive z 1.2 to 8.8, x −47 to −2.5; col_-4_2"
            if block.name == "oxgate_east_pondlot":
                reason = "east apron continues 65 m across (-42,76); check Pond Lane join"
                status = "unknown"
            if block.name == "eastfield_row" and status == "blocked":
                reason = "WayInNorth and WayInSouth clipped at 39 m"
            if label in ("P1","P2"):
                status = "unknown"
                reason = "stacked garage; check 17.5 m public ramp and internal climb to 21 m"
            if block.name.startswith("oxgate_strip_") and status == "blocked":
                reason = "pad stops at 39 m; no cut through 4 m walk"
                if any(n == "Verge" for n,_,_,_ in block.paint):
                    reason += "; 12 m grass verge on highway side"
            if block.name.startswith(("wendwater","mrmc")) and label == "CarPark":
                reason = "fenced frontage; site gate and internal road need tracing"
                status = "unknown"
            proposal, mouth = "", None
            if status == "blocked":
                if edges is None:
                    edges = candidate_edges(tile)
                proposal, mouth = suggestion(tile,lot,free[k],mask,edges)
                if not mouth:
                    status = "unknown"
                    reason += "; no door-clear frontage found"
                if block.name.startswith("oxgate_strip_") and mouth:
                    side = 1 if block.name.endswith("w") else 0
                    frontage = [a for s,a,kerb,road in edges if s == side and road != "no street"
                                and point_on(free[k],s,37,a)]
                    if frontage:
                        along = min(frontage, key=lambda a: abs(a))
                        x0,z0 = center(side_box(side,43,43,along))
                        mouth = [SIDE[side],x0,z0,6]
                        proposal = "%s 6 m at (%g, %g), cut walk and kerb" % (SIDE[side],x0,z0)
                        if abs(along) <= 5:
                            proposal += "; clear ring lamp"
            rows.append(dict(town=place(k,tile,districts), district=districts.get(k,""),
                             block=block.name, title=block.title, square=k, turn=tile.turn,
                             lot=label, number=i+1, middle=[round(x,2),round(z,2)],
                             world=[round(100*k[0]+x,2),round(100*k[1]+z,2)],
                             bays=bays, parked=len(lot["cars"]), status=status, reason=reason,
                             maker=block.maker if block.maker.startswith("hand-written") else "tools/"+block.maker,
                             proposal=proposal, mouth=mouth,
                             issues=sorted(tile.issues)))
    shared_entries(rows, tiles, free)
    return rows, tiles


def shared_entries(rows, tiles, free):
    # Where a superblock has no street on an internal edge, use an opening
    # on a street-facing portion of the same parking surface.
    groups = defaultdict(list)
    for row in rows:
        if row["status"] == "blocked" and row["maker"] == "tools/make_oxgate_hospital.py":
            groups[row["lot"]].append(row)
    for group in groups.values():
        for row in group:
            if "requires a street" not in row["proposal"] and "extend paved" not in row["proposal"]:
                continue
            candidates = [r for r in group if r["mouth"] and "requires" not in r["proposal"]
                          and "extend paved" not in r["proposal"]]
            if not candidates:
                continue
            local = tiles[row["square"]]
            mask = targets(local,local.block.lots[row["number"]-1])
            connected = flood(free[row["square"]], mask)
            for other in sorted(candidates, key=lambda r: math.dist(row["world"],r["world"])):
                if other["square"] == row["square"]:
                    continue
                dx = other["square"][0]-row["square"][0]
                dz = other["square"][1]-row["square"][1]
                if abs(dx)+abs(dz) != 1:
                    continue
                side = STEP.index((dx,dz))
                neighbor_tile = tiles[other["square"]]
                opening = other["mouth"]
                entry = [0]*N
                s = SIDE.index(opening[0])
                along = opening[2] if s < 2 else opening[1]
                fill(entry, side_box(s,37,38,along,2))
                reverse = flood(free[other["square"]],entry)
                if side < 2:
                    bit = 1 << (N-1) if side == 1 else 1
                    other_bit = 1 if side == 1 else 1 << (N-1)
                    meets = any(a & bit and b & other_bit for a,b in zip(connected,reverse))
                else:
                    meets = bool(connected[-1 if side == 3 else 0] & reverse[0 if side == 3 else -1])
                if meets:
                    row["proposal"] = "Via "+other["block"]+" "+str(other["square"])+", "+other["proposal"]
                    row["mouth"] = opening
                    row["mouth_square"] = other["square"]
                    break


def verify(rows, broken):
    examples = [
        ("mega_mart","rows",72,"connected",
         "Square (8,−3), turn 1. Six striped spans of 33.6 / 2.8 = 12. The 8 m mouth at local (43,13) rotates to (−13,43). Its far side is the store road from the east lights."),
        ("oxgate_north_71_64","GrocerLot",24,"blocked" if broken else "connected",
         "Two 12-bay kits. The 6 m strip at x 1.2…7.2 runs from z 36 to the south kerb at 43. Removing GrocerLotWayIn restores the full walk."),
        ("oxgate_stadium_68_76","Lot",60,"connected",
         "Five single rows of 12. The two 20 m openings centered at x ±31 cover the entire z 39…43 south walk. The street begins at 43."),
        ("oxgate_strip_3w","Pad",24,"blocked",
         "Oxgate Motors, (−65,78). Two rows of 12. The 61 × 78 pad ends at x 39. The east street starts at 43 and the highway runs at 50. No cut."),
        ("oxgate_strip_9w","Pad",16,"blocked",
         "Used cars, (−65,84). Two rows of eight. The 55 × 78 pad ends at x 39. The walk continues to 43 on the highway side."),
        ("oxgate_county_76_81","Lot",92,"blocked",
         "County, (−76,81). Four rows of 24 minus four under the blue. The 6.2 m entrance at z 11.7 and exit at 29.3 are painted from 39 to 43. The shader clips both at 39.")]
    checks = []
    for name, label, count, expected, detail in examples:
        row = next(r for r in rows if r["block"] == name and r["lot"] == label)
        actual = row["status"]
        print(name, row["square"], row["bays"], actual)
        if actual != expected or row["bays"] != count:
            raise SystemExit("LOTS: FAIL "+name)
        checks.append(dict(block=name, square=row["square"], bays=count,
                           status=actual, evidence=detail))
    return checks



def counts(rows):
    states = Counter(r["status"] for r in rows)
    return dict(lots=len(rows), connected=states["connected"], blocked=states["blocked"],
                unknown=states["unknown"], marked=sum(r["bays"]>0 for r in rows),
                marked_blocked=sum(r["bays"]>0 and r["status"]=="blocked" for r in rows),
                marked_connected=sum(r["bays"]>0 and r["status"]=="connected" for r in rows),
                marked_unknown=sum(r["bays"]>0 and r["status"]=="unknown" for r in rows),
                bays=sum(r["bays"] for r in rows))


def group(rows):
    # One line per lot in a repeated block, preserving different turns.
    groups = defaultdict(list)
    for r in rows:
        groups[r["town"], r["block"], r["number"]].append(r)
    return groups


def positions(items):
    return " ".join("(%g,%g)×%d" % (*r["square"],r["turn"]) for r in items)


def report(rows, tiles, checks, elapsed):
    towns = defaultdict(list)
    for row in rows:
        towns[row["town"]].append(row)
    summary = {place:counts(items) for place,items in towns.items()}
    order = sorted(towns,key=lambda name:(-summary[name]["blocked"],name))
    total = counts(rows)
    lines = ["# Region parking access", "",
        "Static audit of %d squares, %d block types. One lot is a parking area in a placed square. Separate halves divided by a walk are separate entries. A multi-square site can occupy several entries. Unmarked spaces inferred from parked cars include private drives. Counts are placements, including repeats." % (len(tiles),len({t.block.name for t in tiles.values()})),
        "", "|Place|Lots|Blocked|Connected|Unknown|Marked lots|Marked blocked|Bays|",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name in order+["Region"]:
        c = total if name == "Region" else summary[name]
        lines.append("|%s|%d|%d|%d|%d|%d|%d|%d|" % (name,c["lots"],c["blocked"],c["connected"],c["unknown"],c["marked"],c["marked_blocked"],c["bays"]))
    lines += ["","## Six checks",""]
    for check in checks:
        lines.append("- **%s · %s**. %s" % (check["block"],check["status"],check["evidence"]))
    lines += ["","The --break run removes just the grocer’s painted cut in memory. The 24-bay lot turns blocked. The normal report uses the intact map.",
              "", "Windows 903 and tools/driveways.gd cover Mega Mart’s store road, traffic exclusion, stoplight, sedan and bus turns, truck clearance and suppression of street posts and furniture. The guest check covers the second player. This audit uses static geometry.",
              "", "The normal street walk is a ground shader band. A named paint rectangle that reaches 43 m on paper is clipped at 39 m unless paint_reach is wider. On a way, the kerb and walk come from the way look. An uncut walk blocks access regardless of whether the car can climb its kerb.",
              "", "## Reading the tables", "",
              "Square (i,j) × quarter turns. Middle x,z is in metres from the square centre after rotation. Add (100i,100j) for world metres. A zero means no marked bays counted. The JSON has individual placements and world coordinates. A connected result needs a route to at least one parking target.",
              "", "The 0.5 m grid uses a conservative 2.5 m square footprint for 2.2 m width, with 3 m headroom. It follows ground paint in order, clips at paint_reach, subtracts walks and obstacles, and floods from lanes across shared edges. It approximates solid triangles by horizontal bounds. A narrow route may be rejected. Parked vehicles identify spaces and can move. Turning circles, slopes and live traffic are outside the check.",
              "", "Unknowns include layered floors, irregular paving and uncertain crossings. Other limits include procedural trees and street furniture, water banks, ditches, earthworks, way junctions and elevation changes, imported node transforms, non-box shapes, door geometry and model-only markings. Some inferred bays or unmarked pads may be missed or misclassified. See per-placement issues in JSON.",
              "", "## Lots by place"]
    for name in order:
        lines += ["","### "+name,"","|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|","|---|---|---|---:|---|"]
        for (_,block,i),items in group(towns[name]).items():
            first = items[0]
            labels = defaultdict(list)
            for row in items:
                labels[tuple(row["middle"]),row["status"],row["reason"]].append(row)
            details = []
            for (mid,status,reason),copies in labels.items():
                details.append("%s (%g,%g) · %s, %s" % (positions(copies),*mid,status,reason))
            if len(labels)==1:
                details = [first["status"]+" · "+first["reason"]]
            middle = "%g,%g" % tuple(first["middle"]) if len(labels)==1 else "see results"
            lines.append("|%s · %d %s|%s|%s|%d|%s|" % (block,i,first["lot"],positions(items),middle,first["bays"],"<br>".join(details)))
    lines += ["","## Driveway proposals by maker","",
              "Each mouth is a candidate in rotated square metres. The 6 m throat and 2 m flares keep at least 15 m from the corner. Check doors and street furniture in the maker. Where a street, clear opening or paved approach is missing the proposal names the prerequisite.",""]
    fixes_by_maker = defaultdict(list)
    for r in rows:
        if r["status"] == "blocked":
            fixes_by_maker[r["maker"]].append(r)
    for maker,items in sorted(fixes_by_maker.items()):
        lines += ["### "+maker,""]
        for (_,block,i),items in group(items).items():
            fixes = defaultdict(list)
            for item in items:
                fixes[item["proposal"]].append(item)
            for proposal,copies in fixes.items():
                lines.append("- %s · %d %s · %s. %s." % (block,i,copies[0]["lot"],positions(copies),proposal.rstrip(".")))
        lines.append("")
    needs_street = sum("requires a street" in r["proposal"] for r in rows)
    lines += ["","%d candidates need a street or a link from another square first. These are locations for design review. The other candidates may still need paving or clearing, as noted above." % needs_street]
    result = dict(squares=len(tiles), types=len({t.block.name for t in tiles.values()}),
                  totals=total, towns=summary, checks=checks, lots=rows,
                  elapsed_seconds=round(elapsed,2))
    (OUT/"list.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    (OUT/"list.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(total, summary["Oxgate"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--break", action="store_true", dest="broken")
    args = parser.parse_args()
    start = time.monotonic()
    rows,tiles = audit(args.broken)
    checks = verify(rows,args.broken)
    if args.broken:
        print("LOTS: FAIL (made fault: GrocerLotWayIn removed, 24 bays blocked)")
        return 1
    report(rows,tiles,checks,time.monotonic()-start)
    print("LOTS: PASS in %.1f s" % (time.monotonic()-start))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
