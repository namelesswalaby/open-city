#!/usr/bin/env python3
"""Every weapon, one table (pool P44, Iteration 322).

Reads each weapon in mods/base/weapons/ and prints one line per weapon: reach, rate, harm
to a person and to a car, kick, ammo, its sound and how far it carries, and what it does at
1 m and at 100 m. Then it looks for what is wrong with the set as data:

  - a file that does not parse, or names a sound or model that is not in the mod;
  - a dud: a weapon that cannot hurt (no damage and no blast), never fires (rate 0), or
    a launcher whose shell cannot reach its own range even thrown at 45 degrees;
  - a clone: two weapons of one kind whose range, rate and harm per use are all within
    15% of each other, so one adds nothing;
  - a gun that carries like another: every gun (not a hand weapon) says its own
    "loudness" (how loud it is far off) and "noise" (how far people hear it and run),
    and no two guns say the same pair. Before Iteration 322 the pistol, SMG and shotgun
    all fell back on core/combat.gd's 14 and 45, so a shotgun carried no further than a
    pistol.

Ends with WEAPON_TABLE: PASS or FAIL. It reads files only: no Godot, a second or less.

    python3 tools/weapon_table.py             the table and the verdict
    python3 tools/weapon_table.py --md        the table as markdown (for the DEVLOG)
    python3 tools/weapon_table.py --fault=clone   the SMG made a copy of the pistol: must FAIL
    python3 tools/weapon_table.py --fault=quiet   the shotgun's loudness and noise dropped: must FAIL
    python3 tools/weapon_table.py --fault=dud     the launcher's shell made too slow for its range: must FAIL

The numbers follow core/combat.gd (shoot, _falloff, explode), core/figure.gd (hit_part:
a part's "scale", the head's 2) and core/vehicle.gd (hurt, armour, "doors"), as they stood
in Iteration 322: if those change, change this.
"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD = os.path.join(ROOT, "mods", "base")
GRAVITY = 9.8          # project.godot sets none: Godot's default
PERSON = 100.0         # base:player_health, and a pedestrian's (core/npc.gd, no "health" in pedestrian.json)
HEAD = 2.0             # figures/person.json, parts.head.scale
CAR = 300.0            # core/vehicle.gd's health for a car whose file says none (the sedan)
DEFAULT_LOUD = 14.0    # core/combat.gd, _show_shot
DEFAULT_NOISE = 45.0   # core/combat.gd, shoot (a gun; a hand weapon's is 0)


def load(fault):
    out = {}
    bad = []
    folder = os.path.join(MOD, "weapons")
    for f in sorted(os.listdir(folder)):
        if not f.endswith(".json"):
            continue
        try:
            with open(os.path.join(folder, f)) as h:
                out[f[:-5]] = json.load(h)
        except Exception as e:
            bad.append("%s does not parse (%s)" % (f, type(e).__name__))
    if fault == "clone" and "pistol" in out and "smg" in out:
        out["smg"] = dict(out["pistol"], name="SMG", slot=3)
    if fault == "quiet" and "shotgun" in out:
        out["shotgun"].pop("loudness", None)
        out["shotgun"].pop("noise", None)
    if fault == "dud" and "grenade_launcher" in out:
        out["grenade_launcher"]["speed"] = 12
    return out, bad


def per_use(d):
    """Harm one use does to a person's body at its best (all pellets, no falloff)."""
    if d.get("kind") == "launcher":
        return float(d.get("blast", {}).get("damage", 0.0))
    return float(d.get("damage", 0.0)) * max(1, int(d.get("pellets", 1)))


def falloff(d, gap):
    f = d.get("wounds", {}).get("falloff")
    if not isinstance(f, list) or len(f) < 3:
        return 1.0
    near, far = float(f[0]), max(float(f[0]) + 0.01, float(f[1]))
    t = min(1.0, max(0.0, (gap - near) / (far - near)))
    return 1.0 + (float(f[2]) - 1.0) * t


def shell_reach(d, loft_deg=None):
    """Metres a launcher's shell flies on level ground, thrown at loft_deg (its loft if None)."""
    v = float(d.get("speed", 45.0))
    g = GRAVITY * float(d.get("drop", 1.0))
    a = math.radians(float(d.get("loft", 90.0)) if loft_deg is None else loft_deg)
    return v * v * math.sin(2 * a) / g if g > 0 else float("inf")


def at(d, gap):
    """What one use does to a person standing `gap` metres off, in words."""
    kind = d.get("kind", "hitscan")
    if kind == "launcher":
        b = d.get("blast", {})
        r = float(b.get("radius", 7))
        if gap <= r:
            harm = float(b.get("damage", 0)) * (1 - gap / r)
            return "the burst takes the shooter too (%d to them); %s" % (harm, "blown apart" if gap <= float(b.get("pulps_within", 0)) else "torn")
        lands = shell_reach(d)
        if gap > lands:
            return "shell lands ~%d m short when aimed level; must be aimed up" % (gap - lands)
        return "%d at the middle of a %g m burst" % (b.get("damage", 0), r)
    if gap > float(d.get("range", 60)):
        return "nothing (reach %g m)" % float(d.get("range", 60))
    harm = per_use(d) * falloff(d, gap)
    words = "%d body, %d head" % (harm, harm * HEAD)
    w = d.get("wounds", {})
    if kind == "hitscan":
        if w.get("severs") is False:
            words += "; never severs"
        elif gap <= float(w.get("severs_within", float("inf"))):
            words += "; severs"
        if w.get("opens") and gap <= float(w.get("opens_within", float("inf"))):
            words += ", opens the trunk"
        if float(w.get("pierce", 0)) > 0:
            words += "; through a limb"
    if d.get("behind"):
        words += "; x%g from behind" % float(d["behind"].get("damage", 1))
    if d.get("bleeds"):
        words += "; bleeds %g/s %gs" % (d["bleeds"]["rate"], d["bleeds"]["time"])
    if d.get("throw"):
        words += "; throws %g m/s" % float(d["throw"])
    return words


def car_harm(d):
    if d.get("kind") == "launcher":
        return float(d.get("blast", {}).get("damage", 0.0))
    return per_use(d)


def rows(ws):
    out = []
    for wid, d in sorted(ws.items(), key=lambda kv: int(kv[1].get("slot", 99))):
        kind = d.get("kind", "hitscan")
        gun = kind != "melee"
        rate = float(d.get("rate", 2.0))
        use = per_use(d)
        loud = float(d.get("loudness", DEFAULT_LOUD))
        noise = float(d["noise"]) if "noise" in d else (DEFAULT_NOISE if gun else 0.0)
        out.append({
            "id": wid, "name": d.get("name", wid), "slot": d.get("slot", "?"), "kind": kind,
            "range": "%g" % float(d.get("range", 60)) if kind != "launcher" else "%g aim, ~%d level" % (float(d.get("range", 60)), shell_reach(d)),
            "rate": "%g/s%s" % (rate, " auto" if d.get("auto") else ""),
            "person": "%d (%s)" % (use, "%d pellets" % d["pellets"] if d.get("pellets") else ("burst %gm" % d["blast"]["radius"] if kind == "launcher" else "one")),
            "dps": "%d" % (use * rate),
            "drops": "%d" % math.ceil(PERSON / use) if use > 0 else "never",
            "car": "%d, %s to wreck" % (car_harm(d), math.ceil(CAR / car_harm(d)) if car_harm(d) > 0 else "never"),
            "kick": "%g" % float(d.get("kick", 0)),
            "ammo": "endless",
            "sound": "%s, unit %g%s, heard %gm%s" % (os.path.basename(str(d.get("sound", "none"))), loud, "" if "loudness" in d else " (default)",
                                                   noise, "" if "noise" in d or not gun else " (default)"),
            "at1": at(d, 1.0),
            "at100": at(d, 100.0),
        })
    return out


def check(ws, bad):
    faults = list(bad)
    for wid, d in ws.items():
        for key in ("sound", "model", "shell"):
            if d.get(key) and not os.path.exists(os.path.join(MOD, str(d[key]))):
                faults.append("%s: %s %s is not in the mod" % (wid, key, d[key]))
        if per_use(d) <= 0:
            faults.append("%s is a dud: it hurts nobody (no damage and no blast)" % wid)
        if float(d.get("rate", 2.0)) <= 0:
            faults.append("%s is a dud: rate 0, it never fires" % wid)
        if d.get("kind") == "launcher" and shell_reach(d, 45.0) < float(d.get("range", 60)):
            faults.append("%s is a dud past %d m: its shell cannot reach its range of %g m even at 45 degrees" % (wid, shell_reach(d, 45.0), float(d.get("range", 60))))
    ids = sorted(ws)
    near = lambda a, b: abs(a - b) <= 0.15 * max(abs(a), abs(b), 1e-6)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            da, db = ws[a], ws[b]
            if da.get("kind") == db.get("kind") and near(float(da.get("range", 60)), float(db.get("range", 60))) \
                    and near(float(da.get("rate", 2)), float(db.get("rate", 2))) and near(per_use(da), per_use(db)):
                faults.append("%s and %s are clones: one kind, and range, rate and harm all within 15%%" % (a, b))
    guns = [w for w in ids if ws[w].get("kind", "hitscan") != "melee"]
    pairs = {}
    for w in guns:
        d = ws[w]
        if "loudness" not in d or "noise" not in d:
            faults.append("%s is a gun with no loudness or noise of its own: it carries like every other gun (14, 45 m)" % w)
            continue
        pairs.setdefault((float(d["loudness"]), float(d["noise"])), []).append(w)
    for pair, same in pairs.items():
        if len(same) > 1:
            faults.append("%s carry alike (loudness %g, heard %g m)" % (" and ".join(same), pair[0], pair[1]))
    return faults


def main():
    fault = ""
    for a in sys.argv[1:]:
        if a.startswith("--fault="):
            fault = a.split("=", 1)[1]
    ws, bad = load(fault)
    table = rows(ws)
    cols = [("name", "Weapon"), ("kind", "Kind"), ("range", "Range m"), ("rate", "Rate"), ("person", "Harm a use"),
            ("dps", "Harm/s"), ("drops", "Uses to drop 100"), ("car", "To a car (300)"), ("kick", "Kick"), ("ammo", "Ammo"),
            ("sound", "Sound, carry"), ("at1", "At 1 m"), ("at100", "At 100 m")]
    if "--md" in sys.argv:
        print("| " + " | ".join(c[1] for c in cols) + " |")
        print("|" + "---|" * len(cols))
        for r in table:
            print("| " + " | ".join(str(r[c[0]]) for c in cols) + " |")
    else:
        for r in table:
            print("WEAPON " + " ; ".join("%s=%s" % (c[0], r[c[0]]) for c in cols))
    faults = check(ws, bad)
    for f in faults:
        print("FAULT " + f)
    print("WEAPON_TABLE: %s (%d weapons, %d faults)" % ("FAIL" if faults else "PASS", len(ws), len(faults)))
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
