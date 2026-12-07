"""Models with no far level or no solid (pool P78).

    python tools/model_audit.py [--godot=<exe>] [--json=<measured.json>] [--fault=solid|far]

Runs tools/model_audit.gd (every model in mods/base/models/, measured as Godot imports it), then
finds where each model is used: the block and set scenes that place it, the data files that name it
and the code that loads it, and where those blocks stand on the map (mods/base/maps/*.json).

Two lists, then the verdicts:
  FAR    a model of 1000 triangles or more whose farthest level of detail keeps more than
         FAR_KEEP of them (Godot's importer could not thin it, so it is drawn whole at any
         distance): its triangles, its far triangles, where it stands.
  SOLID  a model placed in a block or set scene that has no solid of its own, where the scene
         adds none: a person or a car goes through it. Models a scene places as moving parts,
         or that the game makes solid itself (props from a data file get one box, a vehicle
         its body), are said, not failed. DRAWN_ONLY names the ones that are drawn only on
         purpose, each with why.

Verdicts: M1 every model placed in a scene is solid or on DRAWN_ONLY; M2 no model over FAR_BIG
triangles keeps more than FAR_KEEP at its far level unless it is on FAR_OK. Ends MODELAUDIT: PASS
or FAIL. --fault=solid pretends the quarry's loading bank has no solid, --fault=far that the
mill keeps every triangle far, --fault=handfar that the open station's hand-made far level is
missing: each must FAIL.
"""
import glob
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GODOT_DEFAULT = r"G:\Steam\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe"
FAR_MIN = 1000      # a model this big is listed when its far level keeps too much
FAR_KEEP = 0.75     # ... more than this share of its triangles
FAR_BIG = 3000      # M2 fails above this many triangles

# Drawn only on purpose (a moving part the game turns, a thing you are meant to pass through,
# or one whose scene puts a solid of its own round it). Model -> why.
DRAWN_ONLY = {
    "mill_wheel": "turns; the wheel pit's walls hold it (art/MODELLING.md, the mill)",
    "mill_shaft": "turns inside the mill",
    "mill_stones": "the runner stone turns inside the mill",
    "mill_stone_bed": "inside the mill, under the turning stone",
    "mill_headgate": "lifts in the race; the race is water",
    "mill_gate": "the sluice in the dam; the dam is solid",
    "crusher_flywheel": "turns; the crusher round it is solid",
    "crusher_jaw": "swings inside the crusher",
    "derrick_jib": "swings; the derrick's mast is solid",
    "derrick_hook": "hangs from the jib, swings",
    "belt_roller": "turns under the conveyor",
    "umbrella": "held in a hand",
    "haul_road": "chips 3 cm over the map's own ground, which is the solid (art/quarry_works.py)",
    "quarry_slip": "a slab 6 cm over the map's ramp, which is the solid (art/quarry_pit.py)",
}
# A far level that cannot be thinner, said why.
FAR_OK = {
    "metro_car": "drawn only on its line, inside a tunnel or a station for most of it",
}


def run_godot(godot, out):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    r = subprocess.run([godot, "--headless", "--path", ROOT, "--script", "tools/model_audit.gd", "--", "--out=" + out],
                       capture_output=True, text=True, timeout=300)
    if not os.path.exists(out):
        print(r.stdout[-2000:], r.stderr[-2000:])
        sys.exit("MODELAUDIT: FAIL (the measure wrote nothing)")


def read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def scene_solids(text):
    """CollisionShape3D nodes a scene itself adds (not counting the models' own)."""
    return len(re.findall(r'type="CollisionShape3D"', text))


def block_places():
    """Block id -> list of (map, square) where it stands."""
    places = {}
    for mp in glob.glob(os.path.join(ROOT, "mods/base/maps/*.json")):
        mname = os.path.splitext(os.path.basename(mp))[0]
        d = json.load(open(mp, encoding="utf-8"))
        size = float(d.get("cell_size", 100))
        for c in d.get("cells", []):
            b = str(c.get("block", "")).split(":")[-1]
            places.setdefault(b, []).append("%s (%d, %d) ~(%.0f, %.0f) m" % (mname, c["at"][0], c["at"][1], c["at"][0] * size, c["at"][1] * size))
        legend = d.get("legend", {})
        rows = d.get("grid", {}).get("rows", [])
        origin = d.get("grid", {}).get("origin", [0, 0])
        for key, val in legend.items():
            b = str(val.get("block", val) if isinstance(val, dict) else val).split(":")[-1]
            n = 0
            first = None
            for r, row in enumerate(rows):
                for col, ch in enumerate(row):
                    if ch == key:
                        n += 1
                        if first is None:
                            first = (origin[0] + col, origin[1] + r)
            if n:
                places.setdefault(b, []).append("%s grid '%s' x%d, first (%d, %d)" % (mname, key, n, first[0], first[1]))
        for ln in d.get("lines", []):
            for st in ln.get("stations", []):
                b = str(st.get("block", "")).split(":")[-1]
                if b:
                    places.setdefault(b, []).append("%s %s, station %s" % (mname, ln.get("name", "line"), st.get("name", "?")))
    return places


def uses():
    """Model -> {"scenes": [(scene, adds_solids)], "data": [...], "code": [...]}."""
    out = {}
    def add(model, kind, what):
        out.setdefault(model, {"scenes": [], "data": [], "code": []})[kind].append(what)
    for p in glob.glob(os.path.join(ROOT, "mods/base/**/*.tscn"), recursive=True):
        t = read(p)
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        # A scene places a model by an ext_resource; a model named in its metadata (a scatter's
        # trees) is data the game makes solid itself.
        placed = set(re.findall(r'\[ext_resource[^\]]*models/([a-z0-9_]+)\.glb', t))
        for m in sorted(placed):
            add(m, "scenes", (rel, scene_solids(t)))
        for m in sorted(set(re.findall(r'models/([a-z0-9_]+)\.glb', t)) - placed):
            add(m, "data", rel)
    for p in glob.glob(os.path.join(ROOT, "mods/base/**/*.json"), recursive=True):
        if "/maps/" in p.replace("\\", "/"):
            continue
        t = read(p)
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        for m in sorted(set(re.findall(r'models/([a-z0-9_]+)\.glb', t))):
            add(m, "data", rel)
    for p in glob.glob(os.path.join(ROOT, "core/**/*.gd"), recursive=True):
        t = read(p)
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        for m in sorted(set(re.findall(r'models/([a-z0-9_]+)\.glb', t))):
            add(m, "code", rel)
    return out


def main():
    args = sys.argv[1:]
    godot = GODOT_DEFAULT
    js = None
    fault = ""
    for a in args:
        if a.startswith("--godot="):
            godot = a[8:]
        elif a.startswith("--json="):
            js = a[7:]
        elif a.startswith("--fault="):
            fault = a[8:]
    if js is None:
        js = os.path.join(ROOT, ".test/p78/models.json")
        run_godot(godot, js)
    meas = json.load(open(js, encoding="utf-8"))
    if fault == "solid":
        meas["loading_bank"]["solids"] = 0
    if fault == "far":
        meas["mill"]["far_tris"] = meas["mill"]["tris"]
    if fault == "handfar":
        meas.pop("station_open_far", None)
    # A hand-made far level is a model of its own, <name>_far, which the scene draws past a
    # distance (station_open.tscn, visibility ranges): the near model's far level is then it.
    for m in list(meas):
        if m.endswith("_far") and m[:-4] in meas:
            meas[m[:-4]]["far_tris"] = min(meas[m[:-4]]["far_tris"], meas[m]["tris"])
    u = uses()
    places = block_places()

    def where(model):
        w = u.get(model, {"scenes": [], "data": [], "code": []})
        bits = []
        for sc, _ in w["scenes"]:
            b = os.path.splitext(os.path.basename(sc))[0]
            pl = places.get(b, [])
            bits.append("%s%s" % (sc, (" at " + "; ".join(pl[:2]) + (" (+%d)" % (len(pl) - 2) if len(pl) > 2 else "")) if pl else ""))
        bits += w["data"][:3] + (["(+%d data files)" % (len(w["data"]) - 3)] if len(w["data"]) > 3 else [])
        bits += w["code"][:2]
        return "; ".join(bits) if bits else "not used"

    fails = []
    print("MODELAUDIT %d models measured" % len(meas))
    far = []
    for m, v in sorted(meas.items(), key=lambda kv: -kv[1].get("tris", 0)):
        if v.get("tris", 0) >= FAR_MIN and v["far_tris"] > FAR_KEEP * v["tris"]:
            far.append(m)
            ok = FAR_OK.get(m)
            print("MODELAUDIT FAR %s: %d triangles, %d at its far level (%.0f%%)%s; %s" % (
                m, v["tris"], v["far_tris"], 100.0 * v["far_tris"] / v["tris"], (" [ok: %s]" % ok) if ok else "", where(m)))
            if v["tris"] > FAR_BIG and not ok:
                fails.append("M2 %s keeps %d of %d triangles far" % (m, v["far_tris"], v["tris"]))
    for m, v in sorted(meas.items()):
        if v.get("solids", 0) > 0:
            continue
        w = u.get(m, {"scenes": [], "data": [], "code": []})
        bare = [sc for sc, n in w["scenes"] if n == 0]
        if not w["scenes"]:
            how = "made solid by the game (a prop's box, a vehicle's body) or not placed" if (w["data"] or w["code"]) else "not used"
            print("MODELAUDIT SOLID %s: none of its own; %s; %s" % (m, how, where(m)))
            continue
        why = DRAWN_ONLY.get(m)
        if m.endswith("_far") and m[:-4] in meas:
            why = "the far level of %s, whose model holds the solid" % m[:-4]
        if why:
            print("MODELAUDIT SOLID %s: drawn only on purpose (%s); %s" % (m, why, where(m)))
        elif bare:
            print("MODELAUDIT SOLID %s: NO SOLID, placed in %s, which adds none; %s" % (m, ", ".join(bare), where(m)))
            fails.append("M1 %s has no solid in %s" % (m, ", ".join(bare)))
        else:
            print("MODELAUDIT SOLID %s: none of its own; its scenes add their own shapes; %s" % (m, where(m)))
    print("MODELAUDIT M1 (every model placed in a scene is solid or drawn only on purpose): %s" % ("ok" if not any(f.startswith("M1") for f in fails) else "FAIL"))
    print("MODELAUDIT M2 (no model over %d triangles drawn whole far off): %s" % (FAR_BIG, "ok" if not any(f.startswith("M2") for f in fails) else "FAIL"))
    for f in fails:
        print("MODELAUDIT   " + f)
    print("MODELAUDIT: %s" % ("PASS" if not fails else "FAIL (%d)" % len(fails)))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
