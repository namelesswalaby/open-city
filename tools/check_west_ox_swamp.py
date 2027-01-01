"""Check the shipped cypress cards without a Godot import. Run from the project root."""
import io
import json
import math
import struct
from pathlib import Path

from PIL import Image


def inspect(suffix, budget, cards):
    name = "west_ox_swamp_cypress_a" + suffix
    data = Path("mods/base/models", name + ".glb").read_bytes()
    length = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20 + length])
    binary = data[28 + length:]

    def view(index):
        part = doc["bufferViews"][index]
        start = part.get("byteOffset", 0)
        return binary[start:start + part["byteLength"]]

    def values(index, fmt):
        accessor = doc["accessors"][index]
        return struct.iter_unpack("<" + fmt, view(accessor["bufferView"])[accessor.get("byteOffset", 0):])

    mesh = next(mesh for mesh in doc["meshes"] if mesh["name"] == name)
    primitive, = mesh["primitives"]
    material, = doc["materials"]
    errors = []
    if material.get("alphaMode") != "MASK" or not material.get("doubleSided"):
        errors.append("expected two-sided alpha-scissor leaf cards")
    texture = material["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    image = doc["images"][doc["textures"][texture]["source"]]
    sheet = Image.open(io.BytesIO(view(image["bufferView"]))).convert("RGBA")
    alpha = sheet.getchannel("A")
    if alpha.crop((0, 0, sheet.width // 2, sheet.height)).getextrema() != (255, 255):
        errors.append("bark must be opaque")
    if alpha.crop((sheet.width // 2, 0, sheet.width, sheet.height)).getextrema() != (0, 255):
        errors.append("missing leaf gaps")
    n = sheet.width // 2
    for row in range(2):
        spray = alpha.crop((n, row*n, 2*n, (row+1)*n))
        inset = n // 32
        inside = spray.crop((inset, inset, n-inset, n-inset))
        if inside.histogram()[0] != spray.histogram()[0] - (n*n - inside.width**2):
            errors.append("spray %d needs a clear border" % row)
        small = spray.resize((16, 16), Image.Resampling.BOX).point(lambda a: 255 if a >= 128 else 0)
        if small.getbbox() is None or small.crop((1, 1, 15, 15)).histogram()[255] != small.histogram()[255]:
            errors.append("distant spray needs a clear border")
        coverage = spray.histogram()[255] / n**2
        print("spray", row, "coverage %.1f%%" % (100*coverage))
        x0, y0, x1, y1 = spray.getbbox() or (0, 0, 0, 0)
        if coverage < .42 or coverage > .75 or min(x1-x0, y1-y0) < .88*n:
            errors.append("spray %d must fill the square with gaps" % row)
    positions = list(values(primitive["attributes"]["POSITION"], "fff"))
    uv = list(values(primitive["attributes"]["TEXCOORD_0"], "ff"))
    index = primitive["indices"]
    fmt = {5123: "H", 5125: "I"}[doc["accessors"][index]["componentType"]]
    indices = [i for i, in values(index, fmt)]
    triangles = len(indices) // 3
    leaves = sum(uv[i][0] > .5 for i in indices[::3])
    wood = [p for p, (u, _) in zip(positions, uv) if u < .5]
    top = max(p[1] for p in wood)
    if len({p for p in wood if p[1] == top}) != 1:
        errors.append("square cut trunk")
    # A vertical component of the card plane keeps its projected area
    # from collapsing when viewed from the ground at a distance.
    tilted = 0
    stained = []
    for j in range(0, len(indices), 3):
        a, b, c = indices[j:j+3]
        if uv[a][0] <= .5:
            for i in (a, b, c):
                if uv[i][1] > .84:
                    stained.append(positions[i][1])
            continue
        p, q, r = positions[a], positions[b], positions[c]
        x, y, z = (v-u for u, v in zip(p, q))
        dx, dy, dz = (v-u for u, v in zip(p, r))
        horizontal = math.hypot(y*dz-z*dy, x*dy-y*dx)
        if horizontal > abs(z*dx-x*dz):
            tilted += 1
    if not stained or max(stained) > 1.3:
        errors.append("repeated flood stain above the foot")
    if tilted < leaves * .6:
        errors.append("too many flat cards")
    if triangles > budget or leaves != 2 * cards:
        errors.append("expected at most %d triangles and exactly %d cards" % (budget, cards))
    print(name, triangles, "triangles,", leaves, "foliage triangles")
    for error in errors:
        print(name, error)
    return len(errors)


if __name__ == "__main__":
    failures = inspect("", 320, 48) + inspect("_far", 110, 22)
    print("CYPRESS_CARDS:", "FAIL" if failures else "PASS")
    raise SystemExit(bool(failures))
