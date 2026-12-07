"""Writes the dry-stone wall's solids, from the numbers in art/dry_wall.py (Windows 86):

    python tools/make_dry_wall.py

  mods/base/street/<name>.json   each piece as a street thing (a body you hit, "share" 0: set by a
                                 look's "pieces" or by name, never scattered on a pavement)
  mods/base/sets/<name>.tscn     each piece as a set a block scene drops in: the model, a
                                 StaticBody3D with the same boxes, and the metadata "pad" = false
                                 on its root, so a block does not level ground under 5 m of wall
                                 or count it as a building (core/block_scene.gd, _piece)

for dry_wall, dry_wall_gateposts and dry_wall_stile. Do not edit those files by hand: change
art/dry_wall.py (and build it) or this script, and run it. tools/check_town_look.py fails when
they differ from what this would write.
"""
import ast
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, "art", "dry_wall.py")
NAMES = {
    "dry_wall": "Dry-stone wall",
    "dry_wall_gateposts": "Dry-stone wall, gateway",
    "dry_wall_stile": "Dry-stone wall, stile",
}


def numbers():
    """The art script's top-level constants (LENGTH, BASE, ...), read without running Blender."""
    out = {}
    for node in ast.parse(open(ART, encoding="utf-8").read()).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name.isupper():
                try:
                    out[name] = ast.literal_eval(node.value)
                except ValueError:
                    pass
    out["COURSES"] = [0.0, 0.27, 0.52, 0.77, out["BODY"]]
    return out


def r(v):
    return round(v + 0.0, 3)


def solids(n):
    """Each piece's boxes in the game's space (x along the wall, y up, z out of the front),
    as [size, pos]. The wall is boxed at its mean thickness, to the top of its copes."""
    L, top = n["LENGTH"], n["BODY"] + n["COPE"]
    thick = (n["BASE"] + n["TOP"]) / 2

    def half(z):
        return n["BASE"] / 2 - (n["BASE"] - n["TOP"]) / 2 * (min(max(z, 0.0), n["BODY"]) / n["BODY"])

    def wall(x0, x1, h=top):
        return [[r(x1 - x0), r(h), r(thick)], [r((x0 + x1) / 2), r(h / 2), 0.0]]

    out = {"dry_wall": [wall(-L / 2, L / 2)]}
    side, height = n["POST"]
    inner = n["POST_X"] + side / 2
    out["dry_wall_gateposts"] = [wall(-L / 2, -inner), wall(inner, L / 2)] + [
        [[side, height, side], [r(s * n["POST_X"]), r(height / 2), 0.0]] for s in (-1, 1)]
    gap = n["STILE_GAP"] / 2
    stile = [wall(-L / 2, -gap), wall(gap, L / 2), wall(-gap, gap, n["BODY"] + 0.08)]
    for z_sign, xs in ((1, n["STEP_X"]), (-1, [-x for x in n["STEP_X"]])):    # the model's front (-Y) is the game's +z
        for t, x in zip(n["STEP_TOPS"], xs):
            face = half(t)
            stile.append([[n["STEP_LONG"], 0.1, n["STEP_OUT"]], [r(x), r(t - 0.05), r(z_sign * (face + n["STEP_OUT"] / 2))]])
    out["dry_wall_stile"] = stile
    return out


def street_text(name, boxes):
    body = {
        "name": NAMES[name],
        "_about": "Windows 86: Stanehollow's dry-stone wall, a 5 m piece. Written by tools/make_dry_wall.py from art/dry_wall.py: do not edit by hand.",
        "model": "models/%s.glb" % name,
        "share": 0,
        "tilts": 5.0,
        "solid": [],
    }
    text = json.dumps(body, indent=2)
    rows = ",\n".join("    " + json.dumps({"size": s, "pos": p}) for s, p in boxes)
    return text.replace('"solid": []', '"solid": [\n' + rows + "\n  ]") + "\n"


def set_text(name, boxes):
    lines = ['[gd_scene load_steps=%d format=3]' % (2 + len(boxes)), '',
             '[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="model"]' % name, '']
    for i, (s, _) in enumerate(boxes):
        lines += ['[sub_resource type="BoxShape3D" id="s%d"]' % i, 'size = Vector3(%s, %s, %s)' % tuple(s), '']
    lines += ['[node name="%s" type="Node3D"]' % name,
              'metadata/pad = false',
              'metadata/_about = "Windows 86: a 5 m piece of Stanehollow\'s dry-stone wall, to drop into any block scene. Written by tools/make_dry_wall.py: do not edit by hand."', '',
              '[node name="Model" parent="." instance=ExtResource("model")]', '',
              '[node name="Solid" type="StaticBody3D" parent="."]', '']
    for i, (_, p) in enumerate(boxes):
        lines += ['[node name="Box%d" type="CollisionShape3D" parent="Solid"]' % i,
                  'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)' % tuple(p),
                  'shape = SubResource("s%d")' % i, '']
    return "\n".join(lines)


def files():
    """path -> text, everything this script writes."""
    out = {}
    for name, boxes in solids(numbers()).items():
        out[os.path.join(ROOT, "mods", "base", "street", name + ".json")] = street_text(name, boxes)
        out[os.path.join(ROOT, "mods", "base", "sets", name + ".tscn")] = set_text(name, boxes)
    return out


if __name__ == "__main__":
    for path, text in files().items():
        open(path, "w", encoding="utf-8", newline="\n").write(text)
        print("wrote", os.path.relpath(path, ROOT).replace(os.sep, "/"))
    sys.exit(0)
