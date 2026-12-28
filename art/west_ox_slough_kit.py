"""West Ox river bottoms. Game coordinates in meters, +Z toward the viewer."""
import os
import sys
from math import cos, sin, tau

import bpy
import numpy as np
from mathutils import Vector

sys.dont_write_bytecode = True
ART = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ART, "lib"))
import oc_build as oc
import oc_painter as op
import oc_painter_signs as signs

BODY, ROOF, PLAIN = 1.0, .5, 0.0  # sedan_painted corner mask. An open boat has no roof.
UP = Vector((0, 1, 0))
SQUARE = [(0, 0), (1, 0), (1, 1), (0, 1)]


class Paint(dict):
    def __init__(self, size, seed):
        super().__init__()
        self.sheet = op.Sheet(*size, ss=2, seed=seed)

    def patch(self, key, w, h, color, width=1, height=1):
        r = self.sheet.place(w, h, width, height, name=key)
        r.fill(color)
        self[key] = r
        return r


def ring(center, radius, sides, turn=0, u=Vector((1, 0, 0)), v=Vector((0, 0, 1))):
    return [Vector(center) + radius * (u * cos(turn + tau*i/sides) + v * sin(turn + tau*i/sides))
            for i in range(sides)]


def middle(points):
    return sum(points, Vector()) / len(points)


class Model:
    """Flat faces with independent UVs. Only designated faces go into the solid."""
    def __init__(self, far):
        self.far = far
        self.faces = []
        self.solid = []

    def face(self, pts, out, key, hit=False, uv=None, shade=1):
        pts = list(map(Vector, pts))
        uv = uv or SQUARE[:len(pts)]
        if (pts[1] - pts[0]).cross(pts[2] - pts[0]).dot(Vector(out)) < 0:
            pts.reverse()
            uv = uv[::-1]
        if key:
            self.faces.append((pts, key, uv, shade))
        if hit and not self.far:
            self.solid.append(pts)

    def cap(self, row, normal, key, hit=False):
        n = len(row)
        coords = [(.5 + .48*cos(tau*i/n), .5 + .48*sin(tau*i/n)) for i in range(n)]
        for i in range(1, n-1):
            ids = (0, i, i+1)
            self.face([row[k] for k in ids], normal, key, hit, [coords[k] for k in ids])

    def band(self, a, b, key, hit=False, lo=0, hi=1, shade=1):
        center = (middle(a) + middle(b)) / 2
        for i in range(len(a)):
            j = (i+1) % len(a)
            pts = [a[i], a[j], b[j], b[i]]
            self.face(pts, middle(pts)-center, key, hit, [(0, lo), (1, lo), (1, hi), (0, hi)], shade)

    def stem(self, path, sides, key="bark", hit=False, end="cut"):
        rows = [ring((x, y, z), r, sides, .18 + i*.09) for i, (x, y, z, r) in enumerate(path)]
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            self.band(a, b, key, hit, shade=.78 if i == 0 else 1)
        self.cap(rows[-1], UP, end, hit)

    def stick(self, start, finish, r, tip=0, key="bark", sides=3, hit=False, cap="cut"):
        axis = (Vector(finish)-Vector(start)).normalized()
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        a = ring(start, r, sides, 0, u, v)
        if tip:
            b = ring(finish, tip, sides, 0, u, v)
            self.band(a, b, key, hit)
            self.cap(b, axis, cap, hit)
        else:
            for i in range(sides):
                j = (i+1) % sides
                self.face([a[i], a[j], finish], a[i]+a[j]-2*Vector(start), key, hit,
                          [(0, 0), (1, 0), (.5, 1)])

    def box(self, low, high, key, hit=False, front=None, top_uv=None):
        x, y, z = low
        X, Y, Z = high
        a, b = [[Vector((s, h, t)) for s, t in [(x, Z), (X, Z), (X, z), (x, z)]] for h in (y, Y)]
        self.face(a, -UP, key, hit, shade=.64)
        self.face(b, UP, key, hit, top_uv)
        for i in range(4):
            j = (i+1) % 4
            self.face([a[i], a[j], b[j], b[i]], a[i]+a[j]-2*middle(a),
                      front if i == 0 and front else key, hit)

    def finish(self, name, size, paint, png):
        # Fit the outermost tips, applying the identical transform to the collision.
        points = np.array([tuple(pt) for pts, *_ in self.faces for pt in pts])
        low, high = points.min(0), points.max(0)
        base = (low + high) * .5
        base[1] = low[1] if size[1] else 0
        scale = np.where(high > low, np.array(size) / np.maximum(high-low, 1e-6), 1)

        def mesh(label, polygons):
            verts, faces = [], []
            for pts in polygons:
                faces.append(list(range(len(verts), len(verts)+len(pts))))
                for pt in pts:
                    x, y, z = (np.array(pt) - base) * scale
                    verts.append((x, -z, y))
            data = bpy.data.meshes.new(label)
            data.from_pydata(verts, [], faces)
            data.update()
            obj = bpy.data.objects.new(label, data)
            bpy.context.scene.collection.objects.link(obj)
            return data

        data = mesh(name, [row[0] for row in self.faces])
        uv = data.uv_layers.new(name="UVMap")
        col = data.color_attributes.new("shade", "BYTE_COLOR", "CORNER")
        data.color_attributes.active_color = col
        masked = "hull" in paint
        for poly, (pts, key, coords, shade) in zip(data.polygons, self.faces):
            a, b, c, d = paint[key].uv()
            for i, (u, v), pt in zip(poly.loop_indices, coords, pts):
                uv.data[i].uv = ((a+(c-a)*u)/paint.sheet.w, 1-(b+(d-b)*v)/paint.sheet.h)
                value = shade * (.7 + .3*min(1, pt.y/.65)) if size[1] else shade
                alpha = BODY if not masked or key == "hull" else PLAIN
                col.data[i].color_srgb = (value, value, value, alpha)
        image = bpy.data.images.load(op.by_hand(png, (paint.sheet.w, paint.sheet.h)) or png)
        data.materials.append(op.painted_material("paint" if masked else "painted", image))
        if self.solid:
            mesh("solid-colonly", self.solid)


def build(name, size, sheet_size, paint, shape, seed):
    p = Paint(sheet_size, seed)
    paint(p)
    for far in (False, True):
        oc.reset()
        stem = name + ("_far" if far else "")
        png = os.path.join(ART, "data", stem + "_sheet.png")
        p.sheet.save(png, shrink=2 if far else 1)
        m = Model(far)
        shape(m)
        m.finish(stem, size, p, png)
        op.export_painted(stem, os.path.dirname(ART), shape.__doc__)


def timber(p, color="#897460"):
    r = p.patch("bark", 144, 224, color, .9, 1.4)
    grain = r.noise(.052, .48) + .2*r.noise(.023, .14)
    r.mottle(.1, .55, .29)
    r.fill("#3b322c", op.ramp(grain, .65, .83), .72)
    r.light(op.ramp(grain, .49, .58) * (grain < .61), "#f8d49b", .32)
    r.fill("#b9b7a0", op.ramp(r.noise(.09, .13), .61, .8), .7)
    r.shade(1-op.ramp(r.Y, 0, .24), "#424833", .23)
    r = p.patch("cut", 64, 64, "#cbab74")
    r.shade(np.sin(95*np.hypot(r.X-.45, r.Y-.53)) > .36, "#704323", .52)
    r.mottle(.11, .14, .2)


def snag_a(m):
    """Tall bleached snag with a split lightning crown and splayed roots."""
    m.stem([(0, 0, 0, .62), (-.04, 1.15, .02, .35), (.22, 4, .1, .26),
            (-.12, 6.55, 0, .18), (.12, 8.48, -.15, .1)], 4 if m.far else 6, hit=True)
    forks = [
        ((.16, 3.75, .1), (1.27, 4.75, .46), (1.5, 5.73, .64)),
        ((0, 5.4, .03), (-1.04, 6.22, -.3), (-1.5, 7.67, -.43)),
        ((-.06, 6.42, 0), (.02, 7.18, 1.14), (-.32, 8.45, 1.5)),
        ((.1, 4.75, .08), (.38, 5.55, -1.25), (.84, 6.37, -1.5))]
    for base, elbow, tip in forks:
        m.stick(base, elbow, .18, .085)
        m.stick(elbow, tip, .105)
    m.stick((.1, 8.25, -.14), (.27, 9, -.21), .11)
    if not m.far:
        for fork, tip in zip(forks, [(.8, 5.04, 1.3), (-1.26, 6.54, .55), (1.03, 7.9, 1.2)]):
            m.stick(fork[1], tip, .072)
        for i in range(6):
            m.stick((0, 1.32, 0), (1.14*cos(i), .025, 1.14*sin(i)), .28, hit=True)
        m.stick((.2, 2.8, 0), (-.58, 3.05, .32), .18, .085)


def snag_b(m):
    """Short storm-broken fork, heartwood exposed on the low side."""
    m.stem([(0, 0, 0, .46), (.14, 1.2, 0, .31), (-.18, 2.84, .1, .25),
            (-.76, 4.12, .31, .17), (-.88, 4.53, .42, .14)], 4 if m.far else 6, hit=True)
    m.stick((-.1, 2.6, .07), (.74, 4.34, -.22), .26, .145, sides=5, hit=True)
    m.stick((.74, 4.3, -.22), (.53, 5.83, -.41), .16, .075, sides=4)
    m.stick((.55, 5.5, -.4), (1, 6, -.43), .095)
    m.stick((-.53, 3.7, .3), (-.28, 4.7, 1), .135)
    m.stick((.7, 4.1, -.2), (.08, 4.9, -1), .125)
    m.stick((-.84, 4.37, .41), (-1, 5.08, .38), .1, key="cut")
    if not m.far:
        for i in range(5):
            m.stick((.06, 1.19, 0), (.92*cos(i*1.26), .014, .92*sin(i*1.26)), .23, hit=True)
        m.stick((.1, 1.64, 0), (.63, 1.83, .62), .17, .092)
        m.stick((.48, 3.9, -.14), (.95, 4.38, .65), .1, .038)




def leaves(r, palette, count, width, aspect):
    """Small strokes with a folded center. Clip each stroke to its own pixel box."""
    rng = r.rng
    for _ in range(count):
        x, y = rng.integers(r.nx), rng.integers(r.ny)
        a = rng.uniform(.55, 1.5)*width*r.sheet.ss
        b, t = a*aspect, rng.uniform(0, tau)
        left, top = max(0, x-int(a)-1), max(0, y-int(a)-1)
        patch = r.px[top:y+int(a)+2, left:x+int(a)+2]
        dy, dx = np.ogrid[top-y:top-y+patch.shape[0], left-x:left-x+patch.shape[1]]
        u, v = (dx*cos(t)+dy*sin(t))/a, (dy*cos(t)-dx*sin(t))/b
        mask = u*u+v*v < 1
        color = op.rgb(rng.choice(palette))
        patch[mask] = color
        patch[mask & (v > .04)] = color*.78
        patch[mask & (abs(v) < .075)] = color*.7 + .27


def brush(p):
    timber(p)
    r = p.patch("buttons", 216, 216, "#334832", 1.5, 1.5)
    leaves(r, ["#99a743", "#537443", "#849a4b", "#436843", "#b1b75d"], 790, 8, .44)
    for x, y in [(.26, .68), (1.04, 1.23), (.92, .94), (.52, .61), (1.31, .52)]:
        r.fill("#51482a", r.line(x-.12, y-.21, x, y, .012))
        r.fill("#be914a", r.oval(x, y, .054, .055))
        r.fill("#fff3b7", r.oval(x, y+.012, .051, .042))
        for i in range(12):
            r.fill("#fffad9", r.oval(x+.06*cos(i*.524), y+.06*sin(i*.524), .009, .009))
    r.shade(1-op.ramp(r.Y, .05, 1.12), "#24331e", .63)


def scrub(m):
    """Buttonbush clump. Pale round blooms above a thicket of flooded stems."""
    m.stem([(0, 0, 0, .33), (.02, 1.56, .02, .17)], 4, hit=True)
    lobes = [(0, 0, 2.4, 1.13), (-1.08, -.33, 1.95, .98), (1.11, .19, 2.05, .97),
             (.26, -1.12, 1.78, .92), (-.32, 1.03, 1.62, 1.04)]
    for i, (x, z, h, r) in enumerate(lobes):
        if i:
            m.stick((x*.24, 0, z*.24), (x, h-.51, z), .135, .058, hit=True)
        n = 4 if m.far else 6
        row = ring((x, h-.57, z), r*1.11, n, i*.41)
        bottom, top = Vector((x*.83, h-1.19, z*.88)), Vector((x+.19, h, z-.1))
        for j in range(n):
            a, b = row[j], row[(j+1) % n]
            m.face([a, b, top], UP, "buttons", uv=[(0, .3), (1, .3), (.48, 1)])
            m.face([a, b, bottom], -UP, "buttons", uv=[(0, .6), (1, .6), (.35, 0)], shade=.8)
    if not m.far:
        for x, z, h, r in lobes:
            m.stick((x*.49, 0, z*.44), (x-.34, h-.37, z+.23), .095)


def mat_paint(p):
    r = p.patch("fronds", 240, 240, "#3d653e", 6, 6)
    leaves(r, ["#9eba4e", "#83ae47", "#bfd562", "#729d47", "#bbcb61"], 7100, 2.5, .76)
    r.mottle(.56, .32, .41)
    r.fill("#204c3f", op.ramp(r.noise(.26, .2), .57, .79), .87)


def duckweed(m):
    """Floating rafts with open water between the lobes. No collision."""
    for x, z, radius, n in [(0, 0, 2.89, 20), (-2.22, 2.38, .43, 5), (2.51, -1.98, .49, 5),
                            (-2.48, -1.88, .35, 5), (2.04, 2.29, .32, 5)]:
        if m.far:
            n = 13 if n == 20 else 4
        row = [Vector((x, .02, z)) + offset*(.84 + .12*sin(j*1.87) + .07*cos(j*2.59))
               for j, offset in enumerate(ring((0, 0, 0), radius, n, .12))]
        for j, a in enumerate(row):
            pts = [a, row[(j+1) % n], Vector((x, .02, z))]
            m.face(pts, UP, "fronds", shade=.82, uv=[(.5+pt.x/6.4, .5+pt.z/6.4) for pt in pts])


def mud(p):
    timber(p, "#715638")
    r = p.patch("lattice", 208, 208, "#58412f", 1.8, 1.8)
    r.mottle(.23, .19, .36)
    for i in range(80):
        x, y = r.rng.uniform(-.2, 1.8, 2)
        dx, dy = r.rng.uniform(.1, .81), r.rng.uniform(-.64, .64)
        thick = r.rng.uniform(.014, .06)
        r.fill("#2f251e", r.line(x, y-.024, x+dx, y+dy-.024, thick+.025), .79)
        r.fill(r.rng.choice(["#836044", "#bc9162", "#6c513c", "#a77c52"]),
               r.line(x, y, x+dx, y+dy, thick))
        r.light(r.line(x, y+.01, x+dx*.8, y+dy*.8+.01, .009), alpha=.35)
    r.mottle(.038, .033, .22)


def lodge(m):
    """Mud-packed beaver lodge with crossed poles and a level walking surface."""
    n = 8 if m.far else 12
    foot = ring((0, 0, 0), 2.5, n)
    rim = ring((0, .91, 0), 1.96, n, .12)
    top = ring((0, 1.8, 0), .89, n, .24)
    m.band(foot, rim, "lattice", True, shade=.79)
    m.band(rim, top, "lattice", True)
    m.cap(top, UP, "lattice", True)
    for i in range(6 if m.far else 29):
        t = i*2.4
        direction = Vector((cos(t), 0, sin(t)))
        across = Vector((-sin(t), 0, cos(t))) * (-1 if i%2 else 1)
        a = direction*2.21 + across*.77 + UP*(.43+.22*sin(3*t))
        b = direction*1.18 - across*.58 + UP*(1.67-.09*cos(t))
        m.stick(a, b, .102, .053, key="cut" if i%5 == 0 else "bark")
        if i%6 == 0:
            m.stick(a.lerp(b, .56), b+across*.6-UP*.2, .054)


def swing_paint(p):
    timber(p, "#735748")
    r = p.patch("hemp", 48, 208, "#dfa962", .14, .65)
    strand = np.sin(160*r.Y+65*r.X)
    r.shade(op.ramp(strand, -.1, .9), "#5e3d22", .78)
    r.mottle(.008, .023, .22)
    r = p.patch("tread", 168, 48, "#b88047", .84, .24)
    r.mottle(.38, .018, .39)
    r.shade(r.Y < .045, "#3e2c1e", .8)
    for x in (.26, .58):
        r.fill("#8e4729", r.oval(x, .128, .026, .031))
        r.fill("#312d26", r.oval(x, .134, .016, .016))
        r.light(r.oval(x, .141, .01, .004), alpha=.8)


def swing(m):
    """Leaning bank tree with a nailed climbing step and a knotted swing rope."""
    m.stem([(-1.5, 0, -1.9, .59), (-1.37, 1.47, -1.71, .41), (-.89, 3.84, -.99, .32),
            (-.72, 5.42, -.61, .24), (-1.24, 6.65, -.23, .145)], 4 if m.far else 7, hit=True)
    m.stick((-.9, 3.72, -1.05), (.26, 4.95, .62), .32, .22, sides=4 if m.far else 6, hit=True)
    m.stick((.22, 4.92, .54), (2.02, 5.64, 2.4), .235, .123, sides=4 if m.far else 6, hit=True)
    m.stick((-.74, 5.18, -.69), (.33, 6.45, -1.24), .21, .085)
    m.stick((.32, 6.41, -1.23), (.41, 7, -1.83), .1)
    m.stick((-1.08, 6.24, -.37), (-2.01, 6.95, .25), .13)
    m.box((-1.83, .72, -1.55), (-.99, .96, -1.16), "tread", True)
    # The rope hangs free. Only the limbs, trunk and step bear weight.
    x, z = 1.41, 1.77
    m.stick((x, 5.47, z), (x, .53, z), .052, .05, "hemp", 3 if m.far else 6, cap="hemp")
    if m.far:
        m.stick((x, .99, z), (x, .72, z), .125, .105, "hemp", cap="hemp")
        return
    for h in (.83, 1.6, 2.38, 5.07):
        m.stem([(x, h-.12, z, .058), (x+.022, h, z, .132), (x, h+.11, z, .063)],
               5, "hemp", end="hemp")
    for d in (-.07, .07):
        m.stick((x+d-.041, 5.39, z+d-.043), (x+d+.041, 5.43, z+d+.043),
                .201, .201, "hemp", 7, cap="hemp")
    m.stick((.2, 4.89, .52), (1.41, 6.26, .17), .17, .062)
    m.stick((1.32, 6.13, .2), (1.17, 6.78, .32), .08)
    for i in (0, 1.1, 2.3):
        m.stick((-1.4, 1.27, -1.74), (-1.37+.89*cos(i), .01, -1.78+sin(i)), .21, hit=True)


def waterlines(p):
    r = p.patch("cypress", 48, 480, "#876648", .4, 4)
    f = p.patch("years", 48, 480, "#876648", .4, 4)
    for panel in (r, f):
        panel.mottle(.026, .71, .38)
        panel.mottle(.011, .16, .17)
        panel.shade(1-op.ramp(panel.Y, .13, 1.2), "#203829", .83)
        panel.fill("#ece1c1", panel.Y > 3.72, .84)
        panel.fill("#ac3c24", panel.Y > 3.86)
    for year, h in [("1982", 1.05), ("1996", 1.74), ("1979", 2.46), ("1993", 3.31)]:
        ink = "#ffecbc" if h < 3 else "#ffce58"
        mask = signs.write(f, year, "slab", .2, h+.053, .136, stretch=.81)
        f.fill("#392a20", f.box(.005, h-.035, .395, h+.218), .79)
        f.fill(ink, mask)
        for panel in (r, f):
            panel.fill("#af3421", panel.box(0, h-.084, .4, h+.023))
            panel.fill(ink, panel.box(0, h, .4, h+.028))
            panel.mottle(.047, .036, .05)


def flood_post(m):
    """Cypress gauge with four hand-painted high water years and a red cap."""
    m.box((-.2, 0, -.2), (.2, 4, .2), "cypress", True, "years",
          [(0, .98), (1, .98), (1, .99), (0, .99)])


def aluminum(p):
    r = p.patch("hull", 448, 88, "#b3c2bd", 4.2, .8)
    r.mottle(.68, .06, .13, warm=False)
    r.shade(1-op.ramp(r.Y, .09, .43), "#305143", .8)
    r.fill("#345963", r.box(0, .48, 4.2, .625))
    r.fill("#db793f", r.box(0, .64, 4.2, .67))
    for h in (.18, .36, .725):
        r.shade(abs(r.Y-h) < .019, "#374245", .69)
        r.light(abs(r.Y-h-.021) < .01, "#fafcee", .61)
        r.fill("#353f42", (r.X % .127 < .023) & (abs(r.Y-h) < .011))
    scuffs = op.ramp(r.noise(.094, .02), .58, .79)
    r.fill("#d6d4bd", scuffs, .81)
    r.fill("#494936", op.ramp(r.noise(.11, .17), .51, .74) * (r.Y < .31), .81)
    rim = p.patch("rim", 192, 32, "#b5bfbe")
    rim.mottle(.3, .08, .27, warm=False)
    rim.shade(rim.Y < .18, "#344044", .79)
    rim.light(abs(rim.Y-.72) < .08, alpha=.6)
    r = p.patch("litter", 424, 152, "#453d2d", 4.2, 1.5)
    leaves(r, ["#ac5823", "#d19846", "#773d22", "#98733e", "#bf8033", "#625636"], 1400, 7, .51)
    r.fill("#365349", op.ramp(r.noise(.41, .27), .44, .74), .84)
    r.shade(abs(r.Y-.75) > .59, "#3d271b", .74)
    plank = p.patch("bench", 192, 48, "#926442", 1.2, .3)
    plank.mottle(.31, .018, .42)
    plank.fill("#41362e", abs(plank.Y-.15) < .007)
    for x in (.08, 1.12):
        for y in (.064, .231):
            plank.fill("#392e27", plank.oval(x, y, .021, .021))


def johnboat(m):
    """Half-sunk, listing aluminum johnboat. Riveted strakes, split thwarts and wet leaf litter."""
    # Station along the keel, half beam, gunwale height. Square transom to lifted bow.
    stations = [(-2.1, .57, .43), (-2.04, .69, .44), (-1.8, .75, .45), (-.7, .8, .5),
                (.52, .8, .56), (1.22, .79, .6), (1.65, .74, .66), (1.96, .62, .711), (2.1, .44, .74)]
    if m.far:
        stations = [stations[i] for i in (0, 2, 4, 6, 8)]
    rows = []
    for x, w, h in stations:
        floor = max(0, x-1.28)*.41
        row = []
        for side in (1, -1):
            y = h-side*.059
            row.append([Vector((x*.92, floor, side*(w-.18))),
                        Vector((x*.97, floor+.093, side*(w-.075))),
                        Vector((x, y, side*w)), Vector((x, y, side*(w-.064))),
                        Vector((x*.99, y-.137, side*(w-.109)))])
        rows.append(row)
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        lo, hi = [(stations[j][0]+2.1)/4.2 for j in (i, i+1)]
        for side in (0, 1):
            outward = (0, 0, 1-2*side)
            left, right = a[side], b[side]
            for j, k, key, start, end in [(0, 1, "hull", 0, .2), (1, 2, "hull", .2, 1),
                                          (2, 3, "rim", 0, 1), (3, 4, "rim", 0, 1)]:
                normal = UP if j == 2 else -Vector(outward) if j == 3 else outward
                m.face([left[j], right[j], right[k], left[k]], normal, key, True,
                       [(lo, start), (hi, start), (hi, end), (lo, end)], .68 if j == 3 else 1)
        m.face([a[0][0], b[0][0], b[1][0], a[1][0]], -UP, "rim", True, shade=.52)
        m.face([a[0][4], b[0][4], b[1][4], a[1][4]], UP, "litter", True,
               [(lo, 0), (hi, 0), (hi, 1), (lo, 1)])
    for row, sign in [(rows[0], -1), (rows[-1], 1)]:
        for j in range(4):
            normal = UP if j == 2 else (sign if j < 2 else -sign, 0, 0)
            m.face([row[0][j], row[1][j], row[1][j+1], row[0][j+1]], normal,
                   "hull" if j == 1 else "rim", True)
    if not m.far:
        for x, h in [(-1.46, .394), (.29, .473), (1.32, .565)]:
            m.box((x-.14, h-.045, -.68), (x+.14, h, .69), "bench", True)
        for x, h in [(-1.83, .45), (-.46, .51), (.87, .58)]:
            for side in (-1, 1):
                m.stick((x, h-.39, side*.701), (x, h-.059*side, side*.8), .028, .024, "rim", 4, cap="rim")


if __name__ == "__main__":
    build("west_ox_slough_snag_a", (3, 9, 3), (256, 256), timber, snag_a, 441)
    build("west_ox_slough_snag_b", (2, 6, 2), (256, 256), lambda p: timber(p, "#796153"), snag_b, 442)
    build("west_ox_slough_scrub", (4, 2.4, 4), (512, 256), brush, scrub, 443)
    build("west_ox_slough_duckweed", (6, 0, 6), (256, 256), mat_paint, duckweed, 444)
    build("west_ox_slough_lodge", (5, 1.8, 5), (512, 256), mud, lodge, 445)
    build("west_ox_slough_rope", (4, 7, 5), (512, 256), swing_paint, swing, 446)
    build("west_ox_slough_flood_post", (.4, 4, .4), (128, 512), waterlines, flood_post, 447)
    build("west_ox_slough_johnboat", (4.2, .8, 1.6), (512, 512), aluminum, johnboat, 448)
