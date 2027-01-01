"""Region road graph. Run python3 -B tools/road_net.py for the map checks.

Nodes are game keys (grid corner or made place). arms includes incoming
one-way roads. outgoing is directed. Named joins are links, not pavement.
Heights are explicit road levels or estimates from the raw height grid.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
import json
import math
from pathlib import Path
import re

SRC = Path(__file__).resolve().parents[2] / "src"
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
    info["buildings"] = re.findall(r'^\[node name="([^"]+)" .*parent="Buildings"', raw, re.M)
    info["drives"] = []
    for node in raw.split("[node ")[1:]:
        title = node.splitlines()[0]
        if not re.search(r"drive|access|entry|entrance|apron|mouth|lane|road", title, re.I):
            continue
        transform = re.search(r"transform = Transform3D\(([^)]+)", node)
        size = re.search(r"size = Vector2\(([^)]+)", node)
        if transform and size:
            tr = list(map(float, transform[1].split(",")))
            w, d = map(float, size[1].split(","))
            info["drives"].append((title.split('"')[1], tr[9], tr[11],
                                   abs(tr[0])*w+abs(tr[6])*d, abs(tr[2])*w+abs(tr[8])*d))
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
    def __init__(self, path=SRC / "region.json"):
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

    def degree(self, k):
        return len(self.arms[k]) + sum(k in ab for ab in self.links)

    def through(self, k):
        if self.degree(k) != 2 or k in self.link_nodes:
            return False
        a, b = self.arms[k]
        return ((k in self.outgoing[a] and b in self.outgoing[k]) or
                (k in self.outgoing[b] and a in self.outgoing[k]))


def build(path=SRC / "region.json"):
    return RoadNet(path)


def self_test(net):
    counts = Counter(e.source for e in net.edges.values())
    print("Measured", len(net.cells), "blocks,", len(net.grid_sources), "grid sides,",
          len(net.arms), "nodes,", len(net.edges), "edges,", counts, len(net.links), "links")
    print("Measured", len(net.way_keys), "ways,", sum(map(len, net.way_keys.values())), "places")
    assert len(net.way_keys) == 187 and sum(map(len, net.way_keys.values())) == 6368
    assert counts["ways"] == 6368 - 187 + 8
    assert len(net.links) == 2
    assert net.xy[-7, -9] == (-750, -950)
    assert net.way_keys["old_highway"][0] == net.way_keys["avenue_north_west"][-1] == (-7, -9)
    assert net.degree((-7, -9)) > 2
    assert net.edges[(-7, -9), (-6, -9)].speed == 12
    assert net.edges[(-7, -9), (-6, -9)].source == "main_roads"
    circle = net.way_keys["circle"]
    assert net.xy[circle[0]] == (-188, -450)
    assert circle[-1] in net.arms[circle[0]] and circle[-1] not in net.outgoing[circle[0]]
    assert net.degree(circle[0]) == 3
    assert net.way_keys["west_ox_main"][0] == net.way_keys["row_5_1"][0] == (-85, 80)
    bridge = net.way_keys["col_6_2_bridge"]
    assert bridge[0] in net.way_keys["roundabout_east_end_north"]
    assert net.degree(bridge[0]) == 3
    assert net.edges[pair(*bridge[:2])].cut
    assert net.edges[pair(*bridge[1:3])].deck
    assert net.edges[pair(*bridge[:2])].heights == (16.4, 16.4)
    assert net.through((-33, 16)) and net.degree((-33, 15)) == 4
    assert {e.speed for e in net.arms[-33, 16].values()} == {11, 20}
    assert net.through((-96, -96)) and net.degree((-80, 80)) >= 3
    assert net.edges[(-80, 77), (-80, 78)].sources == ("street", "ways")
    assert net.degree((4, -6)) == 2 and net.edges[(4, -6), (4, -5)].speed == 8
    assert any(net.xy[k] == (-7050, 4750) and k[1] == ROW for k in net.way_keys["row_3_1"])
    assert net.corner_height((-70,48)) == 21.8
    assert (-70,48) not in net.arms
    assert len(net.cells) == 1838 and len(net.grid_sources) == 2408
    streets = {ab for ab, src in net.grid_sources.items() if "street" in src or "main_roads" in src}
    assert len(streets) == 1994 and len({k for ab in streets for k in ab}) == 1116
    assert sum(e.source == "ways" and e.a[1] != ROW and e.b[1] != ROW and
               math.dist(e.a, e.b) == 1 for e in net.edges.values()) == 3294
    assert len(net.edges) == 8549 and len(net.arms) == 7350
    print("Map checks passed")


if __name__ == "__main__":
    self_test(build())
