#!/usr/bin/env python3
"""Borg and the Borg 220 hang together (the PC's item 378, Windows 215).

  B1  mods/base/brands/borg.json names the brand, its founder Sven Borg, its colours, and every model
      it lists is a vehicle file that names a figure.
  B2  the 220's model (art/data/borg_220.json, written by art/borg220.py) is the size of the brief
      (art/borg220.py's measures: about 5.9 m over the bumpers, 2.0 m wide without mirrors, 1.9 m
      tall, 3.7 m between the axles, a bed about 2 m) and has the parts the brief asks for: two front
      doors hinged at the front, two rear doors hinged at the back, a grille, the cab inside.
  B3  the vehicle file and the figure agree with the model: every part the figure names is in it,
      and wheel_base, track and wheel_radius are the model's own (vehicles/README.md says why).

  python tools/check_borg.py            ends with BORG: PASS or FAIL
  python tools/check_borg.py --break    the model as if its rear doors were hinged at the front (must FAIL)
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def measures():
    with open(os.path.join(ROOT, "art", "borg220.py"), encoding="utf-8") as f:
        src = f.read()
    out = {}
    for line in src.splitlines():
        m = re.match(r"^([A-Z_, ]+) = ([-0-9., ]+)$", line)
        if m:
            names = [n.strip() for n in m.group(1).split(",")]
            vals = [float(v) for v in m.group(2).split(",")]
            if len(names) == len(vals):
                out.update(zip(names, vals))
    return out


def main():
    brk = "--break" in sys.argv
    fails = []

    def check(tag, ok, what):
        print("BORG %s %s: %s" % ("ok" if ok else "FAIL", tag, what))
        if not ok:
            fails.append(tag)

    brand = load("mods/base/brands/borg.json")
    models = brand.get("models", [])
    good = []
    for m in models:
        mod, _, name = str(m.get("vehicle", "")).partition(":")
        path = os.path.join(ROOT, "mods", mod, "vehicles", name + ".json")
        good.append(os.path.exists(path) and bool(load(os.path.relpath(path, ROOT)).get("figure")))
    check("B1", brand.get("name") == "Borg" and brand.get("founder") == "Sven Borg"
          and all(k in brand.get("colors", {}) for k in ("steel", "field", "gate", "letter"))
          and models and all(good),
          "the brand, its founder, its colours, %d model(s) with a vehicle file and a figure" % len(models))

    rec = load("art/data/borg_220.json")
    parts = {p["name"]: p for p in rec["parts"]}
    if brk:
        parts["door_rl"] = dict(parts["door_rl"], joint_m=[1.0, 0.25, 0.74])
    k = measures()
    length = (k["TAIL"] + 0.14) - (k["NOSE"] - 0.151)
    width, height = 2 * k["SKIN"], k["ROOF"] + 0.06
    base = parts["wheel_rl"]["joint_m"][1] - parts["wheel_fl"]["joint_m"][1]
    bed = k["TAIL"] - k["CAB"]
    sizes = abs(length - 5.9) <= 0.15 and abs(width - 2.0) <= 0.05 and abs(height - 1.9) <= 0.05 and abs(base - 3.7) <= 0.05 and abs(bed - 2.0) <= 0.1
    hinges = all(parts["door_r" + s]["joint_m"][1] > parts["door_f" + s]["joint_m"][1] + 1.5 for s in "lr")
    wanted = {"grille", "cab", "steering_wheel", "bonnet", "tailgate", "door_fl", "door_fr", "door_rl", "door_rr"}
    check("B2", sizes and hinges and wanted <= set(parts),
          "%.2f m long, %.2f wide, %.2f tall, %.2f between the axles, a %.2f m bed; rear doors hinged at the back: %s; missing parts: %s"
          % (length, width, height, base, bed, hinges, sorted(wanted - set(parts)) or "none"))

    veh = load("mods/base/vehicles/borg_220.json")
    fig = load("mods/base/figures/borg_220.json")
    named = set(fig["parts"]) | set(fig["wheels"]) | set(fig.get("near", {})) | {p for side in fig["crash"].values() for p in side}
    track = 2 * abs(parts["wheel_fl"]["joint_m"][0])
    agree = (abs(veh["wheel_base"] - base) < 0.02 and abs(veh["track"] - track) < 0.02 and abs(veh["wheel_radius"] - k["WHEEL"]) < 0.005
             and veh["figure"] == "base:borg_220" and fig["model"] == "models/borg_220.glb"
             and os.path.exists(os.path.join(ROOT, "mods", "base", "models", "borg_220.glb")))
    check("B3", agree and named <= set(parts),
          "wheel_base %.2f / %.2f, track %.2f / %.2f; figure parts not in the model: %s"
          % (veh["wheel_base"], base, veh["track"], track, sorted(named - set(parts)) or "none"))

    print("BORG: %s" % ("FAIL (" + ", ".join(fails) + ")" if fails else "PASS (3 checks)"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
