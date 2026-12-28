"""Toadhop supply tender 27. Build with python3 art/build.py army_utility.

Metres, nose at -Y. The rack sits behind the light bridge so a crew can
lash the wheel flat and slide the fuel can out over the right-hand rail.
"""
import json
import math
import os
import sys

import bmesh
import bpy

sys.dont_write_bytecode = True

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
import oc_painter as op

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "art", "data")
SHEET = os.path.join(DATA, "army_utility_sheet.png")
BODY, ROOF, PLAIN = 1.0, .5, 0.0
op.GUTTER = 4
oc.reset()
paint = oc.mat("enamel", "#626d51")
roof = oc.mat("roof", "#424e4b")
steel = oc.mat("steel", "#778174", rough=0.65)
trim = oc.mat("trim", "#252d30")
tyre = oc.mat("tyre", "#191d20")
glass = oc.mat("glass", "#809fa8", rough=0.17)
cloth = oc.mat("seat", "#494d40")
ivory = oc.mat("stencil", "#dadab8")
amber = oc.mat("amber", "#f39a39")
white = oc.mat("lens", "#eefffa")
red = oc.mat("stop", "#bf3026")
parts = []


def part(name, joint, parent=None):
    p = oc.Part(name, joint, parent)
    parts.append(p)
    return p


axle, radius, belt, top = 1.54, .42, 1.11, 1.70
body = part("chassis", (0, 0, .37))
body.box((0, 0, .49), (1.34, 4.36, .24), trim)
body.box((0, 0, .54), (1.88, 2.04, .22), roof, {"top": trim})
# Full-depth dark wheel wells, a recessed engine and a load shelf behind the seats.
body.box((0, -1.59, .79), (1.36, 1.26, .45), trim)
body.box((0, 1.59, .79), (1.36, 1.26, .52), roof, {"top": trim})
body.box((0, -.915, .86), (1.78, .28, .44), trim)
body.box((0, 1.11, .85), (1.74, .16, .42), trim)
for x in (-.44, .44):
    for y in (-.29, .71):
        oc.front_seat(body, (x, y, 1.015), cloth, width=.54)
oc.binnacle(body, (.44, -.29, 1.015), 1.10, trim, ivory)
body.box((0, .67, 1.675), (1.79, 2.99, .07), roof)
body.prism((0, .66, 1.71, 1.78, 2.95), (0, .66, 1.745, 1.66, 2.86), paint)

hood = part("bonnet", (0, -1, belt), body)
hood.loft((-2.22, .973, 1.03, .89), (-1.005, 1.03, belt, .91), paint)
hood.loft((-2.09, 1.03, 1.05, .31), (-1.19, 1.095, 1.132, .41), roof)
screen = part("windscreen", (0, -1, belt), body)
screen.prism((0, -1, belt, 1.82, .035), (0, -.77, 1.65, 1.66, .035), glass)
rear = part("rear_window", (0, 2.13, 1.64), body)
rear.prism((0, 2.195, belt, 1.54, .035), (0, 2.13, 1.65, 1.5, .035), glass)
gate = part("tailgate", (0, 2.2, .61), body)
gate.box((0, 2.195, .84), (1.53, .10, .54), paint)
gate.box((0, 2.251, .95), (.52, .036, .086), trim)
gate.box((0, 2.25, .757), (.35, .015, .115), ivory)

for side, suffix in ((1, "l"), (-1, "r")):
    for y, upper, depth in [(-1, -.77, .085), (.01, .01, .085), (1, 1, .095), (2.14, 2.07, .16)]:
        body.prism((side*.923, y, belt, .105, depth), (side*.84, upper, 1.66, .094, depth), roof)
    body.prism((side*.916, 1.55, belt, .045, 1.06), (side*.84, 1.52, 1.65, .04, 1), glass)
    body.box((side*.95, 0, .408), (.19, 1.97, .096), trim, {"top": steel})
    for end, a in (("f", -axle), ("r", axle)):
        # Angular brows cut right through the wings. The sill stops short of each tyre.
        arch = [(a+dy, h) for dy, h in [(-.51, .38), (-.51, .66), (-.286, .916),
                                        (.286, .916), (.51, .66), (.51, .38)]]
        left, right = (-2.215, -1.01) if a < 0 else (1.01, 2.215)
        wing = [(left, .38)] + arch + [(right, .38), (right, belt), (left, 1.03 if a < 0 else belt)]
        body.plate(side*.98, wing, .318, paint, side, inner=trim)
        rim = [(a+(y-a)*1.085, z+(.055 if z > .40 else 0)) for y, z in arch]
        body.plate(side*1.052, arch+rim[::-1], .113, roof, side)
        centre = (side*.902, a, radius)
        wheel = part("wheel_"+end+suffix, centre, body)
        wheel.wheel(centre, radius, .29, tyre, steel, sides=16, hub_radius=.233, outer=side)
        wheel.disc((side*1.05, a, radius), .106, .027, trim, axis="x", sides=8, cap=steel)
    for end, y0, y1, upper in (("f", -.997, .002, -.723), ("r", .016, 1, .058)):
        door = part("door_"+end+suffix, (side*.95, y0, .68), body)
        mid = (y0+y1)/2
        door.box((side*.948, mid, .79), (.064, y1-y0, .64), paint, {"bottom": trim})
        door.prism((side*.926, mid, belt, .035, y1-y0-.074),
                   (side*.84, (upper+y1-.036)/2, 1.65, .035, y1-.036-upper), glass)
        door.box((side*.987, mid, .535), (.02, y1-y0-.022, .077), roof)
        door.box((side*.995, y1-.16, 1.003), (.034, .193, .05), trim)
        if end == "f":
            door.box((side*1.001, y0+.107, 1.197), (.164, .088, .135), trim, {"back": glass})
            door.box((side*.984, mid, .814), (.008, .38, .28), ivory)
        else:
            door.box((side*.985, mid, .86), (.014, .696, .059), roof)
    head = part("headlight_"+suffix, (side*.698, -2.22, .837), body)
    head.box((side*.708, -2.229, .835), (.497, .07, .237), trim)
    head.box((side*.675, -2.269, .878), (.35, .023, .072), white)
    head.box((side*.52, -2.269, .785), (.04, .024, .116), white)
    head.box((side*.908, -2.266, .834), (.061, .027, .151), amber)
    tail = part("taillight_"+suffix, (side*.872, 2.22, .858), body)
    tail.box((side*.872, 2.227, .858), (.156, .057, .41), trim)
    tail.box((side*.872, 2.259, .927), (.109, .024, .209), red)
    tail.box((side*.872, 2.259, .755), (.109, .024, .064), amber)

body.box((0, -2.221, .764), (.936, .054, .414), trim)
for z in (.70, .80, .90):
    body.box((0, -2.25, z), (.785, .042, .036), roof)
for end, sign in (("f", -1), ("r", 1)):
    bar = part("bumper_"+end, (0, sign*2.22, .495), body)
    bar.prism((0, sign*2.237, .367, 1.77, .17), (0, sign*2.242, .62, 2.016, .215), trim)
    bar.box((0, sign*2.327, .495), (.91, .054, .138), steel)
    for x in (-.723, .723):
        bar.box((x, sign*2.29, .55), (.147, .138, .241), roof)
    if end == "r":
        # Upturned recovery hook under the bumper.
        bar.plate(0.046, [(2.12, .45), (2.12, .29), (2.38, .29), (2.41, .39),
                          (2.35, .39), (2.33, .35), (2.21, .35), (2.21, .45)], .092, amber)

# Roof bridge carries the game's four emissive lenses. Cargo has its own damage parts.
body.box((0, -.59, 1.774), (1.46, .206, .068), trim)
for x in (-.759, .759):
    body.box((x, .886, 1.837), (.05, 1.85, .078), trim)
for y in (.01, .82, 1.76):
    body.box((0, y, 1.779), (1.56, .073, .072), trim)
spare = part("spare", (-.253, 1.214, 1.817), body)
spare.lathe((-.253, 1.214), [(1.81, .38), (1.855, .42), (2.032, .42), (2.073, .38),
                            (2.073, .235), (2.025, .21), (2.025, 0)], 16,
            [tyre, tyre, tyre, tyre, tyre, steel])
spare.box((-.253, 1.214, 2.08), (.068, .88, .019), roof)
can = part("jerrycan", (.431, 1.29, 1.81), body)
can.prism((.431, 1.29, 1.81, .353, .515), (.431, 1.29, 2.023, .328, .483), paint)
can.box((.431, 1.555, 1.927), (.215, .09, .071), trim)
can.disc((.533, 1.49, 2.035), .052, .041, amber, axis="z", sides=8)
for sign in (-1, 1):
    can.beam((.431-sign*.125, 1.10, 2.023), (.431+sign*.125, 1.43, 2.023), .031, .019, roof)
can.box((.431, 1.281, 1.931), (.373, .047, .232), trim)


# Paint the pressed metal, fittings and lamp reflectors into one vehicle-only atlas.
sheet = op.Sheet(512, 512, seed=27, base="#dadbcf")


def patch(name, w, h, colour, width=1, height=1, grain=.035):
    r = sheet.place(w, h, width, height, name=name)
    r.fill(colour)
    r.mottle(width*.12, height*.17, grain, warm=False)
    return r


flank = patch("side from nose to tail", 488, 88, "#f5f4ed", 4.5, .8)
Y, Z = flank.X-2.25, flank.Y+.33
flank.shade(1-op.ramp(Z, .36, .71), "#726c66", .7)
flank.shade(op.ramp(Z, .82, .91)*(1-op.ramp(Z, .91, .95)), "#878883", .43)
flank.light((abs(Z-.949) < .012)*1., "#ffffff", .85)
flank.shade((abs(Z-.927) < .012)*1., "#606261", .67)
for seam in (-1, .01, 1.005):
    flank.shade(1-op.ramp(abs(Y-seam), .009, .034), "#202728", .92)
for a in (-axle, axle):
    d = ((Y-a)**2+(Z-radius)**2)**.5
    flank.shade((1-op.ramp(d, .51, .81))*flank.noise(.05, .07), "#6e5136", .86)
    for j in range(14):
        x = a+2.25+flank.rng.uniform(-.69, .69)
        h = flank.rng.uniform(.01, .41)
        flank.shade(flank.line(x, h, x+.05, h+.018, .009), "#86735e", .8)
for x in (1.33, 2.35):
    for h in (.343, .637):
        flank.fill("#4d5250", flank.box(x, h, x+.096, h+.04))
        flank.fill("#c6c6bf", flank.box(x, h+.029, x+.096, h+.037))
        flank.fill("#202526", flank.oval(x+.06, h+.018, .009, .009))
flank.shade((1-op.ramp(Z+.16*flank.noise(.24, .13), .48, .72))*flank.noise(.04, .04), "#997650", .73)

deck = patch("bonnet and roof", 200, 144, "#e3e5df", 2, 1.3)
for x in (.24, 1.76):
    deck.shade(deck.line(x, .06, x, 1.26, .033, .025), "#646864", .6)
    deck.light(deck.line(x+.024, .06, x+.024, 1.26, .018), "#ffffff")
    for i in range(7):
        y = .95+.032*i
        deck.fill("#353b3a", deck.box(x-.122, y, x+.122, y+.017))
rubber = patch("all terrain tread", 72, 56, "#292b2d", grain=.11)
for j in range(6):
    for x, dx in ((0, .46), (1, -.46)):
        rubber.fill("#101416", rubber.line(x, j/6, x+dx, j/6+.106, .045))
hub = patch("pressed wheel", 120, 120, "#292b2a", grain=.08)
for rad, colour in ((.464, "#15191b"), (.436, "#333635"), (.311, "#171b1c"), (.285, "#82887e"),
                    (.263, "#343f40"), (.238, "#636e64"), (.129, "#303535"), (.096, "#788379")):
    hub.fill(colour, hub.oval(.5, .5, rad, rad))
for i in range(8):
    t = math.tau*i/8
    for r, size, colour in ((.192, .038, "#161d1f"), (.106, .013, "#c5c6ac")):
        hub.fill(colour, hub.oval(.5+r*math.cos(t), .5+r*math.sin(t), size, size))
mark = patch("broken stencil 27", 88, 64, "#363e37", grain=.06)
for x, h in ((.09, .83), (.09, .46), (.09, .105), (.555, .83)):
    mark.fill("#faf6d4", mark.box(x, h, x+.346, h+.091))
for x, h in ((.36, .566), (.09, .21), (.825, .566)):
    mark.fill("#faf6d4", mark.box(x, h, x+.076, h+.246))
mark.fill("#faf6d4", mark.line(.861, .49, .692, .132, .083))
mark.shade(mark.noise(.04, .03), "#6d6753", .55)
fixtures = {}
for token, colour in ((trim, "#292f32"), (steel, "#839089"), (amber, "#e9a230"), (cloth, "#505549"),
                      (paint, "#eeefe9"), (roof, "#dee1dd"), (ivory, "#ede7cd"), (glass, "#436372")):
    r = patch(token.name, 56, 48, colour, grain=.09 if token == cloth else .05)
    r.shade(1-op.ramp(r.Y, 0, .32), "#484544", .42)
    if token == cloth:
        for j in range(5):
            r.fill("#343c38", r.box(.12, .14+j*.17, .88, .166+j*.17), .65)
    fixtures[token] = r
for token, colour in ((white, "#dceceb"), (red, "#ce3034")):
    r = patch(token.name, 88, 48, colour)
    for i in range(11):
        r.shade(r.box(i/11, 0, i/11+.024, 1), "#3d3338", .47)
    r.light(r.oval(.52, .61, .385, .234), "#fff6de", .63)
    fixtures[token] = r
sheet.save(SHEET)


def finish(p, mats, far):
    # Round the panel edges before projection. Keep the door cuts and axles fixed.
    bm = p.bm
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if not far:
        for e in bm.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle() < math.radians(37)
        edges = [e for e in bm.edges if e.calc_length() > .49 and not e.smooth
                 and p.slots[e.link_faces[0].material_index] in (paint, roof)
                 and abs(e.verts[0].co.z-e.verts[1].co.z) < .18]
        if edges:
            bmesh.ops.bevel(bm, geom=edges, offset=.023, segments=2, affect="EDGES", clamp_overlap=True)
    # Roll both ends in plan and soften the shoulder above the waist crease.
    if not p.name.startswith("wheel"):
        for v in bm.verts:
            x, y, z = [v.co[i]+p.origin[i] for i in range(3)]
            v.co.y -= math.copysign(.115*max(0, (abs(y)-1.74)/.62)*x**4, y)
            v.co.x -= x*(.087*max(0, (abs(y)-1.83)/.55)**2 + .028*max(0, 1-abs(z-1.11)/.20))
    p.finish()
    mesh = p.mesh
    faces = [p.slots[f.material_index] for f in mesh.polygons]
    mesh.materials.clear()
    uv = mesh.uv_layers.new(name="UVMap")
    col = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    roles = []
    for f, token in zip(mesh.polygons, faces):
        role = "paint" if far else {glass: "glass", white: "headlight", red: "taillight"}.get(token, "paint")
        if role not in roles:
            roles.append(role)
            mesh.materials.append(mats[role])
        f.material_index = roles.index(role)
        alpha = {paint: BODY, roof: ROOF}.get(token, PLAIN)
        normal = f.normal
        axis = max(range(3), key=lambda i: abs(normal[i]))
        shade = .94 if axis != 2 else (1 if normal.z > 0 else .61)
        for k in f.loop_indices:
            local = mesh.vertices[mesh.loops[k].vertex_index].co
            x, y, z = [local[i]+p.origin[i] for i in range(3)]
            r = fixtures.get(token, rubber)
            u, v = ((y, z), (x, z), (x, y))[axis]
            u, v = .5+.19*u, .14+.37*v
            if token == paint and axis == 0 and z < 1.14:
                r, u, v = flank, y+2.25, z-.33
            elif token in (paint, roof) and axis == 2 and z > 1 and (p.name == "bonnet" or z > 1.65):
                r, u, v = deck, x+1, (y+2.25 if y < -.9 else (y+.84)*.42)
            elif token == ivory and abs(x) > .9 and axis == 0:
                r, u, v = mark, .5+math.copysign(1, x)*(y+.4975)/.38, .5+(z-.814)/.28
            elif token in (white, red):
                u = (abs(x)-.48)/.39 if token == white else (abs(x)-.81)/.124
                v = (z-.72)/.20 if token == white else (z-.81)/.23
            elif p.name.startswith("wheel") or (far and token == tyre):
                if axis == 0 or abs(normal.x) > .42:
                    r, u, v = hub, .5+(y-math.copysign(axle, y))/.84, .5+(z-radius)/.84
                else:
                    u, v = .5+(abs(x)-.902)/.29, .5+(y-math.copysign(axle, y)+z-radius)*1.4
            elif token == cloth:
                u, v = .5+(x-math.copysign(.44, x))/.54, (z-.85)/.68
            a, b, _, _ = r.uv(u, v, u, v)
            uv.data[k].uv = a/sheet.w, 1-b/sheet.h
            col.data[k].color = (shade, shade, shade, alpha)
    mesh.color_attributes.active_color = col
    mesh.update()


def write(name, panels, far=False):
    image = bpy.data.images.load(SHEET)
    image.name = "army_utility_sheet"
    mats = {"glass": glass}
    for role in ("paint", "headlight", "taillight"):
        mats[role] = op.painted_material(role, image)
        mats[role].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .83 if role == "paint" else .24
    for p in panels:
        finish(p, mats, far)
    rec = op.export_painted(name, ROOT, "Supply tender 27. " + ("Distant shell." if far else "Four doors and removable roof cargo."))
    points = [p.obj.matrix_world @ v.co for p in panels for v in p.mesh.vertices]
    rec["size_m"] = [round(max(v[i] for v in points)-min(v[i] for v in points), 3) for i in range(3)]
    rec["tint_mask"] = "paint alpha 1 body, 0.5 roof, 0 untinted"
    rec["parts"] = [dict(name=p.name, hangs_from=p.parent.name if p.parent else None, joint_m=p.origin,
                         triangles=len(p.mesh.polygons), roles=[m.name for m in p.mesh.materials]) for p in panels]
    with open(os.path.join(DATA, name+".json"), "w", encoding="utf-8") as out:
        json.dump(rec, out, indent=2)


write("army_utility", parts)
for p in parts:
    bpy.data.objects.remove(p.obj, do_unlink=True)
far = oc.Part("army_utility_far")
far.loft((-2.33, .37, 1.02, .95), (-1, .37, belt, 1), paint, {"front": trim})
far.box((0, .65, .74), (1.98, 3.3, .74), paint)
far.prism((0, .60, belt, 1.84, 3.2), (0, .68, 1.66, 1.7, 2.91), glass)
far.box((0, .67, 1.7), (1.79, 3, .095), roof)
far.box((0, .885, 1.8), (1.55, 1.83, .108), trim)
far.box((0, -.59, 1.813), (1.38, .18, .15), white)
far.disc((-.253, 1.214, 1.951), .42, .24, trim, axis="z", sides=8)
far.box((.431, 1.29, 1.94), (.35, .52, .21), paint)
for s in (-1, 1):
    for a in (-axle, axle):
        far.disc((s*.902, a, radius), radius, .29, tyre, axis="x", sides=8)
    far.box((s*.68, -2.34, .845), (.39, .064, .129), white)
    far.box((s*.851, 2.31, .875), (.15, .06, .29), red)
write("army_utility_far", [far], True)
