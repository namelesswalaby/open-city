"""Does every road sign's face say what the sign means? (Item 237.)

A playtester took the city's kerb sign for no entry: it was an eight-sided plate with a pale
bar, tinted at random, and tinted red it was the no-entry face. Now each sign carries its
meaning ("meaning" in its street file, mods/base/street/<name>.json), and this holds the
model's colours against that meaning:

  S1  every street thing that is a sign (its name or model says "sign") has a meaning this
      check knows;
  S2  its face is not tinted ("tinted"/"tints"): a sign's colours are its meaning;
  S3  its model has the colours its meaning must show, and none it must never show
      (no parking: red and blue, never white, so never the red disc with a white bar);
  S4  the signs that blocks stand in their scenes (the quarry's warning board) likewise.

Colours are read from the .glb's materials (their base colour), named by hue.

  python tools/check_signs.py            ends with SIGNS: PASS or FAIL
  python tools/check_signs.py --break    reads the no-parking sign as if it had the old white bar
"""
import colorsys
import glob
import json
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "mods", "base")

# What each meaning's face must show and must never show.
MEANINGS = {
    "no_parking": {"must": ["red", "blue"], "never": ["white", "yellow"],
                   "says": "a blue disc in a red ring with a red slash"},
    "no_entry": {"must": ["red", "white"], "never": ["blue"],
                 "says": "a red disc with a white bar"},
    "danger": {"must": ["yellow", "black"], "never": ["blue"],
               "says": "a black figure on yellow"},
}
# Signs that blocks stand in their scenes rather than by street file.
SCENE_SIGNS = {"models/quarry_sign.glb": "danger"}

fails = []


def check(what, ok, why=""):
    print(("  ok    " if ok else "  FAIL  ") + what + ("" if ok else ": " + why))
    if not ok:
        fails.append(what)


def colours(model):
    """The hue names of a .glb's materials."""
    data = open(os.path.join(BASE, model), "rb").read()
    n = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    out = set()
    for m in doc.get("materials", []):
        r, g, b = (m.get("pbrMetallicRoughness", {}).get("baseColorFactor") or [1, 1, 1, 1])[:3]
        r, g, b = (c ** (1 / 2.2) for c in (r, g, b))          # (linear to what the eye sees)
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        if v < 0.25:
            out.add("black")
        elif s < 0.2:
            out.add("white" if v > 0.7 else "grey")
        elif h < 0.05 or h > 0.93:
            out.add("red")
        elif h < 0.18:
            out.add("yellow")
        elif 0.5 < h < 0.75:
            out.add("blue")
        else:
            out.add("other")
    return out


def judge(label, model, meaning, broken=False):
    face = colours(model)
    if broken:
        face.add("white")
    rule = MEANINGS[meaning]
    lack = [c for c in rule["must"] if c not in face]
    bad = [c for c in rule["never"] if c in face]
    check("%s's face reads as %s (%s)" % (label, meaning, rule["says"]), not lack and not bad,
          "it shows %s%s%s" % (", ".join(sorted(face)),
                               "; it lacks " + ", ".join(lack) if lack else "",
                               "; it must never show " + ", ".join(bad) if bad else ""))


broken = "--break" in sys.argv[1:]
signs = 0
for path in sorted(glob.glob(os.path.join(BASE, "street", "*.json"))):
    rec = json.load(open(path, encoding="utf-8"))
    name = os.path.basename(path)[:-5]
    if "sign" not in name and "sign" not in str(rec.get("model", "")) and "sign" not in str(rec.get("name", "")).lower():
        continue
    signs += 1
    meaning = rec.get("meaning")
    check("street/%s has a meaning this check knows" % name, meaning in MEANINGS, "its meaning is %r" % meaning)
    check("street/%s's face is not tinted" % name, not rec.get("tinted") and not rec.get("tints"),
          "tinted %s, tints %s" % (rec.get("tinted"), rec.get("tints")))
    if meaning in MEANINGS:
        judge("street/" + name, rec["model"], meaning, broken and meaning == "no_parking")
for model, meaning in SCENE_SIGNS.items():
    signs += 1
    judge(model, model, meaning)
check("at least the kerb sign and the quarry's board were found", signs >= 2, "found %d" % signs)

print("SIGNS: %s (%d signs%s)" % ("FAIL" if fails else "PASS", signs, "; " + "; ".join(fails) if fails else ""))
sys.exit(1 if fails else 0)
