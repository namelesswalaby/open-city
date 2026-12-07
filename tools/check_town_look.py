"""Checks a town's look (Windows 86; DEVLOG, Windows 84, Part 3 and Part 5 item 2): Stanehollow's
roads and its dry-stone wall. No Godot needed.

    python tools/check_town_look.py

Fails when:
  L1  mods/base/districts/quarry_town.json does not dress "street" and "main_street" in
      street_chips and main_street_chips, or asks for lamps (they stand only at the cross, in
      the four centre scenes);
  L2  either look is not grey chips (surface pattern "chips", a chip under 0.1 m, a grey with
      no hue to speak of), its kerb is not "rough" and low (0.08 m or under), or its pavement is
      not stone flags 1.5 m;
  W1  a wall piece's model is missing or not built (mods/base/models/<name>.glb,
      art/data/<name>.json), or is not exactly 5 m end to end (pieces would gap or overlap);
  W2  a piece's street file or set (mods/base/street/<name>.json, mods/base/sets/<name>.tscn)
      is not what tools/make_dry_wall.py writes from art/dry_wall.py, a set's root is not
      "pad" = false, or a solid reaches past the piece's ends;
  W3  the wall's solid is under 1.2 m (a person would step over it), the gateway is under 3 m
      clear between its posts, or the stile cannot be climbed: a rise of more than 0.35 m from
      the ground to its first step, from step to step, or from the last step to the top stone,
      on either face.
Ends with TOWN_LOOK: PASS or TOWN_LOOK: FAIL.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import make_dry_wall as make  # noqa: E402

DISTRICT = os.path.join(ROOT, "mods", "base", "districts", "quarry_town.json")
LOOKS = os.path.join(ROOT, "mods", "base", "ways", "ways_look.json")
WANT = {"street": "street_chips", "main_street": "main_street_chips"}
PIECES = ["dry_wall", "dry_wall_gateposts", "dry_wall_stile"]
RISE = 0.35
faults = []


def fault(text):
    faults.append(text)
    print("  FAULT " + text)


def grey(hexc):
    c = [int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return max(c) - min(c) <= 0.06


def check_looks():
    d = json.load(open(DISTRICT, encoding="utf-8"))
    looks = json.load(open(LOOKS, encoding="utf-8"))
    for kind, name in WANT.items():
        if d.get("ways", {}).get(kind) != name:
            fault("L1 quarry_town: ways.%s is %r, not %r" % (kind, d.get("ways", {}).get(kind), name))
    if d.get("lamp") is not None:
        fault("L1 quarry_town: asks for lamps (%r); they stand only at the cross, in the centre scenes" % d.get("lamp"))
    for name in WANT.values():
        look = looks.get(name)
        if not isinstance(look, dict):
            fault("L2 look %s is not in ways_look.json" % name)
            continue
        surf, kerb = look.get("surface", {}), look.get("kerb") or {}
        pat = surf.get("pattern") or {}
        if pat.get("kind") != "chips" or not 0 < float(pat.get("size", 0)) < 0.1:
            fault("L2 %s: the surface is not chips under 0.1 m (%r)" % (name, pat))
        if not grey(surf.get("color", "#000000")):
            fault("L2 %s: the surface %s is not grey" % (name, surf.get("color")))
        if kerb.get("profile") != "rough" or float(kerb.get("height", 1)) > 0.08:
            fault("L2 %s: the kerb is %r, %s m high: not rough and low" % (name, kerb.get("profile"), kerb.get("height")))
        flags = kerb.get("pavement_pattern") or {}
        if flags.get("kind") != "slabs" or abs(float(flags.get("size", 0)) - 1.5) > 0.01:
            fault("L2 %s: the pavement is not flags 1.5 m (%r)" % (name, flags))
        print("  look %s: chips %.2f m, %s, kerb %s %.2f m, flags %.2f m" % (
            name, float(pat.get("size", 0)), surf.get("color"), kerb.get("profile"), float(kerb.get("height", 0)), float(flags.get("size", 0))))


def check_wall():
    n = make.numbers()
    L = n["LENGTH"]
    written = make.files()
    boxes = make.solids(n)
    for name in PIECES:
        glb = os.path.join(ROOT, "mods", "base", "models", name + ".glb")
        rec_path = os.path.join(ROOT, "art", "data", name + ".json")
        if not os.path.exists(glb) or not os.path.exists(rec_path):
            fault("W1 %s: not built (python art/build.py dry_wall)" % name)
        else:
            size = json.load(open(rec_path, encoding="utf-8")).get("size_m", [0, 0, 0])
            if abs(float(size[0]) - L) > 0.005:
                fault("W1 %s: the model is %.3f m end to end, not %.1f" % (name, float(size[0]), L))
        for path in (os.path.join(ROOT, "mods", "base", "street", name + ".json"), os.path.join(ROOT, "mods", "base", "sets", name + ".tscn")):
            rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
            have = open(path, encoding="utf-8").read() if os.path.exists(path) else None
            if have != written[path]:
                fault("W2 %s: %s (python tools/make_dry_wall.py)" % (rel, "missing" if have is None else "not what make_dry_wall.py writes"))
            elif path.endswith(".tscn") and not re.search(r'^\[node name="[^"]+" type="Node3D"\]\nmetadata/pad = false$', have, re.M):
                fault("W2 %s: the root is not pad = false" % rel)
        for size, pos in boxes[name]:
            if abs(pos[0]) + size[0] / 2 > L / 2 + 0.001:
                fault("W2 %s: a solid reaches past the piece's end (x %.3f)" % (name, abs(pos[0]) + size[0] / 2))
    wall_top = max(p[1] + s[1] / 2 for s, p in boxes["dry_wall"])
    if wall_top < 1.2:
        fault("W3 dry_wall: the solid is %.2f m high, under 1.2" % wall_top)
    posts = sorted((p[0], s[0]) for s, p in boxes["dry_wall_gateposts"] if s[1] > n["BODY"] + n["COPE"])
    clear = (posts[1][0] - posts[1][1] / 2) - (posts[0][0] + posts[0][1] / 2) if len(posts) == 2 else 0.0
    if clear < 3.0:
        fault("W3 dry_wall_gateposts: %.2f m clear between the posts, under 3" % clear)
    stile = boxes["dry_wall_stile"]
    top_stone = min(p[1] + s[1] / 2 for s, p in stile if s[2] >= 0.5)          # the lowest of the wall's boxes: the top stone
    worst = 0.0
    for face in (1, -1):
        steps = sorted(p[1] + s[1] / 2 for s, p in stile if s[2] < 0.5 and p[2] * face > 0)
        if len(steps) < 2:
            fault("W3 dry_wall_stile: %d steps on the %s face" % (len(steps), "front" if face > 0 else "back"))
            continue
        heights = [0.0] + steps + [top_stone]
        rises = [b - a for a, b in zip(heights, heights[1:])]
        worst = max(worst, max(rises))
        if max(rises) > RISE:
            fault("W3 dry_wall_stile: a rise of %.2f m on the %s face (%s), over %.2f" % (max(rises), "front" if face > 0 else "back", ", ".join("%.2f" % h for h in heights), RISE))
    print("  wall: %d pieces, solid %.2f m high, gateway %.2f m clear, stile's worst rise %.2f m" % (len(PIECES), wall_top, clear, worst))


def main():
    check_looks()
    check_wall()
    if faults:
        print("TOWN_LOOK: FAIL (%d faults)" % len(faults))
        sys.exit(1)
    print("TOWN_LOOK: PASS (2 looks, %d wall pieces)" % len(PIECES))


main()
