"""What Oxgate's painted civic buildings share, on top of oc_trade: brick and limestone, windows, doorway reveals,
open counters, post-and-rail work and the far copy's plain boxes."""
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

LIME, LIME_DARK, JOINT = "#d3cab6", "#a89f8d", "#8d8473"
BRICK, MORTAR = "#9a4a35", "#b9a48c"
BRONZE = "#3b3228"


def brickwork(r, colour=BRICK):
    op.brick(r, colour, course=0.16, length=0.48, mortar=MORTAR)
    r.mottle(5.0, 3.0, 0.09)


def limestone(r, w=1.4, h=0.6, colour=LIME):
    r.fill(colour)
    r.blocks(colour, w, h, 0.03, JOINT, vary=0.045, tints=("#c8bea8", "#ddd5c2"), chance=0.3, lip=0.06)
    r.mottle(2.5, 2.0, 0.06)


def grime(r, runs=8, high=2.0, amount=0.4):
    r.shade((1 - op.ramp(r.Y, 0.0, high)) * (0.35 + 0.65 * r.noise(1.0, 0.7)), "#54483a", amount)
    for _ in range(runs):
        r.drip(float(r.rng.uniform(0.05, 0.95) * r.mw), r.mh, float(r.rng.uniform(1.0, 4.0)), float(r.rng.uniform(0.2, 0.6)), "#4a4038", 0.3)


def band(r, y0, y1, colour=LIME, x0=0.0, x1=None):
    """A stone course or coping lying across a wall, its shadow under it."""
    x1 = r.mw if x1 is None else x1
    r.shade(r.box(x0, y0 - 0.22, x1, y0), "#3a2c22", 0.45)
    r.fill(colour, r.box(x0, y0, x1, y1))
    r.shade(r.box(x0, y0, x1, y0 + 0.07), "#5a5040", 0.5)
    r.light(r.box(x0, y1 - 0.06, x1, y1), alpha=0.6)


def pilaster(r, cx, w, y0, y1, colour=LIME):
    r.shade(r.box(cx + w / 2, y0, cx + w / 2 + 0.3, y1), "#2e2018", 0.45)
    r.fill(colour, r.box(cx - w / 2, y0, cx + w / 2, y1))
    r.shade(r.box(cx + w / 2 - 0.12, y0, cx + w / 2, y1), "#6a5e4c", 0.45)
    r.light(r.box(cx - w / 2, y0, cx - w / 2 + 0.08, y1), alpha=0.6)
    for y in (y0, y1 - 0.3):
        r.fill(colour, r.box(cx - w / 2 - 0.08, y, cx + w / 2 + 0.08, y + 0.3))


def window(r, cx, y0, w, h, panes=3, transom=0.68, lit=True, day=False, frame=BRONZE, trim=LIME):
    """A tall window with a stone sill and head, mullions and one transom."""
    x0, x1, y1 = cx - w / 2, cx + w / 2, y0 + h
    r.shade(r.box(x0 - 0.3, y0 - 0.45, x1 + 0.3, y0 - 0.2), "#3a2c22", 0.45)
    r.fill(trim, r.box(x0 - 0.22, y0 - 0.22, x1 + 0.22, y0))
    r.fill(trim, r.box(x0 - 0.25, y1, x1 + 0.25, y1 + 0.34))
    r.fill(trim, r.box(cx - 0.18, y1, cx + 0.18, y1 + 0.46))
    ot.glazing(r, x0, y0, x1, y1, panes, frame, lit, day)
    r.shade(r.box(x0, y1 - 0.22, x1, y1), "#10141a", 0.45)
    r.fill(frame, r.box(x0, y0 + h * transom - 0.04, x1, y0 + h * transom + 0.04))


def reveals(t, way, at, thick, holes, r, y_from=0.0):
    """The jambs and head of each doorway [(middle, width, sill, head), ...] through a wall whose outer face, looking
    `way`, is at `at`."""
    inner = at - thick if way in ("south", "east") else at + thick
    lo, hi = min(at, inner), max(at, inner)
    for m, w, sill, head in holes:
        a, b = m - w / 2, m + w / 2
        if way in ("south", "north"):
            t.face("east", lo, hi, max(sill, y_from), head, a, r, whole=True)
            t.face("west", lo, hi, max(sill, y_from), head, b, r, whole=True)
            t.flat_up(a, b, lo, hi, head, r, down=True, whole=True)
        else:
            t.face("south", lo, hi, max(sill, y_from), head, a, r, whole=True)
            t.face("north", lo, hi, max(sill, y_from), head, b, r, whole=True)
            t.flat_up(lo, hi, a, b, head, r, down=True, whole=True)


def counter(t, x, z, y, w, h, d, front, top, over=0.2):
    """A counter: its sides and a top a little wider."""
    t.box((x, y + h / 2, z), (w, h, d), front, sides="SNEW")
    t.box((x, y + h + 0.06, z), (w + over, 0.12, d + over), top, sides="SNEWU")


def post(t, x, z, y0, y1, w, r, d=None, sides="SNEW"):
    t.box((x, (y0 + y1) / 2, z), (w, y1 - y0, d or w), r, sides=sides)


def ordered(poly):
    """A convex outline [(x, z)] the way round that walls read left to right from outside."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))
    return list(poly) if area < 0 else list(poly)[::-1]


def inset(poly, by):
    """A convex outline moved `by` metres inward (negative: outward), edge by edge."""
    poly = ordered(poly)
    lines = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = (dx * dx + dz * dz) ** 0.5
        nx, nz = -dz / L, dx / L                                    # outward
        lines.append(((a[0] - nx * by, a[1] - nz * by), (dx / L, dz / L)))
    out = []
    for (p, d), (q, e) in zip(lines[-1:] + lines[:-1], lines):
        cross = d[0] * e[1] - d[1] * e[0]
        k = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / cross
        out.append((p[0] + d[0] * k, p[1] + d[1] * k))
    return out


def span(t, r, a, b, y0, y1, holes=(), u0=0.0, v0=None, light=None):
    """A wall from a to b [(x, z), left to right as seen], less its holes [(metres along, width, sill, head)]."""
    from oc_game import wall_pieces
    L = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
    v0 = y0 if v0 is None else v0
    for p0, p1, q0, q1 in wall_pieces(0.0, L, y0, y1, holes):
        c, d = [(a[0] + (b[0] - a[0]) * p / L, a[1] + (b[1] - a[1]) * p / L) for p in (p0, p1)]
        sh.shape(t, r, [(c[0], q0, c[1]), (d[0], q0, d[1]), (d[0], q1, d[1]), (c[0], q1, c[1])],
                 [(u0 + p0, q0 - v0), (u0 + p1, q0 - v0), (u0 + p1, q1 - v0), (u0 + p0, q1 - v0)], light)


def fan(t, r, poly, y, down=False, light=None):
    """A flat convex floor, roof or ceiling; r laid in metres from the outline's north-west corner."""
    x0, z0 = min(p[0] for p in poly), min(p[1] for p in poly)
    poly = ordered(poly)
    if down:
        poly = poly[::-1]
    for i in range(1, len(poly) - 1, 2):
        pts = [poly[0]] + poly[i:i + 3]
        sh.shape(t, r, [(p[0], y, p[1]) for p in pts], [(p[0] - x0, p[1] - z0) for p in pts], light)


def prism(t, poly, y0, y1, side, top=None, under=None, v0=None, skip=(), whole=False):
    """An upright convex block: its sides (a strip runs round it), its top and, if wanted, its underside."""
    poly = ordered(poly)
    u = 0.0
    for i, (a, b) in enumerate(zip(poly, poly[1:] + poly[:1])):
        L = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        if i not in skip:
            if whole:
                sh.shape(t, side, [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])],
                         [(0, 0), (side.mw, 0), (side.mw, side.mh), (0, side.mh)])
            else:
                span(t, side, a, b, y0, y1, u0=u, v0=v0)
        u += L
    if top:
        fan(t, top, poly, y1)
    if under:
        fan(t, under, poly, y0, down=True)


def square(x, z, w, d):
    return [(x - w / 2, z + d / 2), (x + w / 2, z + d / 2), (x + w / 2, z - d / 2), (x - w / 2, z - d / 2)]


def arched(r, cx, y0, w, h, trim=LIME, lit=True, day=False, frame=BRONZE):
    """A tall round-headed window in a stone arch with a keystone."""
    x0, x1, half = cx - w / 2, cx + w / 2, w / 2
    spring = y0 + h - half

    def arch(g):
        return (r.box(x0 - g, y0 - g, x1 + g, spring) + r.oval(cx, spring, half + g, half + g) * r.box(x0 - g - 0.1, spring, x1 + g + 0.1, y0 + h + g + 0.1)).clip(0, 1)
    r.fill(trim, arch(0.3))
    r.fill(trim, r.box(cx - 0.18, y0 + h, cx + 0.18, y0 + h + 0.5))
    r.shade(arch(0.06), "#3a2c22", 0.55)
    glass = arch(-0.02)
    r.fill("#3d5766", glass)
    r.light(r.poly([(x0, y0 + 0.5), (x0 + w * 0.7, y0 + h), (x0 + w, y0 + h), (x0, y0 + 0.9)]) * glass, "#bcd4e0", 0.55)
    if day:
        r.light(glass, "#e4f0f8", 0.55)
    for k in (-1, 0, 1):
        r.fill(frame, r.box(cx + k * w * 0.25 - 0.035, y0, cx + k * w * 0.25 + 0.035, y0 + h) * glass)
    y = y0 + 0.7
    while y < spring + 0.1:
        r.fill(frame, r.box(x0, y - 0.035, x1, y + 0.035) * glass)
        y += 0.7
    r.fill(trim, r.box(x0 - 0.35, y0 - 0.25, x1 + 0.35, y0))
    r.shade(r.box(x0 - 0.3, y0 - 0.5, x1 + 0.3, y0 - 0.25), "#3a2c22", 0.45)
    if lit:
        op.glows(r, x0, y0, x1, spring)


def books(r, shelf=0.48):
    """Shelves of spines."""
    r.fill("#4c301a")
    y = 0.12
    while y + shelf < r.mh + 0.05:
        x = 0.05
        while x < r.mw - 0.1:
            w = float(r.rng.uniform(0.07, 0.17))
            h = float(r.rng.uniform(0.26, shelf - 0.09))
            if r.rng.random() < 0.93:
                r.fill(("#8f322c", "#315375", "#356144", "#b58636", "#6a4a6a", "#d8ccb0")[int(r.rng.integers(6))], r.box(x, y, x + w - 0.015, y + h))
                r.light(r.box(x, y + h - 0.1, x + w - 0.015, y + h - 0.07), "#ffe9b0", 0.5)
            x += w
        r.fill("#8a6038", r.box(0, y - 0.07, r.mw, y))
        y += shelf


def see_through(panes, alpha=0.22, tint=(0.34, 0.5, 0.55)):
    """Real glass you see through, for openings cut in a south or north wall: one node `glass`, one surface `glass_clear`,
    and an empty `pane_N` at each pane (its scale the pane's width and height), so one can be found and broken.
    panes: [(x0, x1, y0, y1, z)] in the game's metres. What stops a person there is the solid shape's to say."""
    import bpy
    verts, faces = [], []
    for i, (x0, x1, y0, y1, z) in enumerate(panes):
        verts += [(x0, -z, y0), (x1, -z, y0), (x1, -z, y1), (x0, -z, y1)]
        faces.append((4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3))
        e = bpy.data.objects.new("pane_%d" % i, None)
        bpy.context.scene.collection.objects.link(e)
        e.location, e.scale = ((x0 + x1) / 2, -z, (y0 + y1) / 2), (x1 - x0, 1.0, y1 - y0)
    mesh = bpy.data.meshes.new("glass")
    mesh.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new("glass", mesh)
    bpy.context.scene.collection.objects.link(obj)
    m = bpy.data.materials.new("glass_clear")
    m.use_nodes = True
    m.use_backface_culling = False                           # seen from the hall too
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*tint, 1.0)
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = 0.25, 0.0
    m.surface_render_method = "BLENDED"
    mesh.materials.append(m)
    return obj


def thin(t, r, pts, at, light=None):
    """A thin face (a brace, a rail, a tie rod) seen from both sides."""
    import oc_shape as sh
    sh.shape(t, r, pts, at, light)
    sh.shape(t, r, [pts[1], pts[0], pts[3], pts[2]] if len(pts) == 4 else [pts[1], pts[0], pts[2]],
             [at[1], at[0], at[3], at[2]] if len(at) == 4 else [at[1], at[0], at[2]], light)


def rail(t, r, a, b, high=0.92, posts=4, thick=0.05):
    """A handrail from a to b [(x, y, z) at the foot]: two rails and posts, thin faces."""
    for h in (high, high * 0.5):
        pts = [(a[0], a[1] + h - thick, a[2]), (b[0], b[1] + h - thick, b[2]), (b[0], b[1] + h, b[2]), (a[0], a[1] + h, a[2])]
        thin(t, r, pts, [(0, 0), (1, 0), (1, 0.05), (0, 0.05)])
    d = ((b[0] - a[0]) ** 2 + (b[2] - a[2]) ** 2) ** 0.5 or 1.0
    ux, uz = (b[0] - a[0]) / d * thick / 2, (b[2] - a[2]) / d * thick / 2
    for k in range(posts):
        q = k / (posts - 1)
        x, y, z = a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, a[2] + (b[2] - a[2]) * q
        thin(t, r, [(x - ux, y, z - uz), (x + ux, y, z + uz), (x + ux, y + high, z + uz), (x - ux, y + high, z - uz)],
             [(0, 0), (0.05, 0), (0.05, 0.9), (0, 0.9)])


def gable_roof(t, roof, end, x, y, z, w, d, rise, ridge="z", under=None, ends=(True, True)):
    """A pitched roof on a w x d footprint centred on (x, z), eaves at y. ridge: the axis it runs along. end: the gable
    triangles' picture (None: open). under: seen from below, for a room with no ceiling. ends: (south or east, north or
    west) triangle wanted."""
    import oc_shape as sh
    x0, x1, z0, z1, top = x - w / 2, x + w / 2, z - d / 2, z + d / 2, y + rise
    if ridge == "z":
        L, run = d, (rise ** 2 + (w / 2) ** 2) ** 0.5
        slopes = ([(x0, y, z0), (x0, y, z1), (x, top, z1), (x, top, z0)], [(x1, y, z1), (x1, y, z0), (x, top, z0), (x, top, z1)])
        tris = ([(x0, y, z1), (x1, y, z1), (x, top, z1)], [(x1, y, z0), (x0, y, z0), (x, top, z0)])
        span_ = w
    else:
        L, run = w, (rise ** 2 + (d / 2) ** 2) ** 0.5
        slopes = ([(x0, y, z1), (x1, y, z1), (x1, top, z), (x0, top, z)], [(x1, y, z0), (x0, y, z0), (x0, top, z), (x1, top, z)])
        tris = ([(x1, y, z1), (x1, y, z0), (x1, top, z)], [(x0, y, z0), (x0, y, z1), (x0, top, z)])
        span_ = d
    for pts in slopes:
        sh.shape(t, roof, pts, [(0, 0), (L, 0), (L, run), (0, run)])
        if under:
            sh.shape(t, under, [pts[1], pts[0], pts[3], pts[2]], [(0, 0), (L, 0), (L, run), (0, run)], 0.72)
    if end:
        for pts, want in zip(tris, ends):
            if want:
                sh.shape(t, end, pts, [(0, 0), (span_, 0), (span_ / 2, rise)])


def veil(name, quads, material, tint=(0.62, 0.65, 0.68), alpha=0.28):
    """A see-through sheet (chain link): one node `name`, one translucent surface `material`, seen from both sides.
    quads: each four corners in the game's metres. The solid shape says what stops there."""
    import bpy
    verts = [(p[0], -p[2], p[1]) for q in quads for p in q]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(quads))])
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    m = bpy.data.materials.new(material)
    m.use_nodes = True
    m.use_backface_culling = False
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*tint, 1.0)
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Roughness"].default_value = 0.55
    m.surface_render_method = "BLENDED"
    mesh.materials.append(m)
    return obj
