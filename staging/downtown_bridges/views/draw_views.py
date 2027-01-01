"""Run from the repository root, optionally passing the map path.
Use a second argument (air or car) to render one image.
"""
import sys
sys.dont_write_bytecode = True
import array
import json
import math
import struct
import zlib
from pathlib import Path

import draw_bridges as plan

site = plan.Site(plan.sites[0])
center = site.center
blocks = Path(sys.argv[1] if len(sys.argv)>1 else 'mods/base/maps/region.json').resolve().parent
while not (blocks/'blocks').is_dir() and blocks.parent != blocks:
    if (blocks/'mods/base/blocks').is_dir():
        blocks = blocks/'mods/base'
        break
    blocks = blocks.parent
blocks = blocks/'blocks'
W, H = 4800, 2700
sun = -.85+.56j
sky = 0xd8eaf0
white = 0xfffdf1
dark = 0x183341
gray = 0x808b90
concrete = 0xb9b9ad


def color(value):
    return int(value[1:],16)


def shade(rgb, factor):
    return sum(min(255,round((rgb >> shift & 255)*factor)) << shift
               for shift in (0,8,16))


def mix(a,b,t):
    return sum(round((a >> shift & 255)*(1-t)+(b >> shift & 255)*t) << shift
               for shift in (0,8,16))


def side(rgb, normal):
    return shade(rgb,.73+.24*plan.dot(plan.unit(normal),plan.unit(sun)))


def chunk(name, payload):
    return (struct.pack('>I',len(payload))+name+payload+
            struct.pack('>I',zlib.crc32(name+payload)))


class Buffer:
    def __init__(self,w,h,background=0):
        self.w,self.h = w,h
        self.depth = array.array('f',[0])* (w*h)
        self.pixels = array.array('I',[background])*(w*h) if background else None

    def triangle(self,a,b,c,rgb):
        # Interpolate reciprocal depth in screen space, testing each sample.
        a,b,c = sorted((a,b,c),key=lambda p:p[1])
        x,y,z = a
        if c[1]<=0 or y>=self.h or c[1]==y:
            return
        if min(x,b[0],c[0])>=self.w or max(x,b[0],c[0])<=0:
            return
        dx = (c[0]-x)/(c[1]-y)
        dz = (c[2]-z)/(c[1]-y)
        span = b[0]-x-dx*(b[1]-y)
        if abs(span)<1e-8:
            return
        slope = (b[2]-z-dz*(b[1]-y))/span
        depth,pixels,w = self.depth,self.pixels,self.w
        for u,v in ((a,b),(b,c)):
            start = max(0,math.ceil(u[1]-.5))
            end = min(self.h,math.ceil(v[1]-.5))
            if end<=start:
                continue
            short = (v[0]-u[0])/(v[1]-u[1])
            for row in range(start,end):
                t = row+.5-y
                left = x+dx*t
                right = u[0]+short*(row+.5-u[1])
                lo = max(0,math.ceil(min(left,right)-.5))
                hi = min(w,math.ceil(max(left,right)-.5))
                if lo>=hi:
                    continue
                value = z+dz*t+slope*(lo+.5-left)
                pos = row*w+lo
                for i in range(pos,pos+hi-lo):
                    if value>depth[i]:
                        depth[i] = value
                        if pixels is not None:
                            pixels[i] = rgb
                    value += slope


class View(Buffer):
    def __init__(self,mode):
        super().__init__(W,H,sky)
        self.air = mode=='air'
        if self.air:
            self.forward = plan.unit(.035-1j)
            self.pitch = math.radians(37)
            self.eye = center-self.forward*(1640*math.cos(self.pitch))
            self.level = 10+1640*math.sin(self.pitch)
            self.focal = W/2/math.tan(math.radians(25.5))
            self.cy = H/2-105
        else:
            arm = site.arms[0]
            self.eye = arm.point(235,-10.75)
            self.level = arm.height(235)+1.2
            self.forward = -arm.tangent(235)
            self.pitch = 0
            self.focal = W/2/math.tan(math.radians(32.5))
            self.cy = 1490
        self.cos = math.cos(self.pitch)
        self.sin = math.sin(self.pitch)
        self.shadow = Buffer(3200,3200)
        self.density = 2 if self.air else 8
        self.light_center = center if self.air else self.eye+120*self.forward

    def camera(self,p,h):
        q = (p-self.eye)*self.forward.conjugate()
        v = h-self.level
        return q.imag,-v*self.cos-q.real*self.sin,q.real*self.cos-v*self.sin

    def project(self,p):
        x,y,z = p
        return W/2+self.focal*x/z,self.cy+self.focal*y/z,1/z

    def face(self,points,rgb,cast=False):
        if cast:
            light = []
            for p,h in points:
                q = (p-self.light_center-h*sun)*self.density
                light.append((q.real+1600,q.imag+1600,h+100))
            for i in range(2,len(light)):
                self.shadow.triangle(light[0],light[i-1],light[i],0)
        vertices = [self.camera(*v) for v in points]
        if min(v[2] for v in vertices)<.5:
            clipped = []
            for a,b in zip(vertices[-1:]+vertices,vertices):
                if (a[2]<.5)!=(b[2]<.5):
                    t = (.5-a[2])/(b[2]-a[2])
                    clipped.append(tuple(x+t*(y-x) for x,y in zip(a,b)))
                if b[2]>=.5:
                    clipped.append(b)
            vertices = clipped
        screen = [self.project(v) for v in vertices]
        for i in range(2,len(screen)):
            self.triangle(screen[0],screen[i-1],screen[i],rgb)

    def box(self,p,h,d,length,width,height,rgb):
        u,v = d*length/2,1j*d*width/2
        corners = [p-u-v,p+u-v,p+u+v,p-u+v]
        top = [(q,h+height) for q in corners]
        self.face(top,rgb,True)
        for i,b in enumerate(corners):
            a = corners[i-1]
            self.face([(a,h),(b,h),top[i],top[i-1]],side(rgb,-1j*(b-a)),True)

    def finish(self):
        # Reconstruct each pixel's world position to look up the sun depth.
        # Four taps soften the edges of the shadows.
        pixels,depth = self.pixels,self.depth
        light = self.shadow.depth
        result = array.array('I')
        base = (self.eye-self.light_center-self.level*sun)*self.density+complex(1600,1600)
        right = self.forward*1j*self.density/self.focal
        down = (self.cos*sun-self.sin*self.forward)*self.density/self.focal
        front = (self.cos*self.forward+self.sin*sun)*self.density
        for y in range(0,H,2):
            row = front+down*(y+1-self.cy)-right*(W/2-1)
            height = -self.sin-self.cos*(y+1-self.cy)/self.focal
            for x in range(0,W,2):
                i = y*W+x
                a,b,c,d = pixels[i],pixels[i+1],pixels[i+W],pixels[i+W+1]
                if a==b==c==d:
                    rgb = a
                else:
                    rgb = (((a&0xff00ff)+(b&0xff00ff)+(c&0xff00ff)+(d&0xff00ff))>>2 & 0xff00ff)
                    rgb |= (((a&0xff00)+(b&0xff00)+(c&0xff00)+(d&0xff00))>>2 & 0xff00)
                if depth[i]:
                    distance = 1/depth[i]
                    q = base+(row+x*right)*distance
                    sx,sy = int(q.real),int(q.imag)
                    if 1<=sx<3199 and 1<=sy<3199:
                        k = sy*3200+sx
                        threshold = self.level+height*distance+100.32
                        shadow = ((light[k]>threshold)+(light[k+1]>threshold)+
                                  (light[k+3200]>threshold)+(light[k+3201]>threshold))
                        if shadow:
                            rgb = mix(rgb,0x26374a,shadow*.092)
                    if not self.air and distance>350:
                        rgb = mix(rgb,sky,min(.83,(distance-350)/1250))
                result.append(rgb)
        return result


def nearby(line):
    return min(abs(p-center) for p in line.p)<1750


# Keep the actual lane lengths that the plan draws, including the shortened
# north exit. A lane with no room for its taper stops at the fork.
lanes = []
for line in site.lanes:
    if not line.fit:
        continue
    if line.fit<line.full:
        arm = site.arms[line.i]
        stations = plan.sample(line.start,line.start+line.fit+line.taper)
        points = [arm.point(s,-(19.5-5.25*max(0,s-line.start-line.fit)/line.taper))
                  for s in stations]
        line = plan.Line(line.name,points,line.width,'lane',[arm.height(s) for s in stations])
    lanes.append(line)

streets = [l for l in site.near if l.kind in ('ramp','street') and nearby(l)]
tracks = [l for l in site.near if l.kind=='rail' and nearby(l)]
roads = site.highways+site.new+lanes+streets
bins = {}
for line in roads+tracks:
    for i,(p,q) in enumerate(plan.segments(line.p)):
        if min(abs(p-center),abs(q-center))>1850:
            continue
        margin = line.width+15
        for x in range(math.floor((min(p.real,q.real)-margin)/40),
                       math.floor((max(p.real,q.real)+margin)/40)+1):
            for y in range(math.floor((min(p.imag,q.imag)-margin)/40),
                           math.floor((max(p.imag,q.imag)+margin)/40)+1):
                bins.setdefault((x,y),[]).append((line,i,p,q))


def neighbors(p):
    return bins.get((math.floor(p.real/40),math.floor(p.imag/40)),())


def ground(p):
    h = plan.land(p)
    for line,i,a,b in neighbors(p):
        if line.kind in ('street','rail','ramp'):
            continue
        gap,t = plan.nearest(p,a,b)
        if gap<line.width+12:
            road = line.height(line.s[i]+t*(line.s[i+1]-line.s[i]))
            h = min(h,road-.16+max(0,gap-line.width-3)*1.1)
    return h


def terrain(view):
    # Fine grid at the interchange, coarser out to the horizon.
    axis = list(range(-1800,-700,25))+list(range(-700,701,5))+list(range(725,1801,25))
    previous = None
    for z in axis:
        row = []
        for x in axis:
            p = center+complex(x,z)
            h = ground(p) if abs(x)<1250 and abs(z)<1250 else plan.land(p)
            row.append((p,h))
        if previous:
            for i in range(1,len(row)):
                a,b,c,d = previous[i-1],previous[i],row[i],row[i-1]
                gradient = (b[1]-a[1]+.65*(d[1]-a[1]))/abs(a[0]-b[0])
                view.face([a,b,c,d],shade(0xe4e9cf,max(.76,min(1.05,1+gradient*.25))))
        previous = row


def scene_boxes(name):
    # Scene buildings refer to separate models. Use their placement and
    # height metadata, with typical footprints for the different uses.
    widths = {'megacorp_tower':(35,32),'mega_mart':(64,38),'bank':(38,32),
              'police_station':(45,29),'clerks_rows':(24,14)}
    scene = blocks/(name+'.tscn')
    if not scene.exists():
        return [dict(pos=[0,0,0],size=[18,7,16])]
    boxes = []
    for node in scene.read_text().split('[node ')[1:]:
        lines = node.splitlines()
        if 'parent="Buildings"' not in lines[0]:
            continue
        pos = [0,0,0]
        height = 12
        width,depth = widths.get(name,(18,16))
        for line in lines:
            if line.startswith('transform = Transform3D('):
                values = list(map(float,line.split('(')[1].rstrip(')').split(',')))
                pos = values[-3:]
            if line.startswith('metadata/height = '):
                height = float(line.split('=')[1])
        if name=='circle_fronts':
            width,depth = (16,36) if pos[0] else (72,16)
        boxes.append(dict(pos=pos,size=[width,height,depth]))
    return boxes


def buildings(view):
    cache = {}
    for line in site.near:
        if line.kind!='block' or abs(line.p[0]-center)>1450:
            continue
        p = line.p[0]+50+50j
        name = line.name
        if name not in cache:
            path = blocks/(name+'.json')
            if path.exists():
                cache[name] = json.loads(path.read_text()).get('buildings',[])
            elif name in ('avenue_square','circle_green','circle_monument','statehouse_square','ditch_walk'):
                cache[name] = []
            else:
                cache[name] = scene_boxes(name)
        for building in cache[name]:
            x,y,z = building['pos']
            l,h,w = building['size']
            q = p+complex(x,z)
            level = plan.land(p)+y
            view.box(q,level-.15,1,l,w,h+.15,0xe1c29a)


def point(line,s,offset=0,up=0):
    p = line.at(s)
    d = plan.unit(line.at(min(s+1,line.length))-line.at(max(0,s-1)))
    return p+1j*d*offset,line.height(s)+up


def sections(line):
    for i,(a,b) in enumerate(plan.segments(line.p)):
        if min(abs(a-center),abs(b-center))>1550:
            continue
        start,end = line.s[i:i+2]
        step = 4 if line.kind in ('motorway','street','ramp') else 5
        yield from plan.segments(plan.sample(start,end,step))


def strip(view,line,a,b,lo,hi,h,rgb,cast=False):
    view.face([point(line,a,lo,h),point(line,b,lo,h),
               point(line,b,hi,h),point(line,a,hi,h)],rgb,cast)


def shared(line,s,off):
    p,h = point(line,s,off)
    for other,i,a,b in neighbors(p):
        if other is line or other.kind not in ('left','right','lane','motorway'):
            continue
        gap,t = plan.nearest(p,a,b)
        if gap<other.width+.3 and abs(other.height(other.s[i]+t*(other.s[i+1]-other.s[i]))-h)<1.5:
            return True
    return False


def deck(view,line):
    highway = line.kind=='motorway'
    width = line.width
    rgb = color(line.color) if hasattr(line,'color') else gray
    for a,b in sections(line):
        mid = (a+b)/2
        p = line.at(mid)
        height = line.height(mid)-plan.land(p)
        road = rgb if line.kind!='street' else 0xa6aeaa
        strip(view,line,a,b,-width,width,.035,road,height>1)
        if line.kind in ('street','ramp') and height<.6:
            continue
        if height>1:
            strip(view,line,a,b,-width,width,-1.165,shade(rgb,.57))
            if not highway:
                for offset in (-2.6,2.6):
                    strip(view,line,a,b,offset-.14,offset+.14,-1.2,shade(rgb,.42))
        for sign in (-1,1):
            offset = sign*width
            normal = line.direction(mid)*1j*sign
            wall = not shared(line,mid,offset)
            bottom = -1.165 if height>2.9 else min(-1.165,-height-.4)
            top = .835 if wall else .035
            view.face([point(line,a,offset,bottom),point(line,b,offset,bottom),
                       point(line,b,offset,top),point(line,a,offset,top)],side(rgb,normal),height>1)
            if wall:
                inner = offset-sign*.32
                view.face([point(line,a,inner,.035),point(line,b,inner,.035),
                           point(line,b,inner,top),point(line,a,inner,top)],side(rgb,-normal))
                strip(view,line,a,b,offset,inner,top,mix(rgb,white,.33))
                strip(view,line,a,b,offset-sign*.95,offset-sign*1.14,.068,white)
        if highway:
            strip(view,line,a,b,-2,2,.06,0x69757a)
            for sign in (-1,1):
                strip(view,line,a,b,sign*2,sign*2.18,.085,0xf9d37e)
                for offset in (5.5,9):
                    start = max(a,math.floor(a/12)*12)
                    end = min(b,math.floor(a/12)*12+5)
                    if end>start:
                        strip(view,line,start,end,sign*offset-.1,sign*offset+.1,.075,white)
                    if b>math.floor(a/12)*12+12:
                        strip(view,line,math.floor(a/12)*12+12,b,sign*offset-.1,sign*offset+.1,.075,white)


def safe_pier(line,s,offset):
    p,h = point(line,s,offset)
    for other,i,a,b in neighbors(p):
        if other is line:
            continue
        gap,t = plan.nearest(p,a,b)
        if gap < other.width+1.2:
            return False
    return True


def supports(view,line):
    highway = line.kind=='motorway'
    if highway:
        base = site.arms[1 if line is site.highways[1] else 0].base
        start,end = base-800,base+800
    else:
        start,end = 0,line.length
    candidates = []
    for s in plan.sample(start,end,1):
        p,h = point(line,s)
        if h-plan.land(p)<2.9:
            continue
        for offset in (0,-3.1,3.1):
            if safe_pier(line,s,offset):
                candidates.append((s,offset))
                break
    if not candidates:
        return
    # Use the closest safe point to either end of a long obstruction.
    # Within clear runs, divide the distance into roughly 35 m spans.
    runs = [[candidates[0]]]
    for item in candidates[1:]:
        if item[0]-runs[-1][-1][0]>24:
            runs.append([])
        runs[-1].append(item)
    chosen = []
    for run in runs:
        lo,hi = run[0][0],run[-1][0]
        count = max(1,round((hi-lo)/35))
        targets = plan.sample(lo,hi,(hi-lo)/count+.001) if hi-lo>=30 else [(hi+lo)/2]
        for target in targets:
            s,offset = min(run,key=lambda c:abs(c[0]-target)+abs(c[1])*.3)
            if chosen and s-chosen[-1]<25:
                continue
            chosen.append(s)
            q,h = point(line,s,offset)
            assert safe_pier(line,s,offset)
            bottom = ground(q)-.35
            d = line.direction(s)
            view.box(q,bottom,d,1.6,1.6,h-bottom-1.4,concrete)
            view.box(q,h-1.55,d,2.1,2.1,.45,0xa7a99f)
    print(line.name, 'pier gaps',[round(b-a,1) for a,b in plan.segments(chosen)])


def traffic(view):
    def vehicle(p,h,d,rgb,truck=False):
        h += .035
        if truck:
            view.box(p-1.4*d,h,d,8,2.5,3.8,0xf1eee3)
            view.box(p+4*d,h,d,2.8,2.45,3,0x315c73)
            view.box(p+4*d,h+1.8,d,2.85,2.46,.72,0x27404e)
        else:
            view.box(p,h,d,4.5,1.8,.88,rgb)
            view.box(p-.2*d,h+.88,d,2.45,1.65,.53,0x263e4d)
            view.box(p-.2*d,h+1.41,d,2.45,1.65,.09,rgb)
            for sign in (-1,1):
                view.box(p+d*(-2.26+sign*.63j),h+.48,d,.03,.32,.14,0xfa7758)

    for i,line in enumerate(site.new[::2]):
        for s in (line.length*.42,line.length*.73):
            p,h = point(line,s,.55)
            vehicle(p,h,line.direction(s),[0xffe8a6,0xfffaf0,0x6eb6b7,0xf9b145][i])
    for i,arm in enumerate(site.arms):
        for s,offset,rgb in [(198,7.25,0xf4ac44),(105,10.75,0xf9f7ef),
                             (-98,3.75,0x345565),(-245,10.75,0xe7ede7)]:
            vehicle(arm.point(s,-offset),arm.height(s),-arm.tangent(s),rgb,i==0 and s==105)


# Single-line lettering. Points are in tenths of cap height, with the
# baseline at 10. A quadratic arc has a control point and an end point.
GLYPHS = {
    'D': (7,'0,0 0,10 3,10 Q7,10 7,5 Q7,0 3,0 0,0'),
    'W': (11,'0,0 2.5,10 5.5,1 8.5,10 11,0'),
    'N': (7,'0,10 0,0 7,10 7,0'),
    'E': (6,'6,0 0,0 0,10 6,10 M0,5 5,5'),
    'S': (6.5,'6,1 Q5,0 3,0 Q0,0 0,2.5 Q0,4.3 3.2,5 Q6.5,5.7 6.5,7.6 Q6.5,10 3.2,10 Q1,10 0,8.8'),
    'T': (7,'0,0 7,0 M3.5,0 3.5,10'),
    'a': (6,'6,3 6,10 M6,6.5 Q6,3 3,3 Q0,3 0,6.5 Q0,10 3,10 Q6,10 6,6.5'),
    'b': (6,'0,0 0,10 M0,6.5 Q0,3 3,3 Q6,3 6,6.5 Q6,10 3,10 Q0,10 0,6.5'),
    'd': (6,'6,0 6,10 M6,6.5 Q6,3 3,3 Q0,3 0,6.5 Q0,10 3,10 Q6,10 6,6.5'),
    'e': (6,'0,6.4 6,6.4 Q6,3 3,3 Q0,3 0,6.5 Q0,10 3.3,10 Q5,10 5.7,9'),
    'f': (4,'1.4,10 1.4,2 Q1.4,-.6 4,0 M0,3.3 4,3.3'),
    'g': (6,'6,3 6,10 Q6,13 3,13 Q1.5,13 .5,12 M6,6.5 Q6,3 3,3 Q0,3 0,6.5 Q0,10 3,10 Q6,10 6,6.5'),
    'h': (5.5,'0,0 0,10 M0,6 Q0,3 3,3 Q5.5,3 5.5,5.6 5.5,10'),
    'i': (0,'0,3 0,10 M0,0 0,.1'),
    'l': (0,'0,0 0,10'),
    'm': (9.5,'0,10 0,3 M0,5.6 Q0,3 2.5,3 Q4.8,3 4.8,5.6 4.8,10 M4.8,5.6 Q4.8,3 7.3,3 Q9.5,3 9.5,5.6 9.5,10'),
    'n': (5.5,'0,10 0,3 M0,6 Q0,3 3,3 Q5.5,3 5.5,5.6 5.5,10'),
    'o': (6,'0,6.5 Q0,3 3,3 Q6,3 6,6.5 Q6,10 3,10 Q0,10 0,6.5'),
    'p': (6,'0,13 0,3 M0,6.5 Q0,3 3,3 Q6,3 6,6.5 Q6,10 3,10 Q0,10 0,6.5'),
    'r': (3.7,'0,10 0,3 M0,6.5 Q0,3 3.7,3'),
    's': (5,'4.8,3.9 Q4,3 2.5,3 Q0,3 0,4.8 Q0,6 2.5,6.5 Q5,7 5,8.3 Q5,10 2.5,10 Q.8,10 0,9.1'),
    't': (4,'1.4,.8 1.4,7.8 Q1.4,10.5 4,10 M0,3.3 4,3.3'),
    'u': (5.5,'0,3 0,7.4 Q0,10 2.5,10 Q5.5,10 5.5,7 M5.5,3 5.5,10'),
    'v': (6,'0,3 3,10 6,3'),
    'w': (9,'0,3 2.2,10 4.5,3.5 6.8,10 9,3'),
    'y': (6,'0,3 3,10 M6,3 2.6,11 Q1.8,13 0,13'),
    '0': (6,'0,5 Q0,0 3,0 Q6,0 6,5 Q6,10 3,10 Q0,10 0,5'),
    '2': (6,'0,2.8 Q0,0 3,0 Q6,0 6,2.8 Q6,4.5 4,6 0,10 6,10'),
    ',': (1,'1,9.8 Q1,11 0,12'),
    ' ': (2.3,'')
}


def stroke(canvas,start,end,radius,rgb):
    # Round-ended strokes sampled at four points per output pixel.
    delta = end-start
    length = abs(delta)**2
    x0 = math.floor(min(start.real,end.real)-radius-1)
    y0 = math.floor(min(start.imag,end.imag)-radius-1)
    x1 = math.ceil(max(start.real,end.real)+radius+1)
    y1 = math.ceil(max(start.imag,end.imag)+radius+1)
    for y in range(y0,y1):
        for x in range(x0,x1):
            count = 0
            for a,b in ((.25,.25),(.25,.75),(.75,.25),(.75,.75)):
                q = complex(x+a,y+b)-start
                t = max(0,min(1,plan.dot(q,delta)/length)) if length else 0
                count += abs(q-t*delta)<=radius
            if count:
                k = y*2400+x
                canvas[k] = mix(canvas[k],rgb,count/4)


def label(canvas,x,y,text,size,rgb=dark,bold=False):
    scale = size/10
    radius = scale*(.79 if bold else .64)
    for char in text:
        width,path = GLYPHS[char]
        origin = complex(x,y)
        def coordinate(token):
            a,b = map(float,token.split(','))
            return origin+complex(a,b)*scale
        tokens = iter(path.replace('Q','Q ').replace('M','M ').split())
        previous = None
        for token in tokens:
            if token=='M':
                previous = None
                continue
            if token=='Q':
                control = coordinate(next(tokens))
                end = coordinate(next(tokens))
                start = previous
                for k in range(1,13):
                    t = k/12
                    q = start*(1-t)**2+2*control*t*(1-t)+end*t*t
                    stroke(canvas,previous,q,radius,rgb)
                    previous = q
            else:
                q = coordinate(token)
                if previous is not None:
                    stroke(canvas,previous,q,radius,rgb)
                previous = q
        x += (width+2.85)*scale
    return x


def legend(view,canvas):
    def panel(x,y,w,h):
        for row in range(y,y+h):
            start = row*2400+x
            canvas[start:start+w] = array.array('I',[0xfaf9f1])*w

    title = 'Downtown bridges, from the '+('air' if view.air else 'lower highway')
    panel(0,0,1020 if view.air else 1360,110)
    label(canvas,42,30,title,41,bold=True)
    if view.air:
        height = max(max(l.y) for l in site.new)-plan.land(center)
        panel(1360,0,1040,110)
        label(canvas,1400,32,'Top bridge about %d m above the ground'%round(height),32)
        panel(1800,1050,600,160)
        length = plan.bar_length
        a = view.project(view.camera(center-length/2,plan.land(center)))[0]
        b = view.project(view.camera(center+length/2,plan.land(center)))[0]
        left = 1845
        right = left+(b-a)/2
        stroke(canvas,complex(left,1160),complex(right,1160),3,dark)
        for x in (left,right):
            stroke(canvas,complex(x,1148),complex(x,1172),3,dark)
        label(canvas,(left+right)/2-65,1090,str(length)+' m',34)
        label(canvas,2250,1075,'N',34)
        stroke(canvas,2262+1130j,2262+1180j,3,dark)
        for x in (2246,2278):
            stroke(canvas,2262+1130j,complex(x,1155),3,dark)
    panel(0,1234,2400,116)
    for i,t in enumerate(('West','North','East','South')):
        x = 115+i*590
        rgb = color(plan.colors[i])
        x = label(canvas,x,1270,t,37,rgb,True)+6
        stroke(canvas,complex(x,1289),complex(x+58,1289),3,rgb)
        for y in (1276,1302):
            stroke(canvas,complex(x+58,1289),complex(x+41,y),3,rgb)
        label(canvas,x+79,1270,plan.directions[(i+1)%4],37,rgb,True)


def render(mode):
    view = View(mode)
    terrain(view)
    buildings(view)
    for line in streets+site.highways+lanes+site.new:
        deck(view,line)
    for line in site.highways+site.new:
        supports(view,line)
    traffic(view)
    return view,view.finish()


def save(pixels,path):
    raw = bytearray()
    for y in range(H//2):
        raw.append(0)
        for rgb in pixels[y*W//2:(y+1)*W//2]:
            raw.extend((rgb>>16,rgb>>8&255,rgb&255))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W//2,H//2,8,2,0,0,0))
                     +chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))


if __name__=='__main__':
    for mode in sys.argv[2:] or ('air','car'):
        view,pixels = render(mode)
        legend(view,pixels)
        save(pixels,Path(__file__).with_name(mode+'.png'))
