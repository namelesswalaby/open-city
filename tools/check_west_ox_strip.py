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


def check_shop(part):
    name = "west_ox_strip_" + part
    data = Path("mods/base/models", name + ".glb").read_bytes()
    end = 20 + struct.unpack_from("<I", data, 12)[0]
    scene = json.loads(data[20:end])
    nodes = {node["name"]: node["mesh"] for node in scene["nodes"] if "mesh" in node}
    errors = []
    if "inside" not in nodes:
        errors.append("missing inside")
    for node in (name, "solid-colonly"):
        mesh = scene["meshes"][nodes[node]]
        triangles = []
        for primitive in mesh["primitives"]:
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
                if (min(xs) < .5 and max(xs) > -.5 and min(ys) < 2.03 and max(ys) > .04
                        and min(zs) < 6.1 and max(zs) > 5.7):
                    if node + " spans doorway" not in errors:
                        errors.append(node + " spans doorway")
        if node == "solid-colonly":
            blocked = walk(triangles)
            if blocked:
                errors.append(blocked)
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
