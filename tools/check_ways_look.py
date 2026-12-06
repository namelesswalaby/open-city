"""Checks mods/base/ways/ways_look.json, what a way of each kind wears, against the files it
names and the maps that use it. No Godot needed.

    python tools/check_ways_look.py [look file]

Fails when:
  - a kind of way used by an installed map ("ways" in mods/*/maps/*.json) has no look;
  - a colour, a spacing, a "where", "on", "sides" or paint "at" is not one the form allows;
  - a piece names a street thing that has no file in a mod's street/ folder, or whose model
    is not there; a lamp names a model that is not there, or hangs no light;
  - a joined piece (a barrier set end to end) is not as long as its spacing, in its body or
    in its model (art/data/<name>.json), so the run would have gaps or overlaps;
  - a median piece is wider than the narrowest median of the maps that would carry it;
  - a kind that some map raises on a deck has nothing along its edges there (a car could
    go over the side of a bridge): a joined piece on both sides whose body is RAIL_HIGH m
    high or more (the bridge rule, B6 and B9: DEVLOG, iteration 135, Part 3);
  - the junction rule (J5, J7: DEVLOG, iteration 135, Part 2): a kind with a kerb has no
    "crossings"; a crossing is not measured "from" the mouth, or its stop line or give-way
    line is missing or not behind it; "corner_radius" is anything but 0.
Ends with WAYS_LOOK: PASS or WAYS_LOOK: FAIL.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOOK = os.path.join(ROOT, "mods", "base", "ways", "ways_look.json")
HEX = re.compile(r"^#([0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
PAINT_AT = {"outer", "inner", "lanes", "centre"}
WHERE = {"edge", "median", "pavement"}
ON = {"land", "deck", "both"}
SIDES = {"both", "left", "right"}
RAIL_HIGH = 0.9             # a deck's rail stands this high or more above the road

faults = []


def fault(text):
    faults.append(text)
    print("  FAULT " + text)


def resolve(ref, folder=None):
    """'base:crash_barrier' + 'street' -> mods/base/street/crash_barrier.json;
    'base:models/lamp_post.glb' -> mods/base/models/lamp_post.glb."""
    if ":" not in ref:
        return None
    mod, rest = ref.split(":", 1)
    if folder:
        return os.path.join(ROOT, "mods", mod, folder, rest + ".json")
    return os.path.join(ROOT, "mods", mod, rest)


def maps_using():
    """kind -> {"median": narrowest median > 0 or None, "deck": raised anywhere, "maps": [...]}"""
    out = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "mods", "*", "maps", "*.json"))):
        try:
            m = json.load(open(path, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for w in m.get("ways", []) if isinstance(m, dict) else []:
            k = out.setdefault(w.get("kind", ""), {"median": None, "deck": False, "maps": set()})
            k["maps"].add(os.path.basename(path))
            med = float(w.get("median", 0) or 0)
            if med > 0:
                k["median"] = med if k["median"] is None else min(k["median"], med)
            run = w.get("run", [])
            for a, b in zip(run, run[1:]):
                if len(a) > 2 and len(b) > 2:
                    k["deck"] = True
    return out


def model_length(model_path):
    """The model's length along its own X, from its build record, or None."""
    rec = os.path.join(ROOT, "art", "data", os.path.splitext(os.path.basename(model_path))[0] + ".json")
    if not os.path.exists(rec):
        return None
    return float(json.load(open(rec, encoding="utf-8"))["size_m"][0])


def model_width(model_path):
    rec = os.path.join(ROOT, "art", "data", os.path.splitext(os.path.basename(model_path))[0] + ".json")
    if not os.path.exists(rec):
        return None
    return float(json.load(open(rec, encoding="utf-8"))["size_m"][1])


def colour(where, value):
    if not isinstance(value, str) or not HEX.match(value):
        fault("%s: colour %r is not #rrggbb" % (where, value))


def check_kind(name, look, used):
    if not isinstance(look, dict):
        fault("%s: not an object" % name)
        return
    surf = look.get("surface")
    if not isinstance(surf, dict):
        fault("%s: no surface" % name)
    else:
        colour(name + ".surface", surf.get("color"))
    if not isinstance(look.get("shoulder"), (int, float)) or look["shoulder"] < 0:
        fault("%s: shoulder must be metres, 0 or more" % name)
    kerb = look.get("kerb")
    if kerb is not None:
        for key in ("height", "width", "pavement"):
            if not isinstance(kerb.get(key), (int, float)) or kerb[key] <= 0:
                fault("%s.kerb: %s must be more than 0" % (name, key))
        colour(name + ".kerb", kerb.get("color"))
        colour(name + ".kerb.pavement_color", kerb.get("pavement_color"))
    for i, p in enumerate(look.get("paint", [])):
        where = "%s.paint[%d]" % (name, i)
        if p.get("at") not in PAINT_AT:
            fault("%s: at %r is not one of %s" % (where, p.get("at"), sorted(PAINT_AT)))
        if not isinstance(p.get("width"), (int, float)) or not 0 < p["width"] <= 0.5:
            fault("%s: width must be over 0 and at most 0.5 m" % where)
        colour(where, p.get("color"))
        dash = p.get("dash")
        if dash is not None and (not isinstance(dash, list) or len(dash) != 2 or min(dash) <= 0):
            fault("%s: dash must be [on, off], both metres over 0" % where)
        if not 0 <= float(p.get("wear", 0)) < 1:
            fault("%s: wear must be from 0 to under 1" % where)
        if p.get("at") == "inner" and used and used.get("median") is None:
            fault("%s: an inner line, but no map gives this kind a median" % where)
    cross = look.get("crossings")
    if cross is not None:
        for key in ("depth", "stripe", "gap"):
            if not isinstance(cross.get(key), (int, float)) or cross[key] <= 0:
                fault("%s.crossings: %s must be more than 0" % (name, key))
        colour(name + ".crossings", cross.get("color"))
        # The junction rule, J5: a crossing and the line a lane waits at are measured outward
        # from the arm's mouth (where its kerbs begin), the crossing nearest, the line behind it.
        if cross.get("from") != "mouth":
            fault('%s.crossings: "from" must be "mouth" (J5: measured outward from where the arm\'s kerbs begin)' % name)
        back = cross.get("back")
        if not isinstance(back, (int, float)) or back < 0:
            fault("%s.crossings: back must be metres, 0 or more" % name)
            back = 0.0
        outer_edge = back + float(cross.get("depth", 0) or 0)
        for line in ("stop_line", "give_way"):
            ln = cross.get(line)
            if not isinstance(ln, dict):
                fault("%s.crossings: no %s (J5: a lane waits at a stop line or a give-way line, by rank)" % (name, line))
                continue
            if not isinstance(ln.get("width"), (int, float)) or not 0 < ln["width"] <= 0.6:
                fault("%s.crossings.%s: width must be over 0 and at most 0.6 m" % (name, line))
            if not isinstance(ln.get("back"), (int, float)) or ln["back"] < outer_edge + 0.5:
                fault("%s.crossings.%s: back %s must be 0.5 m or more behind the crossing's outer edge (%.1f m from the mouth)" % (name, line, ln.get("back"), outer_edge))
            colour("%s.crossings.%s" % (name, line), ln.get("color"))
        gw = cross.get("give_way") if isinstance(cross.get("give_way"), dict) else {}
        if "dash" in gw and (not isinstance(gw["dash"], list) or len(gw["dash"]) != 2 or min(gw["dash"]) <= 0):
            fault("%s.crossings.give_way: dash must be [on, off], both metres over 0" % name)
    elif kerb is not None:
        fault("%s: a kind with a kerb and a pavement has no crossings (J5: where people walk, a junction has its striped crossing, as the streets' do)" % name)
    radius = look.get("corner_radius")
    if radius != 0:
        fault("%s: corner_radius must be 0 (J7: a true corner, until the junction cut draws rounded ones), not %r" % (name, radius))
    deck_edge = False
    for i, p in enumerate(look.get("pieces", [])):
        where = "%s.pieces[%d] (%s)" % (name, i, p.get("id"))
        if p.get("where") not in WHERE or p.get("on", "both") not in ON or p.get("sides", "both") not in SIDES:
            fault("%s: where/on/sides not in the form" % where)
        if not isinstance(p.get("every"), (int, float)) or p["every"] <= 0:
            fault("%s: every must be metres over 0" % where)
            continue
        path = resolve(str(p.get("id", "")), "street")
        if not path or not os.path.exists(path):
            fault("%s: no street thing file %s" % (where, path))
            continue
        thing = json.load(open(path, encoding="utf-8"))
        model = os.path.join(os.path.dirname(os.path.dirname(path)), thing.get("model", ""))
        if not os.path.exists(model):
            fault("%s: its model %s is missing" % (where, thing.get("model")))
            continue
        if p.get("joined"):
            body = float(thing.get("solid", [{}])[0].get("size", [0])[0])
            length = model_length(model)
            if abs(body - p["every"]) > 0.01:
                fault("%s: joined every %.2f m but its body is %.2f m long" % (where, p["every"], body))
            if length is None or abs(length - p["every"]) > 0.01:
                fault("%s: joined every %.2f m but its model is %s m long" % (where, p["every"], length))
        if p.get("where") == "median":
            width = model_width(model) or 0
            if not p.get("median_min"):
                fault("%s: a median piece needs median_min" % where)
            narrow = used.get("median") if used else None
            if narrow is not None and width > narrow:
                fault("%s: %.2f m wide, the narrowest median is %.2f m" % (where, width, narrow))
        if p.get("where") == "pavement" and kerb is None:
            fault("%s: on a pavement, but this kind has no kerb" % where)
        if p.get("where") == "edge" and p.get("on", "both") in ("deck", "both"):
            top = max([float(b.get("pos", [0, 0, 0])[1]) + float(b.get("size", [0, 0, 0])[1]) / 2 for b in thing.get("solid", [])] or [0.0])
            if p.get("joined") and p.get("sides", "both") == "both" and top >= RAIL_HIGH - 1e-6:
                deck_edge = True
            else:
                deck_edge = deck_edge or None
                print("  (%s: along a deck's edge, but %s)" % (where, "not joined on both sides" if top >= RAIL_HIGH - 1e-6 else "its body is %.2f m high, under %.2f" % (top, RAIL_HIGH)))
    for i, lamp in enumerate(look.get("lamps", [])):
        where = "%s.lamps[%d]" % (name, i)
        path = resolve(str(lamp.get("model", "")))
        if not path or not os.path.exists(path):
            fault("%s: model %s is missing" % (where, lamp.get("model")))
        if not lamp.get("lights"):
            fault("%s: hangs no light" % where)
        if not isinstance(lamp.get("every"), (int, float)) or lamp["every"] <= 0:
            fault("%s: every must be metres over 0" % where)
        if lamp.get("where") not in WHERE or lamp.get("sides", "both") not in SIDES:
            fault("%s: where/sides not in the form" % where)
        if lamp.get("where") == "pavement" and kerb is None:
            fault("%s: on a pavement, but this kind has no kerb" % where)
    if used and used.get("deck") and not deck_edge:
        fault("%s: raised on a deck in %s, but no rail %.1f m high or more, joined on both sides, stands along its edges there" % (name, sorted(used["maps"]), RAIL_HIGH))


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else LOOK
    try:
        look = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError) as e:
        print("WAYS_LOOK: FAIL (cannot read %s: %s)" % (path, e))
        return 1
    kinds = {k: v for k, v in look.items() if not k.startswith("_")}
    used = maps_using()
    for kind, u in sorted(used.items()):
        if kind not in kinds:
            fault("kind %r is used by %s and has no look" % (kind, sorted(u["maps"])))
    for kind, entry in sorted(kinds.items()):
        check_kind(kind, entry, used.get(kind))
        u = used.get(kind)
        print("  %-9s pieces %d, lamps %d, paint %d%s" % (kind, len(entry.get("pieces", [])), len(entry.get("lamps", [])),
              len(entry.get("paint", [])), "" if u else "  (no map uses it yet)"))
    print("WAYS_LOOK: %s (%d kinds, %d faults)" % ("PASS" if not faults else "FAIL", len(kinds), len(faults)))
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
