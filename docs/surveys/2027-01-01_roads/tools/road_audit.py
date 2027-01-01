"""Offline road survey. Run python3 -B tools/road_audit.py from the survey folder.
All distances are metres unless labelled otherwise. The JSON includes the control
inventory and coverage. Only findings go into the CSV. No game files are written.
"""
import csv
import json
import math
import re
import time
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

if __package__:
    from . import road_net as net, hard_corners as corners
else:
    import road_net as net
    import hard_corners as corners

OUT = Path(__file__).resolve().parents[1] / "out"
FT = .3048
MPH = 1 / .44704
EYE, TARGET = 3.5 * FT, 2 * FT
SPEEDS = range(20, 71, 5)
SSD = dict(zip(SPEEDS, [115,155,200,250,305,360,425,495,570,645,730]))
CREST = dict(zip(SPEEDS, [7,12,19,29,44,61,84,114,151,193,247]))
SAG = dict(zip(SPEEDS, [17,26,37,49,64,79,96,115,136,157,181]))
FLAT = dict(zip(range(25,71,5), [155,113,86,68,55,45,38,32,28,25]))
URBAN = dict(zip(range(20,46,5), [3263,1760,1050,688,462,340]))
# Ohio 203-1, 5 mph columns from 25 mph (50 for freeway).
GRADE = {
    'freeway': ((4,4,3,3,3,3),(5,5,4,4,4,4),(6,6,6,5,5,5)),
    'arterial': ((5,5,5,5,5,4,4,3,3,3),(8,7,7,6,6,5,5,4,4,4),(9,8,8,8,7,7,6,6,5,5)),
    "collector": ((7,7,7,7,7,6,6,5),(10,9,9,8,8,7,7,6),(11,10,10,10,10,9,9,8)),
    "local": ((7,7,7,7,7,6,6,5),(11,10,10,10,9,8,7,6),(15,14,14,13,12,10,10)),
    "town arterial": ((7,7,7,7,6,6,5,5),(10,9,8,8,7,7,6,6),(12,11,10,10,9,9,8,8)),
    "town collector": ((9,9,9,9,8,7,7,6),(12,11,10,10,9,8,8,7),(13,12,12,12,11,10,10,9)),
    "town local": ((10,9,9,9,9,8,8,7),(13,12,12,11,11,10,10,8),(15,15,15,14,14,12,12,10))
}
FIELDS = "id check road kind x z x2 z2 measured limit limit_source severity basis in_flight note mend_size".split()
offset, unit, cross, turn = corners.offset, corners.unit, corners.cross, corners.turn


def band(speed):
    return max(20, min(70, 5 * math.ceil(speed * MPH / 5)))


def clamp(t):
    return min(1., max(0., t))


def smooth(t):
    t = clamp(t)
    return t*t*(3-2*t)


def mix(a,b,t):
    return a + (b-a)*t


def point(a,b,t):
    return mix(a[0],b[0],t), mix(a[1],b[1],t)


def vec(a,b):
    return b[0]-a[0], b[1]-a[1]


def dot(a,b):
    return a[0]*b[0]+a[1]*b[1]


def right(v):
    return -v[1],v[0]


def cell(p):
    return math.floor(p[0]/100+.5), math.floor(p[1]/100+.5)


def project(p,a,b):
    d = vec(a,b)
    t = clamp(dot(vec(a,p),d)/dot(d,d))
    return t, math.dist(p,point(a,b,t))


def intersect(a,b,c,d):
    u,v = vec(a,b),vec(c,d)
    den = cross(u,v)
    if abs(den)<1e-8:
        return None
    t,s = cross(vec(a,c),v)/den, cross(vec(a,c),u)/den
    if -1e-7<=t<=1.0000001 and -1e-7<=s<=1.0000001:
        return clamp(t), clamp(s)


def rect(p,w,d):
    return p[0]-w/2,p[1]-d/2,p[0]+w/2,p[1]+d/2


def bounds(a,b,pad=0):
    return min(a[0],b[0])-pad,min(a[1],b[1])-pad,max(a[0],b[0])+pad,max(a[1],b[1])+pad


def clip(a,b,box):
    lo,hi = 0.,1.
    for i in range(2):
        v = b[i]-a[i]
        if not v:
            if not box[i]<=a[i]<=box[i+2]:
                return None
            continue
        t,s = (box[i]-a[i])/v,(box[i+2]-a[i])/v
        lo,hi = max(lo,min(t,s)),min(hi,max(t,s))
        if lo>hi:
            return None
    return lo,hi


class Index:
    def __init__(self,size=100):
        self.size = size
        self.tiles = defaultdict(list)

    def keys(self,box):
        x,z,u,v = (math.floor(a/self.size) for a in box)
        for i in range(x,u+1):
            for j in range(z,v+1):
                yield i,j

    def add(self,box,item):
        for key in self.keys(box):
            self.tiles[key].append(item)

    def near(self,box):
        seen = set()
        for key in self.keys(box):
            for item in self.tiles.get(key,()):
                if item not in seen:
                    seen.add(item)
                    yield item


def ease(x):
    t = clamp((x-7)/86)
    q = .14
    if t<q:
        return t*t/(2*q*(1-q))
    if t>1-q:
        return 1-(1-t)**2/(2*q*(1-q))
    return (t-q/2)/(1-q)


# Two-octave simplex estimate of city_shape.gd's rolling ground. Float
# precision and the engine's gradient lookup cannot be verified here.
GRADIENTS = [(math.cos(math.radians(82.5-i*15)),math.sin(math.radians(82.5-i*15)))
             for i in range(24)]*5
GRADIENTS += [GRADIENTS[i] for i in (1,4,7,10,13,16,19,22)]


def simplex(x,z,seed):
    skew = (x+z)*.366025403784439
    i,j = math.floor(x+skew),math.floor(z+skew)
    unskew = (i+j)*.211324865405187
    u,v = x-i+unskew,z-j+unskew
    value = 0
    for a,b in ((0,0),(int(u>v),int(u<=v)),(1,1)):
        shift = (a+b)*.211324865405187
        dx,dz = u-a+shift,v-b+shift
        weight = .5-dx*dx-dz*dz
        if weight>0:
            h = ((seed ^ ((i+a)*501125321) ^ ((j+b)*1136930381))*0x27d4eb2d)&0xffffffff
            gx,gz = GRADIENTS[((h^(h>>15))>>1)&127]
            value += weight**4*(dx*gx+dz*gz)
    return value*99.836854463


def roll(p,seed,size):
    x,z = p[0]/size,p[1]/size
    return (2*simplex(x,z,seed)+simplex(2*x,2*z,seed+1))/3


def inside_box(k,b):
    return b[0]<=k[0]<=b[2] and b[1]<=k[1]<=b[3]


class Ground:
    def __init__(self,g):
        self.g = g
        self.water = {}
        self.banks = {}
        self.works = Index()
        self.works_list = []
        self.land,self.inside = corners.scatter_reader(g)
        self.rules = self.land.__wrapped__.__globals__
        for lake in g.map["waters"]:
            self.water.update((tuple(k),lake["level"]) for k in lake["cells"])
            for i,j,grid in lake.get("banks",[]):
                self.banks[i,j] = grid,lake["level"],lake.get("keep")
        for work in g.map["earthworks"]:
            for level in work["levels"]:
                line = level["line"]
                x,z = zip(*line)
                self.works.add((min(x),min(z),max(x),max(z)),(work["name"],len(self.works_list)))
                self.works_list.append((work,level))
            for ramp in work.get("ramps",[]):
                x,z,_ = zip(*ramp["run"])
                w = ramp["width"]/2+2
                self.works.add((min(x)-w,min(z)-w,max(x)+w,max(z)+w),(work["name"],len(self.works_list)))
                self.works_list.append((work,ramp))

    def rough(self,k):
        return self.g.blocks.get(k,self.g.map["country"]).get("rough",0)

    @lru_cache(None)
    def corners(self,k):
        i,j = k
        return tuple(self.g.corner_height(n) for n in (k,(i+1,j),(i,j+1),(i+1,j+1)))

    def base(self,p):
        i,j = k = cell(p)
        x,z = p[0]-100*i,p[1]-100*j
        a,b,c,d = self.corners(k)
        u,v = ease(x+50),ease(z+50)
        h = mix(mix(a,b,u),mix(c,d,u),v)
        if k in self.banks:
            grid,level,keep = self.banks[k]
            s,t = (x+50)/5,(z+50)/5
            l,m = min(19,int(s)),min(19,int(t))
            n = m*21+l
            dist = .1*mix(mix(grid[n],grid[n+1],s-l),mix(grid[n+21],grid[n+22],s-l),t-m)
            share = 1-smooth((dist-35)/65)
            if keep:
                dx = max(keep[0]-p[0],p[0]-keep[2],0)
                dz = max(keep[1]-p[1],p[1]-keep[3],0)
                share *= smooth(math.hypot(dx,dz)/65)
            h = mix(h,level+max(-12,.19*dist),share)
        amp = self.rough(k)
        if amp:
            sx,sz = 1 if x>=0 else -1,1 if z>=0 else -1
            l,m = i+(sx>0),j+(sz>0)
            corner = 0 if (l,m) in self.g.arms else min(amp,self.rough((i+sx,j)),self.rough((i,j+sz)),self.rough((i+sx,j+sz)))
            side_x = 0 if net.pair((l,j),(l,j+1)) in self.g.edges else min(amp,self.rough((i+sx,j)))
            side_z = 0 if net.pair((i,m),(i+1,m)) in self.g.edges else min(amp,self.rough((i,j+sz)))
            u,v = smooth((41-abs(x))/41),smooth((41-abs(z))/41)
            amp = mix(mix(corner,side_z,u),mix(side_x,amp,u),v)
            amp = min(amp,max(0,h-self.water.get(k,0)-1)*.8)
        return h,amp

    def height(self,p):
        h,amp = self.base(p)
        i,j = k = cell(p)
        effects = []
        for _,n in sorted(self.works.near((*p,*p)),key=lambda item:item[1]):
            work,level = self.works_list[n]
            if "line" in level:
                line = level["line"]
                if not self.inside(p,line):
                    continue
                dist = min(project(p,a,b)[1] for a,b in zip(line,line[1:]+line[:1]) if a!=b)
                share = smooth(dist/work.get("face",3))
                if work.get("bare") and level is work["levels"][0]:
                    amp *= 1-share
                effects.append((level["how"],level["y"],share))
            else:
                run = level["run"]
                dist,y = min((d,mix(a[2],b[2],t)) for a,b in zip(run,run[1:])
                             for t,d in [project(p,a[:2],b[:2])])
                effects.append(("set",y,1-smooth((dist-level["width"]/2)/2)))
        if amp:
            h += amp*roll(p,self.g.map.get("seed",7),self.g.map.get("rough_size",55))
        if self.g.blocks.get(k,{}).get("level"):
            d = max(abs(p[0]-100*i),abs(p[1]-100*j))
            h = mix(sum(self.corners(k))/4,h,smooth((d-34)/5.5))
        for how,y,share in effects:
            h = mix(h,min(h,y) if how=="cut" else max(h,y) if how=="fill" else y,share)
        return h


def radius(a,b,c):
    angle = abs(turn(a,b,c))
    if angle<.001:
        return math.inf
    return math.dist(a,c)/(2*math.sin(math.radians(angle)))


def curve_limit(speed,urban):
    v = band(speed)
    if urban and v<=45:
        minutes = URBAN[v]
    else:
        minutes = FLAT[max(25,v)] + (2 if urban and v<=55 else int(urban))
    return 18000*FT*60/(math.pi*minutes)


def taper(width,speed):
    v = speed*MPH
    return width*(v if v>=45 else v*v/60)


def grade_limit(kind,terrain,speed):
    row = GRADE[kind][terrain]
    start = 50 if kind=="freeway" else 25
    return row[min(len(row)-1,max(0,(band(speed)-start)//5))]


def control(g,j,signals):
    arms = g.arms[j]
    ranks = {n: 2*e.rank-int(e.one_way and g.way_keys[e.name][-1]==j)
             for n,e in arms.items()}
    result = {}
    for n,e in arms.items():
        if j not in g.outgoing[n]:
            continue
        marked = e.kind=="street" and all(k in g.blocks and g.blocks[k].get("pavement_ring",True)
                                         for k in net.beside(j,n))
        if j in signals:
            line = "light"
        elif len(arms)<=2:
            line = "none"
        elif min(ranks.values())<max(ranks.values()):
            line = "yield" if ranks[n]<max(ranks.values()) else "none"
        else:
            line = "stop" if marked else "none"
        result[n] = line
    return result


def signals(g):
    lights = g.map.get("traffic_lights")
    if lights is None:
        return {}
    result = {}
    also = set(map(tuple,lights.get("also",[])))
    for j,arms in g.arms.items():
        if len(arms)<3:
            continue
        outgoing = g.outgoing[j]
        ways = sum(e.source=="ways" for e in arms.values())
        six = j[1]!=net.ROW and ways==2 and len(arms)==6
        main = (lights.get("main_roads",True) and
                all(arms[n].source!="ways" for n in outgoing if n in arms) and
                sum(arms[n].rank>0 for n in outgoing if n in arms)>=3)
        if (six and lights.get("six_arms",True)) or main or (j in also and len(outgoing)>=3):
            result[j] = 3 if six else 2
    for j in lights.get("not",[]):
        result.pop(tuple(j),None)
    return result


def on_road(g,e,p):
    a,b = g.xy[e.a],g.xy[e.b]
    return project(p,a,b)[1]-e.width/2


def overlap(a,b,c,d):
    # Project the second stretch onto the first. Reject crossings and
    # short wedges where two distinct roads diverge at a common point.
    u,v = unit(a,b),unit(c,d)
    if abs(cross(u,v))>.0872:
        return None
    s,t = sorted((dot(vec(a,c),u),dot(vec(a,d),u)))
    s,t = max(0,s),min(math.dist(a,b),t)
    if t-s<5:
        return None
    return offset(a,u,s),offset(a,u,t)


def ssd_clear(profile,i,j,eye=EYE,target=TARGET):
    a,h = profile[i][:2]
    b,y = profile[j][:2]
    for n in range(i+1,j):
        x,z = profile[n][:2]
        if z>mix(h+eye,y+target,(x-a)/(b-a)):
            return False
    return True


def first_hidden(profile,i,reach,eye=EYE,target=TARGET):
    # Maintain the steepest ray needed to clear the pavement to date.
    s,h = profile[i][:2]
    horizon = -math.inf
    for j in range(i+1,len(profile)):
        x,y = profile[j][:2]
        d = x-s
        if d>reach:
            break
        slope = (y-h-eye)/d
        if slope+target/d<horizon:
            return j
        horizon = max(horizon,slope)
    return None


def road_class(e,town):
    if e.kind=="motorway":
        return "freeway"
    if e.kind=="ramp":
        return "ramp"
    if e.kind=="avenue" or e.rank>=2 or e.speed>=22:
        role = "arterial"
    elif e.kind in ("dirt_track","levee_trail") or (e.kind=="street" and not e.rank):
        role = "local"
    else:
        role = "collector"
    return "town "+role if town else role


def widths(role,speed,lanes):
    # Rural collector scenario 400–1500/day. Urban local residential.
    v = band(speed)
    if role=="freeway":
        return 12,10,10 if lanes>=6 else 4
    if role=="ramp":
        return (16,8,4) if lanes==1 else (12,10,4)
    if role.startswith("town"):
        return (12,8,0) if v>=50 else (10 if role=="town local" else 11,1,0)
    if role=="arterial":
        return (12 if v>=40 else 11),6,0
    return (11 if v>=50 else 10), (5 if v>=55 else 4),0


class Audit:
    def __init__(self):
        self.g = g = net.build()
        self.ground = Ground(g)
        self.index = Index()
        self.obstacles = Index(40)
        self.drives, self.sites = [],{}
        self.drive_origins = {}
        self.rows = []
        self.coverage = Counter()
        self.ignored = Counter()
        self.controls = []
        self.signals = signals(g)
        self.lines = {j:control(g,j,self.signals) for j in g.arms if len(g.arms[j])>=3}
        self.hard = {(round(v["x"],2),round(v["z"],2))
                     for b in net.load(OUT/"hard_corners.json")["bends"] for v in b["vertices"]}
        self.heights = {}
        self.road = {}
        self.sites_checked = []
        self.look = {}
        self.town = {}
        self.approach = set()
        self.ramp_nodes = {k for k,arms in g.arms.items() if any(e.kind=='ramp' for e in arms.values())} | g.link_nodes
        self.runs = []
        self.curves = []
        self.rail = []
        self.pairs = {}
        self.seen = set()
        self.districts = {}
        districts = g.map["districts"]
        for j,row in enumerate(districts["rows"]):
            for i,ch in enumerate(row):
                if ch in districts["legend"]:
                    k = (districts["origin"][0]+i,districts["origin"][1]+j)
                    self.districts[k] = districts["legend"][ch].split(":")[-1]
        self.dress = {name:net.load(net.BASE/"districts"/(name+".json"))
                      for name in set(self.districts.values())}
        for k,p in g.xy.items():
            if k[1]!=net.ROW:
                self.heights[k] = g.corner_height(k)
            elif k in g.given:
                self.heights[k] = g.given[k]
            else:
                self.heights[k] = self.ground.height(p)
        for e in g.edges.values():
            a,b = g.xy[e.a],g.xy[e.b]
            self.index.add(bounds(a,b,30),e)
            self.road[e] = a,b,math.dist(a,b),unit(a,b)
            mid = point(a,b,.5)
            self.look[e] = self.look_at(e,mid)
            i,j = cell(mid)
            self.town[e] = (e.kind in ("avenue","main_street") or
                any((i+x,j+z) in g.cells and g.blocks[i+x,j+z].get("roads",True)
                    for x in (-1,0,1) for z in (-1,0,1)))
            if e.deck:
                self.approach.update((n,e.name) for n in (e.a,e.b))
        for w in g.map["ways"]:
            keys = g.way_keys[w["name"]]
            self.runs.append(keys+keys[:1] if w.get("closed") else keys)
        for chain in corners.chains(g):
            part = [chain[0]]
            for a,b in zip(chain,chain[1:]):
                if g.arms[a][b].kind=="street":
                    part.append(b)
                else:
                    if len(part)>1:
                        self.runs.append(part)
                    part = [b]
            if len(part)>1:
                self.runs.append(part)
        self.surveyed = {g.arms[a][b] for run in self.runs for a,b in zip(run,run[1:])}
        assert self.surveyed==set(g.edges.values())
        self.ends = {k for k in g.arms if g.degree(k)==1 and k not in g.link_nodes}

    def look_at(self,e,p):
        own = self.g.map["ways"][e.run].get("look") if e.source=="ways" else None
        for item in own if isinstance(own,list) else [own]:
            if isinstance(item,str):
                return item
            if item:
                zone = item.get("within",item.get("beyond"))
                if (math.dist(p,zone[:2])<=zone[2])==("within" in item):
                    return item["name"]
        if e.kind not in ("country","motorway","ramp"):
            u = right(self.road[e][3])
            names = [self.districts.get(cell(offset(p,u,s*(e.width/2+2)))) for s in (-1,1)]
            names = [n for n in names if n]
            if names:
                oldest = min(names,key=lambda n:(self.dress[n].get("year",0),n))
                return self.dress[oldest].get("ways",{}).get(e.kind,e.kind)
        return e.kind

    def surface(self,e,t):
        a,b,length,_ = self.road[e]
        y,z = self.heights[e.a],self.heights[e.b]
        if e.deck:
            return mix(y,z,t)
        p = point(a,b,t)
        if e.kind=="street":
            h = self.ground.height(p)
        else:
            h = mix(y,z,t)
        return self.shape(p,h)

    def shape(self,p,h):
        total,weight,most = 0,0,0
        for other in self.index.tiles.get((math.floor(p[0]/100),math.floor(p[1]/100)),()):
            if other.deck or other.kind=="street":
                continue
            a,b,length,u = self.road[other]
            along = dot(vec(a,p),u)
            t = clamp(along/length)
            away = math.dist(p,point(a,b,t))-other.width/2-other.outside-3
            if away>= (2 if other.cut else 8):
                continue
            f = 1-smooth(away/(2 if other.cut else 8))
            w = 40**(min(other.rank,4)-1)*f/max(.01,away)/(1+4*(along-t*length)**2)
            weight += w
            total += w*mix(self.heights[other.a],self.heights[other.b],t)
            most = max(f,most)
        return mix(h,total/weight,most) if weight else h

    def flight(self,p,edges):
        names = {e.name for e in edges}
        x,z = p
        if any(e.kind=="ramp" for e in edges):
            return "ramps"
        if any(e.kind=='motorway' and (e.a in self.ramp_nodes or e.b in self.ramp_nodes) for e in edges):
            return "ramp join"
        if any(name.startswith("west_ox") for name in names) or (x<-8550 and 7350<=z<=8600):
            return "West Ox"
        if "row_5_1" in names and -8550<=x<=-8050:
            return "West Ox bridge"
        if "circle" in names or math.dist(p,(-250,-450))<=110:
            return "Circle"
        if "omni_mart_access" in names or math.dist(p,(2243.6,1521.9))<=60:
            return "Mega Mart entrance"
        if math.dist(p,(327,4750))<=100:
            return "Road Stop exit"
        return ""

    def add(self,check,edges,p,q,value,limit,source,severity,note,basis="inferred",size="local",name=None):
        if not isinstance(edges,(list,tuple)):
            edges = [edges]
        road = name or " / ".join(dict.fromkeys(e.name for e in edges))
        kind = " / ".join(dict.fromkeys(e.kind for e in edges)) or "place"
        flight = self.flight(p,edges) or self.flight(q,edges)
        if flight:
            note = flight+". "+note
        key = (check,road,round(p[0],2),round(p[1],2),round(q[0],2),round(q[1],2))
        if key in self.seen:
            return
        self.seen.add(key)
        if check in ("lane","shoulder","ramp width","speed"):
            basis = "read"
        elif check in ("signal conflict","uncontrolled","stop post","yield post","signal faces","median shoulder"):
            basis = "measured"
        self.rows.append(dict(check=check,road=road,kind=kind,x=round(p[0],2),z=round(p[1],2),
                              x2=round(q[0],2),z2=round(q[1],2),measured=value,limit=limit,
                              limit_source=source,severity=severity,basis=basis,
                              in_flight=bool(flight),note=note,mend_size=size))

    def section(self):
        for e,(a,b,length,u) in self.road.items():
            self.coverage["width and speed"]+=1
            role = road_class(e,self.town[e])
            v = band(e.speed)
            look = self.g.looks.get(self.look[e],{})
            spec = self.g.map["ways"][e.run] if e.source=="ways" else {}
            shoulder = spec.get("shoulder",look.get("shoulder",e.shoulder))
            if e.kind=="street":
                shoulder = 3.5
            if not e.traffic or self.look[e]=="roundabout":
                continue
            lane,outer,inner = widths(role,e.speed,e.lanes)
            note = f"{role}, {e.speed} m/s ({e.speed*MPH:.1f} mph), {e.lanes} lanes. {self.look[e]}."
            if role=="ramp":
                if e.lane_width>=lane*FT and shoulder>=outer*FT:
                    continue
                self.add("ramp width",e,a,b,f"{e.lane_width:g} m lane, {shoulder:g} m each side",
                         f"{lane} ft lane, {inner}/{outer} ft left/right","IN 48-5.02",2,
                         note+" Single-lane cross section.",size="type")
                continue
            if e.lane_width<lane*FT:
                self.add("lane",e,a,b,f"{e.lane_width:g} m",f"{lane} ft","OH 301-2/4",1,note,size="type")
            if shoulder<outer*FT:
                self.add("shoulder",e,a,b,f"{shoulder:g} m",f"{outer} ft","OH 301-3/4",
                         2 if outer*FT-shoulder>.5 and v>=40 else 1,note,size="type")
            if inner and e.median/2<inner*FT:
                self.add("median shoulder",e,a,b,f"at most {e.median/2:g} m",f"{inner} ft",
                         "OH 301-3 D",2,note+" Half the median before the barrier.",size="type")
            limit = 70 if role=="freeway" else (35 if role=="town arterial" else 25) if self.town[e] else 55
            if e.speed*MPH>limit+.5:
                self.add("speed",e,a,b,f"{e.speed:g} m/s",f"{limit} mph","OH 4511.21 B",
                         4 if e.speed*MPH-limit>=10 else 2,note+" Built frontage proxy." if self.town[e] else note,
                         size="setting")
        for j,arms in self.g.arms.items():
            for n,m in self.through_pairs(j):
                a,b = arms[n],arms[m]
                if a.kind=="ramp" or b.kind=="ramp":
                    continue
                shift = abs(a.width-b.width)/2
                if a.lanes!=b.lanes or shift>.05:
                    speed = max(a.speed,b.speed)
                    distance = taper(max(shift,abs(a.lanes-b.lanes)*min(a.lane_width,b.lane_width)/2),speed)
                    p = self.g.xy[j]
                    self.add("taper",[a,b],p,p,f"0 m, {a.lanes} to {b.lanes} lanes",
                             f"{distance:.1f} m","OH 202-1 / 301.1.4",4 if speed>=16 and shift>=1.5 else 2,
                             f"{a.width:g} to {b.width:g} m, {shift:g} m per side. No gradual width in runs. Junction cut may soften edge.",
                             size="stretch")

    def through_pairs(self,j):
        arms = self.g.arms[j]
        choices = []
        for n,m in combinations(arms,2):
            a,b = arms[n],arms[m]
            angle = abs(turn(self.g.xy[n],self.g.xy[j],self.g.xy[m]))
            same = a.source=="ways" and a.name==b.name
            if not same and angle>30:
                continue
            if not (j in self.g.outgoing[n] and m in self.g.outgoing[j] or
                    j in self.g.outgoing[m] and n in self.g.outgoing[j]):
                continue
            choices.append((not same,angle,n,m))
        used = set()
        for _,_,n,m in sorted(choices):
            if n not in used and m not in used:
                used.update((n,m))
                yield n,m


    def transitions(self):
        # Ways ending at a junction can change grade without a shared run.
        for j in self.g.arms:
            for n,m in self.through_pairs(j):
                e,f = self.g.arms[j][n],self.g.arms[j][m]
                if e.name==f.name or e.kind==f.kind=="street" or not e.traffic or not f.traffic:
                    continue
                if e.kind=="ramp" or f.kind=="ramp":
                    continue
                p = self.g.xy[j]
                if j in self.lines and (e.rank!=f.rank or (e.kind=="street" and not e.rank)):
                    continue
                if abs(turn(self.g.xy[n],p,self.g.xy[m]))>20:
                    continue
                profile = self.profile([n,j,m])
                at = next(i for i,v in enumerate(profile) if v[2]==p)
                before,mid,after = profile[at-1:at+2]
                slope1 = (mid[1]-before[1])*100/(mid[0]-before[0])
                slope2 = (after[1]-mid[1])*100/(after[0]-mid[0])
                delta = slope2-slope1
                if abs(delta)>=1.75:
                    k = (after[0]-before[0])/(2*abs(delta))
                    required = (CREST if delta<0 else SAG)[band(max(e.speed,f.speed))]*FT
                    if k<required:
                        self.add("grade break",[e,f],p,p,f"Δ {delta:+.2f} pp, K {k:.2f}",
                                 f"K {required:.2f} m/%","OH 203-3/6",3,
                                 f"{slope1:+.2f}% to {slope2:+.2f}% across a run boundary.",size="stretch")
                self.crests(profile,at)

    def bends(self):
        g = self.g
        for run in self.runs:
            closed = run[0]==run[-1]
            knots = [run[-2]]+run+[run[1]] if closed else run
            previous = None
            for i in range(1,len(knots)-1):
                n,j,m = knots[i-1:i+2]
                if closed and i==len(knots)-2:
                    continue
                e,f = g.arms[j][n],g.arms[j][m]
                a,p,b = g.xy[n],g.xy[j],g.xy[m]
                angle = turn(a,p,b)
                self.coverage["chord vertices"]+=1
                if abs(angle)<.05 or not e.traffic:
                    continue
                speed = max(e.speed,f.speed)
                v = band(speed)
                r = radius(a,p,b)
                urban = self.town[e] or self.town[f]
                minimum = curve_limit(speed,urban)
                chord = min(math.dist(a,p),math.dist(p,b))
                limit = math.degrees(math.atan(1/v if v>=50 else 60/max(25,v)**2))
                listed = (round(p[0],2),round(p[1],2)) in self.hard
                self.curves.append((e,f,n,j,m,angle,r,listed))
                if listed:
                    self.ignored["listed bend vertices"]+=1
                else:
                    note = (f"{angle:+.2f}° between {math.dist(a,p):.1f} and {math.dist(p,b):.1f} m chords. "
                            f"{v} mph, {'urban' if urban else 'rural'} flat road. R {r:.1f} m.")
                    if r<minimum:
                        ratio = r/minimum
                        severity = 4 if ratio<.25 and speed>=16 else 3 if ratio<.5 else 2
                        self.add("radius",[e,f],p,b,f"{r:.1f} m",f"{minimum:.1f} m","OH 202-3",
                                 severity,note,size="stretch")
                    if abs(angle)>limit and (chord>=20 or abs(angle)>=5):
                        self.add("chord kink",[e,f],p,b,f"{angle:+.2f}°",f"{limit:.2f}°","OH 202-1",
                                 4 if abs(angle)>=12 and speed>=16 else 3 if abs(angle)>=7 else 2,note,"measured")
                if previous:
                    old_i,old_p,old_angle,old_listed = previous
                    distance = sum(math.dist(g.xy[x],g.xy[y]) for x,y in zip(knots[old_i:i],knots[old_i+1:i+1]))
                    if angle*old_angle<0 and distance<600*FT and min(abs(angle),abs(old_angle))>=2:
                        self.add("S-bend",e,old_p,p,f"{distance:.1f} m","600 ft","IN 305-2 / MUTCD 2C.07",
                                 3 if distance<60 and speed>=14 else 2,
                                 f"{old_angle:+.1f}° then {angle:+.1f}°. Reverse warning candidate. Gap between vertices.",size="stretch")
                    elif angle*old_angle>0 and i>old_i+1 and distance<600*FT and min(abs(angle),abs(old_angle))>=2:
                        self.add("broken-back",e,old_p,p,f"{distance:.1f} m","short gap <183 m","IN 305-2 / survey",
                                 2,f"{old_angle:+.1f}° then {angle:+.1f}°. Straight gap between same-direction bends.",size="stretch")
                previous = i,p,angle,listed
                if e.kind=="ramp" or not e.traffic or self.look[e]=="roundabout":
                    continue
                # The speed comparison is a warning screen, not an advisory speed study.
                safe = max((v0 for v0 in SPEEDS if curve_limit(v0/MPH,urban)<=r),default=15)
                if speed*MPH-safe>=10 and abs(angle)>=3 and speed>=11:
                    self.add("curve warning",e,p,p,f"{speed*MPH-safe:.1f} mph gap","10 mph",
                             "MUTCD 2C.06–07",3 if speed>=18 else 2,
                             f"No advance device found. Flat curve proxy {safe} mph, {angle:+.1f}°. Volume unknown.",size="sign")

    def profile(self,run):
        g = self.g
        samples = []
        for a,b in zip(run,run[1:]):
            e = g.arms[a][b]
            length = self.road[e][2]
            base = samples[-1][0] if samples else 0
            count = math.ceil(length/4)
            fractions = [i/count for i in range(count+1)]
            if e.kind=="street":
                fractions.extend([.07,.1904,.8096,.93])
            for t in sorted(set(fractions)):
                if t==0 and samples:
                    continue
                y = self.surface(e,t if a==e.a else 1-t)
                samples.append((base+t*length,y,point(g.xy[a],g.xy[b],t),e))
        return samples

    def terrain(self,p):
        return self.relief(cell(p))

    @lru_cache(None)
    def relief(self,k):
        i,j = k
        corners = [self.g.corner_height((i+x,j+z)) for x in (-2,-1,0,1,2,3) for z in (-2,-1,0,1,2,3)
                   if self.g.map["extent"][0]<=i+x<=self.g.map["extent"][2]+1 and
                   self.g.map["extent"][1]<=j+z<=self.g.map["extent"][3]+1]
        relief = max(corners)-min(corners)
        return int(relief>=10)+int(relief>=30),relief

    def grades(self):
        for run in self.runs:
            profile = self.profile(run)
            if run[0]==run[-1]:
                extra = [(profile[-1][0]+s,h,p,e) for s,h,p,e in profile[1:] if s<=230]
                profile.extend(extra)
            self.coverage["profile intervals"]+=len(profile)-1
            grades = [(b[1]-a[1])*100/(b[0]-a[0]) for a,b in zip(profile,profile[1:])]
            bad = []
            for i,grade in enumerate(grades):
                a,b = profile[i:i+2]
                e = b[3]
                if not e.traffic:
                    continue
                role = road_class(e,self.town[e])
                terrain,relief = self.terrain(point(a[2],b[2],.5))
                limit = 5 if role=="ramp" else grade_limit(role,terrain,e.speed)
                if abs(grade)>limit+.01:
                    if bad and bad[-1][1]==i and bad[-1][2]==e and grade*bad[-1][3]>0 and bad[-1][4]==limit:
                        start,_,_,peak,_,_,_ = bad.pop()
                        if abs(peak)>abs(grade):
                            grade = peak
                    else:
                        start = i
                    bad.append((start,i+1,e,grade,limit,terrain,relief))
            for i,j,e,grade,limit,terrain,relief in bad:
                a,b = profile[i],profile[j]
                role = road_class(e,self.town[e])
                self.add("grade",e,a[2],b[2],f"{grade:+.2f}%",f"{limit}%","IN 48-5.04" if role=="ramp" else "OH 203-1",
                         4 if abs(grade)>limit+5 and e.speed>=14 else 3 if abs(grade)>limit+2 else 2,
                         f"{role}, {['level','rolling','hilly'][terrain]}, {relief:.1f} m relief, {band(e.speed)} mph. Peak over {b[0]-a[0]:.1f} m. Base limit.",size="stretch")
            for i in range(1,len(grades)):
                delta = grades[i]-grades[i-1]
                if abs(delta)<1.75:
                    continue
                a,b,c = profile[i-1:i+2]
                e,f = b[3],c[3]
                if not e.traffic:
                    continue
                speed = max(e.speed,f.speed)
                if e.kind==f.kind=="street" and abs(delta)<2.5:
                    continue
                length = (c[0]-a[0])/2
                k = length/abs(delta)
                required = (CREST if delta<0 else SAG)[band(speed)]*FT
                if k>=required:
                    continue
                self.add("grade break",[e,f],b[2],b[2],f"Δ {delta:+.2f} pp, K {k:.2f}",
                         f"K {required:.2f} m/%","OH 203-3/6",
                         4 if abs(delta)>=7 and speed>=14 else 3 if abs(delta)>=4 else 2,
                         f"{grades[i-1]:+.2f}% to {grades[i]:+.2f}%, {band(speed)} mph. "
                         f"Sampled K over {length:.1f} m. Full K×A gives {required*abs(delta):.1f} m. "
                         "Check short-curve case.",size="stretch")
            self.crests(profile)

    def crests(self,profile,boundary=None):
        # Both directions, including one-way roads as physical geometry.
        for direction in (1,-1):
            points = profile if direction==1 else [(-s,h,p,e) for s,h,p,e in reversed(profile)]
            worst = {}
            for i,(s,y,p,e) in enumerate(points):
                if not e.traffic or (direction<0 and e.one_way):
                    continue
                reach = SSD[band(e.speed)]*FT
                j = first_hidden(points,i,reach)
                if j is None:
                    continue
                if boundary is not None:
                    cut = boundary if direction==1 else len(points)-1-boundary
                    if not i<cut<j:
                        continue
                d = points[j][0]-s
                if d>=reach-1:
                    continue
                a,b = points[i],points[j]
                peak = max(points[i+1:j],key=lambda t:t[1]-mix(a[1]+EYE,b[1]+TARGET,(t[0]-a[0])/d))
                key = peak[2]
                if key not in worst or d<worst[key][0]:
                    worst[key] = d,i,j,reach,peak
            for d,i,j,reach,peak in worst.values():
                a,b = points[i],points[j]
                e = a[3]
                margin = peak[1]-mix(a[1]+EYE,b[1]+TARGET,(peak[0]-a[0])/d)
                self.add("crest sight",[e,peak[3]],a[2],b[2],f"hidden by {d:.1f} m",f"{reach:.1f} m",
                         "OH 203-3 / WI 11-10",4 if d<.45*reach and e.speed>=16 else 3 if d<.7*reach else 2,
                         f"{band(e.speed)} mph. Crest ({peak[2][0]:.1f}, {peak[2][1]:.1f}) "
                         f"cuts ray by {margin:.2f} m. Eye {a[1]+EYE:.2f}, target {b[1]+TARGET:.2f} m elevation.",
                         size="stretch")


    def junctions(self):
        g = self.g
        for j,lines in self.lines.items():
            arms = g.arms[j]
            edges = list(arms.values())
            p = g.xy[j]
            pairs = list(self.through_pairs(j))
            speed = max(e.speed for e in edges)
            ways = sum(e.source=="ways" for e in edges)
            phases = self.signals.get(j,0)
            approaches = []
            for n,line in lines.items():
                e = arms[n]
                look = self.look_at(e,offset(p,unit(p,g.xy[n]),min(2,self.road[e][2]/4)))
                crossing = isinstance(g.looks.get(look,{}).get("crossings"),dict)
                marked = e.kind=="street" and all(k in g.blocks and g.blocks[k].get("pavement_ring",True)
                                                 for k in net.beside(j,n))
                paint = "grid" if marked else "way" if ways and not any(a.deck for a in edges) else "uncertain"
                phase = None
                if phases==3:
                    phase = 0 if e.source=="ways" else 1 if n[0]==j[0] else 2
                elif phases==2:
                    phase = int((n[0]==j[0])==(sum(j)%2==1))
                approaches.append(dict(road=e.name,from_xy=g.xy[n],speed_mps=e.speed,traffic=e.traffic,
                                       rule=line,phase=phase,look=look,crossing_look=crossing,
                                       waiting_line=paint if line!="none" else "none",
                                       sign="no automatic post found" if line in ("stop","yield") else ""))
            self.controls.append(dict(x=p[0],z=p[1],arms=len(arms),phases=phases,approaches=approaches,
                                      in_flight=bool(self.flight(p,edges))))
            self.coverage["junctions"]+=1
            if any(e.kind=="ramp" for e in edges):
                self.ignored["ramp junctions"]+=1
                continue
            if len(arms)>4:
                self.add("many arms",edges,p,p,str(len(arms)),"4 arms","survey / game",
                         3 if phases==3 else 4,f"{phases} phases. Check turning paths and sight lines.","measured","junction")
            if phases==2 and ways:
                conflicts = []
                for a,b in combinations(approaches,2):
                    if a["phase"]==b["phase"] and abs(turn(a["from_xy"],p,b["from_xy"]))>30:
                        conflicts.append(a["road"]+" / "+b["road"])
                if conflicts:
                    self.add("signal conflict",edges,p,p,f"{len(conflicts)} pairs","0","game signal_phase",5,
                             "Non-opposing arms share green. "+", ".join(dict.fromkeys(conflicts)),size="junction")
            if phases and pairs:
                for n,m in pairs:
                    for key in (n,m):
                        e = arms[key]
                        if key not in lines or e.kind in ("ramp","avenue"):
                            continue
                        self.add("signal faces",e,p,g.xy[key],"1 post","2 through faces","MUTCD 4D.05",
                                 2,"One post per arrival. Check model for second face.",size="sign")
            if phases and speed>=20:
                self.add("fast signal",edges,p,p,f"{speed*MPH:.1f} mph","review above 40 mph",
                         "MUTCD 4C.02",3,"Review visibility and approach speed. Volumes unknown.",size="junction")
            if not phases and all(v=="none" for v in lines.values()) and speed*MPH>40:
                self.add("uncontrolled",edges,p,p,f"{speed:g} m/s, {len(arms)} arms","control on state routes",
                         "WI 11-10 §5.1.4.1.1",5 if len(arms)>=4 else 4,
                         "No waiting rule on any arrival. State-route comparison only.",size="junction")
            if not phases and any(v=="stop" for v in lines.values()):
                self.add("stop post",edges,p,p,f"{sum(v=='stop' for v in lines.values())} stop arrivals",
                         "STOP signs","MUTCD 2B",2,"Stop lines in traffic rules. No automatic sign found.",size="sign")
            if not phases and any(v=="yield" for v in lines.values()):
                self.add("yield post",edges,p,p,f"{sum(v=='yield' for v in lines.values())} yielding arrivals",
                         "YIELD signs","MUTCD 2B",2,"Rank gives way. No automatic sign found.",size="sign")
            if len(arms)==3 and pairs:
                n,m = pairs[0]
                leg = next(k for k in arms if k not in (n,m))
                if lines.get(leg)=="none" and arms[leg].speed>=11:
                    self.add("T warning",arms[leg],p,g.xy[leg],"no post found","W2-4 review",
                             "MUTCD 2C.41",3 if arms[leg].speed>=16 else 2,
                             "Approach ends at a through road. No waiting rule.",size="sign")
            for n,m in combinations(arms,2):
                a,b = arms[n],arms[m]
                angle = 180-abs(turn(g.xy[n],p,g.xy[m]))
                if angle<75 and a.name!=b.name:
                    self.add("skew",[a,b],p,p,f"{angle:.1f}°","75° typical, 70° min",
                             "WI 11-25 §2.8",4 if angle<60 and speed>=14 else 3 if angle<60 else 2,
                             f"{'Under 60°' if angle<60 else 'Under 75°'}. Adjacent arm bearings.","measured","junction")
                if (a.kind=="motorway")!=(b.kind=="motorway"):
                    self.add("direct motorway",[a,b],p,p,"direct","ramp only","game ways",5,
                             "Shared node without ramp.","measured","junction")
                if b.kind=="dirt_track":
                    a,b = b,a
                if a.kind=="dirt_track" and b.speed>=16 and b.kind!="dirt_track":
                    self.add("track access",[a,b],p,p,f"{a.speed} to {b.speed} m/s","review",
                             "WI 11-5 §5",3 if a.traffic else 1,
                             "Check turning space, visibility and priority." if a.traffic else
                             "Fairground access. Everyday traffic excluded.",size="junction")
            for n,m in pairs:
                a,b = arms[n],arms[m]
                angle = turn(g.xy[n],p,g.xy[m])
                if abs(angle)<1:
                    continue
                r = radius(g.xy[n],p,g.xy[m])
                for k,c in arms.items():
                    if k in (n,m):
                        continue
                    side = cross(unit(g.xy[n],p),unit(p,g.xy[k]))
                    if side*angle>0:
                        v = band(max(a.speed,b.speed))
                        cutoff = 2000 if v<50 else 4000
                        target = 85 if r<cutoff*FT else 80 if r<1.5*cutoff*FT else 75
                        tangent = unit(g.xy[n],g.xy[m])
                        skew = math.degrees(math.acos(min(1,abs(dot(tangent,unit(p,g.xy[k]))))))
                        self.add("inside curve",[a,c],p,g.xy[k],f"R {r:.1f} m",f"{target}° typical",
                                 "WI 11-25 table 2.8",3 if v>=40 else 2,
                                 f"Inside of {angle:+.1f}° turn. Approximate acute angle {skew:.1f}°. Check sight lines.",
                                 size="junction")
        self.spacing()

    def spacing(self):
        g = self.g
        for run in self.runs:
            previous = None
            distance = 0
            for n,j in zip(run,run[1:]):
                e = g.arms[n][j]
                if n in self.lines and not any(a.kind=="ramp" for a in g.arms[n].values()):
                    previous = n
                    distance = 0
                distance += self.road[e][2]
                if previous is None or j not in self.lines or previous==j:
                    continue
                if any(a.kind=="ramp" for a in g.arms[j].values()):
                    continue
                if self.look[e]=="roundabout" or e.kind in ("ramp","motorway"):
                    continue
                role = road_class(e,self.town[e])
                v = max(25,min(65,band(e.speed)))
                if role.endswith("local"):
                    limit = SSD[band(e.speed)]*FT
                    source = "OH 203-3 / survey"
                else:
                    i = (v-25)//5
                    reaction = ([55,65,75,90,100,110,120,130,145] if not self.town[e]
                                else [35,45,50,60,65,75,80,90,95])[i]
                    limit = FT*(reaction+[75,105,145,185,235,290,355,420,480][i])
                    source = "WI 11-25 table 2.4"
                a,b = g.xy[previous],g.xy[j]
                if distance<limit:
                    self.add("spacing",e,a,b,f"{distance:.1f} m",f"{limit:.1f} m",source,
                             3 if distance<limit*.65 else 2,
                             f"{role}, {v} mph. Approach room before queue storage.",size="junction")
                if len(g.arms[previous])==len(g.arms[j])==3 and distance<=180:
                    direction = unit(a,b)
                    legs = []
                    for node in (previous,j):
                        choices = [(abs(cross(direction,unit(g.xy[node],g.xy[k]))),k)
                                   for k in g.arms[node]]
                        _,leg = max(choices)
                        legs.append((leg,unit(g.xy[node],g.xy[leg])))
                    if dot(legs[0][1],legs[1][1])<-.94 and abs(cross(direction,legs[0][1]))>.7:
                        self.add("jog",[g.arms[previous][legs[0][0]],e,g.arms[j][legs[1][0]]],a,b,
                                 f"{distance:.1f} m","review ≤180 m","survey",3 if distance<limit else 2,
                                 "Opposite side roads. Check two turns and queue space.",size="junction")
                previous = j
                distance = 0

    def crossings(self):
        g = self.g
        seen = set()
        for e,(a,b,length,u) in self.road.items():
            for f in self.index.near(bounds(a,b,10)):
                if f.name==e.name or e.source==f.source=="street" or f.kind=="ramp" or e.kind=="ramp":
                    continue
                pair = frozenset((e,f))
                if pair in seen:
                    continue
                seen.add(pair)
                c,d,_,v = self.road[f]
                if not clip(a,b,bounds(c,d,15)):
                    continue
                if {e.a,e.b}&{f.a,f.b}:
                    continue
                hit = intersect(a,b,c,d)
                if hit:
                    t,s = hit
                    p = point(a,b,t)
                    h = abs(self.surface(e,t)-self.surface(f,s))
                    self.coverage["unjoined crossings"]+=1
                    if h<5:
                        self.add("unjoined crossing",[e,f],p,p,f"{h:.2f} m vertical","5 m or shared node",
                                 "game check_ways",5 if h<1 else 4,
                                 "Same level. No shared key." if h<1 else "Check vertical clearance.",size="junction")
                    continue
                if e.source!="ways" or f.source!="ways":
                    continue
                span = overlap(a,b,c,d)
                if not span:
                    continue
                p,q = span
                mid = point(p,q,.5)
                t,_ = project(mid,a,b)
                s,gap = project(mid,c,d)
                if gap>=min(e.width,f.width)/2 or abs(self.surface(e,t)-self.surface(f,s))>1:
                    continue
                self.add("overlap",[e,f],p,q,f"{gap:.2f} m apart over {math.dist(p,q):.1f} m",
                         "separate lanes","survey",4,"Parallel runs at the same level.",size="stretch")
        for line in g.map["lines"]:
            for lie,first,last in line["lie"]:
                if lie=="under":
                    continue
                run = line["run"]
                for i in range(first,last):
                    a,b = run[i:i+2]
                    for e in self.index.near(bounds(a,b)):
                        c,d,_,_ = self.road[e]
                        hit = intersect(a,b,c,d)
                        if not hit:
                            continue
                        t,s = hit
                        p = point(a,b,t)
                        gap = self.surface(e,s)-mix(a[2],b[2],t)
                        gate = any(math.dist(p,x["at"][:2])<5 for x in g.map.get("crossings",[]))
                        self.rail.append(dict(line=line["name"],span=i,road=e.name,at=p,
                                              vertical_m=round(gap,2),gate=gate,lie=lie))
                        if abs(gap)<1 and not gate:
                            self.add("rail crossing",e,p,p,f"{abs(gap):.2f} m vertical","gate or passive signs",
                                     "MUTCD 8B.03–04",5,f"{line['name']} {lie} span {i}. No crossing record or crossbuck found.",
                                     size="junction")
                        elif 1<=abs(gap)<5:
                            self.add("rail clearance",e,p,p,f"{abs(gap):.2f} m","5 m screen",
                                     "survey",4,f"{line['name']} {lie} span {i}. Check deck and train envelope.",size="stretch")


    def lots(self):
        g = self.g
        for k,block in g.blocks.items():
            name = g.cells[k]["block"].split(":")[-1]
            center = (100*k[0],100*k[1])
            turn_count = int(g.cells[k].get("turn",0))
            def place(x,z,w,d):
                for _ in range(turn_count):
                    x,z,w,d = -z,x,d,w
                return (center[0]+x,center[1]+z),w,d
            buildings = block.get("buildings",[])
            for spec in buildings:
                if not isinstance(spec,dict):
                    continue
                x,y,z = spec.get("pos",[0,0,0])
                w,h,d = spec.get("size",[10,4,10])
                if h<.8:
                    continue
                p,w,d = place(x,z,w,d)
                self.obstacle(p,w,d,h+y,name+"/"+spec.get("id","building"))
            for label,x,z,w,d in block.get("drives",[]):
                p,w,d = place(x,z,w,d)
                self.drives.append((name+"/"+label,p,rect(p,w,d)))
            if not buildings or isinstance(buildings[0],str):
                self.scene_boxes(name,place)
            for item in block.get("paint",[]):
                if not isinstance(item,dict) or "pos" not in item or "size" not in item:
                    continue
                x,_,z = item["pos"]
                w,_,d = item["size"]
                if max(w,d)>=15 and min(w,d)>=2 and item.get("color","").lower() in ("#55555a","#505052","#48484b"):
                    p,w,d = place(x,z,w,d)
                    self.drives.append((name+"/paving",p,rect(p,w,d)))
            if buildings or block.get("entities") or re.search("farm|mill|works|station|store|school|tower|market|shop|garage|hotel|factory|house|barn|depot|yard|factory|hospital|hall|office|church|college|club|library|bank|pub|hospital|hotel|shop|garage|castle|clinic|center|centre|church|motel|cafe|diner|restaurant|palace|court|hospital|plant|lodge|shed",name):
                self.sites[k] = name
        for home in g.map["homes"]:
            if "home" in home:
                self.obstacle(tuple(home["at"]),10,10,4,home["home"]+" footprint estimate")
        self.coverage["built cells"] = len(g.cells)
        self.coverage["drive rectangles"] = len(self.drives)

    def scene_boxes(self,name,place):
        path = net.BASE/"blocks"/(name+".tscn")
        if not path.exists():
            return
        for label,x,z,u,v in scene_drives(path):
            p,_,_ = place(x,z,0,0)
            end,_,_ = place(u,v,0,0)
            self.drives.append((name+"/"+label,p,bounds(p,end,1)))
            self.drive_origins[name+"/"+label] = cell(place(0,0,0,0)[0])
        for node in scene_nodes(path):
            label,x,z,w,d,h = node
            p,w,d = place(x,z,w,d)
            self.obstacle(p,w,d,h,name+"/"+label)

    def obstacle(self,p,w,d,h,label):
        box = rect(p,w,d)
        self.obstacles.add(box,(box,p,h,label))
        self.coverage["obstacles"]+=1

    def nearest(self,p,reach,exclude=(),public=False):
        best = (math.inf,None,None)
        for e in self.index.near(rect(p,2*reach,2*reach)):
            if e in exclude or (public and (e.kind in ("ramp","motorway","levee_trail") or not e.traffic)):
                continue
            a,b,_,_ = self.road[e]
            t,d = project(p,a,b)
            if d<best[0]:
                best = d,e,point(a,b,t)
        return best

    def access(self):
        g = self.g
        drive_cells = set()
        for label,p,box in self.drives:
            for e in self.index.near(box):
                a,b,_,_ = self.road[e]
                pad = e.width/2+1
                hit = clip(a,b,(box[0]-pad,box[1]-pad,box[2]+pad,box[3]+pad))
                if not hit:
                    continue
                t = sum(hit)/2
                q = point(a,b,t)
                if e.deck or e.cut or abs(self.surface(e,t)-self.ground.height(p))>2:
                    continue
                if e.kind=="motorway" and not label.endswith("/paving"):
                    self.add("motorway lot",e,p,q,"drive reaches edge","no direct access",
                             "game ways",5,label+" checks against the travel strip.",size="junction")
                elif e.kind not in ("motorway","ramp"):
                    drive_cells.add(self.drive_origins.get(label,cell(p)))
        # Use contiguous built squares as a site only for blocks without their own street.
        # A neighbouring road counts only if it touches the lot or a drive reaches it.
        for k,name in self.sites.items():
            p = (k[0]*100,k[1]*100)
            if name in ("oxgate_north_73_62","oxgate_north_72_62","oxgate_east_pondschool"):
                self.ignored["park or school served via adjoining block"]+=1
                continue
            if k in drive_cells or name.startswith(('mrmc_', 'wendwater_', 'oxgate_glass_', 'oxgate_mill_', 'oxgate_mills_', 'oxgate_cereal_', 'oxgate_works_', 'oxgate_boilers_', 'walabys_', 'sw_r_78_')):
                continue
            box = rect(p,100,100)
            roads = []
            for e in self.index.near(box):
                if e.kind in ("motorway","ramp","levee_trail") or e.cut or not e.traffic:
                    continue
                a,b,_,_ = self.road[e]
                hit = clip(a,b,rect(p,106,106))
                if hit and (not e.deck or abs(self.surface(e,sum(hit)/2)-self.ground.height(p))<2):
                    roads.append(e)
            if roads:
                continue
            if name.startswith('oxgate_st_') and not any(self.drive_origins.get(label)==k for label,_,_ in self.drives):
                self.ignored['lot fragment without a driveway mouth']+=1
                continue
            if name.startswith(("oxgate_south_", "oxgate_college_", "oxgate_highway_", "oxgate_mall_")):
                # The fairground, campus and highway lots extend across squares.
                # These are surveyed as sites, with their own gates and internal paths.
                self.ignored["multi-square site interior"]+=1
                continue
            if re.search('park|field|wood|water|river|quarry|bridge|shore|yard|ground|station|dock|levee|road',name) and not re.search('farm|house|shop|store|school|hotel|garage|office|hall|factory|works',name):
                continue
            dist,e,q = self.nearest(p,500,public=True)
            if e and dist>76:
                self.add("lot access",e,p,q,f"{dist:.1f} m to centreline","lot or drive contact","survey",2,
                         name+" has no road touching this square. Check adjoining plots.",size="local",name=name)
        for group in ("map_view","homes"):
            records = g.map[group]["places"] if group=="map_view" else g.map[group]
            for item in records:
                if "vehicle" in item:
                    continue
                p = tuple(item["at"])
                dist,e,q = self.nearest(p,2000,public=True)
                self.coverage["places and homes"]+=1
                self.sites_checked.append(dict(kind=item.get("kind","home"),at=p,nearest=round(dist,1),
                                               road=e.name if e else "",drive=cell(p) in drive_cells))
                if not e or dist<=75 or cell(p) in drive_cells:
                    continue
                if item.get("kind") in ("pit","leap","race","station","works","tower"):
                    self.ignored["landmark marker away from entrance"]+=1
                    continue
                name = item.get("id",item.get("kind","place"))+" at "+str(cell(p))
                if item.get('kind')=='mill':
                    continue
                self.add("place access",e,p,q,f"{dist:.1f} m to centreline","75 m screen",
                         "survey",3 if dist>150 else 2,"Check entrance and private drives. Marker may be inside grounds.",
                         size="local",name=name)
        self.check_sites(drive_cells)
        for k in sorted(self.ends):
            p = g.xy[k]
            e = next(iter(g.arms[k].values()))
            if not e.traffic or e.kind=="ramp":
                continue
            if e.kind=="motorway" or e.name in ("oxgate_withy_lane","oat_street","branches_lake_ramp","north_arrivals","walabys_entry","walabys_service",
                    "stanehollow_station_road","damhead_service","oxgate_school_lane","omni_mart_access"):
                self.ignored["edge or destination ends"]+=1
                continue
            if e.name in ("lake_road","quarry_road"):
                self.ignored["radial starts inside ring"]+=1
                continue
            exclude = [f for f in self.index.near(rect(p,120,120)) if f.name==e.name or {e.a,e.b}&{f.a,f.b}]
            dist,f,q = self.nearest(p,60,exclude,public=True)
            if f and dist<=60 and f.name!=e.name and dist>1:
                if not ({e.a,e.b}&{f.a,f.b}) and abs(self.heights[k]-self.surface(f,project(q,*self.road[f][:2])[0]))<2:
                    self.add("near miss",[e,f],p,q,f"{dist:.1f} m","≤60 m","survey",4 if dist<15 else 2,
                             "No shared place. Check intended connection.",size="junction")
            if any(math.dist(p,center)<75 for center in ((i*100,j*100) for i,j in self.sites)):
                self.ignored["end near lot"]+=1
                continue
            if any(clip(p,p,box) for _,_,box in self.drives):
                continue
            self.add("dead end",e,p,p,"one arm","purpose or turning room","survey",3,
                     "No adjacent site or mapped turning loop. Check private access.",size="local")
            self.add("dead end warning",e,p,p,"no post found","W14-1 review","MUTCD 2C.24",2,
                     "Check warning at last turn.",size="sign")

    def check_sites(self,drive_cells):
        # A site with its own entrance may contain a number of blocks.
        # Check contact at the perimeter, not the distance from the map pin.
        g = self.g
        groups = defaultdict(list)
        for k,cell_data in g.cells.items():
            name = cell_data["block"].split(":")[-1]
            for prefix in ("wendwater_", "mrmc_", "oxgate_college_", "oxgate_mall_",
                           "oxgate_highway_", "oxgate_glass_", "oxgate_cereal_", "walabys_",
                           "branches_", "omni_mart_", "stone_farm", "mill_falls", "stanehollow_"):
                if name.startswith(prefix):
                    groups[prefix].append(k)
        for prefix,cells in groups.items():
            contacts = set()
            for k in cells:
                p = (100*k[0],100*k[1])
                for e in self.index.near(rect(p,110,110)):
                    if e.kind in ("ramp","motorway") or e.cut or e.deck or not e.traffic:
                        continue
                    if clip(*self.road[e][:2],rect(p,108,108)):
                        contacts.add(e.name)
            self.sites_checked.append(dict(kind=prefix.rstrip("_"),squares=len(cells),
                                           roadside=sorted(contacts),drive=any(k in drive_cells for k in cells)))
        for name in ("mill_town_street_ns","farm_town_street_ns","quarry_town_street_ns","lake_town_link",
                     "north_arrivals","damhead_service","branches_lake_ramp","oxgate_fair_lane"):
            keys = g.way_keys[name]
            self.sites_checked.append(dict(kind="destination link",road=name,
                start=g.xy[keys[0]],end=g.xy[keys[-1]],joined=any(len(g.arms[k])>=3 for k in keys)))

    def vegetation(self):
        g = self.g
        ground = self.ground
        rules = g.map["country"]
        boxes = rules["lands_within"]
        land = ground.land
        env = ground.rules
        entries = [s for s in rules["scatter"] if s["kind"] in ("hedge","tree")]
        cells = set()
        for e,_,n,j,m,angle,r,listed in self.curves:
            if e.kind!="ramp":
                x,z = cell(g.xy[j])
                cells.update((x+i,z+k) for i in range(-2,3) for k in range(-2,3))
        for j in self.lines:
            if any(e.kind=="country" for e in g.arms[j].values()):
                x,z = cell(g.xy[j])
                cells.update((x+i,z+k) for i in range(-2,3) for k in range(-2,3))
        for k in sorted(cells):
            i,j = k
            if k in g.blocks or not any(inside_box(k,b) for b in boxes["in"]) or any(inside_box(k,b) for b in boxes["out"]):
                continue
            name,plot,_ = land(i,j)
            if name in ("earthwork","water"):
                continue
            road = [e for e in self.index.near(rect((100*i,100*j),120,120)) if e.source=="ways"]
            def allowed(p,s,rnd):
                where = s["where"]
                if "ways" in where and road:
                    gap = min(on_road(g,e,p) for e in road)
                    if env["band"](gap,where["ways"])<rnd:
                        return False
                if "patch" in where:
                    patch = rules["patches"][where["patch"]]
                    if env["patch"](patch,rules["seed"]*1000+patch["seed"],*p)<rnd:
                        return False
                y = ground.height(p)
                if y<ground.water.get(k,0)+.3:
                    return False
                if "height" in where and env["band"](y,where["height"])<rnd:
                    return False
                if "water" in where and env["band"](y-ground.water.get(k,0),where["water"])<rnd:
                    return False
                return True
            for spec in entries:
                if spec["kind"]=="tree":
                    if name not in spec.get("lands",[name]):
                        continue
                    if "patch" in spec["where"] and name!=spec["where"]["patch"]:
                        continue
                    rng = Random((i*73856093)^(j*19349663)^(spec["seed"]*83492791))
                    spots = []
                    for _ in range(spec["count"]):
                        p = (100*i+100*rng.rand()-50,100*j+100*rng.rand()-50)
                        keep = rng.rand()
                        height = mix(*spec["height"],rng.rand())
                        rng.rand()
                        if any(math.dist(p,q)<spec["gap"] for q in spots) or not allowed(p,spec,keep):
                            continue
                        spots.append(p)
                        self.obstacle(p,.6,.6,height,"tree estimate")
                    continue
                s = spec
                for override in spec.get("within",[]):
                    if any(inside_box(k,b) for b in override["squares"]):
                        s = dict(s,**override)
                if not s["share"] or s["thing"]=="base:fencerow":
                    continue
                channel = (rules["seed"]*1000+s["seed"])*16
                for side,other in enumerate(((i-1,j),(i,j-1))):
                    if other in g.blocks or env["unit"](i,j,channel+side)>=s["share"]:
                        continue
                    there,other_plot,_ = land(*other)
                    if there=="water" or (name==there and plot and plot==other_plot) or not {name,there}.intersection(s["lands"]):
                        continue
                    rng = Random(env["h32"](i,j,channel+8+side))
                    count = int(100/s["every"])
                    gate = s.get("gate",{})
                    gate_at = rng.next()%count if gate and rng.rand()<gate["chance"] else -1
                    for n in range(count):
                        worn = rng.rand()<s["holes"]
                        rng.next()
                        if worn or n==gate_at:
                            continue
                        pos = (n+.5)*s["every"]
                        p = (100*i-50+side*pos,100*j-50+(1-side)*pos)
                        if allowed(p,s,.5):
                            w,d = (5,1) if side else (1,5)
                            self.obstacle(p,w,d,1.5 if s["thing"]=="base:hedge" else 1.3,s["thing"])


    def ray(self,a,ya,b,yb,eye=EYE,target=TARGET):
        hits = []
        for box,p,height,label in self.obstacles.near(bounds(a,b)):
            hit = clip(a,b,box)
            if not hit:
                continue
            t = sum(hit)/2
            if t<.02 or t>.98:
                continue
            y = mix(ya+eye,yb+target,t)
            foot = self.ground.height(p)
            if foot-.2<=y<=foot+height:
                hits.append((t,p,label,foot+height-y))
        return min(hits,default=None)

    def walk(self,j,n,reach):
        g = self.g
        path = [(0,g.xy[j],self.heights[j])]
        end = j
        while True:
            e = g.arms[end][n]
            a,b = g.xy[end],g.xy[n]
            length = self.road[e][2]
            d = path[-1][0]
            for step in range(1,math.ceil(length/5)+1):
                t = min(step*5/length,(reach-d)/length,1)
                path.append((d+t*length,point(a,b,t),self.surface(e,t if end==e.a else 1-t)))
                if d+t*length>=reach-.0001:
                    return path
            nxt = [k for k in g.arms[n] if k!=end and g.arms[n][k].name==e.name]
            if not nxt and len(g.arms[n])==2:
                nxt = [k for k in g.arms[n] if k!=end and abs(turn(a,b,g.xy[k]))<30]
            if len(nxt)!=1:
                return path
            end,n = n,nxt[0]

    def visibility(self):
        g = self.g
        for j,lines in self.lines.items():
            arms = g.arms[j]
            p = g.xy[j]
            if any(e.kind=="ramp" for e in arms.values()):
                continue
            for n,line in lines.items():
                if line not in ("stop","yield","light"):
                    continue
                e = arms[n]
                reach = SSD[band(e.speed)]*FT
                if line=="light":
                    reach = [175,215,270,325,390,460,540,625,715][min(8,(band(e.speed)-20)//5)]*FT
                path = self.walk(j,n,reach+12)
                if len(path)<3:
                    continue
                _,stop,y = path[min(2,len(path)-1)]
                last = path[-1]
                if last[0]<reach+11:
                    continue
                obstruction = self.ray(last[1],last[2],stop,y,target=1.8 if line!="light" else 4.5)
                if not obstruction:
                    for d,q,yq in path[3:-1]:
                        ray_y = mix(y+(4.5 if line=="light" else 1.8),last[2]+EYE,(d-10)/(last[0]-10))
                        if yq>ray_y:
                            obstruction = (0,q,"crest",yq-ray_y)
                            break
                if obstruction:
                    _,q,label,margin = obstruction
                    self.add("advance warning",e,p,q,f"{line} obscured at {reach:.1f} m","clear approach",
                             "MUTCD 2C.35",3,
                             f"Estimated device at 10 m from junction. {label} cuts ray by {margin:.1f} m. Check actual view.",size="sign")
            if j in self.signals or not any(e.kind=="country" for e in arms.values()):
                continue
            for n,m in self.through_pairs(j):
                for leg,minor in arms.items():
                    if leg in (n,m) or leg not in lines or not minor.traffic:
                        continue
                    for major in (n,m):
                        e = arms[major]
                        if e.kind!="country" or not e.traffic or j not in g.outgoing[major] or self.look[e]=="roundabout":
                            continue
                        if lines.get(major) in ("stop","yield"):
                            continue
                        setback = e.width/2+14.5*FT
                        approach = self.walk(j,leg,setback)
                        if approach[-1][0]<setback-.1:
                            continue
                        _,eye,h = approach[-1]
                        slope = 100*(self.heights[j]-h)/setback
                        gap = 7.5+.5*max(0,e.lanes//2-1)+(.2*slope if slope>3 else 0)
                        distance = gap*e.speed
                        sight = self.walk(j,major,distance)
                        self.coverage["country sight triangles"]+=1
                        for d,q,y in sight:
                            if d<e.width+10:
                                continue
                            hit = self.ray(eye,h,q,y,target=EYE)
                            if hit:
                                _,block,label,margin = hit
                                self.add("sight triangle",[minor,e],p,block,f"blocked at {d:.1f} m",
                                         f"{distance:.1f} m","OH 201-5 / WI 11-10",4 if d<.5*distance and e.speed>=16 else 3,
                                         f"{label}. Eye at {eye[0]:.1f}, {eye[1]:.1f}. {gap:.1f} s gap. "
                                         f"Ray to {q[0]:.1f}, {q[1]:.1f}. {lines[leg]} approach, stopped-car comparison.",size="local")
                                break
        for e,f,n,j,m,angle,r,listed in self.curves:
            if not e.traffic or self.look[e]=="roundabout":
                continue
            reach = SSD[band(e.speed)]*FT
            a = self.walk(j,n,reach)
            b = self.walk(j,m,reach)
            self.coverage["bend sight"]+=1
            for before,after in ((a,b),(b,a)):
                if before is b and e.one_way:
                    continue
                best = None
                for d,p,h in before[1::2]:
                    if d>=reach-5:
                        break
                    for t,q,y in after[1::2]:
                        if d+t>reach:
                            break
                        hit = self.ray(p,h,q,y)
                        if hit and (best is None or d+t<best[0]):
                            best = d+t,p,q,hit
                            break
                if best:
                    distance,p,q,(_,block,label,margin) = best
                    self.add("bend sight",e,p,q,f"blocked at {distance:.1f} m",f"{reach:.1f} m",
                             "OH 203-3 / WI 11-10",4 if distance<.5*reach and e.speed>=14 else 3,
                             f"{label} at ({block[0]:.1f}, {block[1]:.1f}), cuts ray by {margin:.1f} m. "
                             f"Centreline test across bend at {g.xy[j]}.",size="local")

    def drops(self):
        for e,(a,b,length,u) in self.road.items():
            self.coverage["roadside"]+=1
            look = self.g.looks.get(self.look[e],{})
            if e.deck:
                if look.get("deck_rail",True) is False:
                    self.ignored["model rail decks"]+=1
                else:
                    self.ignored["game deck rail"]+=1
                continue
            if e.kind in ("motorway","ramp") or e.cut:
                continue
            if any(p.get("on") in ("land","both") and "barrier" in p["id"] for p in look.get("pieces",[])):
                continue
            reach = e.width/2+e.outside
            best = {}
            for i in range(math.ceil(length/10)):
                t = (i+.5)/math.ceil(length/10)
                along = t*length
                if ((e.a,e.name) in self.approach and along<8 or
                    (e.b,e.name) in self.approach and length-along<8):
                    continue
                p = point(a,b,t)
                h = self.surface(e,t)
                for side in (-1,1):
                    v = right(u)
                    end = offset(p,v,side*(reach+11))
                    bottom = self.ground.height(end)
                    if h-bottom<2:
                        continue
                    # Test the actual blended bank beyond the level strip.
                    q = offset(p,v,side*(reach+3))
                    bank = self.shape(q,self.ground.height(q))
                    fall = bank-bottom
                    if fall<8/3 or h-bottom<3:
                        continue
                    if any(on_road(self.g,f,end)<2 and f!=e and not f.deck for f in self.index.near((*end,*end))):
                        continue
                    water = bottom<self.ground.water.get(cell(end),0)
                    hazard = "water" if water else "bank"
                    if any(name in ("old_pit","stanehollow_quarry") for name,_ in self.ground.works.near((*end,*end))):
                        hazard = "quarry"
                    if side not in best or fall>best[side][0]:
                        best[side] = fall,p,end,h-bottom,hazard
            for side,(fall,p,q,depth,hazard) in best.items():
                self.add("roadside drop",e,p,q,f"{depth:.1f} m, 1:{8/fall:.1f}","3:1 review",
                         "IN 55-4.05(09) / RDG 5.2.1",4 if depth>=6 and e.speed>=14 else 3,
                         f"{hazard}. {fall:.1f} m fall over 8 m beyond level strip. No continuous edge barrier in look. Check site.",size="stretch")


class Random:
    """PCG32 and the two draws per float used by Godot's RandomNumberGenerator."""
    def __init__(self,seed):
        self.state = 0
        self.next()
        self.state = (self.state+seed)&0xffffffffffffffff
        self.next()

    def next(self):
        old = self.state
        self.state = (old*6364136223846793005+1442695040888963407)&0xffffffffffffffff
        x = (((old>>18)^old)>>27)&0xffffffff
        r = old>>59
        return ((x>>r)|(x<<((-r)&31)))&0xffffffff

    def rand(self):
        power = self.next()
        if not power:
            return 0.
        return math.ldexp(self.next()|0x80000001,power.bit_length()-64)


@lru_cache(None)
def scene_drives(path):
    match = re.search(r"^metadata/ways_out = (.*)$",path.read_text(encoding="utf-8"),re.M)
    if not match:
        return []
    try:
        values = json.loads(match[1])
    except json.JSONDecodeError:
        return []
    return [row for row in values if len(row)==5 and all(isinstance(v,(int,float)) for v in row[1:])]


@lru_cache(None)
def scene_nodes(path):
    data = path.read_text(encoding="utf-8")
    nodes = []
    for node in data.split("[node ")[1:]:
        header = node.splitlines()[0]
        if not re.search(r'parent="(Buildings|Walls)"',header):
            continue
        transform = re.search(r"transform = Transform3D\(([^)]+)",node)
        if not transform:
            continue
        tr = list(map(float,transform[1].split(",")))
        size = re.search(r"size = Vector3\(([^)]+)",node)
        if size:
            w,h,d = map(float,size[1].split(","))
        elif 'parent="Walls"' in header and "dry_wall" in header and "gate" not in header:
            w,h,d = 5,1.3,.56
        else:
            continue
        nodes.append((header.split('"')[1],tr[9],tr[11],abs(tr[0])*w+abs(tr[6])*d,
                      abs(tr[2])*w+abs(tr[8])*d,h))
    return nodes


def self_test(s):
    """Paired fault/clear cases, plus fixed locations in the shipped map."""
    g = s.g
    a,b,c = (-40,0),(0,0),(40,0)
    assert math.isinf(radius(a,b,c)) and radius(a,b,(0,40))<curve_limit(20,False)
    assert abs(turn(a,b,c))<.01 and abs(turn(a,b,(0,40)))==90
    assert turn(a,b,(40,10))*turn(b,(40,10),(80,10))<0
    assert turn(a,b,(40,10))*turn(b,(40,10),(80,30))>0
    assert grade_limit("freeway",0,31)==3 and grade_limit("freeway",2,31)==5
    assert 4>grade_limit("freeway",0,31) and 4<grade_limit("freeway",2,31)
    assert 4/8<CREST[45]*FT<200/8 and 4/8<SAG[45]*FT<200/8
    assert first_hidden([(0,0),(20,2),(40,0)],0,50)==2
    assert first_hidden([(0,0),(20,0),(40,0)],0,50) is None
    assert ssd_clear([(0,0),(20,0),(40,0)],0,2)
    assert not ssd_clear([(0,0),(20,2),(40,0)],0,2)
    assert abs(ease(50)-.5)<1e-9 and ease(7)==0 and ease(93)==1
    assert s.ground.base((-9650,-9650))[1]==0
    assert s.ground.base((200,-3400))[1]>0
    assert s.heights[g.way_keys["col_6_2_bridge"][1]]==16.4
    assert widths("freeway",31,6)==(12,10,10)
    assert widths("town local",9,2)==(10,1,0)
    assert 3.5<12*FT<4.25 and .3<4*FT<1.5
    assert taper(3.5,20)>0 and taper(0,20)==0
    assert 180-abs(turn(a,b,(-20,10)))<60 and 180-abs(turn(a,b,(0,20)))==90
    assert 50<335*FT<150
    assert intersect(a,c,(0,-10),(0,10))==(.5,.5)
    assert intersect(a,c,(50,-10),(50,10)) is None
    assert overlap(a,c,(-20,1),(20,1)) and not overlap(a,c,(0,-10),(0,10))
    assert project((10,40),a,c)[1]<60<project((10,80),a,c)[1]
    assert clip(a,c,(-1,-1,1,1)) and not clip(a,c,(-1,2,1,4))
    assert s.signals[-6,-8]==3 and s.signals[-48,80]==2
    assert set(s.lines[0,0].values())=={"stop"}
    assert set(s.lines[72,55].values())=={"none"}
    assert set(s.lines[-7,-9].values())=={"yield","none"}
    assert set(s.lines[-6,-8].values())=={"light"}
    assert len(g.arms[-6,-8])==6 and len(g.arms[0,0])==4
    assert g.degree((-32,32))==1 and g.degree((0,0))==4
    assert g.way_keys["circle"][0] not in s.ends
    assert g.degree((-7,-9))==5 and g.degree((-96,-96))==2
    assert s.ground.rules["unit"](-30,5,80064)>.97
    assert abs(s.ground.rules["unit"](-30,5,80065)-.116613)<.00001
    assert (8/4)<3<(8/2)
    assert s.look[g.arms[g.way_keys["row_5_1"][1]][g.way_keys["row_5_1"][2]]]=="main_street_bridge"
    assert not g.looks["main_street_bridge"]["deck_rail"]
    assert g.looks["country"]["pieces"][-1]["on"]=="deck"
    assert s.flight((327,4750),[]) and not s.flight((0,0),[])
    assert len(s.surveyed)==len(g.edges)
    # Use the same decision rules for a deliberately conflicting
    # two-phase installation and an ordinary aligned intersection.
    s.junctions()
    conflicts = {(r["x"],r["z"]) for r in s.rows if r["check"]=="signal conflict"}
    assert (-4850,7950) in conflicts and (-6450,7950) not in conflicts
    assert any(r["check"]=="uncontrolled" and r["x"]==-4850 and r["z"]==-8050 for r in s.rows)
    assert not any(r["check"]=="uncontrolled" and r["x"]==-50 and r["z"]==-50 for r in s.rows)
    s.rows.clear()
    s.controls.clear()
    s.seen.clear()
    # Change a known-good, four-arm crossing in memory. The equal rank
    # stop rule must disappear when its pavement rings disappear.
    j = (0,0)
    original = g.blocks
    g.blocks = dict(original)
    for key in ((0,0),(-1,0),(0,-1),(-1,-1)):
        g.blocks[key] = dict(original[key],pavement_ring=False)
    assert set(control(g,j,s.signals).values())=={"none"}
    g.blocks = original
    assert set(control(g,j,s.signals).values())=={"stop"}
    # A malformed signal override must not light a two-arm bend.
    g.map["traffic_lights"]["also"].append([-96,-96])
    assert (-96,-96) not in signals(g)
    g.map["traffic_lights"]["also"].pop()
    assert s.signals==signals(g)
    # Raise a road on a flat profile and test the actual reporting path.
    edge = next(e for e in g.edges.values() if e.name=="row_-6_1")
    flat = [(i*10,0,(i*10,0),edge) for i in range(12)]
    s.crests(flat)
    assert not s.rows
    flat[5] = (50,4,(50,0),edge)
    s.crests(flat)
    assert len(s.rows)==2 and all(r["check"]=="crest sight" for r in s.rows)
    s.rows.clear()
    s.seen.clear()
    # Real road and artificial sight obstruction. Test both triangle and bend rays.
    s.obstacle((0,0),2,2,4,"test wall")
    y = s.ground.height((0,0))
    assert s.ray(a,y,c,y) and s.ray(a,y,c,y,target=EYE)
    assert not s.ray((-40,10),y,(40,10),y)
    s.obstacles = Index(40)
    s.coverage.clear()


def run_group(group):
    s = Audit()
    start = time.monotonic()
    if group=="geometry":
        s.section()
        s.bends()
        s.junctions()
        s.crossings()
    elif group=="heights":
        s.grades()
        s.transitions()
    elif group=="sight":
        s.bends()
        s.rows.clear()
        s.seen.clear()
        s.lots()
        s.vegetation()
        s.visibility()
    elif group=="access":
        s.lots()
        s.access()
    elif group=="roadside":
        s.drops()
    print(group,round(time.monotonic()-start,1),"s",len(s.rows),"rows",flush=True)
    return s.rows,s.coverage,s.ignored,s.controls,s.rail,s.sites_checked


def rank(row):
    # A player can encounter an actual conflict before noticing a
    # small shortfall on paper. Keep the most severe cases together.
    weight = {"signal conflict":0,"unjoined crossing":1,"rail crossing":1,
              "direct motorway":1,"motorway lot":1,"crest sight":2,"uncontrolled":3,
              "grade":4,"grade break":5,"roadside drop":6,"taper":7,"skew":8}
    score = 0
    if row["check"]=="crest sight":
        score = float(row["measured"].split()[2])/float(row["limit"].split()[0])
    if row["check"]=="uncontrolled":
        score = -float(row["measured"].split()[0])
    return (row["in_flight"],-row["severity"],weight.get(row["check"],10),score,
            row["check"],row["road"],row["x"],row["z"],row["x2"],row["z2"])


def survey():
    s = Audit()
    self_test(s)
    groups = ["geometry","heights","sight","access","roadside"]
    results = {}
    with ProcessPoolExecutor(max_workers=3) as pool:
        for group,result in zip(groups,pool.map(run_group,groups)):
            results[group] = result
    rows = sorted([r for v in results.values() for r in v[0]],key=rank)
    for i,r in enumerate(rows,1):
        r["id"] = f"B{i:05}"
    coverage = {group:result[1] for group,result in results.items()}
    ignored = {group:result[2] for group,result in results.items()}
    return dict(map="region.json",revision="7105611ec",units="m, m/s unless labelled",
                edges=len(s.g.edges),coverage_measured=coverage,screened_out=ignored,
                junctions=results["geometry"][3],rail_crossings=results["geometry"][4],
                places=results["access"][5],findings=rows)


SOURCES = """# Road audit limits

Read values from the linked editions. All links marked opened were read through web search. Converted distances are measured. Class, speed, traffic volume, terrain, applicability and player impact are inferred. The map gives target speeds, with no separate design speed or posted speed inventory. Use 0.44704 m/s per mph, 0.3048 m per foot. Round up by 5 mph and clamp to available rows.

## Ohio DOT, Location and Design Manual, Volume 1, January 2020

[Opened PDF](https://ftp.dot.state.oh.us/pub/Districts/D08/3-21-25RecordsRequestCLE-275/2020-Jan-LD1.pdf#page=94).

- **OH 202-3**, §202.4.3, fig 202-3. Flat pavement. Maximum degree per 100 ft arc in minutes. Rural 25–70 mph by fives, 155, 113, 86, 68, 55, 45, 38, 32, 28, 25. Urban 20–70, 3263, 1760, 1050, 688, 462, 340, 47, 39, 33, 29, 26. Radius in m = 18000 × 0.3048 × 60 / (π × minutes). Three-point circle, with actual chord angle reported separately.
- **OH 202-1 / 301.1.4**, §202.2 fig 202-1. Tangent of allowable uncurved deflection = 60/V² through 45 mph, 1/V at 50 mph and above. Invert for taper metres per metre of lateral shift, using the larger of half the width change or half the lane change. Survey kink screen uses a 20 m chord or 5° turn. Recommended spacing between deflections 100 ft low speed, 200 ft high.
- **OH 203-1**, §203.2.3 fig 203-1. Maximum grade percent by class and terrain. Rows below start at 25 mph, freeway at 50, increments of 5. Terrain proxy is raw corner relief over a 500 m square, below 10 m, 10 to under 30 m, or 30 m and over. Base comparison before allowances such as 2 points for short grades under 500 ft on rural collectors, and conditional one-way downgrade allowances.

| Class | Level | Rolling | Hilly |
|---|---|---|---|
{grades}

- **OH 203-3/6**, §§203.3.3–4, figs 203-3 and 203-6. 20–70 mph by fives. Stopping distance ft 115, 155, 200, 250, 305, 360, 425, 495, 570, 645, 730. Crest K ft/% 7, 12, 19, 29, 44, 61, 84, 114, 151, 193, 247. Sag K 17, 26, 37, 49, 64, 79, 96, 115, 136, 157, 181. Eye 3.5 ft, object 2 ft. Sag headlamp 2 ft, 1° rise. K = length / absolute grade change in percentage points. A sharp joint has zero transition length. Sampling gives an estimate of smoothing. K comparison uses long-curve design values. Short curves need separate sight checks. The full break table in §203.3.2 fig 203-2 was unreadable. Use 1.75 points as a screen either way, 2.5 on eased streets. The 1.75 figure is the sag sight exception in fig 203-6, not a general break limit.
- **OH 201-5**, §201.3 figs 201-4/5. Stopped car, left 7.5 s, right or crossing 6.5 s. Longer gap plus 0.5 s per extra lane from left and 0.2 s per percent of upgrade above 3%. Distance = speed × gap. Compare open crossings with the stopped-car triangle for screening.
- **OH 301-2/3/4**, §§301.1.2 and 301.2.2–3. Rural freeway 12 ft lanes, 10 ft right shoulder, median 4 ft or 10 ft at six lanes under note D. Treated widths. Collector and local scenario 400–1,500 vehicles/day, 10 ft lanes through 45 mph, 11 ft above, 4 ft shoulder at low speed and 5 ft above 50. Rural arterial scenario 400–2,000/day, 11 ft lane at low speed, 12 ft from 40 mph, 6 ft shoulder. Urban curbed fig 301-4, 10 ft residential local, 11 ft commercial collector or arterial below 50 mph, 1 ft minimum without parking. At 50 mph and up use 12 ft and 8 ft on an arterial. Ordinary streets have 14 m total strip with 3.5 m lanes. The remaining width is a margin.
- **OH 4511.21 B**, [Ohio Revised Code, effective June 30, 2025, opened](https://codes.ohio.gov/ohio-revised-code/section-4511.21). Compare 25 mph municipal streets (B2), 35 mph through routes outside business districts (B3), 55 mph open roads (B5), 70 mph rural freeway (B14). Survey rounding allowance 0.5 mph.

## Wisconsin DOT, Facilities Development Manual

- [Opened 11-10 Design Controls](https://wisconsindot.gov/rdwy/fdm/fd-11-10.pdf), §5 August 15, 2025. §5.1.1.3 eye 3.5 ft, object 24 in. §5.1.4.1.1 prohibits uncontrolled intersections on state trunk highways. §5.1.4.1.2 rural decision point 14.5 ft from edge of mainline lanes. State status unknown.
- [Opened 11-25 Intersections at Grade](https://wisconsindot.gov/rdwy/fdm/fd-11-25.pdf#page=48), chapter dated November 17, 2025. §2.8.1.1 typical 75–105°, minimum 70°, maximum 110°. Inside curves table 2.8 typical minimum 75, 80, 85° by decreasing radius. Low-speed boundaries 3,000 and 2,000 ft, high-speed 6,000 and 4,000 ft. Use 50 mph break. Under 60° is the requested priority mark.
- Same chapter §2.2.2 table 2.4. Lower minimum reaction plus through-lane manoeuvre, zero queue. At 25–65 mph by fives, rural totals ft 130, 170, 220, 275, 335, 400, 475, 550, 640. Urban 110, 150, 195, 245, 300, 365, 435, 510, 590. Approach space proxy. Local screen uses stopping distance. [Opened 11-5 §5.3](https://wisconsindot.gov/rdwy/fdm/fd-11-05.pdf#page=12) gives no universal local or urban spacing. Track access uses the higher-class access principle in §5.

## Indiana DOT and AASHTO

- [Opened Indiana Design Manual 2013 chapter 305](https://www.in.gov/dot/div/contracts/design/Part%203/Chapter%20305%20-%20Horizontal%20Alignment.pdf#page=5), §§305-1 and 305-2 items 7–8. Avoid abrupt reversals and short tangents between same-direction bends. The 183 m survey screen borrows the warning-sign distance below.
- [Opened Indiana Design Manual 2013 chapter 48](https://www.in.gov/dot/div/contracts/design/Part%203/Chapter%2048%20-%20Interchanges.pdf#page=44), §48-5.02 February 2019. Single lane 16 ft plus 4 ft left and 8 ft right, total 28 ft. §48-5.04 January 2020, 5% desirable grade cap, 6% exceptional downhill. Ramps are in flight.
- [Opened Indiana Design Manual 2012 chapter 55](https://www.in.gov/indot/design-manual/files/Ch55_2012.pdf#page=29), §55-4.05(09), aim for 3 horizontal to 1 vertical to reduce barrier need. [Opened AASHTO Roadside Design Guide fourth edition, 2011](https://ftp.dot.state.oh.us/pub/Districts/D08/twebste1/AASHTO%20Roadside%20Design%20Guide%204th%20Edition.pdf#page=140), §§5.2–5.2.1 fig 5-1. Consider slope and height together and the hazard of the barrier itself. The plotted curve was unavailable. Survey screen uses a drop of at least 3 m and steeper than 3:1 over the 8 m blend. Water, pits and banks need separate site checks. No barrier warrant inferred.

## Federal Highway Administration MUTCD, 11th edition, December 2023

- [Opened chapter 2B](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/part2b.pdf), §§2B.04–06 and 2B.09–12. R1-1 STOP, all-way plaque where applicable, R1-2 YIELD.
- [Opened chapter 2C](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/part2c.pdf), §§2C.06–07 table 2C-4. Use 10 mph difference for advance curve review. Advisory speed estimated from flat radius. Applicability depends on traffic and class. Reverse warning below 600 ft tangent, turn at advisory speed ≤30 mph. §2C.35 table 2C-3 W3-1/W3-2/W3-3 when control is hidden. §2C.41 W2-4 T and §2C.24 W14-1 dead end are optional.
- [Opened part 4](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/part4.pdf), §4C.02 above 40 mph affects volume warrants. §4D.05 two through faces. §4D.06 table 4D-2 visibility ft at 20–60 mph by fives, 175, 215, 270, 325, 390, 460, 540, 625, 715. Approach speed proxy. A single post may carry multiple faces.
- [Opened part 8](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/part8.pdf), §§8B.03–04. Passive public crossings use crossbuck and normally YIELD. Active gates are a separate treatment. Rail checks compare open and deck spans.

## Game and survey limits

Local files read from revision 7105611ec. core/city_shape.gd, core/square.gd, core/city.gd, core/junctions.gd, core/ways.gd, core/districts.gd, core/earthworks.gd, mods/base/scripts/ambient.gd, mods/base/scripts/crossings.gd, mods/base/ways/ways_look.json, mods/base/districts, mods/base/blocks, tools/check_ways.py, tools/make_region.py. No web URLs for local files.

- Game joins within 1 m, corner height tolerance 0.05 m. Unjoined ways need 5 m separation by check_ways. Only ramps join motorways. 150° through-arm test. Grid streets ease over 14% at each end of the 86 m change. Way level strip extends 3 m, then 8 m blend or 2 m for cuts. Deck rules B6–8 include 8 m minimum carry at an approach. A model may supply rails. Signal phases use key equality. Grid stop rule needs two paved blocks and equal rank. Crossing looks govern paint.
- Survey screens, inferred. More than four arms, opposite T legs within 180 m, crossing within 1 m vertically, rail clearance below 5 m, different ways within half the narrower width over at least 5 m with ≤5° divergence and ≤1 m height difference. End gap 1–60 m at similar height, excluding the same route and joined arms. 75 m marker search, 100 m block plus 3 m edge allowance. 40 mph selects fast crossings. Inside-curve tests start at 1° deflection. Class proxy uses a street-making block within one cell, avenues and main streets as town roads, high rank or ≥22 m/s as arterial, other country roads as collectors, streets and tracks as local.
- Sight uses 4 m or finer grade intervals and 5 m plan steps. First hidden target within the stop distance gives an upper bound on clear view. Advance device estimate 10 m back, 1.8 m high or 4.5 m for a signal. Signs inferred from scripts. Severity and work size are design judgements.
"""


def write(data):
    rows = data["findings"]
    assert all(set(r)==set(FIELDS) for r in rows)
    assert all(1<=r["severity"]<=5 and r["basis"] in ("measured","read","inferred") for r in rows)
    assert all(r["in_flight"] for r in rows if "ramp" in r["kind"])
    assert all(not (r["check"]=="roadside drop" and r["road"]=="row_5_1" and
                    -8450<=r["x"]<=-8050) for r in rows)
    assert len(data["junctions"])==1463
    assert len(data["rail_crossings"])==8
    assert all(abs(r["vertical_m"])>5 for r in data["rail_crossings"])
    data["method"] = {
        "read":"region.json and game rules, look and district files. See road_audit_sources.md.",
        "measured":"coordinates, distances, counts and angles. x east and z south. x2,z2 mark the second endpoint or object.",
        "inferred":"design class, terrain, stopping envelope, obstruction height and placement, eligibility, priority and work size.",
        "severity":"1 design comparison, 2 small detail, 3 noticeable, 4 serious driving problem, 5 direct conflict.",
        "controls":"rule per incoming arm, no automatic sign found means no sign in the general scripts. Crossing look indicates paint.",
        "scope":"Survey only. Cases flagged in_flight belong to work already under way. Excludes job A corner radii and job C layout."
    }
    grades = "\n".join("| "+role+" | "+" | ".join(" ".join(map(str,r)) for r in table)+" |"
                       for role,table in GRADE.items())
    text = SOURCES.format(grades=grades)
    OUT.mkdir(exist_ok=True)
    with (OUT/"road_audit.csv").open("w",encoding="utf-8",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    (OUT/"road_audit.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (OUT/"road_audit_sources.md").write_text(text,encoding="utf-8")
    (OUT/"road_audit.md").write_text(summary(data),encoding="utf-8")
    print(len(rows),Counter(r["check"] for r in rows if not r["in_flight"]))
    print([(r["id"],r["road"],r["check"],r["x"],r["z"]) for r in rows[:10]])


def summary(data):
    rows = data["findings"]
    active = [r for r in rows if not r["in_flight"]]
    counts = Counter(r["check"] for r in active)
    controls = Counter(tuple(sorted({a["rule"] for a in j["approaches"]})) for j in data["junctions"])
    def n(*names):
        return sum(counts[name] for name in names)
    motor = sum(r["check"]=="crest sight" and r["kind"]=="motorway" for r in active)
    fast = sum(r["check"]=="speed" and r["measured"]=="20 m/s" for r in active)
    short = sum(r["check"]=="shoulder" and r["measured"]=="0.3 m" for r in active)
    checks = data["coverage_measured"]
    return f"""# Road audit · page 1 of 2

**Fix the signal at Main and the mile road in Oxgate first.** At (−4850, 7950) all four approaches get green together. The game tests key numbers for north–south. The four neighbouring points have generated keys, so every approach gets the same phase. This is a code finding, confirmed against the map. The traffic script can let straight traffic continue at speed.

Measured across **{data['edges']:,} stretches**. The CSV has {len(active):,} rows outside current work and {len(rows)-len(active):,} marked in flight. Rows count observations. One change to a road type can settle hundreds. Coordinates are metres east and south. Severity is inferred from play impact, from 1 for a small design difference to 5 for a direct conflict.

## Mending order

| Priority | What a player may notice | Suggested change and files |
|---|---|---|
| 5 | Oxgate signal above. A second phase conflict at (−8050, 7950) is in the West Ox bridge work. | Use actual directions and test opposing pairs in core/city.gd. Check the overrides in tools/make_oxgate_east.py. |
| 5–4 | {n('uncontrolled')} fast junctions with no waiting rule. {sum(r['check']=='uncontrolled' and r['severity']==5 for r in active)} have four or more arms. At (6350, 4750) five arms meet. | Decide which road has priority, then mark it. Change ranks in tools/make_region.py and waiting rules in core/square.gd. |
| 4 | {n('crest sight')} views cut short, {motor} on motorways. {n('grade break')} sharp changes and {n('grade')} steep stretches. The ring near (208, −3394) is especially sensitive to ground roll. | Verify heights in game first. Smooth the road profile across several places in tools/make_region.py and core/ways.gd. Check the join at (−6330, −7391) where the old highway pulls the mill link sideways in height. |
| 4–2 | {n('skew')} narrow angles, {n('many arms')} junctions with over four arms, {n('inside curve')} inside bends. The diagonal avenues repeatedly cross four street arms. {n('spacing')} short approaches and {n('jog')} offsets. | Review the busiest approaches together in tools/make_region.py and core/junctions.gd. At (−750, −950) four lanes become two with no taper. Review all {n('taper')} width steps there and at bridge ends. |
| 4–2 | {n('radius')} tight local radii and {n('chord kink')} sharp changes of heading often describe the same bend. At (7965, −7650) two chords over 100 m meet at 14.8°. Also {n('S-bend')} reversals and {n('broken-back')} short gaps between bends of the same hand. | Smooth the long chords in tools/make_region.py. Review slower local lanes in tools/make_oxgate_south.py and tools/make_oxgate_streets.py. See out/hard_corners.md for the earlier survey. |
| 4–2 | {fast} stretches at 20 m/s near built streets. {n('speed')-fast} other speed comparisons include many small differences. {n('sight triangle')} country sight lines and {n('bend sight')} bend views have potential obstructions. | Set town speeds in tools/make_region.py. Check the dry wall near (4750, −3612) and hedge near (−8050, −6450) before clearing vegetation in core/square.gd. |
| 3–2 | {n('roadside drop')} steep banks, including the old highway. {n('dead end')} unexplained ends. The mill scene has internal roads but its square has no graph frontage. | Check banks and add protection where needed in mods/base/ways/ways_look.json. Check the old highway end and the mill approach in tools/make_region.py and mods/base/blocks/mill_falls.tscn. |
| 2–1 | {n('stop post','yield post')} junctions with waiting rules and no automatic sign found. {n('curve warning','T warning','dead end warning','advance warning')} warning candidates. {short:,} stretches use a 0.3 m shoulder. The motorway lane is 3.5 m against 3.66 m. | Add signs where needed in core/junctions.gd and core/ways.gd. Check the shared look and lane settings before widening roads. |

## Road audit · page 2 of 2

**How it was checked.** The merged graph includes ways, both lists of grid roads and block streets. The survey measured {checks['geometry']['chord vertices']:,} vertices and {checks['heights']['profile intervals']:,} profile intervals, including loop extensions. The {len(data['junctions']):,} junction records in JSON show each arrival, its waiting rule, signal phase and crossing look. Measured counts by rule are {controls['light',]} signals, {controls['stop',]} all stop, {controls['none','stop']} mixed stop, {controls['none','yield']} yield and through, and {controls['none',]} with no control. The game uses rank before pavement. Painted crossings and sign slots do not establish a post.

**Ten highest rows checked by hand.** Compared the four adjacent points for each junction with the run records, traffic flags, ranks, the signal list and the game's phase or waiting rule. All arrivals have traffic enabled, rank 1 and 20 m/s. The first has four generated neighbours. The next two are shared off-grid places. The last seven are grid corners. All nine uncontrolled results stand.

| ID | Location | Result |
|---|---|---|
{chr(10).join(f"| {r['id']} | {r['x']:g}, {r['z']:g} | {'All four on phase 1' if r['check']=='signal conflict' else 'No signal, stop or yield'} |" for r in active[:10])}

**Checks and exclusions.** Made faults and clear cases include a raised and flat road, a wall in and out of the view, a crossing and a miss, parallel and intersecting lines, tight and straight bends, and a pavement change at grid corner [0,0]. Checked the three-phase crossing at [−6,−8], the raised deck on col_6_2_bridge and the equal-rank open crossing at [72,55]. The full tests are in tools/road_audit.py.

- Removed listed bend vertices from radius and kink results. The ring crest estimates at places 41, 52, 90, 236 and 249 depend on roll. Without roll, place 41 and both neighbours sit at 9.2 m. Places 90 and 249 are ramp joins. The 22.9% mill-link peak is a short inferred change where two ways shape the same ground.
- Removed the two factories' centre pins as access alarms. Their gates meet row_-5_1 and row_0_1 or col_-4_2. Pond School uses its adjoining car park. Withy Lane has a gravel turn, Oat Street serves a lot, North Arrivals has a loop and the lake ramp serves parking. The survey checked {checks['access']['built cells']:,} cells and {checks['access']['places and homes']} map places and homes. The JSON includes contact evidence. Eight rail crossings were over the road with more than 5 m separation. No ungated level crossing, direct motorway lot, unjoined same-level crossing or parallel overlap passed the screens.
- The road-junction worker reported 86 block-ground overlaps and 56 junction faults in tighten_2027-01-01.txt. Their check_ways result was 69 and 66 m at [4,−6] and [4,−5] against 120 m. They found 58 of 60 ramps failing check_ramps. Their seven Oxgate decks have solid rails. Seven nearby bank gaps at 15 m with 2–3 m falls are separate from the decks. The log records an approach gap at (−8044, 7954). Oxgate street trees have been mended. West Ox, its bridge, the Circle and shop corner, Mega Mart entrance, Road Stop exit and ramps are marked in flight.

**Limits.** Read explicit heights and ground rules. Estimated roll, earthwork faces, street easing and ranked road blending. Tested {checks['sight']['country sight triangles']} country sight triangles and {checks['sight']['bend sight']} bend locations against estimated trunks, hedge pieces and boxes. No engine run, model inspection, traffic volumes, driving tests, individual building pads, full perimeter forest or private drive verification. Sight and rail decisions need a visual check. See out/road_audit_sources.md for the comparisons and their limits.
"""


if __name__=="__main__":
    write(survey())

