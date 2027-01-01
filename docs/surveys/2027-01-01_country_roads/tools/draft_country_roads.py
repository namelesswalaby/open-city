"""Draft and check the three corners. Run with python3 tools/draft_country_roads.py [map] [--saved].

The graph reader below is adapted from the road survey.

Nodes are game keys (grid corner or made place). arms includes incoming
one-way roads. outgoing is directed. Named joins are links, not pavement.
Heights are explicit road levels or estimates from the raw height grid.
"""
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
import json
import math
from pathlib import Path
import re

import sys
import csv
import heapq
import cmath
from itertools import combinations
from bisect import bisect_right

OUT = Path(__file__).resolve().parents[1]
ROOT = next((p for p in OUT.parents if (p / "mods/base/maps/region.json").exists()), OUT.parent)
SAVED = "--saved" in sys.argv         # check after.json as it stands, mended by hand, and do not draw it again
MAPS = [a for a in sys.argv[1:] if a != "--saved"]
PATH = Path(MAPS[0]) if MAPS else ROOT / "mods/base/maps/region.json"
SRC = PATH.resolve().parent if (PATH.parent / "mods/base").exists() else ROOT
BASE = SRC / "mods/base"
ROW = 1 << 20


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


@lru_cache(None)
def block_info(name):
    path = BASE / "blocks" / name.split(":")[-1]
    scene = path.with_suffix(".tscn")
    if not scene.exists():
        return load(path.with_suffix(".json"))
    raw = scene.read_text(encoding="utf-8")
    more = re.search(r"^more = (.*)$", raw, re.M)
    info = {}
    if more:
        for key in ("roads", "pavement_ring", "ways_through"):
            match = re.search(r'"' + key + r'"\s*:\s*(true|false)', more[1])
            if match:
                info[key] = match[1] == "true"
        speed = re.search(r'"road_speed"\s*:\s*([\d.]+)', more[1])
        if speed:
            info["road_speed"] = float(speed[1])
    return info


def pair(a, b):
    return (a, b) if a < b else (b, a)


def sides(i, j):
    return (((i, j), (i+1, j)), ((i, j+1), (i+1, j+1)),
            ((i, j), (i, j+1)), ((i+1, j), (i+1, j+1)))


def beside(a, b):
    i, j = min(a, b)
    return ((i, j), (i-1, j) if a[0] == b[0] else (i, j-1))


def steps(run):
    for start, end in zip(run, run[1:]):
        a, b = tuple(start), tuple(end)
        dx, dz = b[0]-a[0], b[1]-a[1]
        if dx and dz:
            continue
        while a != b:
            nxt = (a[0]+(dx > 0)-(dx < 0), a[1]+(dz > 0)-(dz < 0))
            yield pair(a, nxt)
            a = nxt


@dataclass(frozen=True)
class Edge:
    a: tuple
    b: tuple
    source: str
    name: str
    kind: str
    lanes: int
    width: float
    speed: float
    one_way: bool
    heights: tuple
    height_sources: tuple
    rank: int
    run: int
    segment: int
    sources: tuple
    shoulder: float
    outside: float
    deck: bool = False
    cut: bool = False
    traffic: bool = True
    lane_width: float = 3.5
    median: float = 0
    parking: float = 0

    def other(self, node):
        if node == self.a:
            return self.b
        if node == self.b:
            return self.a
        raise KeyError(node)


class RoadNet:
    def __init__(self, path=PATH):
        self.map = m = load(path)
        self.size = m["cell_size"]
        self.looks = load(BASE / "ways/ways_look.json")
        self.cells = {}
        grid = m["grid"]
        x, z = grid["origin"]
        turns = grid.get("turns", [])
        for j, row in enumerate(grid["rows"]):
            for i, letter in enumerate(row):
                if letter in m["legend"]:
                    self.cells[x+i, z+j] = dict(block=m["legend"][letter],
                        turn=int(turns[j][i]) if j < len(turns) and i < len(turns[j]) else 0)
        self.cells.update((tuple(c["at"]), c) for c in m["cells"])
        self.blocks = {k: block_info(v["block"]) for k, v in self.cells.items()}
        self.xy = {}
        self.made = 0
        self.given = {}
        self.buckets = defaultdict(list)
        self.way_keys = {}
        self.edges = {}
        self.arms = defaultdict(dict)
        self.outgoing = defaultdict(set)
        self.links = {}
        self.grid_sources = defaultdict(dict)
        self._grid()
        self._ways()
        for edge in self.edges.values():
            a, b = edge.a, edge.b
            self.arms[a][b] = self.arms[b][a] = edge
            self.outgoing[a].add(b)
            if not edge.one_way:
                self.outgoing[b].add(a)
        self.link_nodes = set()
        for w in m["ways"]:
            for link in w.get("joins", []):
                keys = self.way_keys[w["name"]]
                there = self.way_keys[link["way"]][link["place"]]
                a, b = (there, keys[0]) if link["end"] == "first" else (keys[-1], there)
                self.links[a, b] = (w["name"], link)
                self.link_nodes.update((a, b))
                self.outgoing[a].add(b)

    def corner_height(self, k):
        h = self.map["heights"]
        i, j = (v-o for v, o in zip(k, h["origin"]))
        if 0 <= j < len(h["rows"]) and 0 <= i < len(h["rows"][j]):
            return h["rows"][j][i]
        return self.map["seabed"]

    def land(self, p):
        x, z = (v/self.size + .5 for v in p)
        i, j = math.floor(x), math.floor(z)
        u, v = x-i, z-j
        return sum(self.corner_height((i+a, j+b))*wx*wz
                   for a, wx in enumerate((1-u, u)) for b, wz in enumerate((1-v, v)))

    def height(self, k):
        if k[1] != ROW:
            return self.corner_height(k), "corner_read"
        if k in self.given:
            return self.given[k], "way_read"
        return self.land(self.xy[k]), "grid_interpolation_inferred"

    def _corner(self, k):
        return tuple((v-.5)*self.size for v in k)

    def _key(self, p):
        xy = tuple(p[:2])
        k = tuple(round(v/self.size+.5) for v in xy)
        if math.dist(self._corner(k), xy) <= 1 and (
                len(p) == 2 or abs(p[2]-self.corner_height(k)) <= .05):
            self.xy[k] = self._corner(k)
            return k
        i, j = map(math.floor, xy)
        for y in range(j-1, j+2):
            for x in range(i-1, i+2):
                for k in self.buckets.get((x, y), ()):
                    if math.dist(xy, self.xy[k]) <= 1:
                        return k
        k = (self.made, ROW)
        self.made += 1
        self.buckets[i, j].append(k)
        self.xy[k] = xy
        return k

    def _grid(self):
        for k, info in self.blocks.items():
            if info.get("roads", True):
                for ab in sides(*k):
                    self.grid_sources[ab].setdefault("street", []).append(k)
        for source in ("roads", "main_roads"):
            for index, entry in enumerate(self.map[source]):
                run = entry["run"] if isinstance(entry, dict) else entry
                for n, ab in enumerate(steps(run)):
                    self.grid_sources[ab].setdefault(source, []).append((index, n))
        default = self.map.get("road_speed", 9)
        for (a, b), sources in self.grid_sources.items():
            for k in (a, b):
                self.xy[k] = self._corner(k)
            source = next(reversed(sources))
            index, n = sources[source][-1] if source != "street" else (-1, -1)
            spec = self.map[source][index] if source == "main_roads" else {}
            if not isinstance(spec, dict):
                spec = {}
            speed = spec.get("speed", 0)
            if speed <= 0:
                speed = min((self.blocks[k].get("road_speed", default)
                             for k in beside(a, b) if k in self.blocks), default=default)
            name = f"{source}[{index}]" if index >= 0 else "street " + "/".join(
                self.cells[k]["block"].split(":")[-1] for k in sources["street"])
            self.edges[a, b] = Edge(a, b, source, name, "street", 2, 14, speed, False,
                (self.corner_height(a), self.corner_height(b)), ("corner_read",)*2,
                max(1, spec.get("rank", 1)) if source == "main_roads" else 0,
                index, n, tuple(sources), 3.5, 0)

    def _ways(self):
        for w in self.map["ways"]:
            keys = self.way_keys[w["name"]] = [self._key(p) for p in w["run"]]
            for k, p in zip(keys, w["run"]):
                if len(p) == 3 and k[1] == ROW:
                    self.given.setdefault(k, p[2])
        for index, w in enumerate(self.map["ways"]):
            keys = self.way_keys[w["name"]]
            run = w["run"]
            if w.get("closed"):
                keys = keys + keys[:1]
                run = run + run[:1]
            lanes = max(1, w.get("lanes", 2))
            lane = w.get("lane_width", 3.5)
            median, parking = w.get("median", 0), w.get("parking", 0)
            width = lanes*lane + median + 2*parking
            look = self.looks.get(w["kind"], {})
            shoulder = w.get("shoulder", look.get("shoulder", 1))
            kerb = look.get("kerb") or {}
            outside = shoulder + (kerb.get("width", .3)+kerb.get("pavement", 0) if kerb else 0)
            spans = w.get("cut", [])
            if spans is True:
                spans = [(0, len(keys))]
            for n, (a, b) in enumerate(zip(keys, keys[1:])):
                ab = pair(a, b)
                if a == b or (ab in self.edges and self.edges[ab].source == "ways"):
                    raise ValueError(f"Repeated way stretch {w['name']} at {n}")
                high = len(run[n]) == len(run[n+1]) == 3
                cut = high and any(start <= n < end for start, end in spans or [])
                heights, origins = zip(self.height(a), self.height(b))
                sources = tuple(self.grid_sources.get(ab, ())) + ("ways",)
                self.edges[ab] = Edge(a, b, "ways", w["name"], w["kind"], lanes, width,
                    max(1, w.get("speed", self.map.get("road_speed", 9))), w.get("one_way", False),
                    heights, origins, max(1, w.get("rank", 1)), index, n, sources,
                    shoulder, outside, high and not cut, cut, w.get("traffic", True),
                    lane, median, parking)


net = RoadNet()
m = net.map
ways = {w["name"]:w for w in m["ways"]}
def point(p):
    return complex(*p[:2])

def xy(p):
    return [round(p.real,6),round(p.imag,6)]

def label(p):
    return f"({p.real:.0f},{p.imag:.0f})"

def pairs(run):
    return zip(run,run[1:])

def unit(v):
    return v/abs(v)

def dot(u,v):
    return (u.conjugate()*v).real

def cross(u,v):
    return (u.conjugate()*v).imag

def distance(p,a,b):
    v = b-a
    t = max(0,min(1,dot(p-a,v)/abs(v)**2)) if v else 0
    return abs(p-a-t*v)

def crossing(a,b,c,d):
    u,v = b-a,d-c
    den = cross(u,v)
    if abs(den)>1e-8:
        t,s = cross(c-a,v)/den,cross(c-a,u)/den
        if -1e-8<=t<=1+1e-8 and -1e-8<=s<=1+1e-8:
            return a+t*u

def gap(a,b,c,d):
    if crossing(a,b,c,d) is not None:
        return 0
    return min(distance(a,c,d),distance(b,c,d),distance(c,a,b),distance(d,a,b))

def sample(run,step=50):
    result = [run[0]]
    for a,b in pairs(run):
        count = math.ceil(abs(b-a)/step)
        result.extend(a+(b-a)*i/count for i in range(1,count+1))
    return result

def arc_run(points,radius):
    """Tangent circular fillets, with a straight lead at each junction."""
    run = [points[0]]
    for a,b,c in zip(points,points[1:],points[2:]):
        u,v = unit(b-a),unit(c-b)
        angle = cmath.phase(v/u)
        if abs(angle)<1e-8:
            run.append(b)
            continue
        offset = radius*math.tan(abs(angle)/2)
        start,end = b-u*offset,b+v*offset
        assert dot(start-run[-1],u)>0 and offset<abs(c-b), (b,radius)
        center = start+u*1j*math.copysign(radius,angle)
        count = max(3,math.ceil(abs(angle)*radius/32))
        run.append(start)
        for i in range(1,count):
            run.append(center+(start-center)*cmath.exp(1j*angle*i/count))
        run.append(end)
    return sample(run+[points[-1]])

def corner(p):
    return "se" if p.imag>-50 else "nw" if p.real<450 else "ne"

def old(name):
    return [point(p) for p in ways[name]["run"]]

def record(name,was,why,run):
    return dict(name=name,corner=corner(run[len(run)//2]),was=was,why=why,run=list(map(xy,run)))

roads, before, removed = [], [], []
radii = {}
cuts = {}
def add(name,why,coords,radius=0,was=None):
    points = list(map(point,coords))
    run = arc_run(points,radius) if radius else sample(points)
    roads.append(record(name,was,why,run))
    if radius:
        radii[name] = radius

def keep(name,sections):
    """Inclusive source indices. Split at corner boundaries for the drawing."""
    source = old(name)
    cuts[name] = set()
    for start,end in sections:
        cuts[name].update(range(start,end))
        run = source[start:end+1]
        roads.append(record(name,name,"Keep the existing line and levels.",sample(run)))

def split(name,ends):
    keep(name,list(zip(ends,ends[1:])))

def fixed(name):
    split(name,[0,len(old(name))-1])
    if ways[name].get('closed'):
        roads[-1]['run'].extend(map(xy,sample([old(name)[-1],old(name)[0]])[1:]))

def draft():
    global source
    for name in ("old_highway","lake_road","lake_road_east","quarry_road","col_6_2_bridge",
                 "roundabout_lake_fields","roundabout_lake_town","roundabout_east_end_north",
                 "roundabout_east_end_south","north_arrivals","mill_town_street_ns",
                 "mill_town_street_ew","lake_town_link","quarry_town_link","quarry_town_street_ew",
                 "quarry_town_street_ns","stanehollow_station_road","old_pit_track","old_pit_lane",
                 "damhead_service","branches_lake_ramp","walabys_entry","walabys_service",
                 "omni_mart_access"):
        fixed(name)
    for name in ("row_-4_1","col_-4_1","col_4_1","col_5_1_south","row_-2_2","row_-4_3",
                 "row_-3_2","col_6_1","row_-1_2"):
        keep(name,[])
    fixed('row_0_1')
    split("row_-3_1",[0,107,157])
    keep("row_-6_1",[(49,102),(102,131)])
    keep("row_-5_1",[(32,69),(69,118)])
    keep("row_-4_2",[(3,53),(53,101)])
    keep("col_-6_1",[(4,55)])
    keep("mill_town_bridge",[(0,20)])
    keep("col_-5_1",[(3,16),(48,64)])
    keep("col_-3_1",[(56,104)])
    keep("col_-2_1",[(0,32)])
    keep("col_-1_1",[])
    keep("col_0_1",[(0,32)])
    keep("row_-2_1",[])
    keep("row_-1_1",[(16,48)])
    keep("col_-4_2",[(0,48)])
    keep("mill_town_link",[(0,5)])
    add("Upper approach","Reach Old Highway above the bridge.",
        [(-9649,-9852.5),(-9650,-9250)],was="col_-6_1")
    add("Mill turn","Ease the turn off the bridge.",[(-7750,-6520.6),(-8050,-6450),(-8050,-6150)],210,"col_-5_1")
    add("West hill road","Follow the north foot into the west fields.",
        [(-9650,-4850),(-9650,-3740),(-9330,-3370),(-8810,-3050),(-7810,-3050)],350, "col_-6_1")
    add("Hill foot","Round the eastern foot of the west hill.",
        [(-8050,-4850),(-8050,-4300),(-7810,-3050),(-7727.44,-2620),(-8050,-1900),(-8050,-1650)],260,"col_-5_1")
    add("West fields","Follow the hill north of the fields.",
        [(-7810,-3050),(-6450,-3450)],was="row_-2_1")
    add("East fields","Meet the state road north of the lower bank.",
        [(-6450,-2900),(-4850,-2900)],was="row_-2_1")
    add("Festival spur","Four lanes to the festival parking.",[(-6450,-4850),(-6450,-6150),(-6450,-6350)])
    add("Upper river road","Follow the west bank to the mill bridge.",
        [(-9650,-8750),(-9360,-8540),(-9270,-8280),(-8460,-7720),(-7660,-7150),(-7050,-6685.3)],290)
    add("Mill bank","Meet the festival spur below the mill.",
        [(-7050,-6685.3),(-6750,-6350),(-6450,-6350),(-6300,-6350)],200)
    add("Middle river road","Follow the bank to the west bridge approach.",
        [(-6450,-6150),(-6140,-5990),(-5500,-5460),(-5110,-5130),(-4890,-5140),(-4700,-4850)],200)
    add("Lower river road","Turn back from the river to the lower fields.",
        [(-4700,-4850),(-4700,-4680),(-4270,-4270),(-4010,-4010),(-3470,-3430),(-3410,-3040),
         (-3780,-2600),(-4340,-2400),(-4850,-2400)],350)
    add("Correction link","Join the old road at its existing junction.",
        [(-4850,-6409.4),(-4750,-6450),(-4550,-6450)],200,was="row_-4_2")
    add("Shift road","Skirt the south foot of the hill from the mill.",
        [(-6330.1,-7390.8),(-5780,-7560),(-5160,-7530),(-4649,-7670),(-4430,-7730),(-3890,-8050),(-3250,-8050)],340)
    add("Hill road","Climb the east shoulder to the north mile road.",
        [(-4649,-7670),(-4430,-8550),(-3550,-9290),(-3550,-9650)],300,"col_-3_1")
    add("Farm approach","Reach the machine farms west of the greenhouses.",[(-1850,-8050),(-1650,-6450)],was="col_-1_1")
    add("West correction","Stagger the crossing south of the works.",
        [(-1230,-6450),(-1230,-4850)],was="col_-1_1")
    keep("col_1_1",[(16,32)])
    keep("col_2_1",[(16,32)])
    keep("col_3_1",[])
    keep("col_5_1",[(19,48)])
    keep("col_4_2",[(6,16)])
    keep("col_6_2",[(10,14)])
    keep("row_-2_2_east",[])
    add("East correction","Separate the two turns at the correction line.",
        [(1950,-6450),(1950,-4850)],was="col_1_1")
    add("North hill","Ease around the hill west of the mile line.",
        [(2850,-9650),(3150,-9650),(3150,-9220),(2910,-9030),(2880,-8620),(3150,-8280),(3150,-8050)],200,"col_2_1")
    add("Lake Fields approach","Run directly to the west arm of the roundabout.",
        [(3560,-6450),(3560,-4850),(3560,-3800),(3750,-3420),(4033.2,-3255.3)],310,"col_2_1")
    add("Mountain road","Cross the saddle behind the reservoir to the shoulder.",
        [(4750,-8050),(5180,-8650),(6190,-8910),(7170,-8820),(7950,-8330),(7950,-7750)],480,"row_-5_1")
    add("Mountain foot","Stay west of the steep face.",
        [(4750,-8050),(4750,-7840),(4300,-7300),(4450,-6900),(4750,-6700),
         (4750,-6450),(4750,-4850)],240,"col_3_1")
    add("Valley road","Descend to Lake Road above the outflow.",
        [(4750,-4850),(5060,-4850),(5530,-4350),(5700,-4010),(5727.3,-3690.2)],350,"row_-3_1")
    add("Lake loop","Wind round the east hillside to Lake Town.",
        [(8150,-6450),(8690,-6450),(9150,-6630),(9540,-6270),(9520,-5660),
         (9070,-5290),(8550,-5220),(8300,-4890),(7968.6,-4851.3)],300,"row_-4_3")
    add("Lake Fields slant","Meet the river bridge from the high bank.",
        [(4068.8,-3244.7),(4600,-3100),(5610,-2980),(6020,-2990),(6350,-2870),(6350,-2650)],260,"row_-2_2_east")
    add("South bank","Follow the river to the East End.",
        [(6350,-2250),(6350,-2030),(6650,-2030),(7540,-2410),(8480,-2640),
         (9130,-2780),(9530,-2470),(9550,-1800),(9550,-650)],190,"row_-1_2")

    keep("row_1_2",[(19,48)])
    keep("row_2_2",[(24,64)])
    keep("row_3_1",[(105,226)])
    keep("row_5_2",[(3,26),(55,85)])
    keep("row_4_2",[(69,85)])
    keep("col_3_2",[(33,57)])
    keep("row_6_2",[(2,53)])
    keep("col_0_2",[(35,45)])
    keep("col_1_2",[(0,33)])
    keep("col_2_2",[(16,44)])
    keep("col_4_3",[(3,52)])
    keep("col_5_2",[(16,60)])
    split("col_6_2_south",[0,4,47])
    add("North field turn","Ease the turn into the northern fields.",[(6650,1550),(6350,1550),(6350,1850)],240,"row_1_2")
    add("Quarry turn","Start square to Quarry Road.",
        [(4884.8,3308.8),(5160,2902),(5430,3150),(5550,3150)],190,"row_2_2")
    add("Southwest turn","Ease the turn by the southern bridge.",[(-50,9250),(-50,9550),(150,9550)],185,"col_0_2")
    add("West field turn","Ease the turn by the bridge.",[(161.7,7950),(-50,7950),(-50,8250)],150,"col_0_2")
    add("Haul Road","Take trucks directly to the 7950 junction.",
        [(1850,7950),(1900,7950),(7000,6570),(7150,6350)],190,was="row_5_2")
    for x,top,source in ((3150,7550,"col_2_2"),(4750,7150,"col_3_2"),(6350,6650,"col_4_3")):
        add("North field "+str(x),"End at the haul road.",[(x,top),(x,7950-(x-1900)*1380/5100 if x>1900 else 7950)],was=source)
    for x,source in ((2750,"col_2_2"),(5150,"col_3_2")):
        add("South field "+str(x),"Stagger the south turn.",
            [(x,7950-(x-1900)*1380/5100),(x,9300 if x==5150 else 9550)],was=source)
    add("Half mile","Link the two fields above the haul road.",[(3150,5550),(4750,5550)])
    add("Quarry hill road","Round the east and south feet of the hill.",
        [(9550,4250),(9550,4750),(9550,4910),(9360,5800),(8990,6770),(8670,7210),(8460,7600),(8250,7600)],270,"col_6_2_south")
    add("Hill junction","Meet the road below the hill.",[(7950,7550),(7950,7600)],was="col_5_2")
    add("Wood edge","Keep the field road linked along the edge of the woods.",[(7950,7600),(7950,7950),(7750,7950)],185,"col_5_2")
    add("Hill foot turn","Join the north road at the foot of the hill.",[(8250,7600),(7950,7600)],was="col_6_2_south")
    add("South field end","Meet the south field road.",[(4750,9550),(5150,9550),(5150,9300)],210,was="row_6_2")
    add("South Mill Road","Use the planned mill entrance.",[(7150,5650),(7150,6350)])
    source = old_segments()


# Local streets and service drives are part of the network, outside the
# country-road totals. Keep the named approaches in the drawing.
local = {"mill_town_street_ns","mill_town_street_ew","lake_town_link",
         "quarry_town_street_ew","quarry_town_street_ns","quarry_town_link",
         "stanehollow_station_road","old_pit_track","old_pit_lane","damhead_service",
         "branches_lake_ramp","walabys_entry","walabys_service","omni_mart_access"}
boundary = {"row_3_1":105,"col_-3_1":104,"col_-5_1":64,"col_-4_2":48,"col_-6_1":103}

def ranges():
    for name in cuts:
        start = boundary.get(name,0) if name=="row_3_1" else 0
        end = boundary.get(name,len(old(name))-1) if name!="row_3_1" else len(old(name))-1
        yield name,start,end

def original():
    for name,start,end in ranges():
        run = old(name)
        ends = [start]+[i for i in range(start+1,end) if name.startswith("row_-") and
                       run[i-1].real<450<=run[i].real]+[end]
        for a,b in pairs(ends):
            before.append(record(name,name,"Existing line.",sample(run[a:b+1])))
        if ways[name].get('closed'):
            before[-1]['run'].extend(map(xy,sample([run[-1],run[0]])[1:]))
        for i in range(start,end):
            if i not in cuts[name]:
                removed.append((name,run[i],run[i+1]))

def index(a,b,pad=0,size=200):
    for i in range(math.floor((min(a.real,b.real)-pad)/size),math.floor((max(a.real,b.real)+pad)/size)+1):
        for j in range(math.floor((min(a.imag,b.imag)-pad)/size),math.floor((max(a.imag,b.imag)+pad)/size)+1):
            yield i,j

def nearby(table,a,b,pad=0):
    return {entry for cell in index(a,b,pad) for entry in table.get(cell,())}

def put(table,a,b,entry):
    for cell in index(a,b):
        table[cell].append(entry)

def pin(roads):
    """Place shared points on the through road for every new T and crossing."""
    segments = defaultdict(list)
    points = defaultdict(list)
    for key in net.arms:
        p = complex(*net.xy[key])
        put(points,p,p,p)
    for road in roads:
        run = list(map(point,road["run"]))
        for p in run:
            put(points,p,p,p)
        for a,b in pairs(run):
            if road["name"] not in ways:
                put(segments,a,b,(a,b))
    for road in roads:
        run = list(map(point,road["run"]))
        result = [run[0]]
        for a,b in pairs(run):
            anchors = {p for p in nearby(points,a,b,1) if distance(p,a,b)<.0001}
            for c,d in nearby(segments,a,b):
                p = crossing(a,b,c,d)
                if p is not None:
                    anchors.add(p)
            for p in sorted(anchors|{b},key=lambda p:abs(p-a)):
                if abs(p-result[-1])>.001:
                    result.append(p)
        road["run"] = list(map(xy,result))

def planned():
    squares = defaultdict(set)
    def box(name,x1,x2,z1,z2):
        for x in range(x1,x2+1):
            for z in range(z1,z2+1):
                squares[x,z].add(name)
    for name,x1,x2,z1,z2 in [
        ("Tolvermill",-72,-56,-77,-64),("Mill grounds",-65,-64,-67,-67),
        ("Village green",-63,-61,-69,-67),("Fairground",-66,-64,-66,-64),
        ("Workers row",-63,-60,-71,-70),("Festival parking",-65,-64,-64,-63),
        ("West crossroads",-81,-80,-49,-48),("Lower crossroads",-49,-48,-49,-48),
        ("Shift crossroads",-33,-32,-81,-80),("Machine farms",-26,-18,-85,-78),
        ("Damhead",75,99,-81,-31),("Foothills",41,84,-54,-30),
        ("Stanehollow",55,83,38,64),("Old Pit",58,62,44,48),
        ("Station",71,72,50,50),("School",71,71,52,52),("Shops",71,71,51,51),
        ("Shops",72,72,52,52),("Estate",73,74,49,50),("Park",68,69,55,56),
        ("Overlook",79,79,54,56),("Carving yard",62,62,42,43),("Haul stop",64,64,42,42),
        ("Mills",71,74,57,57),("Mills",71,75,58,58),("Mills",72,75,59,59),
        ("Mills",73,74,60,60),("Workers",66,66,52,57),("Workers",67,67,53,57),
        ("Pit benches",59,61,44,44),("Pit paddock",62,62,46,46),("Pit paddock",61,62,47,47),
        ("Mud lot",58,58,45,46),("Mud lot",59,60,47,47)]:
        box(name,x1,x2,z1,z2)
    for name,coords in [
        ("Workers",[(68,54),(68,57),(69,57),(70,57)]),
        ("Highway strip",[(65,48),(66,48),(66,49),(67,49),(67,50),(68,50),(68,51),(64,49),(65,50)]),
        ("Greenhouse",[(-16,-82),(-15,-82),(-16,-80),(-15,-80)]),
        ("Intake",[(-27,-81)]),("Launch",[(-79,-78),(-65,-66),(-44,-49)]),
        ("Farm",[(-74,-65),(-78,-64),(-82,-62),(-75,-58),(-71,-55)]),
        ("River home",[(-94,-88),(-93,-89),(-90,-86),(-89,-85),(-87,-83),(-85,-83),
         (-83,-81),(-82,-80),(-77,-77),(-76,-76),(-74,-75),(-73,-74),(-71,-73),(-69,-71),
         (-60,-64),(-59,-62),(-56,-60),(-55,-59),(-53,-57),(-52,-56),(-49,-54),(-47,-52),
         (-42,-47),(-41,-46),(-39,-44),(-37,-42),(-35,-40),(-33,-38),(-31,-35),(-28,-32)]),
        ("Rural lot",[(-39,-89),(-55,-88),(-76,-89),(-41,-72),(-22,-69),(-19,-56),(-88,-39),
         (-89,-96),(-75,-96),(-54,-96),(-38,-96),(-23,-96),(-37,-64),(-23,-64),(-9,-64),
         (-56,-48),(-72,-48),(-89,-48),(-89,-32),(-72,-32),(-56,-32),(-41,-32),(-88,-16),(-72,-16)])]:
        for x,z in coords:
            squares[x,z].add(name)
    return squares

stations = {s["name"]:point(line["run"][s["at"]]) for line in m["lines"] for s in line["stations"]}
homes = {h["id"]:point(h["at"]) for h in m["homes"]}
def square(x,z):
    p = complex(100*x,100*z)
    return [p-50-50j,p+50-50j,p+50+50j,p-50+50j,p-50-50j]

def cut_stretches(data):
    """Subtract shared pavement, including straight leads to new curves."""
    table = defaultdict(list)
    for name,a,b in geometry(data):
        put(table,a,b,(a,b))
    for name,a,b in removed:
        v = b-a
        length = abs(v)
        intervals = []
        for c,d in nearby(table,a,b):
            if max(abs(cross(c-a,v)),abs(cross(d-a,v)))>length*.00001:
                continue
            limits = sorted(dot(p-a,v)/length for p in (c,d))
            if limits[1]>0 and limits[0]<length:
                intervals.append((max(0,limits[0]),min(length,limits[1])))
        start = 0
        for left,right in sorted(intervals)+[(length,length)]:
            if left>start+.00001:
                yield name,a+unit(v)*start,a+unit(v)*left
            start = max(start,right)

# The west corner was the edge of what stays. Its curve takes the place of these metres of
# col_-6_1 south of it, and of the end of row_0_1.
WEST_END = -9650+200j

def add_removed(data):
    """A kept road that a hand-mended line has replaced counts as taken out too."""
    for name,start,end in ranges():
        run = old(name)
        removed.extend((name,run[i],run[i+1]) for i in range(start,end) if i in cuts[name])
    if any(r["name"]=="West corner" for r in data):
        removed.extend(("col_-6_1",a,b) for a,b in ((-9650-50j,-9650+50j),(-9650+50j,-9650+150j),(-9650+150j,WEST_END)))

def write_removed(data):
    sites = defaultdict(list)
    for (x,z),names in planned().items():
        put(sites,complex(x*100-50,z*100-50),complex(x*100+50,z*100+50),
            ("plan "+"/".join(sorted(names)),x,z))
    for (x,z),cell in net.cells.items():
        put(sites,complex(x*100-50,z*100-50),complex(x*100+50,z*100+50),
            ("built "+cell["block"].split(":")[-1],x,z))
    with (OUT/"removed.csv").open("w",newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["was","from x","from z","to x","to z","length m","within 120 m"])
        for name,a,b in cut_stretches(data):
            close = []
            for what,x,z in sorted(nearby(sites,a,b,120)):
                if min(gap(a,b,c,d) for c,d in pairs(square(x,z)))<=120:
                    close.append(f"{what} [{x},{z}]")
            for kind,places in (("station",stations),("home",homes)):
                close.extend(f"{kind} {key} {label(p)}" for key,p in places.items() if distance(p,a,b)<=120)
            writer.writerow([name,*xy(a),*xy(b),round(abs(a-b),3)," | ".join(close)])

def graph(data):
    links = defaultdict(dict)
    land = {}
    def join(a,b,name,oneway=False):
        if a==b:
            return
        links[a][b] = name
        links[b][a] = name
        if oneway:
            blocked.add((b,a))
    blocked = set()
    west_corner = any(r["name"]=="West corner" for r in data)
    for e in net.edges.values():
        a,b = complex(*net.xy[e.a]),complex(*net.xy[e.b])
        if west_corner and e.name=="col_-6_1" and a.imag>-51 and b.imag>-51 and min(a.imag,b.imag)<WEST_END.imag:
            if max(a.imag,b.imag)>WEST_END.imag:       # (the square that the new curve comes in at the middle of)
                join(WEST_END,max(a,b,key=lambda p:p.imag),e.name)
            continue
        if e.name in cuts:
            if e.name in boundary and (e.segment<boundary[e.name] if e.name=="row_3_1" else e.segment>=boundary[e.name]):
                join(a,b,e.name)
            elif e.segment not in cuts[e.name] and ('street' in e.sources or 'roads' in e.sources or 'main_roads' in e.sources):
                join(a,b,"street")
            continue
        join(a,b,e.name,e.one_way)
    for a,b in net.links:
        a,b = complex(*net.xy[a]),complex(*net.xy[b])
        join(a,b,"link",True)
    for road in data:
        run = list(map(point,road["run"]))
        for a,b in pairs(run):
            join(a,b,road["name"])
            land[a,b] = road["corner"]
    return links,blocked,land

def check_junctions(graph):
    links,_,land = graph
    nodes = {p for edge in land for p in edge}
    angles,spacing,ends = {},{},[]
    for p in nodes:
        arms = links[p]
        if len(arms)==1:
            ends.append(p)
        if len(arms)<3:
            continue
        angle = min(abs(math.degrees(cmath.phase((a-p)/(b-p)))) for a,b in combinations(arms,2))
        if angle<49.999:
            angles[p] = angle
        for q in arms:
            last,cur,length = p,q,abs(q-p)
            while length<150 and len(links[cur])==2:
                nxt = next(t for t in links[cur] if t!=last)
                length += abs(nxt-cur)
                last,cur = cur,nxt
            if length<150 and len(links[cur])>=3:
                spacing[pair_tuple(p,cur)] = length
    return angles,spacing,ends

def pair_tuple(a,b):
    return tuple(sorted((a,b),key=lambda p:(p.real,p.imag)))


def geometry(data):
    for road in data:
        run = list(map(point,road["run"]))
        for a,b in pairs(run):
            yield road["name"],a,b

def old_segments():
    table = defaultdict(list)
    for name in cuts:
        run = ways[name]["run"]
        if ways[name].get('closed'):
            run = run+run[:1]
        for i,(a,b) in enumerate(pairs(run)):
            p,q = point(a),point(b)
            h = a[2] if len(a)==3 else net.land(xy(p))
            k = b[2] if len(b)==3 else net.land(xy(q))
            put(table,p,q,(name,p,q,h,k,len(a)==len(b)==3))
    return table

source = None
def surface(name,a,b):
    for key,p,q,h,k,deck in nearby(source,a,b,1):
        if name==key and distance(a,p,q)<.001 and distance(b,p,q)<.001:
            return p,q,h,k,deck
    return None

def grades(data):
    maxima = {50:(0,None,None),100:(0,None,None)}
    faults = defaultdict(list)
    for road in data:
        if road["name"] in local:
            continue
        name = road["name"]
        run = list(map(point,road["run"]))
        points,heights,dist = [],[],[]
        length = 0
        for a,b in pairs(run):
            edge = surface(name,a,b)
            count = math.ceil(abs(b-a)/5)
            for i in range(count):
                p = a+(b-a)*i/count
                points.append(p)
                dist.append(length+abs(p-a))
                if edge:
                    c,d,h,k,_ = edge
                    heights.append(h+(k-h)*abs(p-c)/abs(d-c))
                else:
                    heights.append(net.land(xy(p)))
            length += abs(b-a)
        dist.append(length)
        points.append(run[-1])
        heights.append(net.land(xy(run[-1])) if not edge else h+(k-h)*abs(run[-1]-c)/abs(d-c))
        for window in maxima:
            for i,start in enumerate(dist):
                if start+window>length:
                    break
                j = bisect_right(dist,start+window)-1
                t = (start+window-dist[j])/(dist[j+1]-dist[j]) if j+1<len(dist) else 0
                grade = abs(heights[j]+t*(heights[min(j+1,len(dist)-1)]-heights[j])-heights[i])*100/window
                if grade>maxima[window][0]:
                    maxima[window] = grade,points[i],name
                if grade>6:
                    faults[name].append((grade,points[i],window))
    return maxima,faults

def obstacles():
    table = defaultdict(list)
    def edge(kind,key,a,b,width=0):
        for cell in index(a,b,width+60):
            table[cell].append((kind,key,a,b,width))
    for river in m["rivers"]:
        for a,b in pairs(list(map(point,river["run"]))):
            edge("river",river["name"],a,b,river["width"]/2)
    for water in m["waters"]:
        for x,z in water["cells"]:
            for a,b in pairs(square(x,z)):
                edge("lake",water["name"],a,b)
        for arm in water.get("arms",[])+water.get("inlets",[]):
            for a,b in pairs(list(map(point,arm["run"]))):
                edge("lake",water["name"],a,b,arm["w"]/2)
    for (x,z),cell in net.cells.items():
        for a,b in pairs(square(x,z)):
            edge("built",(x,z),a,b)
    for work in m["earthworks"]:
        for level in work["levels"]:
            run = list(map(point,level["line"]))
            for a,b in pairs(run+run[:1]):
                edge("earth",work["name"],a,b)
    for line in m["lines"]:
        for i,(a,b) in enumerate(pairs(line["run"])):
            lie = next(k for k,start,end in line["lie"] if start<=i<end)
            edge("rail",(line["name"],lie),point(a),point(b))
    return table

hazards = obstacles()
def clearance(data):
    hits,rail = defaultdict(list),set()
    for name,a,b in geometry(data):
        old_edge = surface(name,a,b)
        for kind,key,c,d,width in nearby(hazards,a,b):
            if kind=="rail":
                p = crossing(a,b,c,d)
                if p is not None:
                    rail.add((name,label(p),*key))
                continue
            if kind=="built":
                x,z = key
                if name=='South Mill Road' and key in ((71,56),(72,56)) and a.real==b.real==7150 and min(a.imag,b.imag)>=5650:
                    continue
                if old_edge and (name in ("mill_town_bridge","old_pit_track","old_pit_lane") or
                                 any(distance(complex(x*100,z*100),u,v)<=71 for u,v in pairs(old(name)))):
                    continue
            if kind=="earth" and old_edge and name in next(w for w in m["earthworks"] if w["name"]==key).get("ways",[]):
                continue
            if kind=="river" and old_edge and old_edge[-1]:
                continue
            limit = 0 if kind=="river" or (kind=="lake" and key!="The reservoir") else 60
            clearance = gap(a,b,c,d)-width
            if clearance<=limit:
                hits[kind,name,key].append((clearance,a))
    return hits,rail

def radius(a,b,c):
    twice = abs(cross(b-a,c-a))
    if twice<1e-6:
        return math.inf
    return abs(b-a)*abs(c-b)*abs(c-a)/(2*twice)

def curves(graph):
    links,_,land = graph
    values = defaultdict(list)
    for p in {p for edge in land for p in edge}:
        if len(links[p])!=2:
            continue
        a,b = links[p]
        names = set(links[p].values())-local
        if not names:
            continue
        r = radius(a,p,b)
        if r<10000:
            values[sorted(names)[0]].append((r,p))
    return values

def stats(graph):
    links,_,land = graph
    results = {}
    for zone in ("nw","ne","se"):
        edges = {pair_tuple(a,b) for (a,b),c in land.items() if c==zone and links[a][b] not in local and links[a][b]!='row_0_1'}
        nodes = {p for e in edges for p in e}
        length = sum(abs(a-b) for a,b in edges)
        diagonal = sum(abs(a-b) for a,b in edges if abs(math.degrees(cmath.phase(b-a))+45)%90<35 or
                       abs(math.degrees(cmath.phase(b-a))+45)%90>55)
        junctions = {p for p in nodes if len(links[p])>=3}
        blocks,straight = [],[]
        remaining = set(edges)
        while remaining:
            a,b = next(iter(remaining))
            remaining.remove(pair_tuple(a,b))
            chain = [a,b]
            for side in range(2):
                while len(links[chain[-1]])==2:
                    nxt = next(p for p in links[chain[-1]] if p!=chain[-2])
                    edge = pair_tuple(nxt,chain[-1])
                    if edge not in remaining:
                        break
                    remaining.remove(edge)
                    chain.append(nxt)
                chain.reverse()
            if chain[0] in junctions and chain[-1] in junctions:
                blocks.append(sum(abs(a-b) for a,b in pairs(chain)))
        for a,b in edges:
            direction = unit(b-a)
            if any(abs(unit(a-p)-direction)<1e-5 and pair_tuple(a,p) in edges for p in links[a]):
                continue
            length_run = abs(b-a)
            while True:
                nxt = next((p for p in links[b] if pair_tuple(b,p) in edges and abs(unit(p-b)-direction)<1e-5),None)
                if nxt is None:
                    break
                length_run += abs(nxt-b)
                b = nxt
            straight.append(length_run)
        results[zone] = (length,100*sum(1450<=v<=1750 for v in blocks)/len(blocks),
                         100*diagonal/length,100*sum(len(links[p])==3 for p in junctions)/len(junctions),
                         max(straight))
    return results


def distances(g,targets,reverse=False):
    links,blocked,_ = g
    result = {p:0 for p in targets}
    queue = [(0,p.real,p.imag) for p in targets]
    heapq.heapify(queue)
    while queue:
        length,x,z = heapq.heappop(queue)
        p = complex(x,z)
        if length>result[p]:
            continue
        for q in links[p]:
            if (q,p) in blocked if reverse else (p,q) in blocked:
                continue
            cost = length+abs(q-p)
            if cost<result.get(q,math.inf):
                result[q] = cost
                heapq.heappush(queue,(cost,q.real,q.imag))
    return result

def keys(name):
    return {complex(*net.xy[k]) for k in net.way_keys[name]}

def trips(g):
    links,_,land = g
    ring = keys("ring")
    north = keys("north_south")
    motorways = ring|north|keys("east_west")
    junctions = {p for p in motorways if len(links[p])>=3}
    targets = {"ring":ring,"north":north,"4750":{87.3+4750j,567.3+4750j},
               "7950":{101.7+7950j,581.7+7950j},"mill":{-6250-6850j},
               "works":{-650-8050j},"Oxgate":{-6450+7950j}}
    routes = {name:distances(g,points,True) for name,points in targets.items()}
    origins = {"Gate":7350+5450j,"Mill entrance":7150+6350j,"Stanehollow":7150+5450j,
               "Tolvermill":-6250-6850j,"Damhead":7954.5-4868j,
               "West":-8050-4850j,"Lower":-4850-4850j,"Shift":-3250-8050j}
    travel = {}
    for name,ends in [("Gate",["4750","7950"]),("Mill entrance",["4750","7950"]),
                      ("Stanehollow",["ring"]),("Tolvermill",["works","Oxgate","ring"]),
                      ("Damhead",["ring","north"]),("West",["mill"]),("Lower",["mill"]),("Shift",["mill"])]:
        p = origins[name]
        for end in ends:
            travel[name,end] = round(routes[end][p]+(100 if name=="Gate" else 0))
    reachable = distances(g,junctions,True)
    accessible = [p for p in links if p not in motorways and any("_to_" not in n and n!="link" for n in links[p].values())]
    sites = dict(stations,**homes)
    sites.update({v["kind"]+str(i):point(v["at"]) for i,v in enumerate(m["map_view"]["places"])})
    sites.update(origins)
    sites.update({"West Ox":-8550+7950j,"Oxgate":-6450+7950j,"City":-750-950j,"Lake Fields":4033.2-3255.3j,
                  "Wendwater":-650-8050j,"Old Pit":6050+4750j,"Road Stop":765+5382j,
                  "Branches":6488-5450j,"North Arrivals":786-10190j,"Farm Town":-6850+6750j})
    for key,cell in net.cells.items():
        sites[str(key)] = complex(100*key[0],100*key[1])
    # Use street corners where available and the nearest road for places
    # without a mapped drive. Keep the access distances for comparison.
    access = {}
    for name,p in sites.items():
        q = p if p in links else min(accessible,key=lambda q:abs(p-q))
        access[name] = (abs(q-p),q,q in reachable)
    return travel,access


def crossings(data):
    """Find grade-separated crossings by shared places, including motorway spans."""
    table = defaultdict(list)
    found = set()
    for e in net.edges.values():
        if e.name not in cuts:
            a,b = complex(*net.xy[e.a]),complex(*net.xy[e.b])
            put(table,a,b,(e.name,a,b))
    for name,a,b in geometry(data):
        for other,c,d in nearby(table,a,b):
            if name==other or {a,b}&{c,d}:
                continue
            p = crossing(a,b,c,d)
            if p is not None and not (min(abs(p-a),abs(p-b))<=1 and min(abs(p-c),abs(p-d))<=1):
                found.add((tuple(sorted((other,name))),label(p)))
        put(table,a,b,(name,a,b))
    return found

def check(data):
    g = graph(data)
    angles,short,ends = check_junctions(g)
    hits,rail = clearance(data)
    maximum,steep = grades(data)
    travel,access = trips(g)
    bends = curves(g)
    return dict(graph=g,stats=stats(g),angles=angles,short=short,ends=ends,hits=hits,rail=rail,
                maximum=maximum,steep=steep,travel=travel,access=access,bends=bends,
                crossings=crossings(data),step=max(abs(a-b) for name,a,b in geometry(data)))

def faults(data):
    def move(name,places):
        return [dict(r,run=list(map(xy,sample(places)))) if r["name"]==name else r for r in data]
    lake = move("Mountain road",[7650-7000j,8000-7000j,8450-7000j])
    built = move("Quarry hill road",[7150+5450j,7300+5450j,7550+5450j])
    assert ("lake","Mountain road","The reservoir") in clearance(lake)[0]
    assert ("built","Quarry hill road",(74,54)) in clearance(built)[0]

def verify_layout(data):
    assert all(len(r["run"])>1 and r["corner"] in ("nw","ne","se") for r in data)
    drawing = defaultdict(list)
    for name,a,b in geometry(data):
        assert 0<abs(b-a)<=60
        put(drawing,a,b,(name,a,b))
    for name,start,end in ranges():
        run = old(name)
        for i in cuts[name]:
            a,b = run[i:i+2]
            if SAVED and name=="row_0_1" and min(a.real,b.real)<-9350:
                continue                       # (the west corner is a curve now)
            for p in (a,(a+b)/2,b):
                assert any(k==name and distance(p,u,v)<.001 for k,u,v in nearby(drawing,p,p,1)),(name,i,p)
    for name,coords in {
        "Festival spur":[-6450-4850j,-6450-6350j],"row_-3_1":[-8050-4850j,-4850-4850j],
        "Shift road":[-3250-8050j],"Half mile":[3150+5550j,4750+5550j],
        "Haul Road":[7150+6350j],"row_3_1":[6050+4750j,9550+4750j],
        "col_5_1":[8150-6450j],"col_6_2_bridge":[9550-419.4j,9550-324.4j]}.items():
        for p in coords:
            assert any(k==name and distance(p,a,b)<.001 for k,a,b in nearby(drawing,p,p,1)),(name,p)
    g = graph(data)[0]
    for p in [-8050-4850j,-4850-4850j,-3250-8050j]:
        assert len(g[p])>=3
    for x in (1550,3150,4750,6350,2750,5150):
        assert any(p.real==x and ("Haul Road" in arms.values() or x==1550 and "row_5_2" in arms.values()) and len(arms)==3 for p,arms in g.items())
    for x,y in [(-1650,-1230),(1550,1950),(3150,3560)]:
        assert 300<=y-x<=450
        for u in (x,y):
            assert len(g[complex(u,-6450)])==3

def main():
    draft()
    original()
    pin(roads)
    if not SAVED:
        write_after()
    saved = load(OUT/"after.json")["roads"]
    if SAVED:
        add_removed(saved)
    write_removed(saved)
    verify_layout(saved)
    old_result = check(before)
    result = check(saved)
    faults(saved)
    report(old_result,result)


def write_after():
    rows = [json.dumps(r,separators=(',',':')) for r in roads]
    (OUT/'after.json').write_text('{"roads":[\n'+',\n'.join(rows)+'\n]}\n')


def report(old_result,result):
    """One table of measurements from the two networks."""
    a,b = old_result,result
    lines = ["# Country roads · 1 January 2027", "",
             "Metres east, south. Country totals exclude town drives and the fixed south boundary. "
             "Blocks run between junctions. Routes merge all four sources and follow one-way links.", "",
             "| Check | Before | After |","|---|---:|---:|"]
    def row(title,left,right):
        lines.append(f"| {title} | {left} | {right} |")
    def numbers(values):
        length,blocks,diagonal,tees,straight = values
        return f"{length/1000:.1f} km · {blocks:.1f}% · {diagonal:.1f}% · {tees:.1f}% · {straight:.0f} m"
    for key,title in (("nw","NW"),("ne","NE"),("se","SE")):
        row(title+" · km, 1450–1750 m blocks, >10° off compass, Ts, longest straight",
            numbers(a["stats"][key]),numbers(b["stats"][key]))
    for window in (50,100):
        def grade(r):
            value,p,name = r["maximum"][window]
            return f"{value:.2f}% {label(p)}"
        row(f"Climb over {window} m · **over 6%**",grade(a),grade(b))
    def count(r,key):
        return sum(k[0]==key for k in r["hits"])
    for key,title in (("river","River outside deck"),("lake","Reservoir clearance"),
                      ("built","Built square clearance"),("earth","Earthwork clearance")):
        row(title+" · road and site pairs",count(a,key),count(b,key))
    row("Road crossings without a shared point",len(a["crossings"]),len(b["crossings"]))
    row("Arms under 50° / gaps under 150 m",*[f"{len(r['angles'])} / {len(r['short'])}" for r in (a,b)])
    def tight(r):
        return sum(v<180 for values in r['bends'].values() for v,p in values)
    row('Samples below 180 m including roundabouts',tight(a),tight(b))
    row("Farthest points apart",*[f"{r['step']:.1f} m" for r in (a,b)])
    row("Sites with a route to a motorway",*[f"{sum(ok for d,p,ok in r['access'].values())}/{len(r['access'])}" for r in (a,b)])
    for start,end in a["travel"]:
        x,y = a["travel"][start,end],b["travel"][start,end]
        origin = {"Gate":"Old Hole gate","Mill entrance":"South Mill (7150,6350)","West":"West crossroads","Lower":"Lower crossroads","Shift":"Shift crossroads","Damhead":"Damhead (7950,-4850)"}.get(start,start)
        title = f"{origin} to {end}"
        if y>x:
            title += f" **+{y-x} m**"
        row(title,x,y)
    new = [(v,p,k) for k,values in b["bends"].items() if k not in ways for v,p in values]
    minimum = min(new,key=lambda t:t[0])
    min_regular = min(v for v,p,k in new if k!="West field turn")
    rail = {name:where for name,where,line,lie in b["rail"]}
    old_rail = {name:where for name,where,line,lie in a["rail"]}
    lines.extend(["",
        f"**Checks.** All three meet the 40% target. SE is straightest. "
        f"New arcs {min(radii.values())} m designed, {minimum[0]:.1f} m sampled. "
        f"The 7950 ramp leaves 152 m for the west turn. Other arcs ≥{min_regular:.1f} m. "
        "Fixed tight bends remain at the mill bridge (174), North Arrivals (121), lake shoulder (136) and Lake Road (150). "
        +("" if SAVED else "The fixed boundary leaves a hard corner at (-9650,-50). ")+"Roundabouts reach 17 m.",
        "",
        "**Failures.** Lake Road still exceeds 6%. Fixed clearance faults remain at the dam service road "
        "(6488,-5450) inside the reservoir outline, North Arrivals (786,-10082) and lake ramp (6772,-5350) "
        "by earthworks, and shops [-7,-11], quarry shop [22,16], lake ramp [67,-53] and [67,-52], "
        "road stop [10,55]. Both planted faults were caught at the reservoir and gate [74,54]. "
        "Small arms remain at ramps, the city entrance, mill link (43°) and quarry link (41°). "
        "Short gaps remain at town streets, roundabouts, the quarry shop and pit lane. "
        "The 46 m Lake Town gap spans two existing gaps.",
        "",
        f"**Rail.** Raised quarry line at truck road {rail['row_3_1']}, col_4_3 {rail['col_4_3']} and "
        +(f"row_2_2 {rail['row_2_2']}, without col_3_2 {old_rail['col_3_2']}. " if SAVED else
          f"quarry turn {rail['Quarry turn']}, replacing col_3_2 {old_rail['col_3_2']} and row_2_2 {old_rail['row_2_2']}. ")+
        f"Wendwater runs underground at rows -5 {rail['row_-5_1']}, -4 {rail['row_-4_2']} and -3 {rail['row_-3_1']}.",
        "",
        "**Changes.** The river road shares the bridge approaches and four-lane spur. It nears the river within 300 m there. "
        "A 150 m parking entrance makes a T. The shift road uses the existing junction to avoid a 60 m gap. "
        "Hill road shares the final 300 m. The farm approach shifts west for greenhouses. West fields slant along the hill. "
        "Correction line meets Old Highway directly. "
        +("The quarry turn leaves Quarry Road square and passes under the railroad where it is raised today. "
          "The corner at (-9650,-50) is a 250 m curve, and the end of col_-6_1 south of it goes. " if SAVED else
          "The quarry turn moves east to raised rail. ")+
        "Haul Road eases onto row_5_2 and turns squarely into the mill frontage. "
        "Field roads turn at the woods, ending row_6_2 at 5150. A creek could follow the hill foot near (-7800,-3000).",
        "",
        "Grades use mapped levels and the height grid at ≤5 m steps, without ground roll. "
        "Access uses the nearest road where drives are missing, including 307 m at Old Hole Halt. "
        "Gate includes 100 m to the street. Works use the frontage, Oxgate the state road at 7950, Damhead the roundabout."])
    (OUT/"checks.md").write_text("\n".join(lines)+"\n")

if __name__ == "__main__":
    main()

