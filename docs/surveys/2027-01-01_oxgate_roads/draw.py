"""Oxgate survey. Run with Python 3 and Pillow from any directory."""
from pathlib import Path
import cmath
import json
import math
import random
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
built = "--built" in sys.argv
map_path = "mods/base/maps/region.json"
data = json.loads(subprocess.check_output(["git", "show", "291e144b6:"+map_path],
                                         cwd=HERE.parents[2]))
ways = {w["name"]: [complex(*p[:2]) for p in w["run"]] for w in data["ways"]}
grid = data["heights"]["rows"]
ox, oz = data["heights"]["origin"]
fast, slow, ink, paper = "#174f83", "#00765a", "#202e3c", "#f8f6ef"
water, fill, gray = "#75add0", "#a49b8a", "#58636b"


def height(p):
    # Bilinear sampling from the country roads drawing.
    u, v = p.real / 100 + .5 - ox, p.imag / 100 + .5 - oz
    i, j = int(u), int(v)
    a, b = u-i, v-j
    return ((1-b)*((1-a)*grid[j][i]+a*grid[j][i+1])
            + b*((1-a)*grid[j+1][i]+a*grid[j+1][i+1]))


def unit(p):
    return p / abs(p)


def arc_run(points, radius):
    # Tangent fillets adapted from draft_country_roads.py, NAM-189.
    run = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        u, v = unit(b-a), unit(c-b)
        angle = cmath.phase(v/u)
        offset = radius*math.tan(abs(angle)/2)
        start, end = b-u*offset, b+v*offset
        assert ((start-run[-1])/u).real > 0 and offset <= abs(c-b), (b,radius)
        center = start + u*1j*math.copysign(radius, angle)
        count = max(3, math.ceil(abs(angle)*radius/5))
        run.extend(center+(start-center)*cmath.exp(1j*angle*k/count)
                   for k in range(count))
        run.append(end)
    if abs(run[-1]-points[-1])>1e-6:
        run.append(points[-1])
    samples = [run[0]]
    for a, b in zip(run, run[1:]):
        n = math.ceil(abs(b-a)/5)
        samples.extend(a+(b-a)*k/n for k in range(1,n+1))
    return samples


# Each portion ends at an existing junction or a protected approach.
def road(radius, *points):
    return arc_run([complex(x,z) for x,z in points], radius)


north = road(650, (-9650,1550), (-9430,1550), (-9040,1710),
             (-8660,1710), (-8260,1550), (-8050,1550))
west = road(240, (-9650,3150), (-9490,3150), (-9250,2880), (-8990,2830),
            (-8600,3280), (-8240,3450), (-8050,3450))
west += road(210, (-8050,3450), (-7870,3450), (-7600,3700), (-7280,3690),
             (-7040,3010), (-6760,3010), (-6610,3150), (-6450,3150))[1:]
east = road(200, (-3490,3030), (-3490,3240), (-3110,3550), (-3050,3840),
            (-3310,4180), (-3250,4560), (-3250,4750))
river = road(125, (-1650,4750), (-1650,4900), (-1880,5120), (-1870,5390),
             (-1510,5730), (-1460,5900), (-1650,6060), (-1650,6350), (-1775,6350))
south = road(185, (-3250,8150), (-3250,8320), (-3620,8590), (-3600,8840),
             (-3890,8980), (-4130,9420), (-4470,9550), (-4850,9550))
changes = {"North shelf":north, "West fields":west,
           "East fields":east, "River fields":river, "South return":south}
retired = [ways["row_1_1"][:17], ways["row_2_1"], ways["col_-2_2"][:17],
           ways["col_-1_2"], ways["col_-2_2"][ways["col_-2_2"].index(-3250+8150j):],
           ways["row_6_1"][ways["row_6_1"].index(-4850+9550j):]]
# Keep the bridge and college approach on their existing line.
retained = [ways["row_1_1"][16:], ways["col_-2_2"][16:ways["col_-2_2"].index(-3250+8150j)+1],
            ways["row_6_1"][:ways["row_6_1"].index(-4850+9550j)+1]]
fixed = ["row_3_1","row_4_1","row_5_1","col_-6_1","col_-5_1","col_-4_2",
         "col_-3_1","col_-3_2"]
# Crown and hollow stations along each run. Half-cosine blend to the field.
rolls = {"West fields":[(460,3.8),(1150,-3.3),(2200,4.2),(2780,-3.5),(3490,3.4)],
         "East fields":[(420,3.6),(1080,-3.5),(1640,3.2)],
         "River fields":[(430,3.3),(1210,-2.2)],
         "South return":[(480,3.5),(1190,-3.3),(1870,3.5)]}


def distance(run):
    s = [0.]
    for a,b in zip(run,run[1:]):
        s.append(s[-1]+abs(b-a))
    return s


stations = {id(run): distance(run) for run in changes.values()}


def sample(run, s):
    from bisect import bisect_right
    d = stations[id(run)]
    i = min(len(d)-2, max(0,bisect_right(d,s)-1))
    return run[i]+(run[i+1]-run[i])*(s-d[i])/(d[i+1]-d[i])


def roll(name,s):
    return sum(h*(1+math.cos(math.pi*(s-c)/200))/2
               for c,h in rolls.get(name,[]) if abs(s-c)<200)


def font(size,bold=False):
    family = "Arial Bold" if bold else "Arial"
    for base in (Path("/System/Library/Fonts/Supplemental"), Path(".")):
        if (base/(family+".ttf")).exists():
            return ImageFont.truetype(str(base/(family+".ttf")),size)
    return ImageFont.truetype("DejaVuSans"+("-Bold" if bold else "")+".ttf",size)


def label(d,xy,text,size=24,color=ink,bold=False,anchor="lm",halo=0):
    d.text(xy,text,font=font(size,bold),fill=color,anchor=anchor,
           stroke_width=halo,stroke_fill=paper)


def survey():
    sites = [complex(*c["at"])*100 for c in data["cells"] if c["at"][0]<-10 and c["at"][1]>0]
    for name,run in changes.items():
        d = distance(run)
        h = [height(p)+roll(name,s) for p,s in zip(run,d)]
        grade = max(abs(b-a)/(t-s) for a,b,s,t in zip(h,h[1:],d,d[1:]))
        print(name, round(d[-1]), "peak grade",round(100*grade,2))
        assert all(max(abs((p-q).real),abs((p-q).imag))>=60 for p in run
                   for q in sites)
        for c,v in rolls.get(name,[]):
            p = sample(run,c)
            print(round(p.real),round(p.imag),v)
        assert grade<.06
        if name!="North shelf":
            levels = [height(sample(run,s))+roll(name,s) for s in range(int(d[-1]))]
            acceleration = max(abs(levels[i-8]+levels[i+8]-2*levels[i])*14**2/64
                               for i in range(8,len(levels)-8))
            print("vertical acceleration",round(acceleration,3))
            assert acceleration<1
        assert all(abs(p-q)>40 for p in run for w in data["earthworks"]
                   if w["name"] in ("oxgate_bigriver","oxgate_arm_north","oxgate_water")
                   for q in (complex(*v[:2]) for v in w["levels"][0]["line"]))
        assert all(c+200<d[-1] for c,v in rolls.get(name,[]))
    assert west[0] in ways["col_-6_1"] and west[-1] in ways["col_-4_2"]
    assert south[-1] in ways["col_-3_2"] and south[0] in ways["col_-2_2"]
    assert -8050+3450j in ways["col_-5_1"] and -8050+3450j in west
    assert north[-1] in ways["col_-5_1"] and east[-1] in ways["row_3_1"]
    assert river[0] in ways["row_3_1"] and river[-1] in ways["row_4_1"]
    assert ways["row_4_1"][-3] == river[-1]
    assert east[-1] == retained[1][0] and south[0] == retained[1][-1]
    assert south[-1] == retained[2][-1]
    assert north[-1] == retained[0][0]


if __name__ == "__main__":
    survey()

def map_sheet():
    sheet = Image.new("RGB",(2640,1790),paper)
    pen = ImageDraw.Draw(sheet)
    label(pen,(62,65),"Oxgate  /  Country roads",54,ink,True)
    label(pen,(2575,65),"SOUTH-WEST     •     1 JAN 2027     /     "+("BUILT" if built else "PLAN"),23,gray,True,"rm")
    scale = .132
    def xy(p):
        return round((p.real+10300)*scale), round((p.imag-100)*scale)

    def line(run,color,width):
        d.line([xy(p) for p in run],color,width,joint="curve")

    def poly(points,color):
        d.polygon([xy(complex(*p[:2])) for p in points],color)

    def box(p,side,color):
        d.rectangle([xy(p-side*(1+1j)),xy(p+side*(1+1j))],color)

    base = Image.new("RGB",(1230,1340))
    d = ImageDraw.Draw(base)
    # Relief and field boundaries, using the survey's height grid.
    for j in range(0,1340,3):
        for i in range(0,1230,3):
            p = complex(i/scale-10300,j/scale+100)
            h = height(p)
            shade = max(-10,min(10,(height(p-40-40j)-h)*6))
            tint = max(0,min(1,h/34))
            color = tuple(round(a+(b-a)*tint+shade) for a,b in
                          zip((209,224,202),(234,221,183)))
            d.rectangle((i,j,i+2,j+2),color)
    for w in data["earthworks"]:
        if w["name"] in ("oxgate_arm_north","oxgate_bigriver","oxgate_water",
                         "oxgate_arm_mouth","oxgate_gorge","oxgate_arm_slope"):
            poly(w["levels"][0]["line"],water)
    for w in data["waters"]:
        for x,z in w["cells"]:
            box(complex(x,z)*100,50,water)
    for r in data["rivers"]:
        line([complex(*p[:2]) for p in r["run"]],water,8)
    for cell in data["cells"]:
        box(complex(*cell["at"])*100,50,fill)
    for a,b,*_ in data["roads"]:
        line([complex(*a)*100-50-50j,complex(*b)*100-50-50j],gray,2)
    for w in data["ways"]:
        name = w["name"]
        if name in fixed or name.startswith(("row_","col_")) and w["kind"]=="country":
            continue
        line(ways[name],ink if w["kind"]=="motorway" else gray,
             11 if w["kind"]=="motorway" else 3)
    for x,z in [(-7100,4750),(-4100,4750),(-6450,4300),(-8050,5300),
                (-3250,5250),(-1900,6350),(-8300,7950)]:
        p = complex(x,z)
        a = 160 if z in (4750,6350,7950) else 160j
        line([p-a,p+a],paper,13)
        line([p-a,p+a],ink,6)
    if built:
        actual = json.loads((HERE.parents[2] / map_path).read_text())
    for proposed,left in [(False,62),(True,1348)]:
        if built and proposed:
            panel = base.copy()
            d = ImageDraw.Draw(panel)
            for w in actual["ways"]:
                if w["kind"] != "country":
                    continue
                lane = w.get("lane_width",3.5)
                color = fast if lane==4.25 else "#f0b343" if lane>3.5 else gray
                if w["speed"]==13.4:
                    color = slow
                line([complex(*p[:2]) for p in w["run"]],color,7 if lane>3.5 else 5)
            for name,p in [("West fields",-8770+2500j),("East fields",-4010+3700j),
                           ("River fields",-2370+5060j),("Boat launch",-3960+9240j),
                           ("Truck road",-5620+4460j),("State highway",-6050+2230j),
                           ("Oxgate",-6940+7410j),("West Ox",-9230+7350j)]:
                label(d,xy(p),name,24,ink,True,"mm",4)
            label(d,xy(-5970+2520j),"x = −6450",20,ink,False,"mm",3)
            d.line([(33,72),(33,26)],ink,4)
            d.polygon([(33,19),(22,42),(44,42)],ink)
            label(d,(33,89),"N",20,ink,True,"mm")
            d.line([(34,1290),(166,1290)],ink,4)
            label(d,(100,1269),"1 km",21,ink,True,"mm",2)
            sheet.paste(panel,(left,179))
            label(pen,(left,139),"Built on the branch",34,slow,True)
            continue
        panel = base.copy()
        d = ImageDraw.Draw(panel)
        for name in fixed:
            run = ways[name][:-2] if proposed and name=="row_4_1" else ways[name]
            line(run,fast if proposed else gray,7 if proposed else 5)
        if proposed:
            for run in retired+[ways["row_4_1"][-3:]]:
                for a,b in zip(run,run[1:]):
                    for k in range(0,round(abs(b-a)),100):
                        line([a+unit(b-a)*k,a+unit(b-a)*min(k+48,abs(b-a))],"#bd735f",3)
            for run,color in zip(retained,[fast,slow,slow]):
                line(run,color,7 if color==fast else 5)
            for name,run in changes.items():
                line(run,fast if name=="North shelf" else slow,7 if name=="North shelf" else 5)
                for center,v in rolls.get(name,[]):
                    x,y = xy(sample(run,center))
                    d.ellipse((x-11,y-11,x+11,y+11),"#b05b1e" if v>0 else "#745097",paper,2)
                    label(d,(x,y+1),"+" if v>0 else "−",18,"white",True,"mm")
            for name,p in [("North shelf",-8880+1200j),("West fields",-8770+2500j),
                           ("East fields",-4010+3700j),("River fields",-2370+5060j),
                           ("South return",-4100+8550j)]:
                label(d,xy(p),name,23,fast if name=="North shelf" else slow,True,"mm",4)
        else:
            for run in retired+retained:
                line(run,gray,5)
        # Town street limits and two approaches to the state route.
        for name,lo,hi in [("col_-4_2",5900,9550),("col_-5_1",5900,9550),
                           ("col_-3_2",7550,9550),("col_-2_2",7550,8150)]:
            line([p for p in ways[name] if lo<=p.imag<=hi],gray,5)
        for p in [(-8050+6350j,-5650+6350j),(-8050+7950j,-3250+7950j),
                  (-8050+9550j,-4850+9550j)]:
            line(p,gray,5)
        for name,p in [("West Ox",-9230+7350j),("Oxgate",-6940+7410j),
                       ("College",-2790+7270j),("Truck road",-5620+4460j),
                       ("Wend River",-1650+2600j),("State highway",-6050+2230j)]:
            label(d,xy(p),name,25,ink,True,"mm",4)
        label(d,xy(-5970+2520j),"x = −6450",20,ink,False,"mm",3)
        if proposed:
            line([-5650+6350j,-5250+6350j],"#f0b343",7)
            for p in [-6450+5500j,-8050+5500j,-4850+7250j,-3250+7250j]:
                line([p-200j,p+200j],"#f0b343",7)
        d.line([(33,72),(33,26)],ink,4)
        d.polygon([(33,19),(22,42),(44,42)],ink)
        label(d,(33,89),"N",20,ink,True,"mm")
        x,y=34,1290
        d.line([(x,y),(x+132,y)],ink,4)
        for dx in (0,132):
            d.line([(x+dx,y-8),(x+dx,y+8)],ink,3)
        label(d,(x+66,y-21),"1 km",21,ink,True,"mm",2)
        sheet.paste(panel,(left,179))
        label(pen,(left,139),"Today" if not proposed else "Proposed",34,ink if not proposed else slow,True)
    if built:
        for x,c,s in [(62,fast,"Fast   4.25 m lanes  +  1.5 m shoulders"),
                      (785,slow,"Slow   3.5 m lanes  +  0.3 m edges"),
                      (1430,gray,"Existing widths"),(1970,"#f0b343","Town approach")]:
            pen.line([(x,1578),(x+52,1578)],c,7)
            label(pen,(x+68,1578),s,24,ink,True)
        label(pen,(62,1644),"The truck road stays direct. Both roads still reach the boat ramp at (−3250, 9550).",28,ink,True)
        label(pen,(62,1714),"Blue sections narrow at bridge approaches. Gold marks the intermediate widths into town.",24,gray)
        sheet.save(HERE/"as_built.png")
        return
    for x,c,s in [(62,fast,"Fast   4.25 m lanes  +  1.5 m shoulders"),
                  (785,slow,"Slow   3.5 m lanes  +  0.3 m edges"),
                  (1430,gray,"Town streets"),(1770,"#f0b343","Town taper"),
                  (2120,"#bd735f","Old line removed")]:
        pen.line([(x,1578),(x+52,1578)],c,7)
        label(pen,(x+68,1578),s,24,ink,True)
    for x,c,s,t in [(62,"#b05b1e","+","Raise ground"),(378,"#745097","−","Lower ground")]:
        pen.ellipse((x,1625,x+30,1655),c)
        label(pen,(x+15,1641),s,23,"white",True,"mm")
        label(pen,(x+45,1641),t,24)
    label(pen,(785,1641),"Each rise or hollow blends into 400 × 440 m of field.  See the plan for heights.",24)
    pen.line([(62,1690),(2578,1690)],"#bdbdb3",2)
    label(pen,(62,1734),"The truck road keeps its direct line.  The south return swings inland before the water’s edge.",28,ink,True)
    sheet.save(HERE/"today_and_proposed.png")


if __name__ == "__main__":
    map_sheet()

def seat(name,station):
    run = changes[name]
    wide = name=="North shelf"
    lane, shoulder = (4.25,1.5) if wide else (3.5,.3)
    end = distance(run)[-1]
    heading = unit(sample(run,station+1)-sample(run,station-1))
    from functools import lru_cache
    @lru_cache(None)
    def point(s,x):
        return sample(run,s)+1j*unit(sample(run,s+1)-sample(run,s-1))*x
    @lru_cache(None)
    def level(s):
        return height(sample(run,s))+roll(name,s)
    eye = point(station,lane/2)
    y = level(station)+1.2
    grade = (level(station+2)-level(station-2))/4
    width, height_px = 1800, 1000
    focal = width/2/math.tan(math.radians(37.5))
    horizon = 433+grade*focal
    canvas = Image.new("RGB",(width,height_px))
    pen = ImageDraw.Draw(canvas)
    rng = random.Random(35 if wide else 13)
    for j in range(510):
        t = min(1,j/460)
        pen.line((0,j,width,j),tuple(round(a+(b-a)*t) for a,b in
                 zip((99,160,200),(245,238,211))))
    for x,z,r in [(230,137,180),(1450,172,215),(1140,82,80),(620,240,93)]:
        for i in range(22):
            a,b = x+rng.uniform(-r,r),z+rng.uniform(-15,15)
            w = rng.uniform(35,100)
            pen.ellipse((a-w,b-w*.21,a+w,b+w*.21),"#e8edf0")
    for j in range(3):
        ridge = [(x,round(horizon-36+15*j+13*math.sin(x/145+j)+
                           rng.uniform(-2,2))) for x in range(0,width+1,10)]
        pen.polygon(ridge+[(width,1000),(0,1000)],["#96a89c","#7b9275","#667f53"][j])
    def project(p,h):
        delta = (p-eye)/heading
        depth = max(.2,delta.real)
        return (round(width/2+delta.imag*focal/depth),round(horizon+(y-h)*focal/depth))
    def at(s,x,h=0):
        return project(point(s,x),level(s)+h)
    def strip(a,b,x1,x2,color):
        pen.polygon([at(a,x1),at(a,x2),at(b,x2),at(b,x1)],color)
    def tree(s,x):
        px,py = at(s,x)
        top = at(s,x,rng.uniform(7,15))[1]
        size = py-top
        pen.line((px,py,px,top+size*.36),"#564835",max(1,round(size*.04)))
        for i in range(22):
            r = rng.uniform(.10,.21)*size
            u = px + rng.uniform(-.23,.23)*size
            v = top + rng.uniform(.15,.62)*size
            pen.ellipse((u-r,v-r,u+r,v+r),rng.choice(["#486343","#526f3a","#789146","#395738"]))
    # Draw distant fields in world coordinates. The near road and its banks
    # are drawn back to front to let the crest hide the pavement beyond it.
    for k in range(50):
        x = rng.randrange(-120,1920)
        b = round(horizon+rng.uniform(-13,9))
        r = rng.randint(5,19)
        pen.ellipse((x-r,b-r*2,x+r,b),rng.choice(["#4d704f","#507140","#566a42"]))
    edge = lane+shoulder
    for s in range(int(min(end-station,900)),1,-1):
        a,b = station+s-1,station+s
        if (point(a,0)-eye).real*heading.real+(point(a,0)-eye).imag*heading.imag < 1:
            continue
        # Cross sections extend into the next field. Their outer edges
        # follow the natural land as the crown feathers out.
        for sign in (-1,1):
            for j in range(4):
                x1,x2 = [edge,8,18,44,120][j:j+2]
                corners = []
                for u,x in ((a,x1),(a,x2),(b,x2),(b,x1)):
                    p = point(u,sign*x)
                    h = level(u) if x<=8 else height(p)+roll(name,u)*max(0,1-(x/220)**2)
                    corners.append(project(p,h))
                color = ["#99a65b","#7c914a","#afaf62","#b8af64"][j]
                pen.polygon(corners,color)
            if s%6==0:
                x = sign*9
                pen.line([at(a,x),at(a,x,1.05)],"#604d33",max(1,round(110/s)))
            for h in (.4,.83):
                pen.line([at(a,sign*9,h),at(b,sign*9,h)],"#756a4b",1)
            if s%57==0 and sign==1:
                x = 17
                pen.line([at(a,x),at(a,x,8)],"#524332",max(1,round(180/s)))
                pen.line([at(a,x-1.3,7.8),at(a,x+1.3,7.8)],"#524332",max(1,round(95/s)))
            if s%83==0 or s%109==0:
                tree(a,sign*rng.uniform(21,35))
        strip(a,b,-edge,edge,"#626568")
        for sign in (-1,1):
            strip(a,b,sign*(lane-.12),sign*lane,"#eeeae1" if wide else "#b6b1a4")
            if wide:
                strip(a,b,sign*(edge-.16),sign*edge,"#86857a")
        for x in (-.14,.14):
            if wide or s%12<5:
                strip(a,b,x-.057,x+.057,"#f6cc58")
    # Road details and the driver’s position on the height profile.
    pen.rectangle((0,894,1800,1000),ink)
    label(pen,(48,947),name+"    /    "+("Fast" if wide else "Slow"),40,"white",True)
    label(pen,(1750,948),("4.25 m lanes   •   1.5 m shoulders" if wide else
                          "3.5 m lanes   •   0.3 m edges   •   30 mph"),27,"white",False,"rm")
    # Profile across the entire road, vertically exaggerated for legibility.
    if not wide:
        points = [(round(570+555*s/end), round(971-4*(level(s)-12))) for s in range(0,int(end),5)]
        pen.line(points,"#a3c7a2",3)
        px = round(570+555*station/end)
        pen.ellipse((px-6,965-4*(level(station)-12),px+6,977-4*(level(station)-12)),"#f6cc58")
    canvas.save(HERE/("seat_fast.png" if wide else "seat_slow.png"))


if __name__ == "__main__" and not built:
    seat("North shelf",135)
    seat("West fields",2340)
