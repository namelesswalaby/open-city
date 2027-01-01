"""Audit placed Oxgate GLBs against the collision the importer builds from -colonly
and the block's own boxes. All measurements are in model metres. Run from the root.
"""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import re

from model_holes import accessor, cross, dot, mat_mul, node_matrix, read_glb, sub

BASE = Path("mods/base")
RADIUS = .35
HEIGHT = 1.8
STEP = .5


def add(a, b, scale=1):
    return tuple(x + scale * y for x, y in zip(a, b))


def point(matrix, p):
    return tuple(round(dot(row[:3], p) + row[3], 4) for row in matrix[:3])


def placements():
    """Find instances, including repeats and nested instances, from the region's cells."""
    for cell in json.loads((BASE / "maps/region.json").read_text())["cells"]:
        block = cell["block"].split(":")[-1]
        if not block.startswith("oxgate_"):
            continue
        scene = (BASE / "blocks" / (block + ".tscn")).read_text()
        models = dict((key, name) for name, key in re.findall(
            r'models/([^"]+)\.glb" id="([^"]+)"', scene))
        for node, key in re.findall(r'\[node name="([^"]+)"[^\n]*instance=ExtResource\("([^"]+)"\)', scene):
            if key in models:
                yield block, models[key], boxes(scene, node)


def boxes(scene, node):
    """The block can add BoxShape3Ds beneath an imported model."""
    sizes = dict(re.findall(r'\[sub_resource type="BoxShape3D" id="([^"]+)"\]\nsize = Vector3\(([^)]+)\)', scene))
    shapes = []
    for path, transform, shape in re.findall(
            r'\[node [^\n]*type="CollisionShape3D" parent="([^"]+)"\]\n'
            r'transform = Transform3D\(([^)]+)\)\nshape = SubResource\("([^"]+)"\)', scene):
        if path.split("/")[-2:-1] == [node]:
            shapes.append((tuple(map(float, transform.split(","))), tuple(map(float, sizes[shape].split(",")))))
    return tuple(shapes)


def box_faces(box):
    t, size = box
    corners = []
    for i in range(8):
        local = [size[k] * (.5 if i & (1 << k) else -.5) for k in range(3)]
        corners.append(tuple(t[9+r] + sum(t[3*k+r]*local[k] for k in range(3)) for r in range(3)))
    for a, b, c, d in ((0,1,3,2), (4,6,7,5), (0,4,5,1), (2,3,7,6), (0,2,6,4), (1,5,7,3)):
        yield tuple(corners[i] for i in (a,b,c))
        yield tuple(corners[i] for i in (a,c,d))


def triangles(name):
    doc, data = read_glb(BASE / "models" / (name + ".glb"))
    visible, solid = [], []

    def visit(index, parent):
        node = doc["nodes"][index]
        matrix = mat_mul(parent, node_matrix(node))
        if "mesh" in node:
            collision = node["name"].endswith("-colonly")
            for part in doc["meshes"][node["mesh"]]["primitives"]:
                if part.get("mode", 4) != 4:
                    continue
                vertices = [point(matrix, p) for p in accessor(doc, data, part["attributes"]["POSITION"])]
                indices = accessor(doc, data, part["indices"]) if "indices" in part else range(len(vertices))
                material = doc["materials"][part["material"]] if "material" in part else {}
                for i in range(0, len(indices), 3):
                    tri = tuple(vertices[j] for j in indices[i:i+3])
                    if collision:
                        solid.append(tri)
                    else:
                        visible.append((tri, material.get("alphaMode") == "MASK"))
        for child in node.get("children", []):
            visit(child, matrix)

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        visit(root, node_matrix({}))
    return visible, solid


def tiles(tri):
    for x in range(math.floor(min(p[0] for p in tri)), math.floor(max(p[0] for p in tri)) + 1):
        for z in range(math.floor(min(p[2] for p in tri)), math.floor(max(p[2] for p in tri)) + 1):
            yield x, z


def index(tris):
    bins = defaultdict(list)
    for tri in tris:
        a, b, c = tri
        normal = cross(sub(b, a), sub(c, a))
        if math.hypot(*normal) < 1e-7:
            continue
        for tile in tiles(tri):
            bins[tile].append((tri, normal))
    return bins


def floor(bins, p):
    """Highest walkable triangle below the rail. A model's ground datum is zero."""
    height = 0 if p[1] > STEP else None
    for tri, n in bins[math.floor(p[0]), math.floor(p[2])]:
        if n[1] < .6 * math.hypot(*n):
            continue
        a, b, c = tri
        y = a[1] - (n[0] * (p[0] - a[0]) + n[2] * (p[2] - a[2])) / n[1]
        if y > p[1] - STEP or height is not None and y <= height:
            continue
        q = (p[0], y, p[2])
        if all(dot(cross(sub(v, u), sub(q, u)), n) >= -1e-6 for u, v in ((a,b),(b,c),(c,a))):
            height = y
    return height


def clip(poly, axis, bound, sign):
    """Clip a triangle to a half space in the moving capsule's frame."""
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        da, db = sign * (a[axis] - bound), sign * (b[axis] - bound)
        if da >= 0:
            out.append(a)
        if (da < 0) != (db < 0):
            out.append(add(a, sub(b, a), da / (da - db)))
    return out


def blocked(bins, p, direction, distance):
    """Approximate a step by testing the cylindrical middle above step height.
    The live Godot check casts the full player capsule, including its caps.
    """
    side = (-direction[2], 0, direction[0])
    end = add(p, direction, distance)
    for tile in tiles([add(q, side, r) for q in (p, end) for r in (-RADIUS, RADIUS)]):
        for tri, normal in bins[tile]:
            if max(v[1] for v in tri) <= p[1] + STEP or min(v[1] for v in tri) >= p[1] + HEIGHT:
                continue
            poly = [(dot(sub(v,p), direction), v[1] - p[1], dot(sub(v,p), side)) for v in tri]
            for axis, lo, hi in ((0, -RADIUS, distance + RADIUS), (1, STEP, HEIGHT - RADIUS),
                                 (2, -RADIUS, RADIUS)):
                poly = clip(clip(poly, axis, lo, 1), axis, hi, -1)
                if not poly:
                    break
            if poly:
                # Restrict to the cylinder, then the two round ends in plan.
                if clip(clip(poly, 0, 0, 1), 0, distance, -1):
                    return True
                for endpoint in (0, distance):
                    for a, b in zip(poly, poly[1:] + poly[:1]):
                        x, z = a[0] - endpoint, a[2]
                        dx, dz = b[0] - a[0], b[2] - a[2]
                        t = max(0, min(1, -(x*dx + z*dz) / (dx*dx + dz*dz or 1)))
                        if math.hypot(x+t*dx, z+t*dz) < RADIUS:
                            return True
    return False


def surface(bins, origin, direction, distance, cull):
    """Nearest visible face on a short ray, in metres."""
    nearest = distance
    for tile in tiles((origin, add(origin, direction, distance))):
        for tri, normal in bins[tile]:
            denom = dot(normal, direction)
            if abs(denom) < 1e-8 or cull and denom >= 0:
                continue
            a, b, c = tri
            t = dot(normal, sub(a, origin)) / denom
            if not 0 < t < nearest:
                continue
            q = add(origin, direction, t)
            if all(dot(cross(sub(v, u), sub(q, u)), normal) >= -1e-8
                   for u, v in ((a,b),(b,c),(c,a))):
                nearest = t
    return nearest


def probes(visible):
    """Use the long edges of upright faces, including sloping stair rails.
    Weld the UV seams and pair opposite faces before testing the silhouette.
    """
    edges = defaultdict(list)
    shared = defaultdict(int)
    for tri, cutout in visible:
        a, b, c = tri
        n = cross(sub(b, a), sub(c, a))
        if math.hypot(*n) < 1e-7 or abs(n[1]) > .35 * math.hypot(*n):
            continue
        for u, v, other in ((a,b,c), (b,c,a), (c,a,b)):
            d = sub(v,u)
            length = math.hypot(d[0],d[2])
            if length >= .35 and abs(d[1]) <= length:
                shared[tuple(sorted((u,v)))] += 1
                along = ((other[0]-u[0])*d[0] + (other[2]-u[2])*d[2]) / length**2
                if other[1] > u[1] + along*d[1] - .005:
                    continue
                edges[tuple(sorted((u,v)))].append((n, cutout, other))
    for (u, v), faces in edges.items():
        if len(faces) == 1 and shared[u,v] > 1:
            continue
        d = sub(v,u)
        length = math.hypot(d[0], d[2])
        normal = (-d[2]/length, 0, d[0]/length)
        paired = any(dot(a,b) < -.99 * math.hypot(*a) * math.hypot(*b)
                     for a,_,_ in faces for b,_,_ in faces)
        count = math.ceil(length / .6)
        for i in range(count):
            yield add(u, d, (i + .5) / count), normal, paired, faces


def audit(name, fault, extra, live):
    visible, solid = triangles(name)
    if fault != "collision":
        for box in extra:
            solid.extend(box_faces(box))
    if fault == "sheet":
        # A free-standing sheet clear of the model, with no other face to hide it.
        x = min(v[0] for tri, _ in visible for v in tri) - 3
        visible.append((((x, 1, 0), (x + 2, 1, 0), (x + 2, .7, 0)), False))
    bins = index(solid)
    hits = {}
    visible_bins = index(t for t, cut in visible if not cut)
    for p, normal, paired, faces in probes(visible):
        if p[1] <= STEP:
            continue
        for sign in (1,-1):
            direction = tuple(v * sign for v in normal)
            if live is not None:
                live.append(tuple(round(v, 5) for v in p + direction))
            start = add(p,direction,-.355)
            y = floor(bins,start)
            if y is None or not STEP < p[1] - y < 1.35:
                continue
            start = (start[0],y,start[2])
            if blocked(bins,start,direction,0):
                continue
            opposite = floor(bins,add(p,direction,.355))
            drop = y - (opposite or 0)

            # Look just inside the triangle, so a ray along a seam cannot miss both halves.
            target = add(p, sub(faces[0][2], p), .01)
            eye = (start[0], y + 1.6, start[2])
            ray = sub(target, eye)
            distance = math.hypot(*ray)
            ray = tuple(v / distance for v in ray)
            if surface(visible_bins, eye, ray, distance - .025, False) < distance - .025:
                continue
            if not blocked(bins, start, direction, .71):
                kind = "FALL" if drop > STEP else "PASS THROUGH"
                if kind not in hits or y > hits[kind][0]:
                    hits[kind] = (y,p)
            if len(faces) == 1 and not faces[0][1] and dot(faces[0][0],direction) > 0:
                if surface(visible_bins, eye, ray, distance + .12, True) >= distance + .12:
                    hits.setdefault("BACK", (y,p))
            elif paired and not faces[0][1]:
                if "FLAT" not in hits or y > hits["FLAT"][0]:
                    hits["FLAT"] = (y,p)
    return hits


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", help="one placed model")
    parser.add_argument("--probes", type=Path, help="write samples for the live capsule check")
    parser.add_argument("--break", dest="fault", choices=["sheet", "collision"])
    args = parser.parse_args()
    models = defaultdict(set)
    for block, model, extra in placements():
        if not args.only or args.only == model:
            models[model, extra].add(block)
    failures = 0
    samples = {}
    for name, extra in sorted(models):
        live = samples.setdefault(name, []) if args.probes else None
        for kind, (y, p) in audit(name, args.fault, extra, live).items():
            print(f"{kind} {name} floor={y:.2f} at=({p[0]:.2f},{p[1]:.2f},{p[2]:.2f}) blocks={len(models[name,extra])}", flush=True)
            failures += 1
    if args.probes:
        args.probes.write_text(json.dumps(samples, separators=(",", ":")))
    print(f"OXGATE_RAILINGS: {'FAIL' if failures or not models else 'PASS'} ({len(models)} models, {failures} findings)")
    return int(bool(failures or not models))


if __name__ == "__main__":
    raise SystemExit(main())
