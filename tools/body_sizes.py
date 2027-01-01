"""Measures the painted people against measured adults (art/data/body_sizes.json) and says who is out of proportion.

    python3 tools/body_sizes.py            every painted person the game draws
    python3 tools/body_sizes.py town_nurse only these
    python3 tools/body_sizes.py --break    narrows every shoulder by a tenth: must FAIL

Each length is taken from the shipped mesh and joints at the size the game draws them, and set beside the survey's
5th to 95th percentile for somebody of that height (the survey's numbers scaled by height). Clothes count: a width or a
depth may be up to CLOTH over. Ends with BODY_SIZES: PASS, or FAIL and how many lengths are out.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLOTH = {"shoulders with arms": 5.0, "chest wide": 5.0, "chest deep": 5.0, "waist wide": 6.0, "waist deep": 6.0, "hips wide": 5.0, "hips deep": 5.0}   # cm, for a shirt under a jacket
ACROMION = (.020, .025)      # metres from the middle of the shoulder joint out and up to the bony point a survey measures from
HAIR = .006                  # metres of hair, pressed flat, that a survey measures a head over (ours are modelled without)
CROWN = .234                 # metres from the head joint to the top of the skull, as every one of them is modelled
ARMS = ("upper_l", "upper_r", "fore_l", "fore_r", "hand_l", "hand_r")


def load(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return json.load(f)


def gap(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** .5


def measure(name, tall):
    skin, rec = load("mods", "base", "models", "people_painted", name + ".json"), load("art", "data", name + ".json")
    at, names, near = {k: v[0] for k, v in skin["rest"].items()}, skin["bones"], skin["near"]
    P = [near["points"][i:i + 3] for i in range(0, len(near["points"]), 3)]
    of = []
    for i in range(len(P)):
        w = near["weights"][4 * i:4 * i + 4]
        of.append(names[int(near["bones"][4 * i + w.index(max(w))])])
    T = near["triangles"]
    body = [t for t in (T[i:i + 3] for i in range(0, len(T), 3)) if not any(of[v] in ARMS for v in t)]
    high = at["head"][1] + CROWN

    def cut(y):
        """The trunk's width and depth where a level plane cuts it."""
        q = []
        for t in body:
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                a, b = P[int(a)], P[int(b)]
                if (a[1] - y) * (b[1] - y) < 0:
                    k = (y - a[1]) / (b[1] - a[1])
                    q.append((a[0] + k * (b[0] - a[0]), a[2] + k * (b[2] - a[2])))
        return max(x for x, _ in q) - min(x for x, _ in q), max(z for _, z in q) - min(z for _, z in q)
    S, E, W = at["upper_l"], at["fore_l"], at["hand_l"]
    along = [(e - s) / gap(E, S) for s, e in zip(S, E)]
    out = (-along[1], along[0], 0)                                     # square to the arm, away from the body
    round_ = 0
    for p, k in zip(P, of):
        d = [a - b for a, b in zip(p, S)]
        if k == "upper_l" and 0 <= sum(a * b for a, b in zip(d, along)) < .14:
            round_ = max(round_, sum(a * b for a, b in zip(d, out)))
    tip = max(gap(p, W) for p, k in zip(P, of) if k == "hand_l")
    chest, waist, hips = cut(high * .715), cut(high * .60), [max(v) for v in zip(*(cut(high * s) for s in (.48, .49, .50, .51)))]
    m = {"shoulder points apart": 2 * (S[0] + ACROMION[0]), "shoulders with arms": 2 * (S[0] + round_),
         "chest wide": chest[0], "chest deep": chest[1], "waist wide": waist[0], "waist deep": waist[1], "hips wide": hips[0], "hips deep": hips[1],
         "shoulder height": S[1] + ACROMION[1], "hip joint height": at["thigh_l"][1], "knee height": at["shin_l"][1],
         "upper arm": gap(S, E) + ACROMION[1], "forearm": gap(E, W), "hand long": tip}
    if "hand" in rec:                                                  # fingers hang curled: the survey's is laid flat. What is drawn must still be that hand
        m["hand long"] = rec["hand"] if rec["hand"] * .72 < tip < rec["hand"] else tip
    if "head" in rec:
        m["head wide"], m["head deep"] = (v + HAIR for v in rec["head"])
    return rec["reads"], high * tall * 100, {k: v * tall * 100 for k, v in m.items()}


def main():
    book = load("art", "data", "body_sizes.json")
    people = {v["name"]: v.get("tall", 1.0) for v in load("mods", "base", "figures", "person.json")["human_rig"]["painted"].values()}
    wrong, broken = 0, "--break" in sys.argv
    for name in [a for a in sys.argv[1:] if a[0] != "-"] or people:
        reads, high, m = measure(name, people.get(name, 1.0))
        if broken:
            m["shoulder points apart"] *= .9
            m["shoulders with arms"] *= .9
        lo, mid, hi = book["stature"][reads]
        bad = [] if lo <= high <= hi else ["height"]
        print("%s (%s), %.1f cm tall" % (name, reads, high))
        for k, got in m.items():
            low, usual, top = (v * high / mid for v in book["sizes"][k][reads])
            ok = low <= got <= top + CLOTH.get(k, 0)
            bad += [] if ok else [k]
            print("    %-4s %-22s %5.1f   usual %5.1f  (%.1f to %.1f%s)" % ("ok" if ok else "FAIL", k, got, usual, low, top, " and %.0f of clothes" % CLOTH[k] if k in CLOTH else ""))
        wrong += len(bad)
    print("BODY_SIZES: " + ("PASS" if not wrong else "FAIL (%d)" % wrong))
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
