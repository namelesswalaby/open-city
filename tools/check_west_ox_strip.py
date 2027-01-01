"""Read-only checks for the strip's generated files. Run from the project root."""
import hashlib
import json
from pathlib import Path
import struct
import sys


def unchanged():
    # The 26 shipped files for the boarded wash, hall and tower, in path order.
    files = sorted(path for folder in ("art/data", "mods/base/models")
                   for part in ("boarded", "hall", "tower")
                   for path in Path(folder).glob("west_ox_strip_" + part + "*")
                   if path.suffix != ".import"
                   and not (folder == "mods/base/models" and path.suffix == ".png"))   # Godot's import unpacks those
    digest = hashlib.sha256(b"".join(path.read_bytes() for path in files)).hexdigest()
    print(len(files), "other outputs", digest)
    return len(files) == 26 and digest == "694fac39c210d1a416aa6130b26417f2984ad34f432cf76464f6848e35eec5f2"


def walk(triangles):
    # Each leg sweeps a 64 cm wide, 1.8 m tall person. All shop solids
    # along the route are axis-aligned, so their triangle bounds suffice.
    route = [(0, 8), (0, 2), (-2, 2), (-2, -2), (2, -2), (2, 2), (0, 2), (0, 8)]
    if "--wall" in sys.argv:
        triangles.append([(-.65, 0, 6), (.65, 0, 6), (.65, 2.46, 6)])
    for a, b in zip(route, route[1:]):
        for triangle in triangles:
            xs, ys, zs = zip(*triangle)
            if (min(xs) < max(a[0], b[0]) + .32 and max(xs) > min(a[0], b[0]) - .32
                    and min(zs) < max(a[1], b[1]) + .32 and max(zs) > min(a[1], b[1]) - .32
                    and min(ys) < 1.835 and max(ys) > .035):
                return "walk blocked from %s to %s" % (a, b)
    return ""


def covers(triangles, point, axis, direction=0):
    """A face through the probe, with the requested winding if given."""
    u, v = (axis + 1) % 3, (axis + 2) % 3
    for a, b, c in triangles:
        if any(abs(p[axis] - point[axis]) > .001 for p in (a, b, c)):
            continue
        edges = [(q[u]-p[u]) * (point[v]-p[v]) - (q[v]-p[v]) * (point[u]-p[u])
                 for p, q in ((a, b), (b, c), (c, a))]
        for sign in ([direction] if direction else [-1, 1]):
            if min(sign * e for e in edges) >= -1e-6 and max(sign * e for e in edges) > 1e-6:
                return True
    return False


def details(part, faces, errors):
    outside, inside, solid = (faces[key] for key in ("west_ox_strip_" + part, "inside", "solid-colonly"))
    glass = faces.get("glass", [])
    for side, sign in (("left", -1), ("right", 1)):
        x = sign * (3.25 if part == "market" else 2.75)
        for label, mesh, z in (("street", outside, 6), ("room", inside, 5.76)):
            if covers(mesh, (x, 1.65, z), 2):
                errors.append(side + " window blocked on " + label)
        if not covers(glass, (x, 1.65, 5.88), 2, 1):
            errors.append(side + " missing glass")
        if not covers(solid, (x, 1.65, 6), 2):
            errors.append(side + " missing window collision")
    bottoms = {"price card": (0, 1.55, -5.79)} if part == "market" else {
        "fish plaque": (0, 1.65, -5.75), "lower rack": (-4.21, .35, 0), "upper rack": (-4.21, 1.45, 0)}
    for label, point in bottoms.items():
        if not covers(inside, point, 1, -1):
            errors.append(label + " missing underside")
    if not covers(solid, (-.85, 1.1, .21), 2, 1):
        errors.append("register missing collision")
    if part == "market":
        for z in (-2.4, 1.2):
            if not covers(solid, (-5.1, 1, z+1.3), 2, 1):
                errors.append("gap behind shelf at %s" % z)
    elif not covers(solid, (4.1, 1, -4.92), 2, 1):
        errors.append("gap beside cooler")
    axes = list(zip(*(p for tri in outside for p in tri)))
    bounds = [(min(a), max(a)) for a in axes]
    print(part, "bounds", bounds)
    expected = (5.57, 4.73, 7.225) if part == "market" else (4.57, 4.4, 7.64)
    if [(round(a, 5), round(b, 5)) for a, b in bounds] != [
            (-expected[0], expected[0]), (0, expected[1]), (-6.08, expected[2])]:
        errors.append("outside size changed")
    # Read the opening from the two jambs, the soffit and the floor.
    jambs = [tri for tri in inside if all(abs(p[0]) < .7 and p[2] > 5.75 for p in tri)
             and max(p[1] for p in tri) > 2.45 and min(p[1] for p in tri) < .01]
    door = [sorted({round(p[i], 5) for tri in jambs for p in tri}) for i in range(3)]
    floor = [tri[0][1] for tri in inside if covers([tri], (0, .025, 0), 1, 1)]
    print("door x, y, z", door, "floor", floor[:1])
    if door != [[-.65, .65], [0, 2.46], [5.76, 6]] or not floor or not covers(inside, (0, 2.46, 5.88), 1, -1):
        errors.append("door or floor moved")


def check_shop(part):
    name = "west_ox_strip_" + part
    data = Path("mods/base/models", name + ".glb").read_bytes()
    end = 20 + struct.unpack_from("<I", data, 12)[0]
    scene = json.loads(data[20:end])
    nodes = {node["name"]: node["mesh"] for node in scene["nodes"] if "mesh" in node}
    errors = []
    if "inside" not in nodes:
        errors.append("missing inside")
    faces = {}
    for node in (name, "solid-colonly", "inside", "glass"):
        if node not in nodes:
            continue
        mesh = scene["meshes"][nodes[node]]
        triangles = faces[node] = []
        for primitive in mesh["primitives"]:
            if node == "glass":
                mat = scene["materials"][primitive["material"]]
                if (mat["name"] != "glass_clear" or mat.get("alphaMode") != "BLEND"
                        or not mat.get("doubleSided") or "baseColorTexture" not in mat["pbrMetallicRoughness"]):
                    errors.append("wrong glass material")
            accessor = scene["accessors"][primitive["attributes"]["POSITION"]]
            view = scene["bufferViews"][accessor["bufferView"]]
            offset = end + 8 + view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
            vertices = list(struct.iter_unpack("<3f", data[offset:offset + 12 * accessor["count"]]))
            index = scene["accessors"][primitive["indices"]]
            view = scene["bufferViews"][index["bufferView"]]
            offset = end + 8 + view.get("byteOffset", 0) + index.get("byteOffset", 0)
            fmt = {5123: "H", 5125: "I"}[index["componentType"]]
            indices = struct.unpack_from("<" + fmt * index["count"], data, offset)
            for start in range(0, len(indices), 3):
                triangle = [vertices[i] for i in indices[start:start+3]]
                triangles.append(triangle)
                xs, ys, zs = zip(*triangle)
                if (node in (name, "solid-colonly") and min(xs) < .5 and max(xs) > -.5 and min(ys) < 2.03 and max(ys) > .04
                        and min(zs) < 6.1 and max(zs) > 5.7):
                    if node + " spans doorway" not in errors:
                        errors.append(node + " spans doorway")
        if node == "solid-colonly":
            blocked = walk(triangles)
            if blocked:
                errors.append(blocked)
    if "inside" in faces:
        details(part, faces, errors)
    lit = json.loads(Path("art/data", name + "_lit.json").read_text())["models"][name]["lit"]
    if len(lit["windows"]) != 1 or not lit.get("rooms"):
        errors.append("expected just the lamp and a room mask")
    for suffix in ("", "_far"):
        record = json.loads(Path("art/data", name + suffix + ".json").read_text())
        print(name + suffix, record["triangles_drawn"], "triangles", record["bytes"], "bytes")
        if record["triangles_drawn"] > (100 if suffix else 2500):
            errors.append("triangle budget")
    print(part, ", ".join(errors) if errors else "clear")
    return not errors


if __name__ == "__main__":
    passed = all([unchanged(), check_shop("market"), check_shop("tackle")])
    print("WEST_OX_FILES:", "PASS" if passed else "FAIL")
    sys.exit(0 if passed else 1)
