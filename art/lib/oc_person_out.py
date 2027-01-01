"""What a painted person's script (art/town_woman.py) writes once the body is modelled: her image, her smooth skin near and far, and the eleven parts
a body is hit and cut by.

  mods/base/models/people_painted/town_woman.json   the skin: points tied to up to four bones, read by core/painted_rig.gd
  mods/base/models/town_woman.glb                   the same body in eleven parts, limbs hanging straight down, with the image
  art/data/town_woman_sheet.png                     the image on its own, to look at
"""
import json
import os
import sys

import numpy as np

import oc_body as ob
from oc_body import V, BONES

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FAR_SHARE = 0.34            # of the near model's triangles
DRAWN = 512                 # the islands are laid out on an image this wide,
SCALE = 2                   # and painted this many times as large: a face has to hold close up on a 4K screen
KNUCKLE = .094                                        # the middle knuckle, below the wrist (town_woman.py, hand)
ROUND = ("face", "hair", "ear", "brim", "bun")      # what the near model draws with four triangles for one, bent to the form: a head is looked at, and seen against the sky
CUT = (300, 470, 40, 28)    # where the image is flesh: the ends of a severed part
PARTS = {                   # a part: the bones it carries, the bone it turns with, what it hangs from
    "hips": (["hips"], "hips", None), "torso": (["waist", "chest", "collar_l", "collar_r"], "waist", "hips"),
    "head": (["neck", "head"], "head", "torso"),
    "upper_arm_l": (["upper_l"], "upper_l", "torso"), "forearm_l": (["fore_l", "hand_l"], "fore_l", "upper_arm_l"),
    "thigh_l": (["thigh_l"], "thigh_l", "hips"), "shin_l": (["shin_l", "shoe_l"], "shin_l", "thigh_l"),
    "upper_arm_r": (["upper_r"], "upper_r", "torso"), "forearm_r": (["fore_r", "hand_r"], "fore_r", "upper_arm_r"),
    "thigh_r": (["thigh_r"], "thigh_r", "hips"), "shin_r": (["shin_r", "shoe_r"], "shin_r", "thigh_r"),
}


def four(w):
    """A point's four strongest bones."""
    top = sorted(w.items(), key=lambda kv: -kv[1])[:4]
    total = sum(v for _, v in top)
    top += [(top[0][0], 0.0)] * (4 - len(top))
    return [BONES.index(k) for k, _ in top], [v / total for _, v in top]


def split(P, N, T, U, weights):
    """One corner for each point and place on the image it is drawn with."""
    seen, pts, tris = {}, [], []
    for t, u in zip(T, U):
        row = []
        for i, uv in zip(t, u):
            key = (int(i), round(float(uv[0]), 3), round(float(uv[1]), 3))
            if key not in seen:
                seen[key] = len(pts)
                pts.append(key)
            row.append(seen[key])
        tris.append(row)
    idx = np.array([k[0] for k in pts])
    bw = [four(weights[i]) for i in idx]
    return {"p": P[idx], "n": N[idx], "uv": np.array([[k[1], k[2]] for k in pts]), "bones": [b for b, _ in bw], "weights": [w for _, w in bw],
            "tris": np.array(tris), "of": idx}


def record(m, W, H):
    seat = [BONES.index(k) for k in ("hips", "thigh_l", "thigh_r")]
    head = [BONES.index(k) for k in ("head", "neck")]
    flags = []
    for b, w in zip(m["bones"], m["weights"]):
        flags += [round(sum(x for i, x in zip(b, w) if i in seat), 3), round(sum(x for i, x in zip(b, w) if i in head), 3)]
    r = lambda a, n: [round(float(x), n) for x in np.asarray(a).reshape(-1)]
    return {"points": r(m["p"], 5), "normals": r(m["n"], 4), "uv": r(m["uv"] / V(W, H), 5), "bones": [int(x) for b in m["bones"] for x in b],
            "weights": r(m["weights"], 4), "flags": flags, "triangles": [int(x) for x in m["tris"].reshape(-1)]}


def bounds(b, rest):
    """The box each bone's own points fill, about the joint with the limb hanging straight down."""
    out = {}
    lead = [max(w.items(), key=lambda kv: kv[1])[0] for w in b.w]
    for k in BONES:
        q = np.array([rest.turn[k].T @ (p - rest.at[k]) for p, l in zip(b.P, lead) if l == k])
        if not len(q):
            q = np.zeros((1, 3))
        out[k] = [round(float(x), 4) for x in list(q.min(0)) + list(q.max(0) - q.min(0))]
    return out


KEEP_INVERT, KEEP_FACTOR = True, 1.0


def far_model(b, share, keep=None):
    """The same body in about a third of the triangles: Blender takes edges out, keeping the image's seams and the bones."""
    import bpy
    me = bpy.data.meshes.new("far")
    me.from_pydata([tuple(p) for p in b.P], [], [list(map(int, t)) for t in b.T])
    uv = me.uv_layers.new(name="UVMap")
    for i, u in enumerate(b.U.reshape(-1, 2)):
        uv.data[i].uv = (u[0], u[1])
    o = bpy.data.objects.new("far", me)
    bpy.context.scene.collection.objects.link(o)
    groups = {k: o.vertex_groups.new(name=k) for k in BONES}
    for i, w in enumerate(b.w):
        for k, v in w.items():
            groups[k].add([i], float(v), "REPLACE")
    mod = o.modifiers.new("less", "DECIMATE")
    mod.ratio = share
    mod.use_symmetry, mod.symmetry_axis = True, "X"
    if keep is not None:                                               # hold on to these points' shape: the rest gives more
        g = o.vertex_groups.new(name="keep")
        for i, v in enumerate(keep):
            g.add([i], float(v), "REPLACE")
        mod.vertex_group, mod.invert_vertex_group, mod.vertex_group_factor = "keep", KEEP_INVERT, KEEP_FACTOR
    done = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    done.calc_loop_triangles()
    P = np.array([v.co[:] for v in done.vertices])
    names = [g.name for g in o.vertex_groups]
    weights = [{names[g.group]: g.weight for g in v.groups if g.weight > 0.004 and names[g.group] != "keep"} or {"hips": 1.0} for v in done.vertices]
    luv = done.uv_layers[0].data
    T = np.array([t.vertices[:] for t in done.loop_triangles])
    U = np.array([[luv[l].uv[:] for l in t.loops] for t in done.loop_triangles])
    far = ob.Body(b.W, b.H)
    far.P, far.T = P, T
    gone = np.array([np.argmin(((b.P - p) ** 2).sum(1)) for p in P])       # the point of the near model each was
    N = far.normals(b.turned()[gone])
    bpy.data.objects.remove(o)
    return split(P, N, T, U, weights)


def part_of(b):
    """Which part each triangle belongs to: the one its corners follow most."""
    which = {bone: part for part, (bones, _, _) in PARTS.items() for bone in bones}
    names = list(PARTS)
    share = np.zeros((len(b.P), len(names)))
    for i, w in enumerate(b.w):
        for k, v in w.items():
            share[i, names.index(which[k])] += v
    return [names[int(np.argmax(share[t].sum(0)))] for t in b.T]


def joints(rest):
    """Where each part's joint is on her, and where the part hangs in the model: limbs straight down."""
    at, hang = {}, {}
    up = V(0, 1, 0)
    at["hips"] = rest.at["hips"] + up * 0.07
    at["torso"] = rest.at["hips"] + up * 0.14
    at["head"] = rest.at["head"]
    hang.update(hips=at["hips"], torso=at["torso"], head=at["head"])
    for s in ("_l", "_r"):
        at["upper_arm" + s], at["forearm" + s] = rest.at["upper" + s], rest.at["fore" + s]
        at["thigh" + s], at["shin" + s] = rest.at["thigh" + s], rest.at["shin" + s]
        hang["upper_arm" + s] = rest.at["upper" + s]
        hang["forearm" + s] = rest.at["upper" + s] - up * 0.31
        hang["thigh" + s], hang["shin" + s] = rest.at["thigh" + s], rest.at["shin" + s]
    return at, hang


def parts_model(b, rest, name, sheet):
    """The eleven parts, each closed with flesh where it was joined to the next."""
    import bpy
    belongs = part_of(b)
    at, hang = joints(rest)
    edges = {}
    for i, t in enumerate(b.T):
        for k in range(3):
            edges.setdefault(tuple(sorted((int(t[k]), int(t[(k + 1) % 3])))), []).append(i)
    mat = bpy.data.materials.new("person")
    mat.use_nodes = True
    mat.use_backface_culling = False
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.91
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(sheet)
    mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    flesh = ((CUT[0] + CUT[2] / 2) / DRAWN, (CUT[1] + CUT[3] / 2) / DRAWN)
    objects, count = {}, 0
    for part, (bones, lead, parent) in PARTS.items():
        tri = [i for i, p in enumerate(belongs) if p == part]
        turn = rest.turn[lead].T
        move = lambda p, part=part, turn=turn: turn @ (p - at[part])       # about the part's own joint
        pts, faces, uvs = [], [], []
        local = {}
        for i in tri:
            row = []
            for v in b.T[i]:
                if int(v) not in local:
                    local[int(v)] = len(pts)
                    pts.append(move(b.P[v]))
                row.append(local[int(v)])
            faces.append(row)
            uvs.append([(u[0] / b.W, u[1] / b.H) for u in b.U[i]])
        smooth = len(faces)
        # the cut: edges whose other triangle went to another part, joined into rings and closed
        nxt = {}
        for (a, c), ts in edges.items():
            mine = [i for i in ts if belongs[i] == part]
            if len(mine) == 1 and len(ts) == 2:
                t = [int(x) for x in b.T[mine[0]]]
                k = t.index(a)
                a, c = (a, c) if t[(k + 1) % 3] == c else (c, a)
                nxt[c] = a                                                 # the cap winds the other way from its neighbour
        while nxt:
            start = next(iter(nxt))
            ring, v = [start], nxt.pop(start)
            while v != start and v in nxt:
                ring.append(v)
                v = nxt.pop(v)
            if len(ring) < 3:
                continue
            q = [move(b.P[v]) for v in ring]
            base = len(pts)
            pts += q + [np.mean(q, 0)]
            for k in range(len(ring)):
                faces.append([base + k, base + (k + 1) % len(ring), base + len(ring)])
                uvs.append([flesh] * 3)
        me = bpy.data.meshes.new(part)
        me.from_pydata([(p[0], -p[2], p[1]) for p in pts], [], faces)
        layer = me.uv_layers.new(name="UVMap")
        for i, u in enumerate(uvs):
            for k in range(3):
                layer.data[3 * i + k].uv = (u[k][0], 1 - u[k][1])
        me.polygons.foreach_set("use_smooth", [True] * smooth + [False] * (len(faces) - smooth))
        me.materials.append(mat)
        me.update()
        o = bpy.data.objects.new(part, me)
        bpy.context.scene.collection.objects.link(o)
        h = hang[part] - (hang[parent] if parent else 0)
        o.location = (h[0], -h[2], h[1])
        if parent:
            o.parent = objects[parent]
        objects[part] = o
        count += len(faces)
    out = os.path.join(ROOT, "mods", "base", "models", name + ".glb")
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True, export_apply=True, export_materials="EXPORT",
                              export_normals=True, export_texcoords=True, export_image_format="AUTO",
                              export_animations=False, export_cameras=False, export_lights=False)
    return out, count


def enlarge(b, k):
    """The same islands on an image k times as wide."""
    b.W, b.H, b.U = b.W * k, b.H * k, b.U * k
    b.islands = {n: tuple(i * k for i in box) for n, box in b.islands.items()}


def rounded(b, isles, bend=.75):
    """A copy whose triangles on these islands are each cut in four, the new points drawn out on to the curve their corners' normals
    give (Phong tessellation). Nothing outside the islands moves, and no island here shares a point with one that is left alone."""
    out = ob.Body(b.W, b.H)
    P, w, T, U = [p for p in b.P], list(b.w), [], []
    mid = {}

    def half(i, j):
        key = (min(i, j), max(i, j))
        if key not in mid:
            a, c = b.P[i], b.P[j]
            m = (a + c) / 2
            on = (m - b.N[i] * ((m - a) @ b.N[i]) + m - b.N[j] * ((m - c) @ b.N[j])) / 2
            mid[key] = len(P)
            P.append(m + (on - m) * bend)
            both = {k: (b.w[i].get(k, 0) + b.w[j].get(k, 0)) / 2 for k in {**b.w[i], **b.w[j]}}
            w.append(both)
        return mid[key]
    for t, u, isle in zip(b.T, b.U, b.isle):
        if isle not in isles:
            T.append(t)
            U.append(u)
            continue
        i, j, k = (int(x) for x in t)
        ij, jk, ki = half(i, j), half(j, k), half(k, i)
        uij, ujk, uki = (u[0] + u[1]) / 2, (u[1] + u[2]) / 2, (u[2] + u[0]) / 2
        T += [(i, ij, ki), (ij, j, jk), (ki, jk, k), (ij, jk, ki)]
        U += [(u[0], uij, uki), (uij, u[1], ujk), (uki, ujk, u[2]), (uij, ujk, uki)]
    out.P, out.T, out.U, out.w = np.array(P), np.array(T), np.array(U), w
    under = b.turned()
    out.N = out.normals(np.concatenate([under, np.zeros(len(out.P) - len(under), bool)]))
    return out


def closed(b, r, near):
    """The hands closed on what they hold (b.closed, by art/town_woman.py hand()): for each hold, the left fingers' corners and their normals.
    The right hand's are the same, turned over. Only the near model has them: nobody with something in hand is drawn by the far one."""
    place = {(int(i), round(float(u), 3), round(float(v), 3)): k for k, (i, (u, v)) in enumerate(zip(near["of"], near["uv"]))}
    left = {i for i in next(iter(b.closed.values())) if i in b.twin and b.twin[i] != i}
    at = [(k, place[(b.twin[i], u, v)]) for (i, u, v), k in place.items() if i in left]
    under = b.turned()
    under = np.concatenate([under, np.zeros(len(r.P) - len(under), bool)])
    out = {"left": [a for a, _ in at], "right": [a for _, a in at], "holds": {}}
    of = near["of"][[a for a, _ in at]]
    hang = r.P
    for name, points in b.closed.items():
        r.P = hang.copy()
        for i, p in points.items():
            r.P[i] = p
        out["holds"][name] = {"at": b.holds[name], "points": [round(float(x), 5) for x in r.P[of].reshape(-1)],
                              "normals": [round(float(x), 4) for x in r.normals(under)[of].reshape(-1)]}
    r.P = hang
    return out


def finish(b, tw):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    name, rest = tw.NAME, tw.R
    enlarge(b, SCALE)
    img = tw.paint(b, 2)
    x, y, w, h = (i * SCALE for i in CUT)
    img[y:y + h, x:x + w] = ob.rgb("#6e1512") * (0.85 + 0.15 * np.random.default_rng(3).random((h, w, 1)))
    sheet = os.path.join(ROOT, "art", "data", name + "_sheet.png")
    ob.write_png(sheet, img)
    hold = tw.far_keep(b.P) if getattr(tw, "far_keep", None) else None
    r = rounded(b, ROUND)
    near = split(r.P, r.N, r.T, r.U, r.w)
    far = far_model(b, FAR_SHARE, hold)
    skin = {"what": "A painted person's smooth skin (art/%s.py): points tied to up to four bones, for core/painted_rig.gd." % name,
            "bones": BONES, "rest": rest.record(), "image_size": [b.W, b.H],
            "body": {"leg": rest.leg, "hips": rest.hips, "span": rest.span, "slope": rest.slope, "lean": tw.LEAN, "clearance": tw.CLEARANCE, "stance": tw.STANCE},
            "bounds": bounds(b, rest), "closed": closed(b, r, near), "near": record(near, b.W, b.H), "far": record(far, b.W, b.H)}
    out = os.path.join(ROOT, "mods", "base", "models", "people_painted", name + ".json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(skin, f, separators=(",", ":"))
    glb, cut = parts_model(b, rest, name, sheet)
    rec = {"model": name, "file": "mods/base/models/%s.glb" % name, "skin": "mods/base/models/people_painted/%s.json" % name,
           "reads": getattr(tw, "READS", "woman"),
           "head": [round(2 * float(tw.HEAD.v[:, 0].max()), 4), round(float(tw.HEAD.v[:, 1].max() - tw.HEAD.v[:, 2].min()), 4)],      # wide, deep: no hair
           "hand": round(tw.HAND * tw.LONG * (KNUCKLE + max(f[1] for f in tw.FINGERS)), 4),      # laid flat, as a survey measures it: they hang curled
           "blender": bpy.app.version_string, "image": [b.W, b.H],
           "near": {"triangles": len(near["tris"]), "corners": len(near["p"])}, "far": {"triangles": len(far["tris"]), "corners": len(far["p"])},
           "parts": {"triangles": cut, "bytes": os.path.getsize(glb)}, "skin_bytes": os.path.getsize(out),
           "notes": "%s, modelled and painted by art/%s.py: a smooth skin on the game's nineteen bones, one image." % (getattr(tw, "WHO", "One woman"), name)}
    with open(os.path.join(ROOT, "art", "data", name + ".json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f, indent=2)
    print("OC_BUILD %s: near %d triangles %d corners, far %d triangles %d corners, parts %d triangles; skin %d bytes, glb %d bytes" % (
        name, len(near["tris"]), len(near["p"]), len(far["tris"]), len(far["p"]), cut, os.path.getsize(out), os.path.getsize(glb)))
