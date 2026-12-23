"""Checks mods/base/ways/ways_look.json, what a way of each kind wears, against the files it
names and the maps that use it. No Godot needed.

    python tools/check_ways_look.py [look file] [--break=look | gate | ring | kerbring]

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
    line is missing or not behind it;
  - the corner radii's roll-out (J7 as DEVLOG, Windows 207, CR5 has it; item 384): a look's
    "corner_radius" is neither 0 nor the value CR2 gives it by the age of the districts that
    wear it, or is not that value where a section whose corners are on wears it; region.json's
    junctions.corners are not tools/map_sections.json's boxes in order, on for every section done
    for the item and at most one more; once every section is done, a look short of its value or a
    map that still carries the gate. --break=look and --break=gate show it failing, and at a
    roundabout --break=ring and --break=kerbring;
  - the squares' streets as ways (DEVLOG, Iteration 159, S3): the "street" and "main_street"
    looks are missing, or do not draw what the ground shader in core/city.gd paints now (its
    widths, colours, centre line, crossings and waiting lines, read from the script itself).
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
PAINT_AT = {"outer", "inner", "lanes", "centre", "parking", "bays"}   # parking, bays: item 285 (core/ways.gd)
WHERE = {"edge", "median", "pavement"}
ON = {"land", "deck", "both"}
SIDES = {"both", "left", "right"}
RAIL_HIGH = 0.9             # a deck's rail stands this high or more above the road
PATTERN_KINDS = {"plain", "setts", "slabs", "blocks", "chips"}     # core/ways.gd PATTERNS, and "plain"
PROFILES = {"square", "rolled", "rough"}
NEVER_DRESSED = {"motorway", "ramp", "country"}           # core/districts.gd: these keep their own look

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
        most = 3.0 if p.get("at") == "bays" else 0.5     # (a bay's end runs across its lane: item 285)
        if not isinstance(p.get("width"), (int, float)) or not 0 < p["width"] <= most:
            fault("%s: width must be over 0 and at most %.1f m" % (where, most))
        colour(where, p.get("color"))
        dash = p.get("dash")
        if dash is not None and (not isinstance(dash, list) or len(dash) != 2 or min(dash) <= 0):
            fault("%s: dash must be [on, off], both metres over 0" % where)
        if not 0 <= float(p.get("wear", 0)) < 1:
            fault("%s: wear must be from 0 to under 1" % where)
        if p.get("at") == "inner" and used and used.get("median") is None:
            fault("%s: an inner line, but no map gives this kind a median" % where)
    check_new_fields(name, look, surf if isinstance(surf, dict) else {}, kerb)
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


def check_pattern(where, pat):
    """A pattern (Windows 57, Part 4 (d); drawn by core/ways_pattern.gdshader): kind, size, strength."""
    if pat is None:
        return
    if not isinstance(pat, dict):
        fault("%s: a pattern is an object {kind, size, strength}" % where)
        return
    if pat.get("kind") not in PATTERN_KINDS:
        fault("%s: kind %r is not one of %s" % (where, pat.get("kind"), sorted(PATTERN_KINDS)))
    if pat.get("kind") != "plain":
        if not isinstance(pat.get("size"), (int, float)) or not 0.05 <= pat["size"] <= 12:
            fault("%s: size must be metres from 0.05 to 12" % where)
        if not isinstance(pat.get("strength"), (int, float)) or not 0 <= pat["strength"] <= 1:
            fault("%s: strength must be from 0 to 1" % where)


def check_new_fields(name, look, surf, kerb):
    """The look form's four fields of Windows 69 (Windows 57, Part 4 (d)): a pattern for the road
    and the pavement, a verge, a kerb's profile, and rails."""
    check_pattern(name + ".surface.pattern", surf.get("pattern"))
    if kerb is not None:
        check_pattern(name + ".kerb.pavement_pattern", kerb.get("pavement_pattern"))
        if kerb.get("profile", "square") not in PROFILES:
            fault("%s.kerb: profile %r is not one of %s" % (name, kerb.get("profile"), sorted(PROFILES)))
    verge = look.get("verge")
    if verge is not None:
        if kerb is None:
            fault("%s: a verge, but no kerb and pavement to lie between" % name)
        elif not isinstance(verge, dict) or not isinstance(verge.get("width"), (int, float)) or verge["width"] <= 0:
            fault("%s.verge: width must be metres over 0" % name)
        elif verge["width"] > float(kerb.get("pavement", 0) or 0) - 0.5:
            fault("%s.verge: %.2f m wide leaves under 0.5 m of the %.2f m pavement to walk on (the verge is the pavement's first metres)" % (name, verge["width"], float(kerb.get("pavement", 0) or 0)))
        if isinstance(verge, dict):
            colour(name + ".verge", verge.get("color"))
    rails = look.get("rails")
    if rails is not None:
        if not isinstance(rails, dict):
            fault("%s.rails: an object {at, gauge, width, color}" % name)
            return
        colour(name + ".rails", rails.get("color"))
        gauge = rails.get("gauge", 1.435)
        width = rails.get("width", 0.08)
        if not isinstance(gauge, (int, float)) or not 0.5 <= gauge <= 2.0:
            fault("%s.rails: gauge must be from 0.5 to 2 m" % name)
            gauge = 1.435
        if not isinstance(width, (int, float)) or not 0 < width <= 0.2:
            fault("%s.rails: width must be over 0 and at most 0.2 m" % name)
        lanes = look.get("lanes")
        paved = (lanes * 3.5 * 0.5 if isinstance(lanes, int) else 3.5) + float(look.get("shoulder", 0) or 0)
        ats = rails.get("at", [0.0])
        if not isinstance(ats, list) or not ats:
            fault("%s.rails: at must be a list of metres across" % name)
            ats = []
        for a in ats:
            if not isinstance(a, (int, float)) or abs(a) + gauge * 0.5 + 0.1 > paved:
                fault("%s.rails: a track at %r m runs off the paved road (%.2f m each side)" % (name, a, paved))


def look_widths(look):
    """(paved, outer) of a street-like look: lanes, shoulder, kerb and pavement."""
    kerb = look.get("kerb") if isinstance(look.get("kerb"), dict) else {}
    lanes = look.get("lanes") if isinstance(look.get("lanes"), int) else 2
    paved = lanes * 3.5 * 0.5 + float(look.get("shoulder", 0) or 0)
    return paved, paved + float(kerb.get("width", 0) or 0) + float(kerb.get("pavement", 0) or 0)


def check_districts(kinds):
    """The districts and towns (mods/*/districts/*.json, Windows 57, Part 4 (b) and Part 5): every
    look a district names is installed, is not for a kind that never takes one, and is as wide as
    its kind (Iteration 185: a district's look changes how a way is drawn, not how wide it is);
    the rest of the form is in range. Lamp models not built yet are listed, not failed: nothing
    reads "lamp" until Part 9's later steps."""
    layout = {}
    try:
        layout = json.load(open(os.path.join(ROOT, "art", "map", "layout.json"), encoding="utf-8"))
    except (OSError, ValueError):
        pass
    eras = {e.get("name") for e in layout.get("eras", []) if isinstance(e, dict)}
    paths = sorted(glob.glob(os.path.join(ROOT, "mods", "*", "districts", "*.json")))
    looked = set()
    lamps_owed = set()
    for path in paths:
        did = os.path.basename(path)[:-5]
        try:
            d = json.load(open(path, encoding="utf-8"))
        except ValueError as e:
            fault("district %s: does not parse (%s)" % (did, e))
            continue
        if not isinstance(d.get("year"), int):
            fault("district %s: year must be a whole number" % did)
        if eras and d.get("era") not in eras:
            fault("district %s: era %r is not one of the layout's %s" % (did, d.get("era"), sorted(eras)))
        if not 0 <= float(d.get("wear", 0) or 0) <= 1:
            fault("district %s: wear must be from 0 to 1" % did)
        for kind, name in (d.get("ways") or {}).items():
            looked.add(name)
            if kind in NEVER_DRESSED:
                fault("district %s: ways.%s, but a %s never takes a district's look" % (did, kind, kind))
            if name not in kinds:
                fault("district %s: ways.%s names look %r, which is not installed" % (did, kind, name))
                continue
            if kind in kinds:
                want, have = look_widths(kinds[kind]), look_widths(kinds[name])
                if abs(want[0] - have[0]) > 0.005 or abs(want[1] - have[1]) > 0.005:
                    fault("district %s: look %r is paved to %.2f and %.2f wide in all, its kind %r to %.2f and %.2f (Iteration 185: keep the kind's widths)" % (did, name, have[0], have[1], kind, want[0], want[1]))
        for f in d.get("facades", []):
            mod, rest = str(f).split(":", 1) if ":" in str(f) else ("", "")
            if not os.path.exists(os.path.join(ROOT, "mods", mod, "facades", rest + ".json")):
                fault("district %s: facade %r has no file" % (did, f))
        for key, vals in (d.get("colors") or {}).items():
            for v in vals:
                colour("district %s.colors.%s" % (did, key), v)
        fl = d.get("floors")
        if not (isinstance(fl, list) and len(fl) == 2 and all(isinstance(x, int) for x in fl) and 1 <= fl[0] <= fl[1]):
            fault("district %s: floors must be [least, most], whole numbers from 1" % did)
        for thing in (d.get("street_things") or {}):
            mod, rest = thing.split(":", 1) if ":" in thing else ("", "")
            if not os.path.exists(os.path.join(ROOT, "mods", mod, "street", rest + ".json")):
                fault("district %s: street thing %r has no file" % (did, thing))
        lamp = d.get("lamp") or {}
        if lamp.get("model"):
            mod, rest = str(lamp["model"]).split(":", 1) if ":" in str(lamp["model"]) else ("", "")
            if not os.path.exists(os.path.join(ROOT, "mods", mod, "models", rest + ".glb")):
                lamps_owed.add(str(lamp["model"]))
    district_looks = sorted(n for n in kinds if n.startswith(("street_", "main_street_", "main_market")) or n in ("market_street", "boulevard"))
    unused = [n for n in district_looks if n not in looked and n != "boulevard"]
    print("  districts: %d files; %d looks named by them; looks no district names: %s" % (len(paths), len(looked), unused or "none"))
    if lamps_owed:
        print("  districts: lamp models named but not built yet (nothing reads them): %s" % ", ".join(sorted(lamps_owed)))
    return len(paths)


CORNERS_ITEM = "384"       # tools/make_region.py's: a section done for it has its corners rounded
REGION = os.path.join(ROOT, "mods", "base", "maps", "region.json")
SECTIONS = os.path.join(ROOT, "tools", "map_sections.json")


def radius_rule(name, named, look=None):
    """CR2 (DEVLOG, Windows 207, Part 1): a look's corner_radius by the age of what wears it. named: look ->
    the years of the districts that name it. look: the look itself (a roundabout's rule asks for its kerb)."""
    if name in ("motorway", "ramp"):
        return 0.0
    if name == "highway_strip":  # Option B, signed for Oxgate's strip (Gemini row 435, item 787): a 19.5 m
        return 9.0               # four-lane road with a turning lane turns wide; CR2's age rule does not reach it
    if name in ("avenue", "avenue_suburb", "boulevard", "country"):
        return 6.0
    # Item 647's ring is a country road closed on itself, so it turns as one. A corner takes the smaller radius of its
    # two arms (core/junctions.gd, _corner), so a ring at 4.5 m would pull in the country road's own 6 m where they meet.
    # Only while it has no kerb: a kerbed ring is a town street, and CR2's age rule holds for it again.
    if name == "roundabout" and look is not None and not look.get("kerb"):
        return radius_rule("country", named)
    if name == "dirt_track":
        return 3.0
    base = name[5:] if name.startswith("main_") else name
    years = named.get(base, []) + named.get("main_" + base, [])
    if not years:
        return 4.5
    return 3.0 if min(years) < 1900 else 6.0


def check_corners(kinds, breaks=()):
    """J7, as Windows 207's CR5 has it: (a) every look's corner_radius is 0 or CR2's value, and that value
    once a section that is on wears it (its districts' looks, the kinds no district dresses, and the squares'
    "street" and "main_street"); (b) region.json's junctions.corners are map_sections.json's boxes in order,
    on for every section done for the item and for at most one other; (c) once every section with squares is
    done, every look has its value and no installed map carries "corners"."""
    named, district_looks = {}, {}
    for path in sorted(glob.glob(os.path.join(ROOT, "mods", "*", "districts", "*.json"))):
        try:
            d = json.load(open(path, encoding="utf-8"))
        except ValueError:
            continue
        did = "%s:%s" % (os.path.basename(os.path.dirname(os.path.dirname(path))), os.path.basename(path)[:-5])
        for kind, look in (d.get("ways") or {}).items():
            named.setdefault(look, []).append(int(d.get("year", 9999)))
            district_looks.setdefault(did, set()).add(look)
    if "ring" in breaks:         # --break=ring: the roundabout's ring wears a town street's corner, not the country road's
        kinds = dict(kinds, roundabout=dict(kinds["roundabout"], corner_radius=4.5))
    if "kerbring" in breaks:     # --break=kerbring: the ring has a town street's kerb and keeps the country road's corner
        kinds = dict(kinds, roundabout=dict(kinds["roundabout"], kerb=kinds["street"]["kerb"]))
    rule = {n: radius_rule(n, named, kinds[n]) for n in kinds}
    if "look" in breaks:         # --break=look: one look wears a radius CR2 does not give it
        kinds = dict(kinds, street=dict(kinds["street"], corner_radius=5.0))
    for n, look in sorted(kinds.items()):
        r = look.get("corner_radius")
        if not isinstance(r, (int, float)) or (abs(r) > 1e-6 and abs(r - rule[n]) > 1e-6):
            fault("%s: corner_radius %r, J7 allows 0 or %.1f (CR2: by the age of the districts that wear it)" % (n, r, rule[n]))
    try:
        secs = json.load(open(SECTIONS, encoding="utf-8"))["sections"]
        region = json.load(open(REGION, encoding="utf-8"))
    except (OSError, ValueError, KeyError) as e:
        fault("corners: cannot read the sections or region.json (%s)" % e)
        return
    with_squares = [s for s in secs if s.get("squares")]
    done = [s["name"] for s in with_squares if CORNERS_ITEM in (s.get("done") or {})]
    have = (region.get("junctions") or {}).get("corners")
    if "gate" in breaks:         # --break=gate: boxes turned on that no section's state allows (two: the rule allows one in hand)
        have = [list(b) for b in have or []]
        turned = 0
        for b in have:
            if b[4] == 0 and turned < 2:
                b[4] = 1
                turned += 1
        if turned == 0:
            have = have[:-1]
    if len(done) == len(with_squares):
        for n in kinds:
            if abs(float(kinds[n].get("corner_radius") or 0) - rule[n]) > 1e-6:
                fault("%s: every section is done for item %s, so its corner_radius must be %.1f (J7 (c))" % (n, CORNERS_ITEM, rule[n]))
        for path in sorted(glob.glob(os.path.join(ROOT, "mods", "*", "maps", "*.json"))):
            m = json.load(open(path, encoding="utf-8"))
            if isinstance(m, dict) and "corners" in (m.get("junctions") or {}):
                fault("%s: still carries junctions.corners though every section is done (J7 (c): delete the key)" % os.path.basename(path))
        print("  corners: every section done; looks at their radii")
        return
    if not isinstance(have, list):
        fault("region.json: no junctions.corners, though %d of %d sections are not done for item %s (J7 (b))" % (len(with_squares) - len(done), len(with_squares), CORNERS_ITEM))
        return
    want = [list(b) for s in with_squares for b in s["squares"]]
    owner = [s["name"] for s in with_squares for b in s["squares"]]
    if len(have) != len(want) or any(list(h[:4]) != w for h, w in zip(have, want)):
        fault("region.json: junctions.corners has %d boxes, not map_sections.json's %d in order (J7 (b); run tools/make_region.py)" % (len(have), len(want)))
        return
    on = {owner[n] for n, h in enumerate(have) if h[4] == 1}
    for n, h in enumerate(have):
        if h[4] not in (0, 1):
            fault("region.json: corners box %r is neither on nor off" % (h,))
        if owner[n] in done and h[4] != 1:
            fault("region.json: section %s is done for item %s but its corners box is off (J7 (b))" % (owner[n], CORNERS_ITEM))
    extra = sorted(on - set(done))
    if len(extra) > 1:
        fault("region.json: corners on in %s, more than the one section in hand beyond those done (J7 (b))" % ", ".join(extra))
    # (a)'s second half: a look worn in a section that is on has its value there
    worn = {}
    for s in with_squares:
        if s["name"] not in on:
            continue
        looks = {"street", "main_street", "avenue", "country"}
        for did in s.get("districts", []):
            looks |= district_looks.get(did, set())
        for n in looks:
            worn.setdefault(n, s["name"])
    for n, sec in sorted(worn.items()):
        if n in kinds and abs(float(kinds[n].get("corner_radius") or 0) - rule[n]) > 1e-6:
            fault("%s: worn in section %s, whose corners are on, so its corner_radius must be %.1f (J7 (a))" % (n, sec, rule[n]))
    print("  corners: %d boxes, on in %s; done for item %s: %s" % (len(have), ", ".join(sorted(on)) or "none",
          CORNERS_ITEM, ", ".join(done) or "none"))


def _lin(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _srgb(v):
    v = min(max(v, 0.0), 1.0)
    return round((v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055) * 255)


def _hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def _near(a, b, tol=2):
    """Two #rrggbb within tol of each other in every channel (rounding between linear and sRGB)."""
    try:
        return all(abs(x - y) <= tol for x, y in zip(_hex_rgb(a), _hex_rgb(b)))
    except (TypeError, ValueError, IndexError):
        return False


def check_streets(kinds):
    """The squares' streets as ways (Iteration 159, Part 2, S3): the "street" and "main_street"
    looks must draw what the ground shader in core/city.gd paints now, to the centimetre and
    the colour. The shader's numbers are read from core/city.gd and core/ways.gd, so a change
    to either side without the other fails here."""
    try:
        # the ground's shader and its numbers moved from city.gd to square.gd (Iteration 193), which
        # city.gd extends: both are read, so the check finds them on either side (P77)
        city = "".join(open(os.path.join(ROOT, "core", f), encoding="utf-8").read() for f in ("city.gd", "square.gd"))
        ways = open(os.path.join(ROOT, "core", "ways.gd"), encoding="utf-8").read()
    except OSError as e:
        fault("streets: cannot read the shader's numbers (%s)" % e)
        return

    def num(text, pattern, what):
        m = re.search(pattern, text)
        if not m:
            fault("streets: %s not found in the scripts (the check needs it)" % what)
            return None
        return float(m.group(1))

    def default(key):
        m = re.search(r'map\.get\("%s", "(#[0-9a-fA-F]{6})"\)' % key, city)
        if not m:
            fault("streets: the ground's default %s not found in core/city.gd or core/square.gd" % key)
            return None
        return m.group(1)

    road_half = num(city, r"const ROAD_HALF := ([0-9.]+)", "ROAD_HALF")
    lot = num(city, r"const LOT := ([0-9.]+)", "LOT")
    cell = num(city, r"var cell_size := ([0-9.]+)", "cell_size")
    lane = num(ways, r"const LANE := ([0-9.]+)", "LANE")
    kerb_k = num(city, r"col = min\(pavement \* ([0-9.]+), vec3\(1\.0\)\);\s*// the kerb stone", "the kerb stone's factor")
    kerb_w = num(city, r"if \(m > half_size - road_half - ([0-9.]+)\) \{", "the kerb stone's width")
    white = num(city, r"col = vec3\(([0-9.]+)\);", "the crossings' white")
    road, walk, line = default("road_color"), default("pavement_color"), default("line_color")
    if None in (road_half, lot, cell, lane, kerb_k, kerb_w, white, road, walk, line):
        return
    outer_want = cell * 0.5 - lot
    kerb_col = "#%02x%02x%02x" % tuple(_srgb(_lin(c) * kerb_k) for c in _hex_rgb(walk))
    white_col = "#%02x%02x%02x" % ((_srgb(white),) * 3)
    for name, double in (("street", False), ("main_street", True)):
        look = kinds.get(name)
        if not isinstance(look, dict):
            fault("streets: no %r look (the squares' streets as ways need it)" % name)
            continue
        lanes = look.get("lanes")
        if not isinstance(lanes, int) or lanes < 2 or lanes % 2:
            fault("%s: lanes must be an even whole number, one each way or more, not %r" % (name, lanes))
            continue
        kerb = look.get("kerb") if isinstance(look.get("kerb"), dict) else {}
        paved = lanes * lane * 0.5 + float(look.get("shoulder", 0) or 0)
        outer = paved + float(kerb.get("width", 0) or 0) + float(kerb.get("pavement", 0) or 0)
        if abs(paved - road_half) > 0.005:
            fault("%s: paved %.2f m from the middle, the shader paints the street to %.2f (ROAD_HALF)" % (name, paved, road_half))
        if abs(outer - outer_want) > 0.005:
            fault("%s: outer edge %.2f m from the middle, the shader's pavement reaches %.2f (half a square less LOT)" % (name, outer, outer_want))
        if abs(float(kerb.get("width", 0) or 0) - kerb_w) > 0.005:
            fault("%s: kerb %.2f m wide, the shader's kerb stone is %.2f" % (name, float(kerb.get("width", 0) or 0), kerb_w))
        surf = look.get("surface") if isinstance(look.get("surface"), dict) else {}
        for what, have, want in (("surface", surf.get("color"), road), ("pavement", kerb.get("pavement_color"), walk),
                                 ("kerb", kerb.get("color"), kerb_col)):
            if not _near(have, want):
                fault("%s: %s colour %r, the shader paints %s" % (name, what, have, want))
        centre = [p for p in look.get("paint", []) if p.get("at") == "centre"]
        if len(centre) != 1:
            fault("%s: %d centre lines, the shader paints one" % (name, len(centre)))
        else:
            c = centre[0]
            if not _near(c.get("color"), line):
                fault("%s: centre line %r, the shader paints %s" % (name, c.get("color"), line))
            if c.get("dash") is not None:
                fault("%s: the shader's centre line is unbroken" % name)
            wide = float(c.get("width", 0) or 0)
            if double:
                gap = float(c.get("double", 0) or 0)
                # the shader: two lines from 0.1 to 0.3 m each side of the middle
                if abs(gap * 0.5 - 0.1) > 0.005 or abs(gap * 0.5 + wide - 0.3) > 0.005:
                    fault("%s: double line %.2f wide with %.2f between, the shader's lie 0.1 to 0.3 m each side" % (name, wide, gap))
            else:
                if "double" in c or abs(wide - 0.24) > 0.005:
                    fault("%s: centre line %.2f wide%s, the shader's is one line 0.24 wide" % (name, wide, " and double" if "double" in c else ""))
        cross = look.get("crossings") if isinstance(look.get("crossings"), dict) else {}
        for what, ln in (("crossings", cross), ("stop_line", cross.get("stop_line") or {}), ("give_way", cross.get("give_way") or {})):
            if not _near(ln.get("color"), white_col):
                fault("%s.%s: colour %r, the shader paints %s" % (name, what, ln.get("color"), white_col))
        # the shader: stripes from 0.7 to 3.3 m out, 0.7 on 0.7 off; the waiting line 4.3 to 4.75 m
        if [cross.get("back"), cross.get("depth"), cross.get("stripe"), cross.get("gap")] != [0.7, 2.6, 0.7, 0.7]:
            fault("%s.crossings: back/depth/stripe/gap %r, the shader's are 0.7, 2.6, 0.7, 0.7" % (name, [cross.get("back"), cross.get("depth"), cross.get("stripe"), cross.get("gap")]))
        for ln in ("stop_line", "give_way"):
            d = cross.get(ln) or {}
            if d.get("back") != 4.3 or d.get("width") != 0.45:
                fault("%s.crossings.%s: back %r width %r, the shader's line is 4.3 to 4.75 m out" % (name, ln, d.get("back"), d.get("width")))
        if look.get("lamps"):
            fault("%s: lamps on the way, but the block's own ring of posts (core/city.gd) lights the street: they would stand twice" % name)
    print("  streets: paved %.2f, outer %.2f; kerb %s, white %s (from the shader)" % (road_half, outer_want, kerb_col, white_col))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    breaks = [a[len("--break="):] for a in sys.argv[1:] if a.startswith("--break=")]
    path = args[0] if args else LOOK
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
    check_streets(kinds)
    check_districts(kinds)
    check_corners(kinds, breaks)
    print("WAYS_LOOK: %s (%d kinds, %d faults)" % ("PASS" if not faults else "FAIL", len(kinds), len(faults)))
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
