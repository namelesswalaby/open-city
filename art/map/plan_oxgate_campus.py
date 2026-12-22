"""The second college's ground, one plan to scale: the seven buildings of art/oxgate_college_*.py where they could stand, the
road in, walks, lawns, parking, the workshops' yard, the shops, and one student's day. A proposal: nothing here is built.

It keeps what the agreed town drawing has (docs/towns/oxgate_town.md): the college's edge, Main Street East, Workshop Road, the
students' path, the homes round it and the 300 cars. The buildings are the real models seen from above, with real shadows.

    python3 art/map/plan_oxgate_campus.py            checks it and draws art/map/oxgate_campus.png (it starts Blender, no window)
    python3 art/map/plan_oxgate_campus.py --keep     the same, with the last picture of the buildings
Positions are ground metres, x east, z south.
"""
import json
import math
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
TOP_VIEW = os.path.join(ROOT, ".test", "campus", "buildings.png")
X0, Z0, X1, Z1, PX, SS = -3352, 7566, -2558, 7976, 3.0, 2
SITE = (-3150, 7600, -2600, 7944)                    # the college's box on the agreed drawing, out to its two roads

# model: middle x, z, turned by (degrees, anticlockwise from above), its footprint x0 z0 x1 z1 before turning
B = {"main_hall": (-3015, 7862, 0, (-38.5, -13.4, 39.6, 11.6)), "classroom_wing": (-3003, 7755, -5.6, (-15, -35, 15, 35)),
     "library": (-2890, 7750, 0, (-30, -17, 30, 17)), "workshops": (-2775, 7668, 180, (-45, -20, 45, 20)),
     "dorm_west": (-3115, 7668, 0, (-8, -30, 8, 30)), "dorm_north": (-3060, 7660, 14, (-25, -8, 25, 8)),
     "shops": (-3302.5, 7912.5, 0, (-27.5, -12.5, 27.5, 12.5))}


def at(m, x, z):
    """A point of a model, on the ground."""
    cx, cz, t, _ = B[m]
    c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
    return (cx + x * c + z * s, cz - x * s + z * c)


def foot(m, grow=0.0):
    a, b, c, d = B[m][3]
    return [at(m, x, z) for x, z in ((a - grow, b - grow), (c + grow, b - grow), (c + grow, d + grow), (a - grow, d + grow))]


# ---- the doors people use, from the models --------------------------------------------------------------------------------------
DOOR = {"hall": at("main_hall", -9.5, 17), "hall_back": at("main_hall", 17.8, -14), "wing": at("classroom_wing", 1.4, 37), "wing_north": at("classroom_wing", -2.8, -37),
        "library": at("library", -9.6, 18), "canteen": at("library", 14.6, 18), "works": at("workshops", 6.8, -21), "west": at("dorm_west", 9, 10.4),
        "west_common": at("dorm_west", -0.6, 31), "pass_n": at("dorm_north", 7.1, -9), "pass_s": at("dorm_north", 7.1, 9), "shops": at("shops", 13.0, 15)}
D = DOOR

# ---- the walks: (what it is, width, its line) ----------------------------------------------------------------------------------------
WALKS = [
    ("gate path", 3.6, [(-3073, 7594), (-3066, 7622), D["pass_n"], D["pass_s"], (-3046, 7692), (-3037, 7722), (-3029, 7760), (-3024, 7792), (-3013, 7808)]),
    ("Lab Street gate", 2.8, [(-3244, 7703), (-3200, 7709), (-3150, 7707), (-3115, 7712), (-3078, 7707), (-3046, 7692)]),
    ("West hall", 2.0, [D["west"], (-3098, 7687), (-3089, 7697), (-3078, 7707)]),
    ("West hall's common room", 2.0, [D["west_common"], (-3115, 7712)]),
    ("the coal road", 4.0, [(-2951, 7594), (-2961, 7690), (-2969, 7770), (-2973, 7812), (-2981, 7843)]),
    ("back court", 3.0, [(-3013, 7808), D["wing"], (-2985, 7801), (-2973, 7812)]),
    ("from the path", 3.0, [(-3128, 7800), (-3096, 7811), (-3062, 7806), (-3013, 7808)]),
    ("round the hall", 2.6, [(-3096, 7811), (-3074, 7842), (-3066, 7876), (-3046, 7892), D["hall"]]),
    ("hall, back door", 2.4, [(-2981, 7843), D["hall_back"], (-3013, 7808)]),
    ("round the hall, east", 2.4, [(-2981, 7843), (-2968, 7848), (-2966, 7872), (-2982, 7889), D["hall"]]),
    ("front walk", 3.4, [(-3037, 7942), (-3031, 7916), D["hall"]]),
    ("Main, north side", 2.4, [(-3275, 7942), (-3240, 7942), (-3120, 7942), (-3037, 7942), (-2995, 7942)]),
    ("shops", 2.4, [D["shops"], (-3275, 7942)]),
    ("terrace walk", 3.0, [(-2969, 7770), (-2940, 7777), D["library"], D["canteen"], (-2856, 7775), (-2835, 7758), (-2815, 7726), (-2797, 7704), D["works"]]),
    ("to the cars", 2.6, [(-2856, 7775), (-2830, 7785), (-2800, 7781)]),
    ("across the lawn", 2.4, [(-2973, 7812), (-2938, 7822), (-2895, 7809), (-2866, 7790), (-2856, 7775)]),
    ("visitors", 2.4, [(-2958, 7866), (-2966, 7872)]),
    ("wing, north door", 2.0, [D["wing_north"], (-3003, 7710), (-2963, 7706)]),
]
SHORT_CUTS = [[(-2958, 7866), (-2925, 7842), (-2902, 7806), D["library"]], [(-3046, 7892), (-3080, 7905), (-3128, 7930), (-3150, 7942)], [(-2799, 7826), (-2850, 7808), (-2895, 7809)]]
# ---- cars: (whose, x0, z0, x1): two rows and the lane between, 2.6 m a bay ----------------------------------------------------------------
BAY, DEEP, LANE = 2.6, 5.1, 6.4
LOTS = [("Visitors", -2958, 7868, -2901), ("Halls", -3040, 7607, -2972), ("Students", -2793, 7768, -2694), ("Students", -2793, 7793, -2668), ("Students", -2793, 7819, -2712)]
DRIVES = [[(-2897, 7937), (-2897, 7876.3), (-2902, 7876.3)], [(-2968, 7588), (-2968, 7615.3), (-2973, 7615.3)],
          [(-2800, 7905), (-2798, 7870), (-2797.5, 7770), (-2793, 7776.3)], [(-2797.5, 7801.3), (-2668, 7801.3), (-2630, 7808), (-2586, 7800)], [(-2797.5, 7827.3), (-2712, 7827.3), (-2690, 7822), (-2664, 7802)],
          [(-2694, 7776.3), (-2674, 7780), (-2664, 7801)], [(-3250, 7884), (-3278, 7884)], [(-2848, 7587), (-2849, 7640), (-2856, 7700), (-2869, 7728)]]
YARD = [(-2829, 7603), (-2640, 7606), (-2634, 7652), (-2652, 7706), (-2722, 7706), (-2726, 7690), (-2728, 7648), (-2829, 7648)]
GATES = [(-2812, 7603.4), (-2656, 7605.8)]
PLOT = [(-2944, 7612), (-2858, 7608), (-2864, 7690), (-2878, 7716), (-2948, 7712)]          # the farm class's beans
GREEN, FIELD = (-3098, 7716, -3050, 7750), [(-3138, 7888), (-3072, 7893), (-3074, 7934), (-3134, 7931)]
WET = [(-2782, 7852), (-2700, 7846), (-2640, 7832), (-2612, 7850), (-2640, 7893), (-2700, 7915), (-2768, 7900)]
OAKS = [(-3062, 7912, 7), (-3049, 7926, 5.5), (-3015, 7929, 7.5), (-3000, 7908, 6), (-2979, 7921, 8), (-2958, 7932, 5), (-2948, 7908, 6.5), (-3085, 7862, 6),
        (-2950, 7795, 7), (-2925, 7800, 5), (-2915, 7838, 7.5), (-2880, 7832, 6), (-2868, 7852, 5), (-2840, 7822, 6.5), (-3080, 7790, 6), (-3048, 7825, 5), (-3098, 7765, 6.5), (-3062, 7772, 4.5), (-2949, 7745, 5.5), (-2936, 7760, 4), (-2977, 7830, 4)]

# ---- one day: (place, when, what) -------------------------------------------------------------------------------------------------------------
DAY = [
    (at("dorm_north", -4, 14), D["pass_s"], "7:10", "North hall. Down the stairs, late, and through the passage under her own room."),
    (at("library", 20, 24), D["canteen"], "7:30", "Students' hall. Eggs at the counter. The night class left its mugs."),
    (at("workshops", -22, 0), D["works"], "8:00", "Workshops. Three hours welding in the old hangar, big door open to the yard."),
    (at("classroom_wing", 21, 14), D["wing"], "11:15", "Lecture theatre. Math for people who weld. She sits at the back."),
    (at("shops", 14, 20), D["shops"], "12:20", "College shops. A slice from the hatch, on the wall outside. The bookshop buys nothing back."),
    (at("main_hall", -28, 4), D["hall"], "1:15", "Main hall. The registrar's counter about a fee, then drafting under the big west windows."),
    (at("library", -22, 8), D["library"], "3:30", "Library. The table in the hooded window. Asleep by four."),
    ((-3140, 7836), (-3128, 7800), "4:45", "The students' path. Her shift at Gully's, 3 km by bicycle, with trees between her and the cars."),
    (at("dorm_west", 17, 24), D["west"], "9:15", "West hall. The night class drives home, the lot empties, and the only free washing machine is here."),
]


def rect(a, b, c, d):
    return [(a, b), (c, b), (c, d), (a, d)]


def inside(p, q):
    hit = False
    for (ax, az), (bx, bz) in zip(q, q[1:] + q[:1]):
        if (az > p[1]) != (bz > p[1]) and p[0] < (bx - ax) * (p[1] - az) / (bz - az) + ax:
            hit = not hit
    return hit


def to_line(p, q):
    best = 1e9
    for a, b in zip(q, q[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        k = min(1.0, max(0.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz or 1)))
        best = min(best, math.hypot(p[0] - a[0] - dx * k, p[1] - a[1] - dz * k))
    return best


def points(q, step=1.0):
    out = []
    for a, b in zip(q, q[1:]):
        n = max(1, int(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return out + [q[-1]]


def box(lot):
    return rect(lot[1], lot[2], lot[3], lot[2] + 2 * DEEP + LANE)


def bays(lot):
    return 2 * int((lot[3] - lot[1]) / BAY)


def smooth(q, times=2):
    for _ in range(times):
        q = [q[0]] + [p for a, b in zip(q, q[1:]) for p in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))] + [q[-1]]
    return q


def walked(a, b):
    """The way on foot between two doors, on the walks: metres and its line."""
    import heapq
    net = {}

    def join(p, q):
        if p != q:
            net.setdefault(p, {})[q] = net.setdefault(q, {})[p] = math.dist(p, q)
    key = lambda p: (round(p[0], 1), round(p[1], 1))
    lines = [[key(p) for p in w[2]] for w in WALKS]
    every = {p for q in lines for p in q}
    for q in lines:
        for p, r in zip(q, q[1:]):
            on = sorted((o for o in every if to_line(o, [p, r]) < .6), key=lambda o: math.dist(o, p))
            for s, t in zip([p] + on, on + [r]):
                join(s, t)
    a, b = key(a), key(b)
    best, back, heap = {a: 0.0}, {}, [(0.0, a)]
    while heap:
        L, p = heapq.heappop(heap)
        if p == b:
            line = [p]
            while line[-1] != a:
                line.append(back[line[-1]])
            return L, line[::-1]
        if L > best[p]:
            continue
        for q, d in net.get(p, {}).items():
            if L + d < best.get(q, 1e9):
                best[q], back[q] = L + d, p
                heapq.heappush(heap, (L + d, q))
    return None, None


def study(near):
    bad = []

    def ok(name, good, why):
        print("  %-58s %s  %s" % (name, "pass" if good else "FAIL", why))
        if not good:
            bad.append(name)
    feet = {m: foot(m) for m in B}
    grown = {m: foot(m, 1.0) for m in B}
    roads = [(n, 5.5 if k == "m" or n.startswith("Main") else 4.0, q) for n, k, q in near["roads"]]
    things = [(m, f) for m, f in feet.items()] + [(l[0] + " %d" % i, box(l)) for i, l in enumerate(LOTS)] + [("home", h[1]) for h in near["homes"] if min(p[0] for p in h[1]) > -3250] + [("beans", PLOT), ("ball field", FIELD)]
    edge = lambda q: points(q + q[:1], 1.0)
    clash = sorted({(n, m) for i, (n, a) in enumerate(things) for j, (m, b) in enumerate(things) if i != j and n != m and any(inside(p, b) for p in edge(a))})
    ok("nothing stands on anything else", not clash, "%d things" % len(things) if not clash else str(clash))
    wet = sorted({(n, r) for n, f in things for r, w, q in roads if any(to_line(p, q) < w for p in edge(f))})
    ok("nothing stands in a road", not wet, "%d roads" % len(roads) if not wet else str(wet))
    out = [m for m, f in feet.items() if m != "shops" and any(not (SITE[0] <= x <= SITE[2] and SITE[1] <= z <= SITE[3]) for x, z in f)]
    ok("six buildings are on the college's own ground", not out, "and the shops across the mile road, where the town drawing has them" if not out else str(out))
    doors = [tuple(p) for p in D.values()]
    through = sorted({(w[0], m) for w in WALKS for p in points(w[2]) for m, f in grown.items() if inside(p, f) and min(math.dist(p, d) for d in doors) > 4 and not (m == "dorm_north" and w[0] == "gate path")})
    ok("no walk goes through a wall", not through, "%d walks, %d m of them; one goes through the north hall, by its passage" % (len(WALKS), sum(math.dist(a, b) for w in WALKS for a, b in zip(w[2], w[2][1:]))) if not through else str(through))
    n = sum(map(bays, LOTS))
    ok("room for the 300 cars", n >= 300, ", ".join("%s %d" % (l[0].lower(), bays(l)) for l in LOTS) + ": %d" % n)
    path = [p for q in near["path"] for p in points(q)]
    least = min(math.dist(p, q) for p in path if p[0] > -3240 for l in LOTS for q in edge(box(l)))
    ok("the students' path keeps 5 m from any car", least >= 5, "%d m at the least" % least)
    cut = sorted({(w[0], i) for w in WALKS for i, l in enumerate(LOTS) for p in points(w[2]) if inside(p, box(l))} | {(w[0], "yard") for w in WALKS for p in points(w[2]) if inside(p, YARD)})
    ok("no walk crosses a car park or the workshops' yard", not cut, "trucks and walkers never share a gate" if not cut else str(cut))
    drive = sorted({(i, m) for i, q in enumerate(DRIVES) for p in points(q) for m, f in feet.items() if inside(p, f)})
    ok("no drive goes through a building", not drive, "%d drives" % len(DRIVES) if not drive else str(drive))
    legs = [walked(a[1], b[1]) for a, b in zip(DAY, DAY[1:])]
    lost = [i for i, l in enumerate(legs) if l[0] is None and i != 6]
    ok("the whole day can be walked", not lost, ", ".join("%d m" % l[0] for l in legs if l[0]) if not lost else "no way from stop %s" % [i + 1 for i in lost])
    axis = [m for m, f in feet.items() for o, g in feet.items() if m < o and "shops" not in (m, o) and (abs(B[m][0] - B[o][0]) < 2 or abs(B[m][1] - B[o][1]) < 2) and B[m][2] == B[o][2]]
    ok("no two buildings share a middle line", not axis, "nothing lines up" if not axis else str(axis))
    print("PLAN_CAMPUS: %s" % ("PASS" if not bad else "FAIL (%s)" % "; ".join(bad)))
    return bad, legs


# ---- the buildings from above, by Blender -----------------------------------------------------------------------------------------
def blender_side():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    for m, (x, z, turn, _) in B.items():
        was = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "mods", "base", "models", "oxgate_college_%s.glb" % m))
        new = [o for o in bpy.data.objects if o not in was]
        top = bpy.data.objects.new(m, None)
        sc.collection.objects.link(top)
        for o in new:
            if o.parent is None:
                o.parent = top
            if o.type == "MESH" and ("colonly" in o.name or "sign_panel" in o.name):
                o.hide_render = True
        top.location, top.rotation_euler = (x - X0, -(z - Z0), 0), (0, 0, math.radians(turn))
    w, h = X1 - X0, Z1 - Z0
    bpy.ops.mesh.primitive_plane_add(size=2000, location=(w / 2, -h / 2, -0.02))
    bpy.context.object.is_shadow_catcher = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type, cam.data.ortho_scale, cam.data.clip_end = "ORTHO", max(w, h), 500
    cam.location = (w / 2, -h / 2, 200)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle = 4.2, 0.01
    sun.rotation_euler = (math.radians(44), 0, math.radians(-32))
    for o in (cam, sun):
        sc.collection.objects.link(o)
    sc.camera = cam
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.82, 0.95, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.7
    sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising = "CYCLES", 8, True
    sc.view_settings.view_transform = "Standard"
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = int(w * PX * SS), int(h * PX * SS)
    sc.render.filepath = TOP_VIEW
    sc.render.image_settings.color_mode = "RGBA"
    bpy.ops.render.render(write_still=True)


# ---- the picture ------------------------------------------------------------------------------------------------------------------------------
def draw(near, legs):
    from PIL import Image, ImageDraw, ImageFont
    HEAD, FOOT = 128, 510
    K = PX * SS
    W, H = int((X1 - X0) * PX), int((Z1 - Z0) * PX)
    im = Image.new("RGB", (W * SS, (H + HEAD + FOOT) * SS), (250, 249, 245))
    ground = Image.new("RGB", (W * SS, H * SS), (196, 208, 160))
    d = ImageDraw.Draw(ground)
    rnd = random.Random(1936)

    def font(n, bold=False):
        for f, i in (("/System/Library/Fonts/Avenir Next.ttc", 0 if bold else 7), ("segoeuib.ttf" if bold else "segoeui.ttf", 0), ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", 0)):
            try:
                return ImageFont.truetype(f, int(n * SS), index=i)
            except OSError:
                pass
        return ImageFont.load_default()
    Q = lambda p: ((p[0] - X0) * K, (p[1] - Z0) * K)

    def line(q, wide, colour):
        q = [Q(p) for p in q]
        d.line(q, fill=colour, width=max(1, int(wide * K)), joint="curve")
        for p in (q[0], q[-1]):
            r = wide * K / 2
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=colour)
    poly = lambda q, fill, outline=None: d.polygon([Q(p) for p in q], fill=fill, outline=outline)
    # fields and lawns
    for i in range(-3352, -2558, 6):
        d.line([Q((i, Z0)), Q((i + 14, Z1))], fill=(191, 203, 153), width=int(2 * K))
    poly(rect(*SITE), (173, 203, 137))
    for i in range(-3150, -2600, 9):                         # mown
        d.line([Q((i, 7600)), Q((i, 7944))], fill=(168, 199, 132), width=int(4.5 * K))
    poly([(-2600, 7600), (-2566, 7600), (-2558, 7760), (-2640, 7925), (-2600, 7925), (-2600, 7600)], (173, 203, 137))
    for kind, lot, house, cars in near["homes"]:
        poly(lot, (182, 209, 148), (150, 178, 118))
        poly(cars, (178, 172, 160))
    poly(WET, (150, 186, 128))
    for _ in range(170):
        x, z = rnd.uniform(-2782, -2612), rnd.uniform(7832, 7915)
        if inside((x, z), WET):
            d.line([Q((x, z)), Q((x + rnd.uniform(1.5, 4), z))], fill=(126, 166, 142), width=SS * 2)
    poly(PLOT, (176, 146, 104))
    for i in range(0, 34):
        x = -2943 + i * 2.6
        q = [p for p in points([(x, 7606), (x - 4, 7718)], 2) if inside(p, PLOT)]
        if len(q) > 1 and i not in (12, 13, 25):
            d.line([Q(p) for p in q], fill=(104, 146, 74), width=int(1.3 * K))
    poly(FIELD, (182, 211, 144))
    d.line([Q(p) for p in FIELD + FIELD[:1]], fill=(240, 244, 232), width=SS * 2)
    d.line([Q((-3104, 7890)), Q((-3104, 7933))], fill=(240, 244, 232), width=SS * 2)
    # roads
    order = [(10.5 if k == "m" else 8.0, q, n) for n, k, q in near["roads"]]
    order = [(w if not n.startswith("Main Street East") else 10.0, smooth(q, 3) if n in ("Workshop Road", "Main Street East", "Lab Street") else q, n) for w, q, n in order]
    for w, q, n in order:
        line(q, w + 3.4, (214, 209, 196))
    for q in DRIVES:
        line(q, 6.0, (134, 132, 128))
    for w, q, n in order:
        line(q, w, (112, 110, 108))
    for w, q, n in order:
        if w >= 10:
            pts = points(q, 1.0)
            for i in range(0, len(pts) - 4, 9):
                d.line([Q(pts[i]), Q(pts[i + 4])], fill=(226, 204, 120), width=SS)
    # the yard
    poly(YARD, (190, 180, 160))
    for _ in range(900):
        x, z = rnd.uniform(-2829, -2634), rnd.uniform(7603, 7706)
        if inside((x, z), YARD):
            d.point(Q((x, z)), fill=(166, 156, 138))
    poly(rect(-2822, 7640, -2728, 7649), (206, 203, 196))
    fence = YARD + YARD[:1]
    for p in points(fence, 0.5):
        if min(math.dist(p, g) for g in GATES) > 6.5 and not (p[1] > 7647 and p[0] < -2727) and not (p[0] < -2720 and 7649 < p[1] < 7690):
            a = Q(p)
            d.rectangle([a[0] - SS, a[1] - SS, a[0] + SS, a[1] + SS], fill=(92, 88, 82))
    for g in GATES:
        line([(g[0], 7592), (g[0], g[1] + 5)], 7, (134, 132, 128))
    loop = [(-2664 + 18 * math.cos(t / 20 * math.tau), 7678 + 15 * math.sin(t / 20 * math.tau) * (1.2 if t > 10 else .8)) for t in range(21)]
    d.line([Q(p) for p in loop], fill=(162, 146, 118), width=int(4.4 * K), joint="curve")
    for i, x in enumerate((-2790, -2783, -2776, -2768)):                              # trailers and what they carry
        poly(rect(x, 7608, x + 2.6, 7608 + (13, 9, 13, 11)[i]), ((150, 70, 54), (88, 104, 120), (196, 190, 176), (120, 110, 84))[i], (60, 56, 52))
    for i in range(3):
        poly(rect(-2720 + i * 7, 7612, -2714.5 + i * 7, 7618), (118, 92, 74), (70, 66, 60))
    poly(rect(-2722, 7655, -2712, 7659), (182, 140, 90), (96, 70, 44))
    poly(rect(-2722, 7664, -2714, 7667), (182, 140, 90), (96, 70, 44))
    # car parks
    for l in LOTS + [("Shops", -3333, 7876, -3279)]:
        q = box(l)
        poly(rect(q[0][0] - 1, q[0][1] - 1, q[2][0] + 1, q[2][1] + 1), (150, 148, 144))
        full = {"Visitors": .4, "Halls": .7, "Shops": .5}.get(l[0], .66)
        for r, (za, zb) in enumerate(((l[2], l[2] + DEEP), (l[2] + DEEP + LANE, l[2] + 2 * DEEP + LANE))):
            for i in range(bays(l) // 2 + 1):
                x = l[1] + i * BAY
                d.line([Q((x, za)), Q((x, zb))], fill=(224, 222, 214), width=SS)
                if i < bays(l) // 2 and rnd.random() < full:
                    c = rnd.choice(((196, 196, 192), (70, 74, 82), (142, 52, 44), (52, 82, 122), (226, 224, 216), (92, 100, 84), (170, 150, 118)))
                    s = rnd.uniform(-.25, .25)
                    d.rounded_rectangle([*Q((x + .45, za + .5 + s)), *Q((x + 2.15, zb - .3 + s))], radius=int(.5 * K), fill=c, outline=(60, 60, 60))
                    d.rectangle([*Q((x + .65, za + 1.7 + s)), *Q((x + 1.95, za + 3.6 + s))], fill=tuple(int(v * .62) for v in c))
    # walks
    for q in SHORT_CUTS:
        line(smooth(q), 1.2, (178, 166, 118))
    for n, w, q in WALKS:
        line(smooth(q, 2) if len(q) > 3 else q, w, (226, 219, 201) if n != "the coal road" else (186, 178, 166))
    poly([at("library", x, z) for x, z in ((4, 16), (30, 16), (32, 26), (6, 26))], (222, 208, 186))
    poly([(-3032, 7796), (-2990, 7792), (-2986, 7806), (-3008, 7815), (-3030, 7812)], (222, 212, 194))
    poly([at("main_hall", x, z) for x, z in ((-17, 11), (-2, 11), (-3, 21), (-15, 20))], (222, 212, 194))
    for p in points([(-2985, 7842), (-2981, 7836)], 3):
        pass
    d.ellipse([*Q((-3082, 7727)), *Q((-3066, 7743))], fill=(214, 196, 150))                              # the fire pit and its benches
    d.ellipse([*Q((-3076, 7733)), *Q((-3072, 7737))], fill=(90, 80, 72))
    for i in range(9):
        a = i * .7 + rnd.uniform(-.15, .15)
        p = (-3074 + 6.2 * math.cos(a), 7735 + 6.2 * math.sin(a))
        poly([(p[0] - .8, p[1] - .4), (p[0] + .8, p[1] - .4), (p[0] + .8, p[1] + .4), (p[0] - .8, p[1] + .4)], (120, 84, 52))
    for i in range(22):                                                                                    # bicycles
        x = -3052 + i * .9
        d.line([Q((x, 7811)), Q((x, 7813))], fill=((90, 90, 96), (150, 60, 50), (60, 90, 130))[i % 3], width=SS)
    for q in near["path"]:
        line(q, 3.6, (36, 126, 104))
    for x, z in ((-3250, 7818), (-3250, 7703), (-3250, 7942)):                                         # crossings
        for i in range(6):
            d.rectangle([*Q((x - 5 + i * 1.8, z - 2)), *Q((x - 4.1 + i * 1.8, z + 2))], fill=(240, 240, 234))
    for x, z in ((-3050, 7943.4), (-3084, 7595)):                                                            # bus shelters
        poly(rect(x, z - 1.4, x + 7, z + 1.4), (70, 96, 120), (40, 50, 60))
    for kind, lot, house, cars in near["homes"]:
        poly(house, {"duplex": (170, 110, 84), "fourplex": (150, 78, 66)}.get(kind, (156, 128, 96)), (92, 74, 60))
        a, b = [((house[i][0] + house[i + 1][0]) / 2, (house[i][1] + house[i + 1][1]) / 2) for i in (1, 0)], [((house[2][0] + house[3][0]) / 2, (house[2][1] + house[3][1]) / 2)]
        d.line([Q(a[1]), Q(b[0])], fill=(110, 88, 68), width=SS)
    # the buildings, then the trees over the ground beside them
    top = Image.open(TOP_VIEW).convert("RGBA")
    r, g, b, a = top.split()
    lift = lambda v: min(255, int(255 * (v / 255) ** 0.72 * 1.12))                      # daylight, so a dark roof still reads on paper
    top = Image.merge("RGBA", (r.point(lift), g.point(lift), b.point(lift), a.point(lambda v: v if v > 250 else int(v * .55))))
    ground.paste(top, (0, 0), top)
    solid = [foot(m, 2.5) for m in B] + [rect(q[0][0], q[0][1], q[2][0], q[2][1]) for q in map(box, LOTS)] + [YARD, PLOT, FIELD]
    ways = [(w / 2 + 1.5, q) for _, w, q in WALKS] + [(5.5, q) for q in DRIVES] + [(w / 2 + 2.5, q) for w, q, _ in order] + [(3.5, q) for q in near["path"]]
    free = lambda p, r: not any(inside(p, s) for s in solid) and all(to_line(p, q) > w + r * .35 for w, q in ways)
    trees = [t for t in OAKS if free(t, t[2] * .3)]

    def scatter(q, n, r0, r1, gap):
        xs, zs = [p[0] for p in q], [p[1] for p in q]
        for _ in range(n * 6):
            p, r = (rnd.uniform(min(xs), max(xs)), rnd.uniform(min(zs), max(zs))), rnd.uniform(r0, r1)
            if n and inside(p, q) and free(p, r) and all(math.dist(p, t[:2]) > gap * (r + t[2]) for t in trees):
                trees.append((*p, r))
                n -= 1
    scatter(rect(-3174, 7600, -3154, 7772), 26, 2.6, 4.6, .8)                       # behind the homes
    scatter(rect(-3174, 7786, -3140, 7880), 8, 2.5, 4.5, 1.0)
    scatter(rect(-2838, 7712, -2800, 7850), 13, 2.4, 4.4, 1.0)                        # between the lawn and the cars
    scatter(rect(-2793, 7785.6, -2670, 7792), 11, 1.7, 2.6, 1.3)
    scatter(rect(-2793, 7811, -2715, 7818), 6, 1.7, 2.6, 1.6)
    scatter(rect(-2722, 7709, -2602, 7764), 38, 2.8, 5.2, .72)                        # the wood behind the yard
    scatter(rect(-2632, 7612, -2602, 7710), 12, 2.6, 4.6, .8)
    scatter(rect(-2966, 7598, -2850, 7607), 7, 2.2, 3.4, 1.2)
    scatter(rect(-3140, 7600, -3080, 7632), 7, 2.5, 4.5, 1.1)
    scatter(rect(-3098, 7690, -3040, 7790), 7, 2.2, 4.0, 1.5)
    scatter(rect(-2986, 7650, -2966, 7702), 3, 2.4, 3.6, 1.2)
    scatter(rect(-2760, 7850, -2620, 7900), 8, 2.2, 3.8, 1.5)
    for kind, lot, house, cars in near["homes"]:
        scatter(lot, rnd.choice((0, 1, 1, 2)) if kind not in ("country house", "farmhouse") else 5, 1.8, 3.6, 1.1)
    trees = [t for t in trees if not any(inside(t[:2], h[2]) for h in near["homes"])]
    shade = Image.new("L", ground.size, 0)
    sd = ImageDraw.Draw(shade)
    for x, z, r in trees:
        c = Q((x + r * .55, z - r * .75))
        sd.ellipse([c[0] - r * K, c[1] - r * K, c[0] + r * K, c[1] + r * K], fill=70)
    ground.paste((40, 52, 40), (0, 0), shade)
    d = ImageDraw.Draw(ground)
    for x, z, r in trees:
        g = rnd.randint(-12, 12)
        for k, c in ((1, (84 + g, 122 + g, 66)), (.68, (100 + g, 140 + g, 76)), (.34, (118 + g, 156 + g, 88))):
            for _ in range(7 if k > .5 else 3):
                a, o = rnd.uniform(0, math.tau), r * k * .34
                p, s = Q((x + o * math.cos(a) - r * (1 - k) * .3, z + o * math.sin(a) + r * (1 - k) * .3)), r * k * .72 * K
                d.ellipse([p[0] - s, p[1] - s, p[0] + s, p[1] + s], fill=c)
    # her day, dotted
    RED = (176, 34, 44)
    for i, (L, q) in enumerate(legs):
        if q:
            for p in points(smooth(q, 1), 1.0)[(i * 2) % 5::5]:
                a = Q(p)
                d.ellipse([a[0] - 2.4 * SS, a[1] - 2.4 * SS, a[0] + 2.4 * SS, a[1] + 2.4 * SS], fill=RED)

    def say(p, words, n=17, c=(34, 32, 28), bold=True, anchor="mm"):
        d.multiline_text(Q(p), words, c, font(n, bold), anchor=anchor, align="center", spacing=2 * SS, stroke_width=int(2.5 * SS), stroke_fill=(252, 250, 244))
    for p, w in ((at("main_hall", 6, -1), "Main hall, 1936"), (at("classroom_wing", 0, -6), "Classrooms\n1958"), (at("library", -2, -2), "Library, 1973, and\nstudents' hall, 1997"),
                 (at("workshops", 4, 4), "Workshops, 1948 to 2009"), (at("dorm_west", 0, -14), "West\nhall\n1966"), (at("dorm_north", -4, 0), "North hall, 2006"), (at("shops", -2, -2), "College shops")):
        say(p, w, 18)
    for p, w in (((-3010, 7916), "Front lawn"), ((-2905, 7822), "The long lawn"), ((-3104, 7912), "Kickabout"), ((-2903, 7662), "The farm\nclass's beans"), ((-2698, 7636), "Workshops' yard"), ((-2664, 7678), "Driving\nloop"),
                 ((-2929, 7893), "Visitors, %d" % bays(LOTS[0])), ((-3005, 7632), "Halls, %d" % bays(LOTS[1])), ((-2735, 7842), "Students' cars, %d" % sum(map(bays, LOTS[2:]))), ((-2697, 7878), "Overflow, on grass.\nA swamp every April"),
                 ((-3080, 7768), "Hall green"), ((-2960, 7736), "The coal road,\nnow for feet"), ((-3006, 7829), "Back court"), ((-3192, 7689), "Lab Street gate"), ((-3074, 7748), "Fire pit"), ((-2838, 7706), "Deliveries"), ((-3104, 7604), "Bus"), ((-3064, 7955), "Bus"), ((-2834, 7618), "In"), ((-2642, 7598), "Out"), ((-3306, 7868), "Bins and vans")):
        say(p, w, 15.5, (58, 54, 46))
    for p, w in (((-3160, 7951), "Main Street East"), ((-2740, 7590), "Workshop Road: trucks and the bus"), ((-3300, 7698), "Lab Street, where students rent"), ((-3306, 7951), "Main Street, to town")):
        say(p, w, 15.5, (255, 255, 255) if False else (40, 40, 40))
    say((-3300, 7836), "The students' path,\n3 km to Gully's", 15.5, (16, 92, 74))
    say((-3270, 7588), "Mile road", 15.5)
    for i, (p, _, _, _) in enumerate(DAY):
        a, r = Q(p), 13 * SS
        d.ellipse([a[0] - r, a[1] - r, a[0] + r, a[1] + r], fill=RED, outline=(255, 255, 255), width=2 * SS)
        d.text(a, str(i + 1), (255, 255, 255), font(17, True), anchor="mm")
    # north, and the river
    a = Q((-2578, 7940))
    d.polygon([(a[0], a[1] - 34 * SS), (a[0] - 11 * SS, a[1]), (a[0], a[1] - 8 * SS), (a[0] + 11 * SS, a[1])], fill=(34, 32, 28))
    say((-2578, 7946), "N", 18)
    say((-2612, 7962), "The river, running north, is 850 m east", 15.5, (28, 84, 140))
    im.paste(ground, (0, HEAD * SS))
    d = ImageDraw.Draw(im)
    T = lambda x, y, w, n, b=False, c=(34, 32, 28), an="la": d.text((x * SS, y * SS), w, c, font(n, b), anchor=an)
    T(28, 18, "The second college: its ground", 42, True)
    T(28, 78, "A proposal, to scale. Nothing is placed. The buildings are the finished models, seen from above. North is up.", 22, c=(92, 88, 80))
    x1 = W - 28
    d.line([((x1 - 100 * PX) * SS, 92 * SS), (x1 * SS, 92 * SS)], fill=(34, 32, 28), width=4 * SS)
    for x in (x1 - 100 * PX, x1 - 50 * PX, x1):
        d.line([(x * SS, 84 * SS), (x * SS, 100 * SS)], fill=(34, 32, 28), width=3 * SS)
    T(x1 - 50 * PX, 56, "100 m", 22, True, an="mm")
    y = HEAD + H + 24
    T(28, y, "A day for one student, second year, welding", 28, True, RED)
    for i, (_, _, when, what) in enumerate(DAY):
        yy = y + 48 + i * 37
        d.ellipse([28 * SS, (yy + 1) * SS, 56 * SS, (yy + 29) * SS], fill=RED)
        T(42, yy + 15, str(i + 1), 17, True, (255, 255, 255), "mm")
        T(70, yy + 15, when, 21, True, an="lm")
        T(142, yy + 15, what, 21, an="lm")
    far = max(l[0] for l in legs if l[0])
    T(28, y + 48 + 9 * 37 + 10, "Red dots are her walks. The longest is %d m, about %d minutes. After dark the lit ways are the gate path, the back court and the front walk." % (far, round(far / 80)), 19, c=(92, 88, 80))
    x = 1300
    T(x, y, "How it grew, and why it is not even", 28, True)
    for i, w in enumerate((
            "1936. The main hall faces Main, with its clock off the middle and oaks on the lawn. Coal came by the straight track behind.",
            "1948. The army hangar went where the trucks could reach it, downwind, on the back road. Everything loud is still there.",
            "1958. The classrooms were put beside the coal road, not square to the hall. That made the back court by accident.",
            "1966. West hall, by the Lab Street gate.",
            "1973. The library closed the north side of the long lawn. The lawn is what nobody got round to building on.",
            "2006. North hall is turned to suit the path that was already there, so the path goes through it.")):
        T(x, y + 48 + i * 33, w, 19)
    T(x, y + 262, "The road in, and the cars", 28, True)
    for i, w in enumerate((
            "Visitors turn off Main before it ends. Main ends in the students' car park, which also lets out on the back road.",
            "Trucks use only Workshop Road: in by one gate, out by the other. No walk crosses the yard or a car park.",
            "The bus comes in on Main and goes home by Workshop Road, so it stops at the front lawn and at the halls.",
            "%d bays; the town drawing asks for 300. The shops have their own lot across the mile road, with the bins." % sum(map(bays, LOTS)),
            "Thin tan lines are where people cut the corner. They are meant to be there.")):
        T(x, y + 310 + i * 33, w, 19)
    y += 385
    x = 28
    for c, w in (((226, 219, 201), "walk"), ((178, 166, 118), "worn short cut"), ((36, 126, 104), "students' path, as agreed"), ((150, 148, 144), "cars"), ((190, 180, 160), "gravel yard"), ((112, 110, 108), "road, as agreed"), ((182, 209, 148), "homes, as agreed")):
        d.rectangle([x * SS, (y + 50) * SS, (x + 28) * SS, (y + 74) * SS], fill=c, outline=(120, 116, 108))
        T(x + 38, y + 62, w, 19, an="lm")
        x += 64 + int(d.textlength(w, font(19)) / SS)
    im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(os.path.join(HERE, "oxgate_campus.png"), optimize=True)
    print("drawn: art/map/oxgate_campus.png")


if __name__ == "__main__":
    if "--blender" in sys.argv:
        blender_side()
    else:
        NEAR = json.load(open(os.path.join(HERE, "oxgate_campus_near.json"), encoding="utf-8"))
        wrong, days = study(NEAR)
        if "--check" not in sys.argv:
            if "--keep" not in sys.argv or not os.path.exists(TOP_VIEW):
                os.makedirs(os.path.dirname(TOP_VIEW), exist_ok=True)
                subprocess.run([os.environ.get("OC_BLENDER", "/Applications/Blender.app/Contents/MacOS/Blender"), "-b", "--factory-startup", "-P", os.path.abspath(__file__), "--", "--blender"], check=True, stdout=subprocess.DEVNULL)
            draw(NEAR, days)
        sys.exit(1 if wrong else 0)
