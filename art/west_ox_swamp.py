"""West Ox sloughs. python3 art/build.py west_ox_swamp

For just the bald cypress, pass -- --cypress-a after the Blender script.

Blender Z up, in metres. Plant at mud level except lily pads at water level.
Only woody obstacles have collision. Each far mesh uses the half-size atlas.
"""
import os
import sys
from math import cos, sin, tau

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
import oc_cutout
import oc_painter as paint

PREFIX = "west_ox_swamp_"


def paint_bark(r):
    # Riven bark, silver edges and a dark flood line.
    r.fill("#947558")
    grain = r.X + .024 * r.noise(.13, .27) + .013 * np.sin(12*r.Y + r.X*9)
    grooves = np.sin(81*grain) + .52*np.sin(191*grain)
    r.fill("#433833", grooves < -.62, .82)
    r.light(grooves > .85, "#eddbb3", .32)
    r.fill("#373b2c", r.Y < .19 + .08*r.noise(.13, .3), .65)
    r.mottle(.06, .33, .43)


def atlas():
    sheet = paint.Sheet(256, 256, ss=2, seed=115)
    tiles = {}

    def tile(name, w=112, h=112):
        r = sheet.place(w, h, w / 112, h / 112, name=name)
        tiles[name] = r
        return r

    paint_bark(tile("bark"))
    # Overlapping sprays with lit tips on the upper face of the crown.
    r = tile("sprays")
    r.fill("#304939")
    for i in range(165):
        x, y = r.rng.uniform(0, 1), i/165
        reach = r.rng.uniform(.05, .18)
        for j in range(7):
            dx = (j-3)*reach/4
            r.fill(("#58703b", "#768343", "#a2a54e", "#c4af57")[int(y*2.9 + r.rng.random())],
                   r.line(x, y, x+dx, y-reach+.55*abs(dx), .017), .74)
    r.mottle(.12, .1, .42)

    r = tile("pad")
    r.fill("#588347")
    for i in range(13):
        a = i*tau/13
        r.light(r.line(.5, .5, .5+.47*cos(a), .5+.47*sin(a), .014), "#f8df82", .44)
    r.shade(1-r.oval(.5, .5, .46, .46), "#91452a", .7)
    r.mottle(.11, .12, .34)

    r = tile("blade", 32)
    r.fill("#899140")
    r.fill("#e8c368", r.X < .04, .75)
    r.shade(r.X > .15, "#23422a", .56)
    r.shade(1-r.Y, "#292f1b")
    r.mottle(.04, .4, .3)
    r = tile("seed", 48, 40)
    r.fill("#8c4122")
    r.light(r.X < .09, "#edb660", .33)
    r.mottle(.04, .03, .66)
    r = tile("cut", 48, 40)
    r.fill("#dfae70")
    d = np.hypot(r.X-.21, r.Y-.18) + .026*r.noise(.15, .13)
    r.shade(np.sin(189*d) > .37, "#75412b", .56)
    r.fill("#443427", d < .071)
    return sheet, tiles


class Mesh:
    """Small polygon soup with face-local UVs, including true triangular tips."""
    def __init__(self):
        self.points, self.faces, self.uvs = [], [], []

    def face(self, points, tile="bark", uv=((0, 0), (1, 0), (1, 1), (0, 1))):
        start = len(self.points)
        self.points.extend(points)
        self.faces.append(range(start, len(self.points)))
        self.uvs.extend((tile, u, v) for u, v in uv[:len(points)])

    def make(self, name, tiles, material=None, round_leaves=False):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.points, [], self.faces)
        mesh.update()
        if material:
            mesh.materials.append(material)
            layer = mesh.uv_layers.new()
            for loop, (tile, u, v) in zip(layer.data, self.uvs):
                x, y, w, h = tiles[tile].rect
                size = tiles[tile].sheet.w
                # Keep even the filtered corners inside the transparent gutter.
                pad = w // 32 if round_leaves and tile != "bark" else 1
                loop.uv = ((x+pad+u*(w-2*pad))/size, 1-(y+h-pad-v*(h-2*pad))/size)
            if round_leaves:
                # Light the card corners together across each low shelf of leaves.
                normals = []
                for face in mesh.polygons:
                    if self.uvs[face.loop_start][0] == "bark":
                        normals.extend([face.normal] * face.loop_total)
                        continue
                    for i in face.vertices:
                        offset = mesh.vertices[i].co - face.center
                        normals.append(Vector((offset.x, offset.y, 1.6 + offset.z)).normalized())
                mesh.normals_split_custom_set(normals)
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)

    def wood(self, path, n, tile="bark", cap=False, split=False, tip=None, base_v=0):
        # Sections share an axis so a crooked limb stays joined at the elbow.
        axis = (Vector(path[-1][:3])-Vector(path[0][:3])).normalized()
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        rings = []
        circle = [(cos(i*tau/n), sin(i*tau/n)) for i in range(n)]
        for j, (x, y, z, radius) in enumerate(path):
            ring = [Vector((x, y, z)) + radius*(a*u+b*v) for a, b in circle]
            if split and j == len(path)-1:
                for i in range(n):
                    ring[i] += axis * radius * (i % 2) * 1.6
            if j:
                p = rings[-1]
                bottom = base_v + (1-base_v)*(j-1)/(len(path)-1)
                top = base_v + (1-base_v)*j/(len(path)-1)
                for i in range(n):
                    left, right = (i % 2)*.5, (i % 2+1)*.5
                    self.face([p[i-1], p[i], ring[i], ring[i-1]], tile,
                              [(left, bottom), (right, bottom), (right, top), (left, top)])
            rings.append(ring)
        if tip is not None:
            for i in range(n):
                self.face([ring[i-1], ring[i], tip], tile, [(0, .6), (1, .6), (.5, 1)])
        if cap:
            uv = [(.5+.49*a, .5+.49*b) for a, b in circle]
            end = "cut" if tile == "bark" else tile
            self.face(rings[0][::-1], end, uv[::-1])
            self.face(rings[-1], end, uv)

    def crown(self, x, y, z, width, height, n, phase, far):
        rim, shoulder = [], []
        for i in range(n):
            a = phase+tau*i/n
            radius = width*(1+.15*sin(5*a+z))
            rim.append((x+radius*cos(a), y+.88*radius*sin(a), z+height*(.18*sin(3*a)+.12*cos(7*a))))
            shoulder.append((x+radius*.64*cos(a+.17), y+radius*.58*sin(a+.17),
                             z+height*(.72+.15*cos(4*a))))
        top = (x+.15*width, y, z+height)
        bottom = (x, y, z-.38*height)
        for i in range(n):
            self.face([rim[i], rim[i-1], bottom], "sprays", [(1, .37), (0, .37), (.5, 0)])
            if far:
                self.face([rim[i-1], rim[i], top], "sprays", [(0, .2), (1, .2), (.5, 1)])
            else:
                self.face([rim[i-1], rim[i], shoulder[i], shoulder[i-1]], "sprays",
                          [(0, .1), (1, .1), (.9, .84), (.1, .84)])
                self.face([shoulder[i-1], shoulder[i], top], "sprays",
                          [(0, .57), (1, .57), (.5, 1)])


def cypress_bark(r):
    """Broad, broken ridges. Only the bottom ring samples the flood stain."""
    r.fill("#896d52")
    grain = r.X + .035*r.noise(.23, .58)
    grooves = np.sin(31*grain) + .38*np.sin(51*grain + r.Y*3)
    r.shade(np.clip(-grooves, 0, 1), "#46392e", .63)
    r.light(np.clip(grooves, 0, 1), "#d8bd8e", .23)
    r.mottle(.14, .52, .24)
    water = .26 + .035*r.noise(.22, .4)
    r.fill("#414431", np.clip((water-r.Y)/.14+.5, 0, 1), .58)


def feather(r, variant):
    """A spray of overlapping pinnae, with the outer tips left open."""
    rng = np.random.default_rng(115 + variant)
    r.fill("#40542e")
    mask = np.zeros_like(r.px[:, :, 0])
    greens = ("#435932", "#536d35", "#67813a", "#758d41", "#899c49")
    for layer, green in enumerate(greens):
        for i in range(13):
            a = i*tau/13 + layer*.43 + rng.uniform(-.14, .14)
            c, s = cos(a), sin(a)
            length = rng.uniform(.46, .53) - layer*.043
            start = .012 + .032*(i % 3)
            along = (r.X-.5)*c + (r.Y-.5)*s
            across = (r.Y-.5)*c - (r.X-.5)*s
            t = (along-start)/(length-start)
            bend = .042*sin(i*4+layer)*np.clip(t, 0, 1)**2
            side = abs(across-bend)
            width = .076*np.sqrt(np.clip(4*t*(1-t), 0, 1))
            tooth = (t*13 - side*21) % 1
            shape = (side < width*(.65+.35*tooth)) & ((tooth < .82) | (side < .009))
            r.fill(green, shape)
            r.light(shape & (across > bend), "#d6ce81", .13)
            mask = np.maximum(mask, shape)
    return mask * ((r.X > .045) & (r.X < .955) & (r.Y > .045) & (r.Y < .955))


def cypress_material(far):
    """Keep the shared swamp sheet intact. Bark and two sprays share one cutout."""
    regions = {}

    def draw(r):
        mask = np.ones_like(r.px[:, :, 0])
        half = r.w // 2
        wood = r.part(0, 0, half, r.h, 1, 2, name="bark")
        cypress_bark(wood)
        regions["bark"] = wood
        for i in range(2):
            leaf = r.part(half, i*half, half, half, 1, 1, name="spray%d" % i)
            regions[leaf.name] = leaf
            mask[i*r.nx//2:(i+1)*r.nx//2, r.nx//2:] = feather(leaf, i)
        for part in regions.values():
            part.rect = (*part.home[1:], part.w, part.h)
        return mask

    png = os.path.join(HERE, "data", PREFIX + "cypress_a" + ("_far" if far else "") + "_sheet.png")
    cut = oc_cutout.Cutout(png, 1, 1, 256 if far else 512, draw)
    return regions, cut.material()


def bald_cypress(m, solid, far):
    # Retain the original collision hull and sink the flutes below mud level.
    solid.wood([(0, 0, -.15, .91), (0, 0, 1.2, .42), (-.24, 0, 8.6, .18)], 5, cap=True)
    if far:
        m.wood([(0, 0, -.15, .91), (0, 0, 1.2, .42), (-.24, 0, 9.8, .065)], 6,
               tip=(-.25, 0, 10.25))
    else:
        rings = []
        for z, radius, flare in [(-.15, .62, .48), (.53, .48, .29), (1.65, .38, .06), (9.8, .065, 0)]:
            ring = []
            for i in range(10):
                a = i*tau/10
                d = radius + flare*(i % 2)*(1+.23*sin(3*a))
                ring.append((d*cos(a)-.024*z, d*sin(a), z))
            if rings:
                bottom, top = [(0, .25), (.25, .48), (.48, 1)][len(rings)-1]
                for i in range(10):
                    left = (i % 2)*.5
                    right = left + .5
                    m.face([rings[-1][i-1], rings[-1][i], ring[i], ring[i-1]], "bark",
                           [(left, bottom), (right, bottom), (right, top), (left, top)])
            rings.append(ring)
        for i in range(10):
            m.face([ring[i-1], ring[i], (-.25, 0, 10.25)], "bark", [(0, .85), (.5, .85), (.25, 1)])
        for i in range(5):
            a = i*2.4 - .24
            d = 1.12 + .46*sin(a*4)**2
            p, q = d*cos(a), d*sin(a)
            h = .64 + .24*cos(a*7)
            m.wood([(p, q, -.12, .24), (.94*p, .94*q, h*.6, .14)], 3,
                   tip=(.96*p, .96*q, h))

    # Each limb carries a pair of crossed sprays. The near mesh adds
    # smaller sprays along the limb and above the outer pair.
    for i, (height, reach) in enumerate([(5.1, 2.5), (5.7, 2.8), (6.3, 2.35),
                                         (6.9, 2.45), (7.4, 2.05), (8, 1.9),
                                         (8.55, 1.5), (9.1, 1.25), (9.75, .65)]):
        a = i*2.4 + .15
        outward = Vector((cos(a), sin(a), 0))
        side = Vector((-sin(a), cos(a), 0))
        start = Vector((-.024*height, 0, height-1.35))
        tip = start + outward*reach + Vector((0, 0, 1.35))
        if not far or i < 5:
            m.wood([(*start, .14), (*tip, .045)], 3, base_v=.4)
        size = 1.45 - .065*i
        for j in range(2 if far else 5):
            center = tip - outward*(.62 if far else .35)
            if j == 1:
                center -= side*.31 + outward*(.58 if far else .26)
            elif j == 2:
                center -= outward*.95 + side*.35
            elif j == 3:
                center += side*.64 + Vector((0, 0, .48))
            elif j == 4:
                center -= outward*.64 - side*.56 + Vector((0, 0, .32))
            angle = a + j*1.57 + .45*sin(i+j*3) + .38
            width = size * (1.12 if far else 1)
            across = Vector((cos(angle), sin(angle), .32*sin(i+j*2))) * width
            tilt = .12 + .32*sin(i*3+j)
            rise = Vector((-sin(angle)*tilt, cos(angle)*tilt, .86)) * size
            m.face([center-across-rise, center+across-rise, center+across+rise,
                    center-across+rise], "spray%d" % ((i+j) % 2))
    for j in range(4 if far else 3):
        angle = j*2.4
        center = Vector((-.25, 0, 9.9))
        if far and j >= 2:
            center.z = 6.65 + .85*(j-2)
        across = Vector((cos(angle), sin(angle), 0))
        rise = Vector((-.32*sin(angle), .32*cos(angle), .95))
        m.face([center-across-rise, center+across-rise, center+across+rise,
                center-across+rise], "spray%d" % (j % 2))


def tree(m, solid, far, kind):
    snag = kind == "snag"
    x, h = (-.55, 5.1) if snag else (.85, 6.6)
    trunk = [(0, 0, -.15, .91), (0, 0, 1.2, .42), (x, 0, h, .18)]
    m.wood(trunk, 4 if far else 6, cap=snag, split=snag)
    solid.wood(trunk, 5, cap=True)
    for i in range(0 if far else (3 if snag else 5)):
        a = i*2.4 + x
        d = 1.12 + .46*sin(a*4)**2
        p, q = d*cos(a), d*sin(a)
        m.wood([(p, q, -.12, .24), (.96*p, .96*q, .64+.24*cos(a*7), .045)], 3, cap=True)
    if snag:
        for i, (a, b, c) in enumerate([
                ((-.12, 0, 2), (1.08, 0, 2.6), (1.4, .13, 3.65)),
                ((-.26, 0, 3.1), (-1.37, .2, 3.87), (-1.55, .1, 4.46)),
                ((-.42, 0, 4), (-.92, -.53, 4.58), (-.86, -.6, 5.62)),
                ((0, 0, 1.6), (.1, 1, 2.3), (.36, 1.47, 2.4))]):
            if not far or i < 2:
                m.wood([(*a, .16), (*b, .09), (*c, .038)], 3, cap=True)
        return
    lobes = [(-1.28, .2, 4.76, 1.87, 1.65), (2.24, -.25, 5.31, 1.76, 1.45),
             (.5, 1.3, 5.78, 1.8, 1.53), (.74, -.18, 6.54, 2.24, 1.62)]
    for i, (cx, cy, cz, w, rise) in enumerate(lobes):
        if i < 2:
            start = x*(cz-2)/h
            branch = [(start, 0, cz-2, .19), (cx, cy, cz, .09)]
            if not far:
                branch.insert(1, (start*.25+cx*.75, cy*.6, cz-1.32+.44*i, .125))
            m.wood(branch, 3 if far else 4)
        m.crown(cx, cy, cz, w, rise, 5 if far else 7, i*1.73, far)


def log(m, solid, far):
    path = [(-1.97, 0, .35, .39), (1.97, 0, .21, .25)]
    m.wood(path, 5 if far else 9, cap=True, split=not far)
    solid.wood(path, 5, cap=True)
    for x, y, h in [(-.85, .29, 1.07), (.6, -.55, .66)]:
        if not far or x < 0:
            m.wood([(x, 0, .3, .15), (x+.26, y, h, .065)], 3 if far else 5, cap=True)


def rushes(m, far, cattails):
    for i in range(5 if far else 14):
        a = i*2.4
        d = .14+.2*sin(7*a)**2
        h = (1.32 if cattails else 1.1)*(.68+.32*cos(4*a))
        direction = Vector((cos(a), sin(a), 0))
        across = Vector((-sin(a+.54), cos(a+.54), 0))*(.092 if far else .063)
        foot = d*direction - Vector((0, 0, .09))
        mid = foot + direction*.15 + Vector((0, 0, h*.68))
        tip = foot + direction*(.32+.39*(1-h)) + Vector((0, 0, h+.13))
        m.face([foot-across, foot+across, mid+across*.65, mid-across*.65], "blade")
        m.face([mid-across*.65, mid+across*.65, tip], "blade",
               [(0, .78), (1, .78), (.5, 1)])
    if cattails:
        for x, y, h in [(-.35, .06, 1.49), (.25, -.13, 1.24), (.06, .24, 1.66)][:1 if far else 3]:
            m.wood([(x*.6, y, -.06, .027), (x, y, h, .019)], 3, "blade")
            m.wood([(x, y, h-.05, .058), (x*1.08, y, h+.24, .044)], 3, "seed", cap=True)


def pads(m, far):
    for j, (x, y, r) in enumerate([(0, 0, .34), (-.48, .19, .22), (.44, .22, .23),
                                   (.26, -.39, .16), (-.38, -.26, .19)]):
        z = .025+j*.004
        n = 4 if far else 10
        a = j*2.33
        for i in range(n):
            p, q = a+i*(tau-.45)/n, a+(i+1)*(tau-.45)/n
            m.face([(x, y, z), (x+r*cos(p), y+r*sin(p), z+.012),
                    (x+r*cos(q), y+r*sin(q), z+.012)], "pad",
                   [(.5, .5), (.5+.5*cos(p), .5+.5*sin(p)), (.5+.5*cos(q), .5+.5*sin(q))])


def build(cypress_only=False):
    if not cypress_only:
        sheet, tiles = atlas()
    for far in (False, True):
        stem = PREFIX + ("far_" if far else "")
        png = os.path.join(HERE, "data", stem+"sheet.png")
        if not cypress_only:
            sheet.save(png, shrink=2 if far else 1)
        kinds = ("cypress_a",)
        if not cypress_only:
            kinds += ("cypress_b", "snag", "log", "cattails", "reeds", "lily_pads")
        for kind in kinds:
            oc.reset()
            name = PREFIX + kind + ("_far" if far else "")
            m, solid = Mesh(), Mesh()
            if kind == "cypress_a":
                bald_cypress(m, solid, far)
                own_tiles, mat = cypress_material(far)
                m.make(name, own_tiles, mat, round_leaves=True)
                if not far:
                    solid.make(name+"-colonly", own_tiles)
                paint.export_painted(name, ROOT, "West Ox bald cypress, mud level origin.")
                continue
            if kind == "log":
                log(m, solid, far)
            elif kind == "lily_pads":
                pads(m, far)
            elif kind in ("cattails", "reeds"):
                rushes(m, far, kind == "cattails")
            else:
                tree(m, solid, far, kind)
            mat = paint.painted_material("painted", bpy.data.images.load(png))
            mat.use_backface_culling = kind not in ("reeds", "cattails", "lily_pads")
            m.make(name, tiles, mat)
            if solid.faces and not far:
                solid.make(name+"-colonly", tiles)
            paint.export_painted(name, ROOT, "West Ox " + kind.replace("_", " ") +
                                 (", water surface origin." if kind == "lily_pads" else ", mud level origin."))


if __name__ == "__main__":
    build("--cypress-a" in sys.argv)
