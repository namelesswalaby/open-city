"""Survey through bends. Run with python3 -B tools/hard_corners.py.

Distances in metres. Geometry is plan view. A window collects signed
heading changes along the road, never across an additional arm.
"""
import ast
import csv
import json
import math
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

if __package__:
    from . import road_net
else:
    import road_net

OUT = Path(__file__).resolve().parents[1] / "out"
GUIDE = "https://www.fdot.gov/docs/default-source/roadway/fdm/current/2018fdm122varexcept.pdf#page=12"
# FDOT 2018, table 122.5.5, AASHTO 2011 table 3-7, e_max = 0.04.
FEET = dict(zip(range(15, 65, 5), (42, 86, 154, 250, 371, 533, 711, 926, 1190, 1500)))
MPH = 1 / .44704
CLASSES = ("country", "town_edge", "city_grid", "dead_grid")


def minimum(speed):
    mph = speed * MPH
    band = max(15, math.ceil(mph/5)*5)
    if band not in FEET:
        raise ValueError("Outside 4% table")
    return band, FEET[band] * .3048


def interpolated(speed):
    """Estimate between the two published rows for comparison only."""
    mph = max(15, speed*MPH)
    lo = math.floor(mph/5)*5
    if lo == mph:
        return FEET[lo]*.3048
    return .3048*(FEET[lo]+(FEET[lo+5]-FEET[lo])*(mph-lo)/5)


def offset(p, v, d):
    return p[0] + v[0]*d, p[1] + v[1]*d


def unit(a, b):
    d = math.dist(a, b)
    return (b[0]-a[0])/d, (b[1]-a[1])/d


def cross(a, b):
    return a[0]*b[1] - a[1]*b[0]


def turn(a, b, c):
    u, v = unit(a, b), unit(b, c)
    return math.degrees(math.atan2(cross(u, v), u[0]*v[0]+u[1]*v[1]))


def chains(g):
    """Walk every edge once, starting at ends and junctions, then loops."""
    used = set()
    stops = [k for k in g.arms if not g.through(k)]
    for start in stops + list(g.arms):
        for second, edge in g.arms[start].items():
            if edge in used:
                continue
            nodes = [start, second]
            used.add(edge)
            while g.through(nodes[-1]):
                nxt = next(t for t in g.arms[nodes[-1]] if t != nodes[-2])
                edge = g.arms[nodes[-1]][nxt]
                if edge in used:
                    break
                used.add(edge)
                nodes.append(nxt)
            if nodes[-1] == start and g.through(start):
                nodes = nodes[-2:-1] + nodes + nodes[1:2]
            yield nodes
    assert len(used) == len(g.edges)


def windows(angles, gaps, limit):
    """Maximum signed change in any subinterval of a chain, inclusive ends."""
    best = (0, 0, 0)
    for i in range(len(angles)):
        length = total = 0
        for j in range(i, len(angles)):
            if j > i:
                length += gaps[j-1]
            if length > limit + 1e-8:
                break
            total += angles[j]
            if abs(total) > best[0]:
                best = abs(total), i, j
    return best


def bends(g):
    """Keep individually sharp vertices. Group smaller turns of one sign."""
    seen = set()
    for nodes in chains(g):
        points = [g.xy[k] for k in nodes]
        gaps = [math.dist(a, b) for a, b in zip(points, points[1:])]
        angles = [0] + [turn(*points[i-1:i+2]) for i in range(1, len(nodes)-1)] + [0]
        i = 1
        while i < len(nodes)-1:
            if abs(angles[i]) < .01 or nodes[i] in seen:
                i += 1
                continue
            j = i
            while (j+1 < len(nodes)-1 and gaps[j] <= 60 and abs(angles[j]) < 20 and
                   abs(angles[j+1]) < 20 and
                   abs(angles[j+1]) >= .01 and angles[j]*angles[j+1] > 0 and
                   nodes[j+1] not in seen):
                j += 1
            if j > i and windows(angles[i:j+1],gaps[i:j],60)[0] >= 20 - 1e-8:
                # Keep both ends of an oval when a gentle stretch separates them.
                radii = [(gaps[k-1]+gaps[k])/2 / abs(math.radians(angles[k]))
                         for k in range(i,j+1)]
                tight = [k for k in range(i,j+1)
                         if radii[k-i] < minimum(max(e.speed for e in g.arms[nodes[k]].values()))[1]]
                for a,b in zip(tight,tight[1:]):
                    if sum(gaps[a:b]) > 60:
                        j = max(range(a,b),key=lambda k: radii[k-i])
                        break
            group = nodes[i:j+1]
            seen.update(group)
            a = angles[i:j+1]
            w30 = windows(a, gaps[i:j], 30)
            w60 = windows(a, gaps[i:j], 60)
            if w60[0] >= 20 - 1e-8:
                peak = max(range(w60[1], w60[2]+1), key=lambda n: abs(a[n]))
                yield group, a, peak, w30, w60, nodes[i-1], nodes[j+1]
            i = j+1


def classify(g, node, edges):
    x, z = g.xy[node]
    nearby = [k for k in g.cells if max(abs(k[0]*100-x), abs(k[1]*100-z)) <= 150]
    if all(e.kind == "street" for e in edges):
        touching = [k for k in nearby if max(abs(k[0]*100-x), abs(k[1]*100-z)) <= 50]
        if not touching:
            return "dead_grid"
        if all(g.cells[k]["block"].endswith("_plot") for k in touching):
            return "town_edge"
        if len(nearby) >= 4 and any(g.blocks[k].get("roads", True) for k in touching):
            return "city_grid"
    if nearby or any(e.kind in ("street", "main_street", "avenue") for e in edges):
        return "town_edge"
    return "country"


def flight(g, node, edges):
    names = [e.name for e in edges]
    x, z = g.xy[node]
    if any(e.kind == "ramp" for e in edges):
        return "ramp"
    if any(n.startswith("west_ox") for n in names) or (x < -8550 and 7350 <= z <= 8600):
        return "West Ox"
    if "row_5_1" in names and -8550 <= x <= -8050:
        return "West Ox bridge"
    if "circle" in names or math.dist((x,z), (-250,-450)) < 100:
        return "Circle"
    if "omni_mart_access" in names or math.dist((x,z), (2243.6,1521.9)) < 50:
        return "Mega Mart entrance"
    if math.dist((x,z), (327,4750)) < 100:
        return "Road Stop exit"
    return ""


def generator(edge):
    name = edge.name
    if edge.source == "roads":
        for last, part in [(5,"hospital"), (23,"south"), (24,"quad"), (40,"streets"),
                           (54,"north"), (71,"west_ox")]:
            if edge.run <= last:
                return f"make_oxgate_{part}.roads" if part != "west_ox" else "make_west_ox.STREETS"
    if edge.source == "main_roads":
        return "make_region." + {5:"NORTH", 8:"EAST", 11:"SOUTH", 16:"NORTH_EAST",
                                 17:"build / make_sw_site1.ACCESS"}[edge.run]
    if edge.source == "street":
        return "make_region.HOME_PLOTS" if "_plot" in name else "city_shape._build_roads / " + name
    for prefix, source in (("west_ox", "make_west_ox.ways"),
                           ("oxgate_lane_", "make_oxgate_streets.ways"),
                           ("oxgate_park_road", "make_oxgate_river.road_run"),
                           ("oxgate_", "make_oxgate_south.all_ways"),
                           ("main_street_east", "make_oxgate_college.ways"),
                           ("old_pit", "make_region.old_pit / OLD_PIT"),
                           ("north_arrivals", "north_arrivals.approach"),
                           ("roundabout_lake", "make_region.lake_road_junctions"),
                           ("roundabout_east", "make_region.build / east end"),
                           ("damhead_service", "make_region.build / access"),
                           ("farm_town_link", "make_region.build / LINK_LINES / make_oxgate_north.bend"),
                           ("row_-2_2_east", "make_region.lake_road_junctions"),
                           ("col_5_1_south", "make_region.lake_road_junctions"),
                           ("col_6_2_south", "make_region.build / east end"),
                           ("row_1_1", "make_sw_site1.join")):
        if name.startswith(prefix):
            return source
    return "make_region.build / " + ("country" if name.startswith(("row_", "col_")) else name)


def arm(edge, group, label):
    return dict(name=edge.name, source=edge.source, sources=edge.sources, kind=edge.kind,
                road_class=label, speed_mps=edge.speed, speed_mph=round(edge.speed*MPH,2),
                width_m=edge.width, lanes=edge.lanes, one_way=edge.one_way, traffic=edge.traffic,
                segment=edge.segment, run_index=edge.run, generator=generator(edge),
                deck=edge.deck, cut=edge.cut, heights_m=edge.heights,
                height_sources=edge.height_sources, outward_key=edge.a if edge.b in group else edge.b)


def reach(g, k, previous):
    """Uninterrupted tangent to the first junction, end or further bend."""
    distance = 0
    while True:
        distance += math.dist(g.xy[previous], g.xy[k])
        if not g.through(k):
            return distance
        nxt = next(t for t in g.arms[k] if t != previous)
        if abs(turn(g.xy[previous], g.xy[k], g.xy[nxt])) > 2:
            return distance
        previous, k = k, nxt


def survey(g):
    g.features = Features(g)
    rows = []
    for group, angles, peak, w30, w60, prev, nxt in bends(g):
        node = group[peak]
        x, z = g.xy[node]
        path = [prev]+group+[nxt]
        first, last = w60[1:]
        edges = [g.arms[group[first]][path[first]], g.arms[group[last]][path[last+2]]]
        label = classify(g, node, edges)
        speed = max(e.speed for e in edges)
        band, limit = minimum(speed)
        angle = w60[0]
        # An already drawn arc can be shorter than the 60 m window.
        # Use the tightest local chord support for its speed screen.
        points = [g.xy[k] for k in path]
        gaps = [math.dist(a,b) for a,b in zip(points,points[1:])]
        local = [(gaps[i]+gaps[i+1])/2 / abs(math.radians(a)) for i,a in enumerate(angles)]
        effective = min(local[first:last+1]) if len(group)>1 else 0
        if effective >= limit:
            continue
        in_flight = flight(g, node, edges)
        ring = edges[0].name.startswith("roundabout_")
        hard = w60[0] >= 60 - 1e-8
        kind = "roundabout" if ring else "vertex" if len(group)==1 else "spread"
        span = sum(gaps[first+1:last+1]) + (gaps[first]+gaps[last+1])/2
        radius = span / math.radians(angle) if len(group)>1 else 0
        origin = points[first+1]
        end = points[last+1]
        u, v = unit(origin, points[first]), unit(end, points[last+2])
        if first != last:
            delta = (end[0]-origin[0], end[1]-origin[1])
            if abs(cross(u,v)) > .00001:
                origin = offset(origin, u, cross(delta,v)/cross(u,v))
        available = [reach(g, path[first], group[first]), reach(g, path[last+2], group[last])]
        available[0] += math.dist(origin, points[first+1])
        available[1] += math.dist(origin, end)
        row = dict(x=x, z=z, road_class=label, in_flight=bool(in_flight), flight_reason=in_flight,
                   hard_60=hard, shape=kind, traffic=all(e.traffic for e in edges),
                   angle_deg=round(angle,2), group_turn_deg=round(abs(sum(angles)),2),
                   peak_vertex_deg=round(max(map(abs,angles)),2),
                   window_vertices=[first,last], sharp_vertex_60=max(map(abs,angles)) >= 60,
                   window30_deg=round(w30[0],2), window60_deg=round(w60[0],2),
                   radius30_m=round(30/math.radians(w30[0]),2),
                   radius60_m=round(60/math.radians(w60[0]),2),
                   effective_radius_m=round(effective,2), mean_radius_m=round(radius,2),
                   speed_mps=speed, speed_mph=round(speed*MPH,2), design_mph=band,
                   minimum_radius_m=round(limit,2), interpolated_radius_m=round(interpolated(speed),2),
                   arms=[arm(e,group,label) for e in edges],
                   vertices=[dict(x=p[0],z=p[1],turn_deg=round(abs(a),3),
                                  radius_m=round(r,2) if len(group)>1 else 0)
                             for p,a,r in zip(points[1:-1],angles,local)],
                   available_m=[round(d,1) for d in available],
                   width_m=max(e.width+2*e.outside for e in edges),
                   corner_key=node, degree=g.degree(node),
                   approach_origin_m=[round(d,2) for d in origin])
        row["score"] = round(speed**2 * w60[0]/max(10,effective),2)
        row["nearby_drives"] = g.features.drives_at((x,z),max(e.width/2 for e in edges))
        row["options"] = {}
        choices = [("full",band), ("advisory20",20), ("advisory15",15)]
        if band > 30:
            choices.append(("advisory30",30))
        for key, mph in choices:
            row["options"][key] = option(g, origin, u, v, angle, FEET[mph]*.3048, mph,
                                         available, row["width_m"], group, kind)
        rows.append(row)
    rows.sort(key=lambda row: (CLASSES.index(row["road_class"]),row["in_flight"],
                               -row["score"],row["x"],row["z"]))
    for index, row in enumerate(rows,1):
        row["id"] = f"HC{index:03}"
    return rows

def scatter_reader(g):
    """Reuse the map checker's land arithmetic, without running its survey."""
    path = road_net.SRC / "tools/check_scatter.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = {"h32","unit","down","band","patch","corner","mean_height",
             "where_at_middle","inside","field_in","land"}
    tree.body = [item for item in tree.body if isinstance(item, ast.FunctionDef) and item.name in names]
    m = g.map
    rules = m["country"]
    env = dict(math=math, BREAK="", M1=73856093, CELL=g.size, SEED=rules["seed"],
               PATCHES=rules["patches"], WATER=m["water_level"], SEABED=m["seabed"],
               first=m["heights"]["origin"], rows=m["heights"]["rows"],
               LANDS=[e for e in rules["scatter"] if e["kind"]=="land"],
               BARE=[(e["levels"][0]["line"],"") for e in m["earthworks"]
                     if e.get("bare") and e.get("levels")],
               water_of={tuple(k): w["level"] for w in m["waters"] for k in w["cells"]})
    exec(compile(tree, str(path), "exec"), env)
    return lru_cache(None)(env["land"]), env["inside"]


def segment_distance(p, a, b):
    dx, dz = b[0]-a[0], b[1]-a[1]
    denom = dx*dx+dz*dz
    t = ((p[0]-a[0])*dx + (p[1]-a[1])*dz)/denom if denom else 0
    t = max(0, min(1, t))
    return math.hypot(p[0]-a[0]-dx*t, p[1]-a[1]-dz*t)


def tiles(x0,z0,x1,z1):
    for i in range(math.floor(x0/100+.5), math.floor(x1/100+.5)+1):
        for j in range(math.floor(z0/100+.5), math.floor(z1/100+.5)+1):
            yield i,j


def box_distance(p, box):
    x,z = p
    return math.hypot(max(0,box[0]-x,x-box[2]),max(0,box[1]-z,z-box[3]))


def forest_depth(t, side):
    # mods/base/ways/edge_forest.gd reach() and west_forest.gd depth()
    bays = [[(-9200,1350,975),(-3300,810,610),(5500,1170,880)],
            [(-5240,890,985),(4210,1090,955)],
            [(-3400,1170,620),(2480,850,690),(8040,980,1450)],
            [(-2000,1480,735),(4940,1140,770)]]
    q = t + [0,2701,-2917,4072][side]
    d = 585 + sum(a*math.sin(q/b) for a,b in [(222,731),(128,238),(91,97),(51,41),(30,16)])
    d += sum(a*max(0,1-((t-c)/b)**2)**2 for c,a,b in bays[side])
    corner = min(t+10450,10350-t) if side%2==0 else min(t+10050,9950-t)
    d += 1650*max(0,1-corner/2400)**2
    if side==0 and -750<t<2250:
        west = 358+92*math.sin(t/189)+39*math.sin(t/64)+22*math.sin(t/19)
        d += (west-d)*min(1,(t+750)/700,(2250-t)/700)
    return max(200,d)


class Features:
    def __init__(self,g):
        self.g = g
        self.land,self.inside = scatter_reader(g)
        self.index = defaultdict(list)
        self.water = {tuple(k): w for w in g.map["waters"] for k in w["cells"]}
        for river in g.map["rivers"]+g.map["canals"]:
            self.line("water",river["name"],river["run"],river.get("width",0)/2)
        for line in g.map["lines"]:
            form = road_net.load(road_net.BASE/"lines"/(line["kind"]+".json"))
            half = form["box"]["inside_width"]/2 + form["box"]["wall"]
            for lie, a, b in line["lie"]:
                self.line("railways",line["name"]+" "+lie,line["run"][a:b+1],half)
        for e in g.map["earthworks"]:
            for level in e["levels"]:
                poly = level["line"]
                self.add("earthworks",e["name"],poly,e["face"],True)
            for ramp in e.get("ramps",[]):
                self.line("earthworks",e["name"]+" ramp",ramp["run"],ramp["width"]/2+2)
        for edge in g.edges.values():
            a,b = g.xy[edge.a],g.xy[edge.b]
            half = edge.width/2 + edge.outside
            self.add("roads",edge.name,[a,b],half,False,edge)
            if edge.cut:
                self.add("earthworks",edge.name+" cut",[a,b],half+8,False)
            if edge.deck:
                self.add("decks",edge.name,[a,b],half,False)
        for stand in g.map["tree_stands"]:
            i,j,k,l = stand["cells"]
            self.add("tree_stands","tree_stands "+str(stand["cells"]),
                     [(i*100-50,j*100-50),(k*100+50,j*100-50),
                      (k*100+50,l*100+50),(i*100-50,l*100+50)],0,True)
        for (i,j), block in g.blocks.items():
            for name,x,z,w,d in block.get("drives",[]):
                for _ in range(g.cells[i,j].get("turn",0)):
                    x,z,w,d = -z,x,d,w
                x,z = i*100+x,j*100+z
                label = g.cells[i,j]["block"].split(":")[-1]+"/"+name
                self.add("drive_paint",label,[(x-w/2,z-d/2),(x+w/2,z-d/2),
                                             (x+w/2,z+d/2),(x-w/2,z+d/2)],0,True)

    def drives_at(self,p,half):
        """Flag painted access close enough to merit a look at the corner."""
        x,z = p
        names = set()
        for k in tiles(x-half-3,z-half-3,x+half+3,z+half+3):
            for kind,name,_,_,_,_,bounds in self.index.get(k,()):
                if kind == "drive_paint" and box_distance(p,bounds) <= half+3:
                    names.add(name)
        return sorted(names)

    def line(self,kind,name,run,half):
        for a,b in zip(run,run[1:]):
            self.add(kind,name,[a,b],half,False)

    def add(self,kind,name,points,half,poly,edge=None):
        x,z = zip(*(p[:2] for p in points))
        bounds = (min(x)-half,min(z)-half,max(x)+half,max(z)+half)
        feature = (kind,name,points,half,poly,edge,bounds)
        for k in tiles(*bounds):
            self.index[k].append(feature)

    def inspect(self,points,half,group):
        hits = defaultdict(set)
        g = self.g
        visited = set()
        names = {e.name for k in group for e in g.arms[k].values()}
        land = g.map["country"]["lands_within"]
        for p in points:
            x,z = p
            for k in tiles(x-half,z-half,x+half,z+half):
                i,j = k
                box = (i*100-50,j*100-50,i*100+50,j*100+50)
                if box_distance(p,box)>half:
                    continue
                if k not in visited:
                    visited.add(k)
                    if k in g.cells:
                        block = g.cells[k]["block"].split(":")[-1]
                        site = f"{block} [{i},{j}]"
                        hits["blocks"].add(site)
                        if any(t in block for t in ("field","farm")):
                            hits["farms_fields"].add(site)
                        if "bridge" not in block and any(t in block for t in ("plot","lot","house","bungalow","terrace","estate","oxgate_","sw_h_","stone_row")):
                            hits["lots"].add(site)
                        if g.blocks[k].get("buildings"):
                            hits["building_sites"].add(site)
                    elif any(a<=i<=c and b<=j<=d for a,b,c,d in land["in"]) and not any(
                            a<=i<=c and b<=j<=d for a,b,c,d in land["out"]):
                        kind = self.land(i,j)[0]
                        if kind=="field":
                            hits["farms_fields"].add(f"field [{i},{j}]")
                        if kind in ("wood","forest"):
                            hits["tree_stands"].add(f"{kind} [{i},{j}]")
                    if k in self.water:
                        hits["water"].add(self.water[k]["name"]+" cell")
                if k not in g.cells:
                    if any(d <= forest_depth(t,s)+half for s,(d,t) in enumerate(
                            [(x+10050,z),(z+10450,x),(9950-x,z),(10350-z,x)])):
                        hits["tree_stands"].add("edge forest zone")
                    if -10050-half<=x<=-9450+half and -50-half<=z<=1550+half:
                        hits["tree_stands"].add("west forest zone")
                for kind,name,poly,r,closed,edge,bounds in self.index.get(k,()):
                    if name in hits[kind] or box_distance(p,bounds)>half:
                        continue
                    if edge and (edge.name in names or edge.a in group or edge.b in group):
                        continue
                    if closed and self.inside(p,poly):
                        hits[kind].add(name)
                        continue
                    start = 0 if closed else 1
                    if any(segment_distance(p,poly[n-1],poly[n])<=r+half for n in range(start,len(poly))):
                        hits[kind].add(name)
            for home in g.map["homes"]:
                if math.dist(p,home["at"])<=half+(15 if home.get("home")=="base:house" else 10):
                    hits["homes"].add(home["id"])
            for dx,dz in [(0,0),(half,0),(-half,0),(0,half),(0,-half)]:
                q = (x+dx,z+dz)
                water = self.water.get(tuple(round(v/100) for v in q))
                if g.land(q) < (water["level"] if water else g.map["water_level"]):
                    hits["water"].add("wet height grid")
        return {k:sorted(v) for k,v in hits.items() if v}


def option(g, origin, u, v, angle, radius, mph, available, width, group, kind):
    half = math.radians(angle)/2
    tangent = radius*math.tan(half)
    external = radius*(1/math.cos(half)-1)
    start, end = offset(origin,u,tangent),offset(origin,v,tangent)
    bisect = unit((0,0),(u[0]+v[0],u[1]+v[1]))
    centre = offset(origin,bisect,external+radius)
    start_angle = math.atan2(start[1]-centre[1],start[0]-centre[0])
    sweep = math.copysign(2*half,-cross(u,v))
    length = radius*2*half
    count = max(1,math.ceil(length/2))
    points = [offset(centre,(math.cos(start_angle+sweep*i/count),
                             math.sin(start_angle+sweep*i/count)),radius) for i in range(count+1)]
    assert math.dist(points[-1],end)<1e-5
    # 1 m allowance for sample spacing, 3 m level ground past each side.
    hits = g.features.inspect(points,width/2+4,group)
    return dict(mph=mph, radius_m=round(radius,2), tangent_m=round(tangent,2),
                external_m=round(external,2), arc_m=round(length,2),
                tangent_points=[[round(d,2) for d in p] for p in (start,end)],
                centre=[round(v,2) for v in centre], fits_approaches=kind!="roundabout" and
                    min(available)>=tangent, footprint=hits)


CATEGORIES = ("blocks","building_sites","lots","homes","farms_fields","tree_stands",
              "water","earthworks","railways","decks","roads","drive_paint")
METHOD = {
    "read": "region.json, core/city_shape.gd, core/ways.gd, core/square.gd, core/junctions.gd, core/districts.gd, mods/base/ways/ways_look.json, mods/base/blocks, mods/base/lines, mods/base/scripts/ambient.gd. Map coordinates, names, indices (zero based), kinds, traffic flags, explicit heights, speeds, widths and defaults are read or computed from these. Street names identify the requesting block or run. Street width includes the shoulders.",
    "measured": "Metres, m/s, mph and degrees. X east, Z south. Degree counts both directions and named ramp links. Vertices follow survey order. Deflections >=20 degrees stand alone. Smaller same-sign deflections within 60 m of each other form a series. Use its largest 60 m turn once, locate the peak vertex and retain all vertices. Window radii are distance divided by angle in radians. Effective radius is zero for a point turn and the smallest local half-chord support divided by deflection in radians in a series. Mean radius uses the whole winning window's support. A 60+ flag refers to the window. Radii describe the centreline.",
    "inferred": "The faster arm sets the full-speed screen. Round up to a 5 mph table speed, at least 15. Interpolated radius is a sensitivity estimate. A slow option is a geometry test, not a safe posting. Fit tests straight approach lengths only, allowing up to 2 degrees of drift per vertex. For an existing curve use the intersection of the outside tangents to the winning window. Roundabout options are illustrative only. Score = speed squared times 60 m angle divided by max(10 m, effective radius).",
    "classes": "Street pairs without a touching block are dead_grid. A pair within a cluster of at least four built squares (centres within 150 m on both axes), with a street-making block touching the turn, is city_grid. Home plots and remaining streets, avenues, main streets and bends near built squares are town_edge. Other roads are country. In-flight locations inferred from names and proximity per COMMON.md.",
    "geometry": "Read core/ways.gd _across and mitre, core/square.gd ground shader and core/junctions.gd setup. Two arms have no centreline fillet. Read mods/base/scripts/ambient.gd for the 6 m traffic-only hairpin at 120 degrees or more on a way. Measured T = R tan(angle/2), E = R (1/cos(angle/2) - 1). The arc centre and tangent points use the unrounded turn. Measurements use metre coordinates and the 0.44704 m/s per mph conversion.",
    "footprint": "Plan-view overlap of the replacement arc, sampled at <=2 m. Half the widest arm plus 3 m level ground and 1 m sampling allowance. Ways use the kind's default look with explicit shoulder overrides. Built blocks and lots use whole 100 m squares. Building sites indicate building data, not walls. Homes use 10 m or 15 m around the placement. Named drive paint uses bounding boxes. Water uses river width, canal line, listed water cells and five raw height probes per sample. Earthworks include outlines, faces, ramps and road cuts. Rail uses the box plus walls, including buried sections. Other roads exclude the surveyed road names and immediate arms. Open fields and woods reuse tools/check_scatter.py land rules. Forest zones use edge_forest.gd reach and west_forest.gd site. These are potential overlaps.",
    "unchecked": "No game run, steering, actual bank, grades, sight distance, building solids, individual tree positions, utility clearance, unlabelled private drives or finished terrain. A blank footprint means no overlap found by these tests. Heights of unlevelled ways are estimates from the raw grid. Street mesh and painted lots do not supply graph links.",
    "guidance": "Read FDOT Design Manual, January 1 2018, sections 122.5 and 122.5.4.1, Table 122.5.5, AASHTO Green Book 2011 Table 3-7, rural highway and high-speed urban street, maximum superelevation 4%. Used as a common comparison across facilities.",
    "url": GUIDE,
    "feet_by_mph_read": FEET,
    "check": "Measured against tools/check_ways.py on region.json. 187 ways, 6368 places, 6189 stretches, 1838 blocks, 1994 street/main sides and 3294 claimed grid stretches. Exact street and shared-edge sets agreed. The checker omitted roads from its street set. Its one failed check was motorway clearance at [4,-6] and [4,-5]."
}


def flatten(row):
    flat = {k:v for k,v in row.items() if k not in ("options","arms","vertices")}
    for index,arm in enumerate(row["arms"],1):
        for k,v in arm.items():
            flat[f"arm{index}_{k}"] = v
    for key,option in row["options"].items():
        for k,v in option.items():
            if k != "footprint":
                flat[f"{key}_{k}"] = v
        for k in CATEGORIES:
            flat[f"{key}_{k}"] = " | ".join(option["footprint"].get(k,[]))
    flat["vertices"] = row["vertices"]
    flat["provenance"] = "read inputs and design table | measured graph, turns, distances | inferred classes, limits, footprint risks and ranking"
    flat["guide_read"] = "FDOT 2018 122.5.5, AASHTO 2011 3-7, 4% maximum"
    flat["guide_url"] = GUIDE
    flat["unchecked"] = "gameplay, exact solids, individual trees, unmarked drives, grade and banking"
    return {k:json.dumps(v,separators=(",",":")) if isinstance(v,(list,tuple,dict)) else v
            for k,v in flat.items()}


def counts(rows):
    result = {}
    for label in CLASSES:
        group = [r for r in rows if r["road_class"]==label]
        result[label] = dict(under_min_20=len(group), hard_60=sum(r["hard_60"] for r in group),
                             in_flight=sum(r["in_flight"] for r in group),
                             roundabout=sum(r["shape"]=="roundabout" for r in group),
                             spread=sum(r["shape"]=="spread" for r in group),
                             new_hard=sum(r["hard_60"] and not r["in_flight"] for r in group))
    return result


def priority(rows):
    eligible = [r for r in rows if r["road_class"] in ("country","town_edge")
                and r["shape"]=="vertex" and not r["in_flight"]
                and any(a["kind"]=="country" for a in r["arms"])]
    return sorted(eligible,key=lambda r:(-r["score"],r["x"],r["z"]))[:20]


def verify(g,rows,top):
    assert len(top)==20
    assert len({r["corner_key"] for r in rows})==len(rows)
    assert all(g.through(r["corner_key"]) for r in rows)
    assert all(r["window60_deg"]>=20 and r["effective_radius_m"] < r["minimum_radius_m"] for r in rows)
    assert all(not r["in_flight"] and r["shape"]=="vertex" for r in top)
    assert sum(g.through(k) for k in g.arms)==5831
    assert sum(r["shape"]=="roundabout" for r in rows)==48
    assert sum(r["hard_60"] for r in rows)==93
    by_xy = {(r["x"],r["z"]):r for r in rows}
    assert by_xy[-9650,-9650]["angle_deg"] == 90
    assert by_xy[-3350,1550]["options"]["full"]["fits_approaches"] is False
    assert by_xy[-3350,1550]["options"]["advisory30"]["fits_approaches"]
    assert by_xy[-7550,9050]["peak_vertex_deg"] == 88.97
    assert by_xy[1250,-3050]["road_class"] == "dead_grid"
    assert by_xy[5905,4565]["peak_vertex_deg"] < 20 < by_xy[5905,4565]["window60_deg"]
    assert (-750,-950) not in by_xy
    assert all(r["in_flight"] for r in rows if any(a["kind"]=="ramp" for a in r["arms"]))


def main():
    g = road_net.build()
    road_net.self_test(g)
    rows = survey(g)
    top = priority(rows)
    verify(g,rows,top)
    summary = counts(rows)
    for i,r in enumerate(top,1):
        r["priority"] = i
    OUT.mkdir(exist_ok=True)
    document = dict(method=METHOD,counts_measured=summary,priority_inferred=[r["id"] for r in top],
                    bends=rows)
    (OUT/"hard_corners.json").write_text(json.dumps(document,indent=2,allow_nan=False)+"\n")
    table = [flatten(r) for r in rows]
    columns = list(dict.fromkeys(k for row in table for k in row))
    with (OUT/"hard_corners.csv").open("w",newline="",encoding="utf-8") as file:
        writer = csv.DictWriter(file,fieldnames=columns)
        writer.writeheader()
        writer.writerows(table)
    (OUT/"hard_corners.md").write_text(report(rows,summary,top),encoding="utf-8")
    print("Measured",len(rows),"bends",summary)


def report(rows,summary,top):
    total = {k:sum(v[k] for v in summary.values()) for k in next(iter(summary.values()))}
    text = [
        "# Hard corners",
        "",
        f"**{total['new_hard']} turns of 60° or more outside work in progress.** Start with 15 right angles where open roads meet at 20 m/s (44.7 mph). Numbers are measured unless marked otherwise.",
        "",
        "| Class | 20°+ below minimum | 60°+ | In flight | 60°+ outside that work |",
        "|---|---:|---:|---:|---:|",
    ]
    for label,v in list(summary.items())+[("Total",total)]:
        text.append(f"| {label} | {v['under_min_20']} | {v['hard_60']} | {v['in_flight']} | {v['new_hard']} |")
    text += [
        "",
        f"Includes {total['roundabout']} vertices on four existing roundabouts and {total['spread']} tight curved stretches. West Ox and ramps are marked `in_flight`. The Circle, Mega Mart entrance, Road Stop exit and West Ox bridge yielded no qualifying turn.",
        "",
        "## First 20 to review",
        "",
        "Inferred ranking by speed squared × angle on country routes. Replace the point with a circular arc. R is radius, T is distance along each approach, E is the inward cut, all in metres. Land overlaps are inferred.",
        "",
        "| ID | x, z | Arms | Turn | R / T / E | Land or adjustment |",
        "|---|---|---|---:|---:|---|"
    ]
    for r in top:
        opt = r["options"]["full"]
        names = " + ".join(a["name"] for a in r["arms"])
        hits = opt["footprint"]
        issues = []
        for key,label in [("blocks","lots"),("farms_fields","fields"),("tree_stands","trees"),
                          ("earthworks","earthworks"),("water","water"),("railways","rail")]:
            if key in hits:
                issues.append(label)
        note = ", ".join(issues) or "open"
        if not opt["fits_approaches"]:
            slow = r["options"]["advisory30"]
            note = f"100 m to junction. Try 30 mph, R{slow['radius_m']:.0f}, field and wood"
        elif "decks" in hits:
            note = "Bridge and earthworks. Try 20 mph, R26"
        elif "blocks" in hits:
            note += ". Check 20 mph, R26"
        if "drive_paint" in hits:
            note += ", drives"
        size = " / ".join(str(round(opt[k])) for k in ("radius_m","tangent_m","external_m"))
        text.append(f"| {r['id']} | {r['x']:g}, {r['z']:g} | {names} | {r['angle_deg']:.0f}° | {size} | {note} |")
    text += [
        "",
        "**Game (read).** Two arms get no road fillet. `core/ways.gd` joins strips on a mitre, `core/square.gd` paints square corners, and `core/junctions.gd` rounds kerbs from three arms. The 6 m hairpin in `mods/base/scripts/ambient.gd` is a traffic path for turns of at least 120° involving a way.",
        "",
        "**Where to edit (read).** `tools/make_region.py` → `build()` makes the country rows, columns, town links and dam access. Check `lake_road_junctions()` for the split lake runs. `make_sw_site1.py` → `join()` and `ACCESS` meet at the housing turn. `make_oxgate_south.py` → `roads()` and `all_ways()` meet at Kiln End and Bottom Street. Grid corners come from the district `main_roads` lists, `grid` and `cells`. Both arm sources are in the data.",
        "",
        "**Check.** Matched `tools/check_ways.py` on 6,189 stretches and all 1,994 street/main sides. Added 414 explicit sides. The checker flagged motorway clearance at [4,−6] and [4,−5]. Scanned 5,831 through points and 30 and 60 m windows. Inferred classes use block density and road type. Empty grid corners have no touching block. No gameplay, individual walls, tree trunks or unmarked drives checked. Drive paint near HC085 needs a look.",
        "",
        "**Guidance (read).** AASHTO Green Book 2011 Table 3-7 via FDOT Design Manual 2018 Table 122.5.5, 4% maximum banking. Inferred screen uses the next higher table speed. The 15 and 20 mph options need 12.8 and 26.2 m radii. [Source]("+GUIDE+")"
    ]
    return "\n".join(text)+"\n"


if __name__=="__main__":
    main()

