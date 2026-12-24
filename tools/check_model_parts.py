"""Does every part a model's record names exist in the model? (art/data/<model>.json against mods/base/models/<model>.glb.)

The Oxgate makers read "glass" and the other roles from the record (tools/make_oxgate_edge.py's lights(), the hospital maker) and trust it:
oxgate_gullys listed "glass" and its built model had no such material (2026-12-23). Read from the glb's own JSON chunk, no Blender:

  - "glass", which the makers read from the record's "roles" (lights()), is a material of the model. (The rest of "roles" is the palette of
    the build the model came from, 29 names for a bank trolley that uses four: it is not asked.);
  - each entry of "parts" is a node or a mesh of the model, and each role it names is a material of the model;
  - each marker named in "markers" is a node of the model.

    python3 tools/check_model_parts.py             lists what is wrong, ends CHECK_MODEL_PARTS: PASS or FAIL
    python3 tools/check_model_parts.py --break=part    a made fault, in memory: a record that names a part the model hasn't got (must FAIL)
A record whose glb is not there is counted and skipped (the record says where it is, "file"); a record with no "parts" or "roles" is not asked.
"""
import glob
import json
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")


def glb(path):
    """The glTF JSON chunk of a .glb."""
    with open(path, "rb") as f:
        head = f.read(20)
        if head[:4] != b"glTF":
            raise ValueError("not a glb")
        return json.loads(f.read(struct.unpack("<I", head[12:16])[0]))


def faults(rec, g):
    nodes = {n.get("name") for n in g.get("nodes", [])} | {m.get("name") for m in g.get("meshes", [])}
    mats = {m.get("name") for m in g.get("materials", [])}
    out = []
    for p in rec.get("parts", []):
        if p.get("name") not in nodes:
            out.append("part %s: the model has no such node or mesh" % p.get("name"))
        gone = [r for r in p.get("roles", []) if r not in mats]
        if gone:
            out.append("part %s: roles with no material in the model: %s" % (p.get("name"), ", ".join(gone)))
    for m in rec.get("markers", []):
        n = m.get("name") if isinstance(m, dict) else m
        if n not in nodes:
            out.append("marker %s: the model has no such node" % n)
    return out


def main():
    bad = skipped = looked = palette = 0
    for f in sorted(glob.glob(os.path.join(ROOT, "art", "data", "*.json"))):
        try:
            rec = json.load(open(f, encoding="utf-8"))
        except ValueError:
            continue
        if not isinstance(rec, dict) or not ("parts" in rec or "roles" in rec):
            continue
        path = os.path.join(ROOT, rec.get("file") or "mods/base/models/%s.glb" % os.path.basename(f)[:-5])
        if not os.path.isfile(path):
            skipped += 1
            continue
        looked += 1
        if BREAK == "part" and looked == 1:
            rec = dict(rec, parts=list(rec.get("parts", [])) + [{"name": "no_such_part_here", "roles": []}])
        try:
            why = faults(rec, glb(path))
        except (ValueError, OSError, struct.error) as e:
            why = ["the model cannot be read: %s" % e]
        palette += "glass" in rec.get("roles", []) and "glass" not in {m.get("name") for m in glb(path).get("materials", [])}
        for w in why:
            print("  %s: %s" % (os.path.basename(f), w))
        bad += bool(why)
    print("  %d records list glass in their roles (the palette) and have no glass material: not judged" % palette)
    print("  %d records looked at, %d with no model there" % (looked, skipped))
    print("CHECK_MODEL_PARTS: %s" % ("FAIL (%d records)" % bad if bad else "PASS"))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
