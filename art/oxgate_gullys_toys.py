"""Gully's playable props. Run python3 art/build.py oxgate_gullys_toys.
Set OC_TOY_PREVIEWS=1 for painted views in .test/look. Game coordinates, front +Z.
The scripts supply collision, live text and screen. Hook stays behind on pickup.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
import oc_painter as paint

PREFIX = "oxgate_gullys_toys_"
INK, BLUE, RED, GOLD, BONE = "#111527", "#284991", "#ef4428", "#ffb638", "#ffedbc"


def swatches(sheet, colours):
    chips = []
    for colour in colours:
        r = sheet.place(16, 16, 1, 1, name="trim")
        r.fill(colour)
        r.mottle(.2, .2, .04)
        chips.append(r)
    return [r.uv() for r in chips]


def cabinet(sheet, far):
    """Cone Run. Screen and text are separate nodes supplied by arcade.gd."""
    # Sunset over a roadworks cone, like a screen-printed vinyl transfer.
    s = sheet.place(184, 480, .84, 2.13, name="roadworks")
    s.fill(BLUE)
    s.fill(INK, s.poly([(0, 0), (.84, 0), (.84, 1.68), (0, .68)]))
    s.fill(GOLD, s.oval(.39, 1.59, .305, .305))
    for i in range(7):
        y = 1.26 + i * .052
        s.fill(BLUE, s.box(.06, y, .72, y + .037 - i * .005))
    for i, c in enumerate([RED, GOLD, BONE]):
        x = .04 + i * .115
        s.fill(c, s.poly([(x, 0), (x+.085, 0), (.77, .98+i*.14), (.77, 1.08+i*.14)]))
    for y in [.12, .36, .6, .84]:
        s.fill(BONE, s.line(.055, y, .055, y+.12, .014))
    s.fill(INK, s.poly([(.09, .87), (.44, 1.53), (.51, 1.53), (.68, 1.01)]))
    s.fill(RED, s.poly([(.14, .9), (.45, 1.5), (.49, 1.51), (.64, 1.02)]))
    for x, y, w in [(.247, 1.10, .36), (.35, 1.30, .205)]:
        s.fill(BONE, s.poly([(x,y), (x+w,y+.08), (x+w-.02,y+.143), (x+.037,y+.07)]))
    s.fill(RED, s.line(.104, .91, .68, 1.044, .074))
    s.fill(INK, s.box(0, 0, .84, .07))
    s.mottle(.035, .06, .085)

    f = sheet.place(144, 304, .70, 1.54, name="glass and scoreboards")
    f.fill(INK)
    for y, h, c in [(.014,.484,GOLD), (.566,.638,"#8eacd3"), (1.346,.176,RED)]:
        f.fill(c, f.box(.012,y,.688,y+h))
        f.fill(INK, f.box(.018,y+.006,.682,y+h-.006))
    for x in [.066, .634]:
        for i in range(13):
            f.fill("#50638e", f.line(x-.02,.65+i*.04,x+.02,.65+i*.04,.014))
    f.fill("#492348", f.box(.023,1.357,.677,1.511))
    f.mottle(.04,.05,.035)

    d = sheet.place(120, 96, .70, .55, name="coin returns")
    d.fill(BLUE)
    for i in range(9):
        d.fill(GOLD if i%2 else RED, d.line(i*.09,.02,i*.09+.05,.09,.046))
    d.fill(INK, d.box(.16,.12,.54,.51))
    d.raised(.16,.12,.54,.51,.012)
    for x in [.27,.43]:
        d.fill(RED, d.box(x-.045,.33,x+.045,.468))
        d.fill(BONE, d.box(x-.026,.36,x+.026,.447))
        d.fill(INK, d.box(x-.009,.37,x+.009,.436))
        d.fill("#57627a", d.box(x-.05,.17,x+.05,.28))
        d.fill("#070910", d.box(x-.04,.18,x+.04,.25))
    d.mottle(.02,.013,.12)
    deck = sheet.place(144, 56, .7, .28, name="hand wear")
    deck.fill(BLUE)
    for x in [.10,.41,.50,.59]:
        deck.fill(INK, deck.oval(x,.14,.05,.05))
        deck.light(deck.oval(x,.07,.064,.05,.032), alpha=.2)
    deck.mottle(.02,.016,.14)
    dark, red, gold, cream = swatches(sheet, [INK, RED, GOLD, BONE])
    k = paint.Skin(sheet)
    # Two cheeks follow the kickboard, ledge and raked crown.
    profile = [(0,.32),(.44,.32),(.55,.48),(.60,.48),(.62,.398),
               (1.91,.398),(1.967,.42),(2.13,.385)]
    if far:
        profile = [(0,.32),(.60,.48),(.62,.398),(2.13,.398)]
    for a,b in [(-.375,-.35),(.35,.375)]:
        for (y,z),(v,w) in zip(profile,profile[1:]):
            for x in (a,b):
                pts = [(x,y,-.35),(x,y,z),(x,v,w),(x,v,-.35)]
                uv = [(s.uv()[0]+(p[2]+.35)*s.w/s.mw, s.uv()[1]-p[1]*s.h/s.mh) for p in pts]
                if x == b:
                    pts.reverse()
                    uv.reverse()
                k.quad_uv(pts,uv)
            k.quad([(a,y,z),(b,y,z),(b,v,w),(a,v,w)],gold)
    k.north(-.375,.375,0,2.13,-.35,dark)
    k.down(-.375,.375,-.35,.31,0,dark)
    k.south(-.35,.35,0,.48,.31,d.uv())
    k.box(-.35,.35,.48,.60,.30,.59,dark,sides="SEWD",uvs={"S":red})
    k.up(-.35,.35,.354,.59,.60,deck.uv())
    k.south(-.35,.35,.60,1.93,.354,f.uv(0,0,.7,1.33))
    if far:
        k.south(-.35,.35,1.93,2.13,.342,f.uv(0,1.34,.7,1.54))
        k.up(-.375,.375,-.35,.398,2.13,dark)
    else:
        # Opening x +/- .21, y 1.15..1.75. Quad lies 6 mm off the backing.
        for x in (-.245,.21):
            k.box(x,x+.035,1.15,1.75,.354,.391,dark,sides="SEW")
        for y in (1.12,1.75):
            k.box(-.245,.245,y,y+.03,.354,.391,dark,sides="SUD")
        k.quad([(-.35,1.93,.357),(.35,1.93,.357),(.35,2.13,.324),(-.35,2.13,.324)],f.uv(0,1.34,.7,1.54))
        k.up(-.375,.375,-.35,.324,2.13,dark)
        for x in (-.375,.35):
            k.up(x,x+.025,.324,.385,2.13,gold)
        k.down(-.35,.35,.354,.357,1.93,dark)
        k.box(-.261,-.239,.60,.672,.439,.461,cream,sides="NSEW")
        for x,y,r,c in [(-.25,.67,.038,red),(.06,.60,.032,red),(.15,.60,.032,gold),(.24,.60,.032,cream)]:
            button(k,x,y,r,c)
    return {"Cabinet":k}


def button(k,x,y,r,uv):
    def ring(h, scale):
        return [(x+r*scale*math.sin(i*math.pi/4), h, .45+r*scale*math.cos(i*math.pi/4)) for i in range(8)]
    a,b = ring(y,1),ring(y+(.055 if x<0 else .024),.81)
    for i in range(8):
        k.quad([a[i-1],a[i],b[i],b[i-1]],uv,.82)
    for i in (1,3,5):
        k.quad([b[0],b[i],b[i+1],b[i+2]],uv)


def guitar(sheet, far):
    """Acoustic and detachable Hook, both relative to the hand pivot."""
    # Centre of the neck is also the hand pivot. The hanger grips just under the nut.
    wood = sheet.place(312, 400, .4, .5, name="spruce")
    wood.fill("#b74f21")
    for y,w,h in [(.158,.181,.154),(.374,.145,.122)]:
        wood.fill("#ed9b42",wood.oval(.2,y,w,h,.04))
        wood.light(wood.oval(.2,y,w*.76,h*.81,.053),alpha=.37)
    wood.mottle(.004,.22,.13)
    wood.fill("#642923",wood.poly([(.256,.365),(.311,.376),(.338,.33),(.313,.21),(.263,.18),(.25,.23)]))
    for r,c in [(.068,INK),(.065,BONE),(.061,"#73321c"),(.057,GOLD),(.055,INK),(.052,BONE),(.049,"#190e15")]:
        wood.fill(c,wood.oval(.2,.308,r,r))
    wood.fill("#402021",wood.box(.116,.126,.284,.163))
    wood.fill(BONE,wood.line(.163,.154,.237,.154,.004))
    for i in range(6):
        wood.fill(BONE,wood.oval(.175+.01*i,.137,.003,.003))

    neck = sheet.place(48,464,.06,.635,name="rosewood")
    neck.fill("#3a2020")
    neck.mottle(.004,.08,.13)
    for i in range(21):
        y = .635 - .638*(1-2**(-i/12))
        neck.fill("#d8bb96",neck.box(0,y-.0025,.06,y))
        if i in (3,5,7,9,12,15,17):
            for x in ([.019,.041] if i==12 else [.03]):
                neck.fill(BONE,neck.oval(x,y+.009,.0038,.0038))
    head = sheet.place(56,88,.085,.133,name="peghead")
    head.fill("#59211c")
    head.fill(GOLD,head.poly([(.042,.084),(.027,.104),(.042,.123),(.057,.104)]))
    for x in [.019,.066]:
        for y in [.023,.049,.075]:
            head.fill(BONE,head.oval(x,y,.007,.007))
            head.fill(INK,head.oval(x,y,.003,.003))
    mahogany, ivory, wire, iron = swatches(sheet,["#7f321e",BONE,"#d5b787","#252431"])
    k = paint.Skin(sheet)
    sections = [(0,.048),(.041,.156),(.083,.188),(.14,.2),(.19,.192),
                (.235,.157),(.264,.132),(.291,.123),(.36,.159),(.407,.16),
                (.449,.139),(.481,.098),(.5,.045)]
    if far:
        sections = sections[::2]
    for (y,r),(v,t) in zip(sections,sections[1:]):
        a,b = y-.70,v-.70
        front = [(-r,a,.05),(r,a,.05),(t,b,.05),(-t,b,.05)]
        u0,w0,u1,w1 = wood.uv(.2-r,y,.2+r,v)
        l,_,h,_ = wood.uv(.2-t,y,.2+t,v)
        k.quad_uv(front,[(u0,w0),(u1,w0),(h,w1),(l,w1)])
        k.quad([(x,z,-.05) for x,z,_ in reversed(front)],mahogany)
        for sign in [-1,1]:
            x,j = sign*r,sign*t
            edge = .05 if far else .046
            k.quad([(x,a,-.05),(x,a,edge),(j,b,edge),(j,b,-.05)][::-sign],mahogany)
            if not far:
                k.quad([(x,a,.046),(x,a,.05),(j,b,.05),(j,b,.046)][::-sign],ivory)
    k.down(-.048,.048,-.05,.05,-.70,mahogany)
    k.up(-.045,.045,-.05,.05,-.20,mahogany)
    k.box(-.03,.03,-.2,.24,.014,.05,mahogany,sides="NEW")
    k.box(-.03,.03,-.292,.24,.05,.057,mahogany,sides="SEWUD",uvs={"S":neck.uv(0,.103,.06,.635)})
    k.box(-.0425,.0425,.24,.373,.016,.055,mahogany,uvs={"S":head.uv()})
    hook = paint.Skin(sheet)
    hook.box(-.072,.072,.162,.269,-.109,-.085,mahogany)
    if far:
        hook.box(-.051,.051,.22,.24,-.085,.014,iron,sides="EWUD")
    else:
        for sign in [-1,1]:
            x = sign*.042
            hook.box(x-.01,x+.01,.22,.24,-.085,.071,iron,sides="SEWUD")
            hook.box(x-.01,x+.01,.24,.261,.051,.071,iron,sides="NSEWU")
            for y in [.263,.289,.315]:
                x = sign*.052
                k.box(x-.01,x+.01,y-.007,y+.007,.028,.042,ivory,sides="NSUD"+("E" if sign>0 else "W"))
        for i in range(6):
            x = (i-2.5)*.01
            k.quad([(x-.0007,-.563,.059),(x+.0007,-.563,.059),
                    (x*.76+.0007,.24,.059),(x*.76-.0007,.24,.059)],wire)
    return {"Acoustic":k,"Hook":hook}


def preview(name, centre, scale):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = False
    scene.render.resolution_x, scene.render.resolution_y = 600, 840
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.color = (.16,.19,.24)
    target = Vector((0,0,centre))
    for p,power in [((-3,-4,5),540),((4,1,3),380)]:
        bpy.ops.object.light_add(type="AREA",location=p)
        light = bpy.context.object
        light.rotation_euler = (target-light.location).to_track_quat("-Z","Y").to_euler()
        light.data.energy,light.data.size = power,4
    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    cam.data.type,cam.data.ortho_scale = "ORTHO",scale
    for shot,offset in [("front",(0,-5,0)),("three_quarter",(3.6,-5,1.65))]:
        cam.location = target+Vector(offset)
        cam.rotation_euler = (-Vector(offset)).to_track_quat("-Z","Y").to_euler()
        scene.render.filepath = os.path.join(ROOT,".test","look",name+"_"+shot+".png")
        bpy.ops.render.render(write_still=True)


for kind, maker, centre, scale in [("arcade",cabinet,1.065,2.62),("guitar",guitar,-.164,1.23)]:
    for far in (False,True):
        oc.reset()
        name = PREFIX+kind
        sheet = paint.Sheet(512,512,ss=2,seed=111)
        parts = maker(sheet,far)
        png = os.path.join(HERE,"data",name+"_sheet.png")
        if not far:
            sheet.save(png, colours=0)
        for part,skin in parts.items():
            skin.bake(reach=.09,ground=(1,1),strength=.46,inset=.01)
            skin.make(part,png)
        rec = paint.export_painted(name+("_far" if far else ""),ROOT,maker.__doc__)
        assert rec["triangles_drawn"] <= (100 if far else 300)
        if not far and os.getenv("OC_TOY_PREVIEWS") == "1":
            preview(name,centre,scale)
