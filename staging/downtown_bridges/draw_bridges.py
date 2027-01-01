"""Run from the repository root. All horizontal distances and road heights are in metres."""
import bisect
import cmath
import json
import math
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
data = json.loads(Path(sys.argv[1] if len(sys.argv)>1 else 'mods/base/maps/region.json').read_text())
ways = {w['name']:w for w in data['ways']}
sites = [('Downtown',398,164,'east_west','north_south'),
         ('Ring north',500,-3365,'ring','north_south'),
         ('Ring west',-2475,306,'east_west','ring'),
         ('Ring east',1966,80,'east_west','ring'),
         ('Ring south',365,1693,'ring','north_south')]
directions = ['West','North','East','South']
colors = ['#b83258','#005eac','#7e3993','#006f61']
blue = '#766751'
ink = '#183341'
paper = '#fdfbf2'
land_color = '#e9edd9'
road = '#90989b'
rail = '#51475a'
red = '#af3c21'
half = 4.265
lane = 14.25
edge = 15.5
clear = 5.5+1.2
limit_grade = 5
DOWNTOWN_CROP = (2800, 2160)
RING_CROP = (2800, 1980)
SIDE_CROP = (2800, 1760)
BRIDGE_RADIUS = 275
turn_speed = 35
bar_length = 200
grid = data['grid']
cell = data['cell_size']
heights = data['heights']
ox,oz = heights['origin']

def ease(t):
    t = min(1,max(0,t))
    return t*t*(3-2*t)

def land(p):
    def axis(x):
        i = math.floor(x/cell+.5)
        t = max(0,min(1,(x/cell-i+.43)/.86))
        if t<.14:
            return i,t*t/(2*.14*.86)
        if t>.86:
            return i,1-(1-t)**2/(2*.14*.86)
        return i,(t-.07)/.86
    i,u = axis(p.real)
    j,v = axis(p.imag)
    rows = heights['rows']
    def row(k):
        a,b = rows[k-oz][i-ox:i-ox+2]
        return a*(1-u)+b*u
    return row(j)*(1-v)+row(j+1)*v

def dot(a,b):
    return (a.conjugate()*b).real

def cross(a,b):
    return (a.conjugate()*b).imag

def unit(a):
    return a/abs(a)

def hit(a,b,c,d):
    k = cross(b-a,d-c)
    if abs(k)>1e-9:
        t,u = cross(c-a,d-c)/k,cross(c-a,b-a)/k
        if -1e-8<=t<=1+1e-8 and -1e-8<=u<=1+1e-8:
            return t,u

def nearest(p,a,b):
    v = b-a
    t = max(0,min(1,dot(p-a,v)/dot(v,v))) if v else 0
    return abs(p-a-t*v),t

def segments(points):
    return zip(points,points[1:])

def stations(points):
    lengths = [0.]
    for a,b in segments(points):
        lengths.append(lengths[-1]+abs(b-a))
    return lengths

def index(s,x):
    return max(0,min(len(s)-2,bisect.bisect_right(s,x)-1))

def interp(s,values,x):
    i = index(s,x)
    return values[i]+(values[i+1]-values[i])*(x-s[i])/(s[i+1]-s[i])

class Line:
    def __init__(self,name,p,width,kind,values=None):
        self.name,self.p,self.width,self.kind = name,p,width,kind
        self.s = stations(p)
        self.length = self.s[-1]
        self.y = values

        self.bounds = (min(x.real for x in p),max(x.real for x in p),min(x.imag for x in p),max(x.imag for x in p))
        self.boxes = [(min(a.real,b.real),max(a.real,b.real),min(a.imag,b.imag),max(a.imag,b.imag)) for a,b in segments(p)]

    def at(self,x):
        return interp(self.s,self.p,x)

    def height(self,x):
        if hasattr(self,'deck') and not self.deck[index(self.s,x)]:
            return land(self.at(x))
        return interp(self.s,self.y,x)

    def direction(self,x):
        return unit(self.at(x+.1)-self.at(x-.1))

def existing(w,kind,width):
    run = w['run']
    p = [complex(*r[:2]) for r in run]
    if w.get('closed'):
        p.append(p[0])
    y = [r[2] if len(r)>2 else None for r in run]
    if w.get('closed'):
        y.append(y[0])
    # A deck needs heights at both ends. Otherwise sample the ground at the crossing.
    line = Line(w['name'],p,width,kind,y)
    line.deck = [a is not None and b is not None for a,b in segments(y)]
    return line

def map_lines():
    lines = []
    for w in data['ways']:
        kind = w['kind'] if w['kind'] in ('motorway','ramp') else 'street'
        shoulder = {'motorway':3,'ramp':1.5}.get(kind,1)
        width = (w['lanes']*w.get('lane_width',3.5)+w.get('median',0))/2+w.get('shoulder',shoulder)
        lines.append(existing(w,kind,width))
    for w in data['lines']:
        lines.append(existing(w,'rail',4.7))
    for w in data['rivers']+data['canals']:
        lines.append(existing(w,'water',w.get('width',60)/2))
    blocks = {}
    gx,gz = grid['origin']
    for j,row in enumerate(grid['rows']):
        for i,key in enumerate(row):
            if key in data['legend']:
                blocks[i+gx,j+gz] = data['legend'][key]
    for c in data['cells']:
        blocks[tuple(c['at'])] = c['block']
    streets = set()
    for (i,j),name in blocks.items():
        p = complex(i,j)*cell
        a = p-complex(50,50)
        corners = [a,a+100,a+100+100j,a+100j,a]
        lines.append(Line(name.split(':')[-1],corners,0,'block'))
        for u,v in segments(corners):
            streets.add(tuple(sorted((u,v),key=lambda q:(q.real,q.imag))))
    for home in data['homes']:
        if 'home' in home:
            p = complex(*home['at'])
            a = p-50-50j
            lines.append(Line(home['home'].split(':')[-1],[a,a+100,a+100+100j,a+100j,a],0,'block'))
    for r in data['roads']+[w['run'] for w in data['main_roads']]:
        for a,b in segments(r):
            streets.add(tuple((complex(*p)-.5-.5j)*cell for p in (a,b)))
    for a,b in streets:
        lines.append(Line('street',[a,b],7,'street',[land(a),land(b)]))
        lines[-1].deck = [False]
    return lines

world = map_lines()
roads = {l.name:l for l in world if l.kind=='motorway'}

def crossing(a,b,near):
    for i,(p,q) in enumerate(segments(a.p)):
        if min(abs(p-near),abs(q-near))>600:
            continue
        for j,(r,t) in enumerate(segments(b.p)):
            h = hit(p,q,r,t)
            if h:
                u,v = h
                return p+u*(q-p),a.s[i]+u*abs(q-p),b.s[j]+v*abs(t-r)
    raise ValueError(near)

def sample(a,b,step=3):
    n = max(1,math.ceil(abs(b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]

def arc(center,start,sweep):
    return [center+(start-center)*cmath.exp(1j*t) for t in sample(0,sweep,3/abs(start-center))]

def chain(*parts):
    result = []
    for part in parts:
        for p in part:
            if not result or abs(p-result[-1])>1e-6:
                result.append(p)
    return result

class Arm:
    def __init__(self,road,station,direction):
        self.road,self.base = road,station
        self.sign = 1 if dot(road.direction(station+5),direction)>0 else -1
        self.d = self.tangent(0)

    def tangent(self,s):
        return self.sign*self.road.direction(self.base+self.sign*s)

    def point(self,s,offset):
        return self.road.at(self.base+self.sign*s)+1j*offset*unit(self.road.at(self.base+self.sign*(s+18))-self.road.at(self.base+self.sign*(s-18)))

    def height(self,s):
        return self.road.height(self.base+self.sign*s)

def turn(a,b,radius,offset,loop=False):
    # Intersect the two lines parallel to the approach tangents, one radius
    # inside each bend. Iterate to pick the actual highway segments at contact.
    s,t = radius+offset,radius+offset
    if loop:
        s,t = -s,-t
    sign = -1
    for _ in range(12):
        u,v = a.tangent(s),b.tangent(t)
        p = a.point(s,-offset)+u*1j*radius*sign
        q = b.point(t,offset)-v*1j*radius*sign
        ds = cross(q-p,v)/cross(u,v)
        dt = cross(q-p,u)/cross(u,v)
        s,t = s+ds,t+dt
        if abs(ds)+abs(dt)<.0001:
            break
    center = p+ds*u
    start = center-1j*radius*sign*u
    sweep = cmath.phase(v/(-u))
    if loop:
        sweep += 2*math.pi
    points = arc(center,start,sweep)
    return points,s,t

def sweep_turn(a,b,radius,offset):
    # Integrate the heading of two 60 m spirals and the circle between them.
    u,v = a.d,b.d
    angle = -cmath.phase(v/(-u))
    easing = 60
    length = radius*angle+easing
    def heading(x):
        if x<easing:
            return x*x/(2*radius*easing)
        if x>length-easing:
            return angle-(length-x)**2/(2*radius*easing)
        return (x-easing/2)/radius
    curve = [0j]
    for x,y in segments(sample(0,length)):
        curve.append(curve[-1]-(y-x)*u*cmath.exp(-1j*heading((x+y)/2)))
    delta = b.point(0,offset)-a.point(0,-offset)-curve[-1]
    s = cross(delta,v)/cross(u,v)
    start = a.point(0,-offset)+s*u
    return [start+p for p in curve]

def lead(arm,station,side,point):
    start = arm.point(station,side*19.5)
    length = abs(point-start)
    a = arm.tangent(station)*length
    b = arm.d*length
    return [start+(point-start)*ease(t)-a*t*(1-t)**2+b*t*t*(1-t)
            for t in sample(0,1,3/length)]

def ramp_profile(x,length,easing=28):
    # Constant slope with a linear change in slope at each end.
    e = min(easing,length/2)
    x = max(0,min(length,x))
    if x<e:
        return x*x/(2*e*(length-e))
    if x>length-e:
        return 1-(length-x)**2/(2*e*(length-e))
    return (x-e/2)/(length-e)

def grade(line):
    # The steepest 20 m window starts or ends at a vertex of the profile.
    points = set(line.s+[s-20 for s in line.s])
    windows = [(abs(line.height(s+20)-line.height(s))*5,s) for s in points if 0<=s<=line.length-20]
    steep,station = max(windows)
    line.steep = station
    return steep

def radius(line):
    result = math.inf
    for a,b,c in zip(line.p,line.p[1:],line.p[2:]):
        area = abs(cross(b-a,c-b))
        if area>1e-7:
            result = min(result,abs(a-b)*abs(b-c)*abs(a-c)/(2*area))
    return result

class Site:
    def __init__(self,info):
        self.name,x,z,h,v = info
        self.highways = [roads[h],roads[v]]
        a,b = self.highways
        self.center,s,t = crossing(a,b,complex(x,z))
        self.arms = [Arm(a,s,-1),Arm(b,t,-1j),Arm(a,s,1),Arm(b,t,1j)]
        self.levels = [a.height(s),b.height(t)]
        self.now = abs(self.levels[0]-self.levels[1])
        self.new,self.lanes,self.old,self.events,self.alerts = [],[],[],[],[]
        self.weave = []
        self.downtown = self.name=='Downtown'
        self.near = []
        for line in world:
            if line.kind not in ('street','rail','water') and min(abs(p-self.center) for p in line.p)>1850:
                continue
            if line.kind=='ramp' and all(w.name in line.name for w in self.highways) and min(abs(p-self.center) for p in line.p)<550:
                self.old.append(line)
            elif line not in self.highways:
                self.near.append(line)
        print('\n',self.name,'today',h,v,*[round(y,3) for y in self.levels],'gap',round(self.now,3),'FAIL' if self.now<clear else '')
        if self.downtown:
            self.bridges()
        else:
            self.loops()
        self.check()

    def add(self,i,j,kind,p,y):
        line = Line(directions[i]+' to '+directions[j],p,half,kind,y)
        line.i,line.j = i,j
        line.color = colors[i] if kind=='left' else blue
        self.new.append(line)
        line.grade = grade(line)
        print(line.name,kind,'length %.1f, radius %.1f, grade %.3f%%'%(line.length,radius(line),line.grade))
        if line.grade>limit_grade:
            print('  FAIL grade')
        return line

    def terminal(self,i,exit_,start,full,taper,offset):
        arm = self.arms[i]
        side = -1 if exit_ else 1
        distances = sample(start,start+full)+sample(start+full,start+full+taper)[1:]
        p = [arm.point(s,side*(offset-(offset-lane)*max(0,s-start-full)/taper)) for s in distances]
        if exit_:
            p.reverse()
            distances.reverse()
        line = Line(directions[i]+(' exit' if exit_ else ' entry'),p,half,'lane',[arm.height(s) for s in distances])
        line.i,line.exit,line.color = i,exit_,blue
        line.full,line.taper = full,taper
        line.start = start
        line.available = full+taper
        self.lanes.append(line)
        return line

    def bridges(self):
        # The two turns on each approach share the outer lane up to the fork.
        starts = [465,465,465,485]
        for i in range(4):
            for exit_ in (True,False):
                full,taper = (244,91) if exit_ else (375,183)
                self.terminal(i,exit_,starts[i] if exit_ else (465 if i%2 else 575),full,taper,19.5)
        for i,a in enumerate(self.arms):
            start = starts[i]
            for left in (True,False):
                j = (i+1 if left else i-1)%4
                b = self.arms[j]
                if left:
                    middle = sweep_turn(a,b,BRIDGE_RADIUS,19.5)
                else:
                    offset = 39
                    middle,s,t = turn(a,b,250,offset)
                end = 575 if j%2==0 else 465
                if left:
                    inbound = lead(a,start,-1,middle[0])
                    outbound = lead(b,end,1,middle[-1])
                else:
                    inbound = [a.point(x,-(19.5+(offset-19.5)*ease((start-x)/125))) for x in sample(start,s)]
                    span = 235 if end>start else 125
                    outbound = [b.point(x,19.5+(offset-19.5)*ease((end-x)/span)) for x in sample(end,t)]
                p = chain(inbound,middle,outbound[::-1])
                length = stations(p)
                y0,y1 = a.height(start),b.height(end)
                if left:
                    top = 15.3 if i%2==0 else 22.1
                    rise = (top-y0)/.0495+18
                    fall = (top-y1)/.0495+18
                    y = [top-(top-y0)*(1-ramp_profile(x,rise,18))-(top-y1)*(1-ramp_profile(length[-1]-x,fall,18)) for x in length]
                else:
                    y = [y0+(y1-y0)*ramp_profile(x,length[-1]) for x in length]
                    if i in (1,2):
                        # Keep the northern rights above the tunnel roof.
                        y = [h+2.4*math.sin(math.pi*x/length[-1])**2 for h,x in zip(y,length)]
                self.add(i,j,'left' if left else 'right',p,y)

        # Match the approaches where the two paths share pavement.
        for r in self.new[1::2]:
            left = next(l for l in self.new[::2] if l.j==r.j)
            if r.j%2:
                # The last 135 m follow the same descent as the left turn.
                shared = 135
                height = left.height(left.length-shared)
                slope = .0495
                span = r.length-shared
                for k,x in enumerate(r.s):
                    if x>=span:
                        r.y[k] = left.height(left.length-r.length+x)
                    else:
                        base = r.y[0]+(height-r.y[0])*ease(x/span)
                        r.y[k] = base+slope*(span-x)*ease(1-(span-x)/90)
            else:
                for k,x in enumerate(r.s):
                    remain = r.length-x
                    if remain<175:
                        factor = ease((175-remain)/145)
                        r.y[k] += factor*(left.height(left.length-remain)-r.y[k])
            r.grade = grade(r)
            print("  merged grade",r.name,r.grade)
            assert r.grade<=limit_grade

    def loops(self):
        # A loop leaves the outer lane and makes the long turn to the next
        # highway. Each carriageway links a loop entrance to the next exit.
        offset = 19.5
        ends = {}
        for i,a in enumerate(self.arms):
            j = (i+1)%4
            b = self.arms[j]
            p,s,t = turn(a,b,50,offset,True)
            y0,y1 = a.height(s),b.height(t)
            length = stations(p)
            y = [y0+(y1-y0)*ramp_profile(x,length[-1]) for x in length]
            self.add(i,j,'loop',p,y)
            ends[(i+2)%4,False] = -s
            ends[(j+2)%4,True] = -t
        for i,a in enumerate(self.arms):
            j = (i-1)%4
            b = self.arms[j]
            r = 380
            if self.name=='Ring north' and i==2:
                r = 480
            p,s,t = turn(a,b,r,offset)
            length = stations(p)
            y0,y1 = a.height(s),b.height(t)
            y = [y0+(y1-y0)*ramp_profile(x,length[-1]) for x in length]
            self.add(i,j,'right',p,y)
            self.terminal(i,True,s,244,91,offset)
            self.terminal(j,False,t,375,183,offset)
            for exit_,start in [(True,s),(False,t)]:
                k = i if exit_ else j
                arm = self.arms[k]
                end = ends[k,exit_]
                distances = sample(start,end)
                if not exit_:
                    distances.reverse()
                line = Line(directions[k]+' shared', [arm.point(x,(-1 if exit_ else 1)*offset) for x in distances],half,'lane',[arm.height(x) for x in distances])
                line.i,line.exit,line.color = k,exit_,blue
                self.lanes.append(line)
        for i,a in enumerate(self.arms):
            b = self.arms[(i+2)%4]
            p = [a.point(x,-offset) for x in sample(ends[i,True],0)]
            p += [b.point(x,offset) for x in sample(0,ends[(i+2)%4,False])[1:]]
            y = [a.height(x) for x in sample(ends[i,True],0)]+[b.height(x) for x in sample(0,ends[(i+2)%4,False])[1:]]
            line = Line(directions[i]+' to '+directions[(i+2)%4],p,half,'weave',y)
            line.color = blue
            line.i = i
            self.weave.append(line)
            print('shared',line.name,round(line.length,1))

    def check(self):
        proposed = self.new+self.lanes+self.weave
        for a in proposed:
            for b in self.highways+self.near:
                self.compare(a,b)
        for a,b in combinations(proposed,2):
            self.compare(a,b)
        for line in self.lanes+self.weave:
            line.grade = grade(line)
            print('  20 m',line.name,'%.3f%%'%line.grade,'FAIL' if line.grade>limit_grade else '')
            if not hasattr(line,'available'):
                continue
            for other in self.near:
                if other.kind not in ('ramp','street','block'):
                    continue
                if not any(a is line and b is other for a,b,_,_ in self.alerts):
                    continue
                for s,p in zip(line.s,line.p):
                    if any(nearest(p,r,t)[0]<=line.width+other.width+8 for r,t in segments(other.p)):
                        dist = line.length-s if line.exit else s
                        line.available = min(line.available,dist)
            line.fit = max(0,math.floor(line.available)-line.taper)
            if line.available<line.taper:
                print('  space',line.name,round(line.available,1),'FAIL taper needs',line.taper)
            else:
                print('  space',line.name,round(line.available,1),'usable parallel',line.fit,'plus taper',line.taper)
        for a in self.new:
            if a.kind=='left':
                print('  peak',a.name,'%.2f'%max(a.y))
        if self.downtown:
            bridges = [e for e in self.events if e[0].kind=='left' and e[1].kind=='left']
            assert len(bridges)==4
            assert all(abs(radius(l)-BRIDGE_RADIUS)<.01 for l in self.new if l.kind=='left')
            assert all(abs(y-z)>=clear for a,b,s,w,y,z in self.events if a.kind in ('left','right') and b.kind=='rail')
            assert not any(a.kind=='left' and b.kind in ('block','ramp','street','water') for a,b,g,p in self.alerts)
            assert all(abs(y-z)>=clear for a,b,s,w,y,z in self.events if a.kind in ('left','right') and b.kind in ('left','right','motorway'))
            assert all(grade(l)<=limit_grade for l in self.new)
        else:
            assert len(self.weave)==4
            if self.name=='Ring north':
                for loop in self.new[:4]:
                    for end in (loop.p[0],loop.p[-1]):
                        assert min(nearest(end,p,q)[0] for line in self.weave for p,q in segments(line.p))<.01
            assert all(abs(radius(l)-50)<.001 for l in self.new if l.kind=='loop')

    def compare(self,a,b):
        # Bounding boxes only reject distant pairs. For each remaining pair
        # check both projections and intersections, including end caps.
        limit = a.width+b.width+8
        x0,x1,y0,y1 = a.bounds
        u0,u1,v0,v1 = b.bounds
        if x0>u1+limit or u0>x1+limit or y0>v1+limit or v0>y1+limit:
            return
        best = (math.inf,0,0)
        events = []
        if b.kind=='block':
            for i,p in enumerate(a.p):
                if u0<=p.real<=u1 and v0<=p.imag<=v1:
                    best = (0,a.s[i],0)
                    break
        if len(a.p)>len(b.p):
            left,right = b,a
        else:
            left,right = a,b
        bx,by,bz,bw = right.bounds
        for j,(r,t) in enumerate(segments(left.p)):
            low,high,top,bottom = left.boxes[j]
            low -= limit
            high += limit
            top -= limit
            bottom += limit
            if low>by or high<bx or top>bw or bottom<bz:
                continue
            for i,(x1,x2,z1,z2) in enumerate(right.boxes):
                if x1>high or x2<low or z1>bottom or z2<top:
                    continue
                p,q = right.p[i:i+2]
                h = hit(p,q,r,t)
                if h:
                    u,v = h
                    s,w = right.s[i]+u*abs(q-p),left.s[j]+v*abs(t-r)
                    if left is a:
                        s,w = w,s
                    best = (0,s,w)
                    if not events or all(abs(s-e[0])>.1 for e in events):
                        events.append((s,w))
                elif best[0]>0:
                    for pt,at in ((p,right.s[i]),(q,right.s[i+1])):
                        gap,u = nearest(pt,r,t)
                        if gap<best[0]:
                            best = (gap,at,left.s[j]+u*abs(t-r)) if left is b else (gap,left.s[j]+u*abs(t-r),at)
                    for pt,at in ((r,left.s[j]),(t,left.s[j+1])):
                        gap,u = nearest(pt,p,q)
                        if gap<best[0]:
                            best = (gap,right.s[i]+u*abs(q-p),at) if left is b else (gap,at,right.s[i]+u*abs(q-p))
        gap,s,w = best
        if gap>limit:
            return
        gap -= a.width+b.width
        if b.kind=='motorway' and not events:
            return
        if b.kind in ('lane','weave','left','right','loop'):
            if a.kind in ('lane','weave') and b.kind in ('lane','weave'):
                if a.i%2==b.i%2:
                    return
            if a.kind in ('left','right') and b.kind in ('left','right'):
                if a.i==b.i:
                    events = [(s,w) for s,w in events if max(s,w)>125]
                if a.j==b.j:
                    events = [(s,w) for s,w in events if max(a.length-s,b.length-w)>235]
                if not events and (a.i==b.i or a.j==b.j):
                    return
            if min(abs(a.p[0]-b.p[0]),abs(a.p[-1]-b.p[-1]),abs(a.p[0]-b.p[-1]),abs(a.p[-1]-b.p[0]))<2:
                events = [(s,w) for s,w in events if min(s,a.length-s)>2 or min(w,b.length-w)>2]
                if not events:
                    return
        if b.kind not in ('motorway','left','right','loop','lane','weave') or (not events and a.kind not in ('lane','weave') and b.kind not in ('lane','weave')) or (gap<0 and not events):
            self.alerts.append((a,b,gap,a.at(s)))
            print('  near',a.name,a.kind,b.name,b.kind,'%.1f'%gap,tuple(round(v) for v in (a.at(s).real,a.at(s).imag)))
        for s,w in events:
            if b.kind in ('block','water'):
                continue
            y,z = a.height(s),b.height(w)
            if b.kind=='motorway' and (s<1 or a.length-s<1):
                continue
            self.events.append((a,b,s,w,y,z))
            print('  cross',a.name,a.kind,b.name,b.kind,'%.2f / %.2f = %.2f'%(y,z,abs(y-z)), 'FAIL' if abs(y-z)<clear else 'PASS')

sites_data = [Site(info) for info in sites]

class Sheet:
    def __init__(self,title,shift):
        self.parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="2800" height="2800" viewBox="0 0 2800 2800">',
                      '<title>'+title+'</title>',
                      '<rect width="2800" height="2800" fill="'+paper+'"/>',
                      f'<g transform="translate(0 {shift})" font-family="Helvetica, Arial, sans-serif" fill="{ink}">']

    def save(self,name):
        (HERE/(name+'.svg')).write_text('\n'.join(self.parts+['</g></svg>']))

    def text(self,x,y,words,size=42,color=ink,anchor='start',weight=700):
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{words}</text>')

    def box(self,x,y,w,h,fill,rounding=0):
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" rx="{rounding}"/>')

    def path(self,p,color,width=3,dash='',fill='none'):
        points = ' '.join(f'{z.real:.1f},{z.imag:.1f}' for z in p)
        self.parts.append(f'<polyline points="{points}" fill="{fill}" stroke="{color}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="{dash or "none"}"/>')

    def dot(self,p,r,fill,stroke='none',width=0):
        self.parts.append(f'<circle cx="{p.real:.1f}" cy="{p.imag:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')

    def arrow(self,p,d,color,size=23):
        d = unit(d)*size
        t = [p+d,p-d*.75+d*.68j,p-d*.48,p-d*.75-d*.68j,p+d]
        self.path(t,paper,6,fill=paper)
        self.path(t,color,1,fill=color)

    def scale(self,x,y,scale):
        length = bar_length*scale
        self.path([complex(x,y),complex(x+length,y)],ink,6)
        for q in (x,x+length):
            self.path([complex(q,y-12),complex(q,y+12)],ink,5)
        self.text(x+length/2,y-23,f'{bar_length} m',42,ink,'middle')

    def label(self,p,words,color=ink,wide=160):
        self.box(p.real-wide/2,p.imag-31,wide,62,paper,13)
        self.text(p.real,p.imag+14,words,40,color,'middle')

    def callout(self,point,pos,words,color,wide=160):
        self.path([point,pos],paper,9)
        self.path([point,pos],color,4)
        self.dot(point,8,color,paper,3)
        self.label(pos,words,color,wide)

def driver(line):
    return f'From the {directions[line.i].lower()}, turning {directions[line.j].lower()}'

def plan(site):
    downtown = site.downtown
    title = 'Downtown bridges' if downtown else 'North ring loops'
    sheet = Sheet(title,50 if downtown else 62)
    top = 515 if downtown else 595
    bottom = top+1410
    cy = (top+bottom)/2
    sheet.text(65,top-120,title,82)
    sheet.text(2735,top-125,'Four levels' if downtown else 'Two levels',52,ink,'end')
    for after,cx in enumerate((720,2080)):
        scale = 1.28 if downtown and after else 1.09 if downtown else 1.10
        center = complex(cx,cy)
        def project(p):
            return center+(p-site.center)*scale
        def outline(line,fill,width,dash=''):
            sheet.path([project(p) for p in line.p],fill,width,dash)
        left = cx-652
        sheet.text(left,top-34,'After' if after else 'Today',52)
        sheet.text(left+1304,top-38,('Four left turns' if downtown else 'Four loops') if after else 'Right turns only',42,ink,'end',400)
        sheet.box(left,top,1304,bottom-top,land_color,22)
        clip = 'map'+str(after)
        sheet.parts.append(f'<clipPath id="{clip}"><rect x="{left}" y="{top}" width="1304" height="{bottom-top}" rx="22"/></clipPath><g clip-path="url(#{clip})">')
        for l in site.near:
            if l.kind=='block':
                p = project(l.p[0])
                if abs(p.real-cx)<820 and abs(p.imag-cy)<840:
                    sheet.box(p.real+5,p.imag+5,100*scale-10,100*scale-10,'#ddc4a0',6)
        for l in site.near:
            if l.kind in ('street','ramp','water'):
                if min(abs(p-site.center) for p in l.p)>1100:
                    continue
                outline(l,'#89c7d7' if l.kind=='water' else '#a2aaab',max(6,2*l.width*scale))
        for l in site.near:
            if l.kind=='rail' and min(abs(p-site.center) for p in l.p)<900:
                outline(l,paper,10)
                outline(l,rail,5,'13 12')
        order = sorted(range(2),key=lambda k:site.levels[k])
        for k in order:
            l = site.highways[k]
            outline(l,paper,43*scale)
            outline(l,road,34*scale)
            outline(l,'#f4f3ed',4)
            for side in (-1,1):
                p = [project(a)+side*1j*unit(b-a)*9*scale for a,b in segments(l.p)]
                sheet.path(p,'#e3e6e4',2,'12 14')
        if not after:
            for l in site.old:
                outline(l,paper,16)
                outline(l,road,10)
                fraction = .35 if abs(l.p[0].real-site.center.real)>200 else .65
                sheet.arrow(project(l.at(l.length*fraction)),l.direction(l.length*fraction),ink,19)
            for k in range(2):
                a = site.arms[k]
                pos = center+(-1-1j if k==0 else 1-1j)*207
                sheet.callout(project(a.point(92,0)),pos,f'{site.levels[k]:.1f} m',ink,180)
            sheet.callout(center,center-175+238j,f'{site.now:.1f} m apart',red,276)
        else:
            for l in site.lanes:
                if hasattr(l,'available') and l.available<l.full+l.taper:
                    outline(l,red,10,'16 14')
                    if l.fit:
                        a = site.arms[l.i]
                        points = [project(a.point(s,(-1 if l.exit else 1)*(19.5-5.25*max(0,s-l.start-l.fit)/l.taper))) for s in sample(l.start,l.start+l.fit+l.taper)]
                        sheet.path(points,blue,12)
                    continue
                outline(l,blue,12)
                if l.grade>limit_grade:
                    sheet.path([project(l.at(s)) for s in sample(l.steep,l.steep+20)],red,13)
            for l in site.weave:
                outline(l,blue,14)
            for l in sorted(site.new,key=lambda q:max(q.y)):
                if l.kind=='left':
                    points = [project(p) for p in l.p]
                    sheet.path([p+5+7j for p in points],'#42403b',26)
                    sheet.path(points,paper,28)
                    sheet.path(points,l.color,22)
                    for f in (.13,.49,.84):
                        s = l.length*f
                        sheet.arrow(project(l.at(s)),l.direction(s),paper,13)
                elif l.kind=='loop':
                    # Carry the pavement through both tangencies into the shared lane.
                    points = [project(p) for p in l.p]
                    incoming = site.weave[l.i]
                    outgoing = site.weave[(l.j+2)%4]
                    points.insert(0,project(incoming.at(incoming.length-20)))
                    points.append(project(outgoing.at(20)))
                    sheet.path(points,blue,14)
                    sheet.arrow(project(l.at(l.length*.5)),l.direction(l.length*.5),paper,11)
                else:
                    outline(l,paper,17)
                    outline(l,blue,11)
                    for f in ((.28,.76) if downtown else (.34,.73)):
                        s = l.length*f
                        sheet.arrow(project(l.at(s)),l.direction(s),blue,19)
            if downtown:
                for a,b,s,w,y,z in site.events:
                    if a.kind!='left' or b.kind!='left':
                        continue
                    p = project(a.at(s))
                    dx,dy = {(0,1):(1,-1),(0,3):(-1,-1),(1,2):(1,1),(2,3):(-1,1)}[a.i,b.i]
                    pos = center+complex(dx*265,dy*245)
                    sheet.path([p,pos],paper,8)
                    sheet.path([p,pos],ink,3)
                    sheet.dot(p,8,ink,paper,3)
                    sheet.box(pos.real-91,pos.imag-56,182,112,paper,14)
                    for row,(height,color) in enumerate(sorted([(y,a.color),(z,b.color)],reverse=True)):
                        sheet.text(pos.real,pos.imag-9+row*49,f'{height:.1f} m',42,color,'middle')
                for a,b,g,p in site.alerts:
                    if b.kind=='ramp' or (b.kind=='street' and a.kind=='lane'):
                        sheet.dot(project(p),13,paper,red,5)
                    if b.kind=='rail' and a.kind in ('left','right','lane'):
                        sheet.dot(project(p),8,rail,paper,3)
                    if b.kind=='block':
                        sheet.callout(project(p),project(p)+120j,b.name,red,260)
                for i,exit_,pos,words in [
                    (1,False,center+338-524j,('Joining lane too short','The slip road is in the way')),
                    (0,True,center-365+384j,('Exit lane too short','The slip road is in the way'))]:
                    lane = next(l for l in site.lanes if l.i==i and l.exit==exit_)
                    p = project(lane.at(lane.length-lane.available if exit_ else lane.available))
                    sheet.path([p,pos],paper,9)
                    sheet.path([p,pos],red,4)
                    sheet.dot(p,9,red,paper,3)
                    sheet.box(pos.real-264,pos.imag-59,528,118,paper,14)
                    for row,word in enumerate(words):
                        sheet.text(pos.real,pos.imag-10+row*48,word,38,red,'middle')
            else:
                for i,l in enumerate(site.weave):
                    pos = center+[-384+124j,-245-404j,384-124j,245+404j][i]
                    point = project(l.at(l.length*.21))
                    sheet.callout(point,pos,f'{l.length:.0f} m · short',blue,293)
                sheet.callout(center,center+355-465j,f'Gap {site.now:.1f} m · need {clear:.1f} m',red,492)
        sheet.parts.append('</g>')
        sheet.text(left+68,top+82,'N',42,ink,'middle')
        sheet.arrow(complex(left+68,top+124),-1j,ink,25)
        sheet.scale(left+48,bottom-49,scale)
        sheet.label(complex(left+1100,bottom-76),'Rail tunnel' if downtown else 'Ring above',rail if downtown else ink,260)
    if downtown:
        for i,l in enumerate(site.new[::2]):
            x = 72+(i%2)*710
            y = bottom+78+(i//2)*78
            sheet.arrow(complex(x+24,y-14),1,l.color,22)
            sheet.text(x+65,y,driver(l),42,l.color)
        sheet.text(2732,bottom+78,'Right turns',42,blue,'end')
        sheet.text(2732,bottom+156,'Upper bridge first',42,ink,'end')
        sheet.text(68,bottom+251,'Red dashes show where the full lanes would run.',44,red)
        sheet.text(2732,bottom+251,f'Today’s gap {site.now:.1f} m · Need {clear:.1f} m',44,red,'end')
        upper = [(a.at(s),max(y,z)) for a,b,s,w,y,z in site.events if a.kind==b.kind=='left']
        above = max(h-land(p) for p,h in upper)
        sheet.text(68,bottom+445,f'Left turns  {turn_speed} mph · {radius(site.new[0]):.0f} m radius',51)
        sheet.text(2732,bottom+445,f'Top bridge up to {above:.1f} m above ground at crossings',48,ink,'end')
        sheet.text(68,bottom+339,'Street bridges also block the full lanes north and west.',42,ink)
        sheet.text(2732,bottom+339,'Heights in metres above map zero',42,ink,'end')
    else:
        sheet.text(68,bottom+85,f'Loop radius  {radius(site.new[0]):.0f} m',48,blue)
        sheet.text(2732,bottom+85,'Joining and leaving share a lane.',46,ink,'end')
        sheet.text(68,bottom+175,'All four shared lanes are short.',46,red)
        sheet.text(2732,bottom+175,f'Ring lanes reach {max(l.grade for l in site.lanes):.1f}% · Limit {limit_grade}%',42,red,'end')
        sheet.text(68,bottom+265,f'Today’s highway gap is {site.now:.1f} m. Required {clear:.1f} m.',42,ink)
        sheet.text(2732,bottom+265,'The ring runs above the north–south highway.',42,ink,'end')
    sheet.save('downtown_now_and_after' if downtown else 'ring_north_now_and_after')

def profile(site):
    l = max((q for q in site.new if q.kind=='left'),key=lambda q:q.length)
    sheet = Sheet('Longest downtown bridge',34)
    sheet.text(80,630,'Longest downtown bridge',79)
    sheet.text(2710,630,driver(l),57,l.color,'end')
    sheet.text(80,715,f'{l.length:.1f} m long',49)
    sheet.text(2710,715,f'Highest point  {max(l.y):.1f} m',49,ink,'end')
    x,y = 210,1810
    scale = 2430/l.length
    vertical = 40
    def project(s,h):
        return complex(x+s*scale,y-h*vertical)
    for h in range(0,26,5):
        sheet.path([project(0,h),project(l.length,h)],'#d3d9d1',3)
        sheet.text(x-25,y-h*vertical+14,f'{h} m',41,ink,'end',400)
    for s in range(0,int(l.length)-60,bar_length):
        sheet.text(x+s*scale,y+59,f'{s} m',39,ink,'middle',400)
    sheet.text(x+l.length*scale,y+59,f'{l.length:.1f} m',39,ink,'middle')
    for a,b,s,w,h,k in site.events:
        if l not in (a,b):
            continue
        other = b if l is a else a
        if other.kind not in ('left','motorway'):
            continue
        d,level = (s,k) if l is a else (w,h)
        p = project(d,level)
        color = other.color if other.kind=='left' else road
        sheet.path([p-38,p+38],color,18)

        name = driver(other) if other.kind=='left' else ('North–south' if other.name=='north_south' else 'East–west')
        if other.kind=='left':
            pos = p+112j        # the name in two lines, clear of the climbing road on both sides
            sheet.path([p+19j,p+66j],color,4)
            first,name = name.split(', ')
            sheet.text(pos.real,pos.imag,first+',',40,ink,'middle')
            pos += 46j
        elif other.name=='east_west':
            pos = p-157j
            sheet.path([p-19j,pos+81j],color,4)
        else:
            pos = p+162j
            sheet.path([p+19j,pos-60j],color,4)
        sheet.text(pos.real,pos.imag,name,40,ink,'middle')
        sheet.text(pos.real,pos.imag+50,f'{level:.1f} m',40,color if other.kind=='left' else ink,'middle')
    line = [project(s,h) for s,h in zip(l.s,l.y)]
    sheet.path(line+[p+1.2*vertical*1j for p in reversed(line)]+[line[0]],l.color,2,fill='#ded9e7')
    sheet.path(line,l.color,12)
    for s in (0,l.length):
        p = project(s,l.height(s))
        sheet.dot(p,11,l.color,paper,4)
        sheet.label(p+4j+(200 if s==0 else -200),f'{l.height(s):.1f} m',l.color,160)
    sheet.scale(80,2070,scale)
    sheet.text(2705,2068,f'Steepest 20 m  {l.grade:.2f}%   ·   Limit  {limit_grade}%',47,ink,'end')
    sheet.text(80,2180,'Heights stretched for clarity',39,ink,weight=400)
    sheet.text(2705,2180,'Distance along the bridge',39,ink,'end',400)
    sheet.save('longest_bridge_side')

plan(sites_data[0])
plan(sites_data[1])
profile(sites_data[0])
