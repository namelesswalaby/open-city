"""FOB Toadhop supply detail, truck 17. python3 art/build.py west_ox_utility_vehicle
Blender -Y is the nose. The sedan's breakable parts ride on army_truck running gear.
Add -- --preview to the direct Blender invocation for the scale plate.
"""
import json
import math
import os
import sys

import bpy
import mathutils

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
import oc_painter as op

ROOT = os.path.dirname(HERE)
NAME = "west_ox_utility_vehicle"
DATA = os.path.join(HERE, "data")
PNG = os.path.join(DATA, NAME + "_sheet.png")
BODY, ROOF, PLAIN = 1., .5, 0.
op.GUTTER = 4
sheet = op.Sheet(512, 512, ss=3, seed=117)
ink, iron, cream, yellow = "#191f21", "#424942", "#eee9c9", "#edb836"


def patch(label, w, h, color, wear=.07):
    r = sheet.place(w, h, 1, 1, name=label)
    r.fill(color)
    r.mottle(.12, .08, wear)
    return r


def rect(r, color, *bounds):
    r.fill(color, r.box(*bounds))


def stamp(r, text, y, h, color=cream):
    r.letters(text, .5, y, h, color, serif=False, squeeze=.8)


steel = patch("enamel", 40, 40, "#e4e4dc")
rubber = patch("rubber", 32, 32, ink)
rail = patch("phosphate", 32, 32, iron)
window = patch("distant glass", 24, 24, "#354850")
cloth = patch("seat", 48, 48, "#525545", .16)
for x in (.12, .88):
    cloth.raised(x-.04, 0, x+.04, 1, .018)
door = patch("door", 112, 96, "#e1e0d6")
door.raised(.01, .01, .99, .99, .018)
door.raised(.08, .15, .92, .71, .025, sunk=True)
door.shade(op.ramp(door.Y, .45, 0), "#80603b", .45)
for x in (.015, .985):
    rect(door, iron, x-.009, 0, x+.009, 1)
for y in (.21, .78):
    rect(door, "#92958b", 0, y, .094, y+.08)
    door.raised(0, y, .094, y+.08, .014)
rect(door, ink, .665, .79, .905, .89)
rect(door, "#868981", .68, .845, .89, .874)
door.drip(.79, .78, .24, .06)
badge = patch("pool stencil", 104, 64, "#394438")
stamp(badge, "FOB", .68, .19)
stamp(badge, "TOADHOP", .42, .18)
stamp(badge, "17", .065, .28, yellow)
for x in (.1, .72):
    rect(badge, yellow, x, .15, x+.18, .22)
canvas = patch("waxed duck", 152, 96, "#898461", .16)
for x in (.055, .5, .945):
    for d in (-1, 1):
        canvas.shade(canvas.line(x, .14, x+.13*d, .65, .03, .04), "#312d21", .5)
        canvas.light(canvas.line(x, .1, x+.15*d, .58, .02, .04), cream, .29)
    rect(canvas, "#454736", x-.02, 0, x+.02, 1)
    rect(canvas, "#aea680", x-.012, .17, x+.009, 1)
    rect(canvas, ink, x-.033, .07, x+.033, .17)
    canvas.raised(x-.033, .07, x+.033, .17, .012)
canvas.raised(.005, .02, .995, .97, .015)
canvas.shade(op.ramp(canvas.Y, .38, 0), ink, .47)
fly = patch("roll flap", 136, 80, "#716f52", .15)
for x in (.1, .9):
    rect(fly, iron, x-.02, 0, x+.02, 1)
for y in (.1, .8):
    fly.raised(.1, y, .9, y+.05, .012)
stamp(fly, "SUPPLY", .34, .19)
grille = patch("radiator", 160, 64, "#535945")
rect(grille, ink, .21, .09, .79, .94)
for i in range(6):
    y = .14+i*.13
    rect(grille, "#676e60", .23, y, .77, y+.055)
    grille.raised(.23, y, .77, y+.055, .017)
for x in (.11, .89):
    rect(grille, ink, x-.095, .33, x+.095, .89)
    rect(grille, "#e68a23", x-.068, .16, x+.068, .25)
for x in (.34, .66):
    rect(grille, ink, x-.016, .09, x+.016, .93)
bonnet = patch("pressed hood", 120, 104, "#ecebe3")
for x in (.18, .82):
    bonnet.raised(x-.075, .09, x+.075, .96, .013)
    for i in range(6):
        y = .61+i*.05
        rect(bonnet, iron, x-.059, y, x+.059, y+.021)
gate = patch("drop gate", 144, 56, "#d4d5ca")
for x in (.05, .28, .51, .74):
    gate.raised(x, .18, x+.2, .81, .025, sunk=True)
rect(gate, ink, .42, .79, .58, .93)
bumper = patch("recovery bar", 168, 32, "#3a3e39")
for x in (.07, .82):
    for i in range(3):
        u = x + i*.04
        bumper.fill(yellow, bumper.poly([(u,.2),(u+.021,.2),(u+.044,.8),(u+.023,.8)]))
    rect(bumper, ink, x+.013, .38, x+.108, .59)
rect(bumper, ink, .404, .1, .596, .9)
bumper.letters("WO 17", .5, .26, .47, cream, thick=.033, thin=.025, squeeze=.093, gap=.014, serif=False)
wheel = patch("split rim", 136, 136, "#26282a", .18)
for radius, color in [(.47, "#141719"), (.455, "#292a29"), (.356, "#161819"),
                      (.319, "#a3a58e"), (.298, "#353933"), (.258, "#787d61"),
                      (.135, ink), (.102, "#999980"), (.075, iron)]:
    wheel.fill(color, wheel.oval(.5, .5, radius, radius))
for count, radius, size, color in [(32,.48,.028,ink),(8,.213,.038,ink),(8,.12,.016,cream)]:
    for i in range(count):
        a = math.tau*i/count+math.pi/2
        wheel.fill(color, wheel.oval(.5+radius*math.sin(a), .5+radius*math.cos(a), size, size))
wheel.shade(op.ramp(wheel.noise(.08,.08), .4,.8), "#755e46", .42)
tread = patch("lugs", 48, 40, "#323433")
for x in (.1, .6):
    for y in (0, 1):
        tread.fill(ink, tread.line(x,y,x+.23,.5,.13))
head = patch("beam", 64, 40, "#bbbba8")
tail = patch("stop", 40, 64, "#922c23")
for r, color in [(head,"#fff6d5"), (tail,"#fb4930")]:
    for x in (.25,.75):
        r.fill(color, r.oval(x,.5,.21,.41))
        r.fill("#ffffff", r.oval(x,.57,.12,.24), .48)
    for i in range(10):
        rect(r, "#777668", .1*i, 0, .1*i+.009, 1)
marker = patch("reflective stripe", 48, 16, iron)
for x in (.03,.36,.69):
    marker.fill(yellow,marker.poly([(x,.12),(x+.18,.12),(x+.29,.88),(x+.11,.88)]))
dash = patch("instruments", 112, 32, "#303432")
for x in (.63,.72,.81):
    dash.fill(ink, dash.oval(x,.54,.044,.21))
    dash.fill(cream, dash.line(x,.53,x+.016,.68,.015))
for x in (.1,.29,.48,.92):
    rect(dash, ink, x-.05,.42,x+.05,.66)
# Painting coordinates above are fractions. Record physical sizes for the guide.
for tile,w,h in [(badge,.58,.35),(canvas,1.39,.87),(fly,1.88,.97),(grille,1.9,.75),
                 (gate,1.46,.64),(wheel,.8,.8),(door,1,.73),(bonnet,1.9,1.4)]:
    tile.mw,tile.mh = w,h
sheet.save(PNG)

# Corner colours, UVs and local pivots follow sedan_painted.Panel.
def spot(r, mx, my):
    """A place in a piece, in its metres, to a UV."""
    x, y, _, _ = r.uv(mx*r.mw, my*r.mh, mx*r.mw, my*r.mh)
    return (x / r.sheet.w, 1 - y / r.sheet.h)


class Panel:
    """One part: faces by corners in world metres, each with its own picture, role and tint."""

    def __init__(self, name, origin, parent=None):
        self.name, self.origin, self.parent = name, origin, parent
        self.verts, self.index, self.faces = [], {}, []

    def _v(self, p):
        k = tuple(round(c, 4) for c in p)
        if k not in self.index:
            self.index[k] = len(self.verts)
            self.verts.append(p)
        return self.index[k]

    def face(self, pts, out, uvs, role="paint", tint=PLAIN, shade=1.0):
        """pts in order round the face; out: roughly which way it looks."""
        n = mathutils.Vector()
        for a, b in zip(pts, list(pts[1:]) + [pts[0]]):
            n += mathutils.Vector(a).cross(mathutils.Vector(b))
        if n.length < 1e-9:
            return
        if n.dot(mathutils.Vector(out)) < 0:
            pts, uvs = pts[::-1], uvs[::-1]
        ids = [self._v(p) for p in pts]
        keep = [i for i in range(len(ids)) if ids[i] != ids[i - 1]]
        if len(keep) > 2:
            self.faces.append(([ids[i] for i in keep], [uvs[i] for i in keep], role, tint, shade))

    def finish(self, mats):
        me = bpy.data.meshes.new(self.name)
        o = self.origin
        me.from_pydata([[p[i] - o[i] for i in range(3)] for p in self.verts], [], [f[0] for f in self.faces])
        roles = [r for r in ("paint", "fittings", "glass", "headlight", "taillight") if any(f[2] == r for f in self.faces)]
        for r in roles:
            me.materials.append(mats[r])
        uv, col = me.uv_layers.new(name="UVMap"), me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        k = 0
        for poly, (ids, uvs, role, tint, shade) in zip(me.polygons, self.faces):
            poly.material_index, poly.use_smooth = roles.index(role), True
            for i in range(len(ids)):
                uv.data[k].uv = uvs[i]
                col.data[k].color = (shade, shade, shade, tint)
                k += 1
        me.color_attributes.active_color = col
        me.set_sharp_from_angle(angle=math.radians(36))
        self.obj = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(self.obj)
        base = self.parent.origin if self.parent else (0, 0, 0)
        self.obj.location = [o[i] - base[i] for i in range(3)]
        if self.parent:
            self.obj.parent = self.parent.obj
        m = self.obj.modifiers.new("tri", "TRIANGULATE")
        m.keep_custom_normals = True

    def draw(self, q, normal, tile, tint=PLAIN, role="paint", uv=None, shade=1.):
        coords = uv or [(0,0),(1,0),(1,1),(0,1)]
        self.face(q, normal, [spot(tile, u, v) for u, v in coords], role, tint, shade)

    def side(self, x, a, b, z, h, tile, tint=PLAIN, **kw):
        self.draw([(x,a,z),(x,b,z),(x,b,h),(x,a,h)], (x,0,0), tile, tint, **kw)

    def end(self, y, a, b, z, h, tile, tint=PLAIN, **kw):
        self.draw([(a,y,z),(b,y,z),(b,y,h),(a,y,h)], (0,y,0), tile, tint, **kw)

    def box(self, x, X, a, b, z, h, tile, tint=PLAIN, skip="", skins=None):
        x, X = sorted((x,X))
        a, b = sorted((a,b))
        for key, n, q in [
            ("l",(1,0,0),[(X,a,z),(X,b,z),(X,b,h),(X,a,h)]),
            ("r",(-1,0,0),[(x,a,z),(x,b,z),(x,b,h),(x,a,h)]),
            ("f",(0,-1,0),[(x,a,z),(X,a,z),(X,a,h),(x,a,h)]),
            ("b",(0,1,0),[(X,b,z),(x,b,z),(x,b,h),(X,b,h)]),
            ("u",(0,0,1),[(x,a,h),(X,a,h),(X,b,h),(x,b,h)]),
            ("d",(0,0,-1),[(x,a,z),(X,a,z),(X,b,z),(x,b,z)])]:
            if key not in skip:
                self.draw(q,n,*(skins or {}).get(key,(tile,tint)),shade=.52 if key=="d" else 1.)


def cover(p, far):
    # Folded shoulders over the bows. The rear flap sits above the drop gate.
    path = [(-.94,1.15),(-.89,1.9),(-.66,2.12),(.66,2.12),(.89,1.9),(.94,1.15)]
    for i, ((x,z),(X,h)) in enumerate(zip(path,path[1:])):
        p.draw([(x,1.04,z),(x,2.43,z),(X,2.43,h),(X,1.04,h)],
               (x+X,0,2 if i in (1,2,3) else 0), canvas,
               uv=[(0,1),(1,1),(1,0),(0,0)] if i>2 else None)
    for y,d in [(1.04,-1),(2.43,1)]:
        p.draw([(x,y,z) for x,z in path], (0,d,0), fly if d>0 else rail,
               uv=[(.5-x/1.88,(z-1.15)/.97) for x,z in path])
    if not far:
        p.box(-.947,.947,1.04,2.43,1.12,1.155,rail,skip="u")
        p.box(-.78,.78,2.43,2.485,1.18,1.26,cloth,skip="f")


def tyre(p, s, y, far):
    count = 8 if far else 14
    def ring(x, r):
        return [(s*x, y+r*math.cos(math.tau*i/count+math.pi/2), .4+r*math.sin(math.tau*i/count+math.pi/2)) for i in range(count)]
    face = ring(1.005, .4 if far else .36)
    p.draw(face,(s,0,0),wheel,uv=[(.5+(v-y)/.8,.5+(z-.4)/.8) for x,v,z in face])
    if far:
        return
    outer, inner = ring(.966,.4), ring(.69,.4)
    for i in range(count):
        j = (i+1)%count
        n = (0,outer[i][1]-y,outer[i][2]-.4)
        p.draw([face[i],face[j],outer[j],outer[i]],(s,*n[1:]),rubber)
        p.draw([outer[i],outer[j],inner[j],inner[i]],n,tread)
    p.draw(inner,(-s,0,0),rubber,uv=[(.5,.5)]*count)


def arch(p, s, y):
    # Five facets leave the tyre room to steer. Return the lip into the well.
    path = [(-.5,.4),(-.46,.68),(-.29,.89),(.29,.89),(.46,.68),(.5,.4)]
    for a,b in zip(path,path[1:]):
        u,z = a
        v,h = b
        p.draw([(.95*s,y+u,z),(.95*s,y+v,h),(.95*s,y+v,1.15),(.95*s,y+u,1.15)],(s,0,0),steel,BODY)
        def lip(x, k):
            return [(s*x,y+t*k,.4+(w-.4)*k) for t,w in (a,b)]
        n = (0,u+v,z+h-.8)
        p.draw(lip(.95,1.15)+lip(1.04,1)[::-1],(s,n[1],n[2]),rail)
        p.draw(lip(.655,1)+lip(1.04,1)[::-1],(0,-n[1],-n[2]),rubber)
    a,b = (-2.45,-2.05) if y<0 else (2.05,2.45)
    p.side(s*.95,a,b,.4,1.15,steel,BODY)
    p.side(s*.953,a+.035,b-.035,.965,1.055,marker)


def cab_door(p, s, a, b, front, far):
    p.side(s*.95,a,b,.46,1.19,door,BODY)
    if front:
        u,v = (a+.22,a+.8) if s>0 else (a+.8,a+.22)
        p.side(s*.954,u,v,.62,.97,badge)
    # Outer frame and four inset window corners in the same inclined plane.
    def pt(y,z):
        return (s*(.95-.11*(z-1.19)/.69),y,z)
    q = [pt(a,1.19),pt(b,1.19),pt(b,1.88),pt(a+(.33 if front else 0),1.88)]
    if far:
        p.draw(q,(s,0,0),window)
        return
    glass = [pt(a+.091,1.25),pt(b-.05,1.25),pt(b-.05,1.825),pt(a+(.36 if front else .06),1.825)]
    p.draw(glass,(s,0,0),window,role="glass")
    for i in range(4):
        p.draw([q[i-1],q[i],glass[i],glass[i-1]],(s,0,0),steel,BODY)
    p.box(s*.95,s*.886,a,b,.46,1.19,rail,skip="l" if s>0 else "r")
    if front:
        p.box(s*.94,s*1.14,a+.14,a+.26,1.28,1.45,rail,skins={"b":(window,PLAIN)})


def build(far=False):
    body = Panel(NAME+"_far" if far else "chassis",(0,0,0) if far else (0,0,.32))
    parts = [body]

    def joint(name, at):
        if far:
            return body
        parts.append(Panel(name,at,body))
        return parts[-1]

    cover(body,far)
    for s,side in [(1,"l"),(-1,"r")]:
        for e,y,a,b in [("f",-1.55,-1.05,-.045),("r",1.55,-.045,1.0)]:
            tyre(joint("wheel_"+e+side,(s*.84,y,.4)),s,y,far)
            cab_door(joint("door_"+e+side,(s*.95,a,.78)),s,a,b,e=="f",far)
            if not far:
                arch(body,s,y)
    if far:
        body.draw([(-.95,-1.05,1.19),(.95,-1.05,1.19),(.84,-.72,1.88),(-.84,-.72,1.88)],
                  (0,-1,1),window)
        body.box(-.942,.942,-2.45,2.45,.4,1.19,steel,BODY,skip="u",
                 skins={"f":(grille,PLAIN),"b":(gate,BODY)})
        body.box(-.85,.85,-.76,1.02,1.88,1.96,steel,ROOF,skip="d")
        body.draw([(-.942,-2.45,1.19),(.942,-2.45,1.19),(.942,-1.05,1.19),(-.942,-1.05,1.19)],
                  (0,0,1),bonnet,BODY)
        for s in (-1,1):
            body.end(-2.456,s*.59,s*.89,.69,1.02,head)
            body.end(2.456,s*.76,s*.92,.66,1.04,tail)
        body.end(-2.46,-.99,.99,.34,.58,bumper)
        body.end(2.46,.99,-.99,.34,.58,bumper)
        return parts

    body.box(-.655,.655,-2.45,2.45,.32,.46,rubber,skip="u")
    body.box(-.88,.88,-1.05,1.04,.36,.46,rail)
    body.box(-.95,.95,-2.45,-2.12,.4,1.15,rail,skip="lrf")
    body.end(-2.45,-.95,.95,.4,1.15,grille)
    body.box(-.655,.655,-2.12,-1.05,.45,1.08,rubber,skip="df")
    body.box(-.45,.45,-1.95,-1.26,1.08,1.15,rail,skip="d",skins={"u":(grille,PLAIN)})
    body.box(-.92,.92,-1.05,-.97,.46,1.19,rail,skip="d")
    body.box(-.947,.947,1,1.05,.4,1.19,rail,skip="d")
    body.box(-.655,.655,1.05,2.36,.45,.94,rail,skip="dfu")
    body.end(2.36,-.73,.73,.94,1.12,rail)
    hood = joint("bonnet",(0,-1.05,1.19))
    hood.box(-.95,.95,-2.45,-1.05,1.15,1.19,steel,BODY,skins={"u":(bonnet,BODY)})
    lid = joint("boot",(0,2.4,.57))
    lid.box(-.73,.73,2.36,2.45,.48,1.12,steel,BODY,skins={"b":(gate,BODY)})
    lid.end(2.455,.3,-.3,.64,.96,badge)
    for d,e in [(-1,"f"),(1,"r")]:
        bar = joint("bumper_"+e,(0,d*2.45,.48))
        bar.box(-1,1,d*2.39,d*2.56,.34,.58,rail,skip="f" if d>0 else "b",
                skins={"f" if d<0 else "b":(bumper,PLAIN)})
    for s,n in [(1,"l"),(-1,"r")]:
        body.box(s*.73,s*.95,2.36,2.45,.4,1.12,rail,skip="lf" if s>0 else "rf")
        for d,name,x,X,z,h,tile in [(-1,"headlight",.59,.89,.69,1.02,head),(1,"taillight",.76,.92,.66,1.04,tail)]:
            lamp = joint(name+"_"+n,(s*(x+X)/2,d*2.45,(z+h)/2))
            lamp.end(d*2.456,s*x,s*X,z,h,tile,role=name)
        body.box(s*.88,s*1.045,-.99,.99,.32,.4,rail)
        body.box(s*.77,s*.835,.95,1.025,1.19,1.88,steel,BODY,skip="ud")
        body.box(s*.77,s*.832,-.085,-.01,.46,1.88,rail,skip="ud")
        for y in (-1.55,1.55):
            body.box(s*.655,s*.95,y-.48,y+.48,.91,1.15,rubber,skip="lur")
            body.box(s*.63,s*.69,y-.5,y+.5,.4,.92,rubber,skip="dur" if s>0 else "dul")
        for y in (-.18,.69):
            body.box(s*.18,s*.73,y-.46,y,.46,.8,cloth,skip="d")
            body.box(s*.18,s*.73,y-.06,y+.07,.8,1.36,cloth,skip="d")
    body.box(-.87,.87,-.99,-.71,.91,1.18,rail,skip="f",skins={"b":(dash,PLAIN)})
    body.box(-.875,.875,-.8,1.035,1.88,1.96,steel,ROOF,skins={"d":(cloth,PLAIN)})
    screen = joint("windscreen",(0,-1.05,1.19))
    screen.draw([(-.87,-1.05,1.19),(.87,-1.05,1.19),(.77,-.72,1.88),(-.77,-.72,1.88)],
                (0,-1,1),window,role="glass")
    for s in (-1,1):
        body.draw([(s*.87,-1.05,1.19),(s*.95,-1.05,1.19),(s*.84,-.72,1.88),(s*.77,-.72,1.88)],
                  (0,-1,1),steel,BODY)
    joint("rear_window",(0,1,1.19)).end(1,-.8,.8,1.19,1.88,window,role="glass")
    # The driver brings a moving wheel. Vehicle hides this one while occupied.
    parked = joint("steering_wheel",(.4,-.55,1.09))
    parked.box(.37,.43,-.72,-.55,1.05,1.125,rubber,skip="f")
    for i in range(8):
        a,b = math.tau*i/8,math.tau*(i+1)/8
        parked.draw([(.4+r*math.cos(t),-.55-.06*math.sin(t),1.09+r*math.sin(t))
                   for t,r in [(a,.175),(b,.175),(b,.146),(a,.146)]],(0,1,1),rubber)
    parked.draw([(.242,-.542,1.07),(.558,-.542,1.07),(.558,-.542,1.11),(.242,-.542,1.11)],(0,1,0),rubber)
    return parts


def write(far):
    oc.reset()
    parts = build(far)
    image = bpy.data.images.load(PNG)
    image.name = NAME+"_sheet"
    mats = {k:op.painted_material(k,image) for k in ("paint","headlight","taillight")}
    mats["glass"] = oc.mat("glass","#658595",rough=.15)
    for p in parts:
        p.finish(mats)
    name = NAME + ("_far" if far else "")
    rec = op.export_painted(name,ROOT,"FOB Toadhop supply truck. 3.10 m wheelbase, 1.68 m track, 0.40 m tyres.")
    rec["parts"] = [dict(name=p.name, hangs_from=p.parent.name if p.parent else None,
                         joint_m=list(p.origin), triangles=sum(len(f[0])-2 for f in p.faces),
                         roles=[m.name for m in p.obj.data.materials]) for p in parts]
    rec["size_m"] = [round(max(v)-min(v),3) for v in zip(*(q for p in parts for q in p.verts))]
    rec["tint_mask"] = "paint alpha 1 body, 0.5 roof, 0 untinted"
    with open(os.path.join(DATA,name+".json"),"w",encoding="utf-8") as f:
        json.dump(rec,f,indent=2)
    return parts,mats


write(True)
near, materials = write(False)


def preview():
    # Apply the game's two tints only after export. Show both LODs at the same scale.
    scene = bpy.context.scene
    far = build(True)
    far[0].finish(materials)
    for parts,x,angle in [(near,-3.05,50),(far,3.05,230)]:
        parts[0].obj.location.x = x
        parts[0].obj.rotation_euler.z = math.radians(angle)
        for p in parts:
            colors = p.obj.data.color_attributes["Color"]
            for poly in p.obj.data.polygons:
                _,_,role,mask,shade = p.faces[poly.index]
                color = {PLAIN:"#ffffff",BODY:"#838b66",ROOF:"#aba786"}[mask]
                for k in poly.loop_indices:
                    colors.data[k].color = (*[oc._linear(c)*shade for c in op.rgb(color)],1.)
    for role,mat in materials.items():
        nodes = mat.node_tree.nodes
        bs = nodes["Principled BSDF"]
        if role == "glass":
            bs.inputs["Transmission Weight"].default_value = .78
            bs.inputs["IOR"].default_value = 1.12
            continue
        mix = nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 1
        attr = nodes.new("ShaderNodeVertexColor")
        attr.layer_name = "Color"
        link = mat.node_tree.links.new
        link(attr.outputs[0],mix.inputs[1])
        link(next(n for n in nodes if n.type=="TEX_IMAGE").outputs[0],mix.inputs[2])
        link(mix.outputs[0],bs.inputs["Base Color"])

    # Anonymous survey mannequin. Head reaches exactly 1.80 m.
    def limb(a,b,r,t,color):
        v = mathutils.Vector(b)-mathutils.Vector(a)
        bpy.ops.mesh.primitive_cone_add(vertices=10,radius1=r,radius2=t,depth=v.length,
                                       location=mathutils.Vector(a)+v/2)
        ob = bpy.context.object
        ob.rotation_euler = v.to_track_quat("Z","Y").to_euler()
        ob.data.materials.append(oc.mat(color,color))

    for d in (-1,1):
        limb((d*.15,0,0),(d*.15,-.04,.12),.086,.078,"#292c2e")
        limb((d*.15,0,.09),(d*.125,-.025,.53),.068,.085,"#414950")
        limb((d*.125,-.025,.49),(d*.094,0,.94),.084,.106,"#414950")
        limb((d*.19,0,1.44),(d*.26,.01,1.14),.082,.064,"#d59643")
        limb((d*.26,.01,1.15),(d*.275,-.085,.91),.064,.047,"#d59643")
        limb((d*.275,-.085,.93),(d*.275,-.1,.8),.048,.04,"#292c2e")
    limb((0,0,.86),(0,0,1.04),.182,.154,"#414950")
    limb((0,0,1),(0,0,1.45),.156,.218,"#d59643")
    limb((0,0,1.45),(0,0,1.54),.218,.084,"#d59643")
    limb((0,0,1.52),(0,0,1.61),.074,.068,"#414950")
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,location=(0,-.015,1.68))
    bpy.context.object.scale = (.093,.105,.12)
    bpy.context.object.data.materials.append(oc.mat("head","#c1b9a8"))
    bpy.ops.mesh.primitive_plane_add(size=200)
    bpy.context.object.data.materials.append(oc.mat("ground","#a1a29b"))
    scene.world = bpy.data.worlds.new("day")
    scene.world.color = (.68,.75,.84)
    bpy.ops.object.light_add(type="SUN",location=(3,-5,6))
    sun = bpy.context.object
    sun.data.energy = 3.2
    sun.data.angle = .15
    sun.rotation_euler = (-sun.location).to_track_quat("-Z","Y").to_euler()
    bpy.ops.object.camera_add(location=(0,-16,5.7))
    cam = scene.camera = bpy.context.object
    cam.rotation_euler = (mathutils.Vector((0,0,1))-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.type,cam.data.ortho_scale = "ORTHO",12.2
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.render.resolution_x,scene.render.resolution_y = 1920,660
    scene.render.resolution_percentage = 100
    scene.render.filepath = os.path.join(ROOT,".test","preview_utility_vehicle.png")
    bpy.ops.render.render(write_still=True)


if "--preview" in sys.argv:
    preview()
