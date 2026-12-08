"""Is every metro platform's edge close to the cars, and has every platform under the land a way up? (item 235)

    python tools/check_platform_gap.py [--break=gap|oneside|drawn] [--list]

A playtester (clip 18:55): "the platform should be a lot closer to the train cars, right now there's a
very sizable gap"; and at South Ditch "there's only a way to get up from one side of the platform". This
reads every map in mods/base/maps/ that has lines, each line's kind (mods/base/lines/) for its tracks'
spacing and its car (mods/base/trains/) for the car's width, and each station's block scene
(mods/base/blocks/<name>.tscn) for its platform markers (core/blocks/platform.gd: on the edge, +x
away from the track), its mouths and its stairs.

  P1 gap:     every platform's edge stands GAP_MIN to GAP_MAX m clear of a car's side at its doors (the
              car's half width plus SKIN, art/metro_car.py's belt and door rubbers, from its track's
              middle; the track at half the kind's track_apart): close enough not to step into, not so
              close that the two touch;
  P2 facing:  each marker's +x points away from the track (the side the trains stop their doors on);
  P3 both:    a station with two tracks has a platform on each side;
  P4 way up:  in a station under the land (one with a mouth), every platform has a mouth, and a stair
              model, on its own side: nobody has to cross the tracks to get out;
  P5 drawn:   what is drawn agrees with the markers: art/metro_station.py's and art/metro_station_open.py's
              EDGE, and a quarry platform's model stood at its marker's edge, its width the marker's.

Ends PLATFORM_GAP: PASS or FAIL. --break=gap reads the edges as they were before item 235 (4.2 m: P1
must FAIL); --break=oneside leaves South Ditch's left stair out (P4 must FAIL); --break=drawn reads
art/metro_station.py's EDGE as 4.2 (P5 must FAIL). --list prints every platform's numbers.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
GAP_MIN, GAP_MAX = 0.02, 0.10
SKIN = 0.006            # art/metro_car.py: the belt stands 6 mm proud of the car's side (W / 2 + 0.006)
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
LIST = "--list" in sys.argv

fails = []
passes = 0


def say(ok, what):
    global passes
    if ok:
        passes += 1
    else:
        fails.append(what)
    if LIST or not ok:
        print(("  ok    " if ok else "  FAIL  ") + what)


def mod_file(ref, folder):
    mod, name = ref.split(":", 1) if ":" in ref else ("base", ref)
    return os.path.join(ROOT, "mods", mod, folder, name)


def nums(s):
    return [float(v) for v in s.split(",")]


def scene_nodes(path):
    """Each [node ...] of a scene: {name, type, parent, instance, script, transform (12 numbers), size}."""
    text = open(path, encoding="utf-8").read()
    ext = dict((m.group(2), m.group(1)) for m in re.finditer(r'\[ext_resource [^\]]*path="([^"]+)"[^\]]*id="([^"]+)"\]', text))
    out = []
    for block in re.split(r"\n(?=\[)", text):
        m = re.match(r'\[node name="([^"]+)"([^\]]*)\]', block)
        if not m:
            continue
        head = m.group(2)
        n = {"name": m.group(1), "parent": (re.search(r'parent="([^"]*)"', head) or [None, ""])[1],
             "instance": "", "script": "", "transform": [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0], "size": None}
        inst = re.search(r'instance=ExtResource\("([^"]+)"\)', head)
        if inst:
            n["instance"] = ext.get(inst.group(1), "")
        sc = re.search(r'^script = ExtResource\("([^"]+)"\)', block, re.M)
        if sc:
            n["script"] = ext.get(sc.group(1), "")
        tf = re.search(r"^transform = Transform3D\(([^)]*)\)", block, re.M)
        if tf:
            n["transform"] = nums(tf.group(1))
        sz = re.search(r"^size = Vector[23]\(([^)]*)\)", block, re.M)
        if sz:
            n["size"] = nums(sz.group(1))
        out.append(n)
    meta = dict((m.group(1), m.group(2).strip()) for m in re.finditer(r"^metadata/(\w+) = (.*)$", text, re.M))
    return out, meta


def art_edge(script):
    for line in open(os.path.join(ROOT, "art", script), encoding="utf-8"):
        m = re.match(r"EDGE\s*=\s*([0-9.]+)", line)
        if m:
            return float(m.group(1))
    return None


def art_plat_w(script):
    for line in open(os.path.join(ROOT, "art", script), encoding="utf-8"):
        if line.startswith("PLAT_W, "):
            return float(line.split("=")[1].split("#")[0].split(",")[0])
    return None


seen = set()
for mp in sorted(glob.glob(os.path.join(ROOT, "mods", "base", "maps", "*.json"))):
    m = json.load(open(mp, encoding="utf-8"))
    for line in m.get("lines", []):
        kind = json.load(open(mod_file(line.get("kind", "metro"), "lines") + ".json", encoding="utf-8"))
        car = json.load(open(mod_file(kind.get("car", "base:metro_car"), "trains") + ".json", encoding="utf-8"))
        tracks = int(kind.get("tracks", 2))
        apart = float(kind.get("track_apart", 3.6))
        side_x = (apart / 2 if tracks > 1 else 0.0) + float(car.get("width", 2.9)) / 2 + SKIN
        for st in line.get("stations", []):
            block = st.get("block", "")
            path = mod_file(block, "blocks") + ".tscn"
            where = "%s/%s/%s (%s)" % (os.path.basename(mp)[:-5], line["name"], st["name"], block)
            if not os.path.exists(path):
                say(False, "%s: no scene %s" % (where, os.path.relpath(path, ROOT)))
                continue
            nodes, meta = scene_nodes(path)
            plats = [n for n in nodes if n["script"].endswith("core/blocks/platform.gd")]
            mouths = [n for n in nodes if n["script"].endswith("core/blocks/mouth.gd")]
            stairs = [n for n in nodes if n["instance"].endswith("station_stair.glb")]
            if BREAK == "oneside" and st["name"] == "south_ditch":
                mouths = [n for n in mouths if n["name"] != "MouthLeft"]
                stairs = [n for n in stairs if n["name"] != "StairLeft"]
            sides = set()
            for p in plats:
                t = p["transform"]
                x, facing = t[9], t[0]
                edge = 4.2 if BREAK == "gap" else abs(x)
                gap = edge - side_x
                sides.add(1 if x > 0 else -1)
                say(GAP_MIN <= gap <= GAP_MAX, "%s %s: edge %.2f m from the middle, %.3f m from a car's side at %.3f (P1: %.2f to %.2f)"
                    % (where, p["name"], edge, gap, side_x, GAP_MIN, GAP_MAX))
                say(facing * x > 0, "%s %s: its +x points away from the track (P2)" % (where, p["name"]))
                if block.endswith("stanehollow_station") or block.endswith("stanehollow_quarry_station"):
                    models = [n for n in nodes if n["instance"].endswith("quarry_platform.glb") and (n["transform"][9] > 0) == (x > 0)]
                    w = art_plat_w("stanehollow_quarry_station.py")
                    say(len(models) == 1 and abs(models[0]["transform"][9] - x) < 0.01 and w is not None and abs(w - p["size"][1]) < 0.01,
                        "%s %s: the platform's model stands at its edge (%s) and is its %.2f m wide (art: %s) (P5)"
                        % (where, p["name"], ["%.2f" % n["transform"][9] for n in models], p["size"][1], w))
                for blk, art in (("station_under", "metro_station.py"), ("station_open", "metro_station_open.py")):
                    if block.endswith(":" + blk):
                        e = art_edge(art)
                        if BREAK == "drawn" and art == "metro_station.py":
                            e = 4.2
                        say(e is not None and abs(e - abs(x)) < 0.01, "%s %s: art/%s draws the edge at %s, the marker says %.2f (P5)" % (where, p["name"], art, e, abs(x)))
            if tracks > 1:
                say(sides == {1, -1}, "%s: a platform each side of the two tracks (sides %s) (P3)" % (where, sorted(sides)))
            if mouths:
                for s in sorted(sides):
                    mo = [n for n in mouths if (n["transform"][9] > 0) == (s > 0)]
                    sa = [n for n in stairs if (n["transform"][0] > 0) == (s > 0)]    # (a stair turned half round, basis -x, serves the left)
                    say(len(mo) >= 1 and len(sa) >= 1, "%s: the %s platform has a way up of its own (%d mouth, %d stair) (P4)"
                        % (where, "right" if s > 0 else "left", len(mo), len(sa)))
                if len(stairs) > 1:
                    say(meta.get("twin") == "true", "%s: %d stairs, and the metadata twin tells core/lines.gd of the second (P4)" % (where, len(stairs)))
            seen.add(block)

if not seen:
    fails.append("no station read")
print("PLATFORM_GAP: %s (%d stations' scenes, %d ok, %d wrong)%s" % ("PASS" if not fails else "FAIL", len(seen), passes, len(fails),
      "" if not fails else ": " + fails[0]))
sys.exit(0 if not fails else 1)
