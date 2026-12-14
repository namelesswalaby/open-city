#!/usr/bin/env python3
"""Who gives way, where people cross, and what stands at a railroad crossing: the rules every Oxgate detail
drawing shares (walaby, 2026-12-14: "what else are we leaving out"). Used by tools/plan_oxgate_*.py.

A street has a class: A, an arterial (the mile roads: Main, Water Street, the highway); B, a collector (a street
that carries traffic through a district); C, a local street (the default). A junction's control follows from the
classes of the streets that meet there:

    A with A or B            signals
    B with B                 an all-way stop
    A or B with C            the local street stops (a two-way stop)
    C with C, four ways      an all-way stop downtown (buildings hide the corner); elsewhere the east-west street stops
    C with C, a T            the street that ends stops
    junctions under 45 m apart   one junction, one control: signals if any of them would have them, else an all-way stop

Marked crossings: on every leg of a signal or an all-way stop, and on each stopped leg of a two-way stop; two kerb
ramps at every corner. A railroad crossing at grade has gates and flashing lights on both approaches; nothing joins
the street within QUEUE metres of the track (room for a lorry, 22.4 m, to stand clear), and a signal within PREEMPT
metres is tied to the gates so it empties the crossing before a train arrives (the traffic manual's 200 ft; the
section is still to be checked against the document before it is quoted as a rule).
"""
import math

MERGE, QUEUE, PREEMPT, SIGNAL_GAP = 45.0, 30.0, 61.0, 150.0


def _hit(a, b, c, d, ext_ab, ext_cd):
    """Where segment ab meets segment cd, each allowed to reach ext metres past its ends; None if they do not."""
    rx, rz, sx, sz = b[0] - a[0], b[1] - a[1], d[0] - c[0], d[1] - c[1]
    den = rx * sz - rz * sx
    la, lc = math.hypot(rx, rz), math.hypot(sx, sz)
    if la < 1e-6 or lc < 1e-6 or abs(den) < 1e-6 * la * lc + 1e-9 or abs(den) / (la * lc) < 0.05:
        return None                                          # parallel, or nearly
    t = ((c[0] - a[0]) * sz - (c[1] - a[1]) * sx) / den
    u = ((c[0] - a[0]) * rz - (c[1] - a[1]) * rx) / den
    if -ext_ab / la <= t <= 1 + ext_ab / la and -ext_cd / lc <= u <= 1 + ext_cd / lc:
        return [a[0] + t * rx, a[1] + t * rz, t, u, la, lc]
    return None


def find(streets, classes, local="allway"):
    """Every junction of the public streets: [{at, streets, legs, control, stopped, members}]."""
    pub = [s for s in streets if s["kind"] in ("street", "existing")]
    raw = []
    for i, s in enumerate(pub):
        for t in pub[i + 1:]:
            if s["name"] and s["name"] == t["name"]:
                continue
            for a, b in zip(s["line"], s["line"][1:]):
                for c, d in zip(t["line"], t["line"][1:]):
                    h = _hit(a, b, c, d, t["w"] / 2 + 1, s["w"] / 2 + 1)
                    if not h:
                        continue
                    x, z, tt, uu, la, lc = h
                    legs = []
                    for (p, q, par, ln, st, other) in ((a, b, tt, la, s, t), (c, d, uu, lc, t, s)):
                        ux, uz = (q[0] - p[0]) / ln, (q[1] - p[1]) / ln
                        first, last = st["line"][0] == p, st["line"][-1] == q
                        reach = other["w"] / 2 + 2
                        if par * ln > reach or not first:
                            legs.append({"street": st["name"], "dir": [-ux, -uz], "w": st["w"]})
                        if (1 - par) * ln > reach or not last:
                            legs.append({"street": st["name"], "dir": [ux, uz], "w": st["w"]})
                    same = [r for r in raw if math.hypot(r["at"][0] - x, r["at"][1] - z) < 1.0]
                    if same:
                        for lg in legs:
                            if not any(g["street"] == lg["street"] and abs(g["dir"][0] - lg["dir"][0]) + abs(g["dir"][1] - lg["dir"][1]) < 0.01 for g in same[0]["legs"]):
                                same[0]["legs"].append(lg)
                    else:
                        raw.append({"at": [round(x, 1), round(z, 1)], "legs": legs})
    # junctions under MERGE metres apart are one junction
    group = list(range(len(raw)))

    def root(i):
        while group[i] != i:
            i = group[i]
        return i
    if MERGE > 0:
        for i in range(len(raw)):
            for j in range(i + 1, len(raw)):
                if math.hypot(raw[i]["at"][0] - raw[j]["at"][0], raw[i]["at"][1] - raw[j]["at"][1]) < MERGE:
                    group[root(j)] = root(i)
    out = []
    for g in sorted(set(root(i) for i in range(len(raw)))):
        mem = [raw[i] for i in range(len(raw)) if root(i) == g]
        legs = [lg for r in mem for lg in r["legs"]]
        if len(mem) > 1:                                     # legs that only join one member to another are inside the junction
            keep = []
            for r in mem:
                for lg in r["legs"]:
                    inward = any(o is not r and (o["at"][0] - r["at"][0]) * lg["dir"][0] + (o["at"][1] - r["at"][1]) * lg["dir"][1]
                                 > 0.97 * math.hypot(o["at"][0] - r["at"][0], o["at"][1] - r["at"][1]) for o in mem)
                    if not inward:
                        keep.append(dict(lg, frm=r["at"]))
            legs = keep
        else:
            legs = [dict(lg, frm=mem[0]["at"]) for lg in legs]
        if len(legs) < 3:
            continue                                         # two streets ending on each other: a bend, not a junction
        names = sorted(set(lg["street"] for lg in legs))
        cls = {n: classes.get(n, "C") for n in names}
        ranks = sorted(cls.values())
        through = {n for n in names if sum(1 for lg in legs if lg["street"] == n) >= 2}
        if len(ranks) >= 2 and ranks[0] == "A" and ranks[1] in "AB":
            control, stop = "signal", []
        elif len(mem) > 1:
            control, stop = "allway", names
        elif len(ranks) >= 2 and ranks[0] == "B" and ranks[1] == "B":
            control, stop = "allway", names
        elif len(set(ranks)) > 1:
            control, stop = "twoway", [n for n in names if cls[n] == max(ranks)]
        elif len(legs) <= 3:
            control, stop = "twoway", [n for n in names if n not in through] or names[-1:]
        elif local == "allway":
            control, stop = "allway", names
        else:
            control, stop = "twoway", [lg["street"] for lg in legs if abs(lg["dir"][0]) > abs(lg["dir"][1])][:1]
        at = [round(sum(r["at"][0] for r in mem) / len(mem), 1), round(sum(r["at"][1] for r in mem) / len(mem), 1)]
        marked = [lg for lg in legs if control in ("signal", "allway") or lg["street"] in stop]
        out.append({"at": at, "streets": names, "legs": legs, "control": control, "stopped": sorted(set(stop)), "members": len(mem),
                    "walks": [walk_line(lg) for lg in marked], "corners": len(legs)})
    return out


def walk_line(leg):
    """A marked crossing over one leg: a line across its roadway, just back from the junction."""
    back = 14 if leg["w"] <= 24 else 26
    cx, cz = leg["frm"][0] + leg["dir"][0] * back, leg["frm"][1] + leg["dir"][1] * back
    half = leg["w"] / 2 - 3
    return [[round(cx - leg["dir"][1] * half, 1), round(cz + leg["dir"][0] * half, 1)],
            [round(cx + leg["dir"][1] * half, 1), round(cz - leg["dir"][0] * half, 1)]]


def crossings(marks, streets, junctions):
    """For each level crossing [x, z, street]: its gates, the nearest thing that joins the street, and any signal to tie in."""
    out = []
    for x, z, name in marks:
        st = [s for s in streets if s["name"] == name and any(_near_seg([x, z], a, b) < 1.5 for a, b in zip(s["line"], s["line"][1:]))][0]
        a, b = [(p, q) for p, q in zip(st["line"], st["line"][1:]) if _near_seg([x, z], p, q) < 1.5][0]
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uz = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
        half = st["w"] / 2 - 2
        gates = [[[x + sg * ux * 9 - uz * half, z + sg * uz * 9 + ux * half], [x + sg * ux * 9 + uz * half, z + sg * uz * 9 - ux * half]] for sg in (-1, 1)]
        joins = []
        for j in junctions:                                  # junctions on this street
            if name in j["streets"]:
                joins.append((math.hypot(j["at"][0] - x, j["at"][1] - z), j["control"], "/".join(n for n in j["streets"] if n != name) or "a junction"))
        for s in streets:                                    # alleys, lanes and works roads that open on it
            if s["kind"] in ("alley", "works"):
                for p in (s["line"][0], s["line"][-1]):
                    if _near_seg(p, a, b) <= st["w"] / 2 + 1.5 and min(_near_seg(p, a, b) for _ in [0]) >= 0:
                        joins.append((math.hypot(p[0] - x, p[1] - z), s["kind"], "an alley or works road"))
                for p, q in zip(s["line"], s["line"][1:]):
                    h = _hit(p, q, a, b, 0, 0)
                    if h:
                        joins.append((math.hypot(h[0] - x, h[1] - z), s["kind"], "an alley or works road"))
        joins.sort()
        nearest = joins[0] if joins else (1e9, "none", "nothing")
        out.append({"at": [x, z], "street": name, "gates": gates, "nearest": round(nearest[0], 1), "nearest_what": nearest[2],
                    "preempt": [w for d, c, w in joins if c == "signal" and d <= PREEMPT]})
    return out


def _near_seg(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dz * dz or 1e-9
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / l2))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dz)


def check(res, junctions, xings, classes):
    """The shared checks; res(name, good, why) is the drawing's own reporter."""
    n = {c: sum(1 for j in junctions if j["control"] == c) for c in ("signal", "allway", "twoway")}
    loose = [j["at"] for j in junctions if j["control"] not in n or (j["control"] == "twoway" and not j["stopped"])]
    res("every junction has a control", junctions and not loose,
        "%d junctions: %d signals, %d all-way stops, %d two-way stops" % (len(junctions), n["signal"], n["allway"], n["twoway"]))
    close = [(a["at"], b["at"]) for i, a in enumerate(junctions) for b in junctions[i + 1:]
             if math.hypot(a["at"][0] - b["at"][0], a["at"][1] - b["at"][1]) < 40.0]    # the rule itself, not MERGE
    res("no two junctions under 40 m apart", not close, "%d pairs%s; %d made one junction of several" % (len(close), (": %s" % close[:2]) if close else "", sum(1 for j in junctions if j["members"] > 1)))
    sig = [j for j in junctions if j["control"] == "signal"]
    minor = [j["at"] for j in sig if not any(classes.get(s) == "A" for s in j["streets"])]
    tight = [(a["at"], b["at"]) for i, a in enumerate(sig) for b in sig[i + 1:] if set(a["streets"]) & set(b["streets"])
             and math.hypot(a["at"][0] - b["at"][0], a["at"][1] - b["at"][1]) < SIGNAL_GAP]
    res("signals only on the main roads", not minor and not tight, "%d off an arterial, %d pairs under %d m apart on one road" % (len(minor), len(tight), SIGNAL_GAP))
    bare = [j["at"] for j in junctions if not j["walks"]]
    res("a marked crossing at every junction", not bare, "%d marked crossings, %d kerb ramps; %d junctions with none"
        % (sum(len(j["walks"]) for j in junctions), 2 * sum(j["corners"] for j in junctions), len(bare)))
    short = [(x["street"], x["nearest"], x["nearest_what"]) for x in xings if x["nearest"] < QUEUE]
    res("room to queue clear of the tracks", not short, "%d level crossings, gates on both approaches; nearest thing joining: %s%s"
        % (len(xings), ", ".join("%s %d m" % (x["street"], x["nearest"]) for x in xings) or "none", (": TOO NEAR %s" % short) if short else ""))
    tied = [(x["street"], x["preempt"]) for x in xings if x["preempt"]]
    print("  (signals tied to a crossing's gates: %s)" % (", ".join("%s at %s" % (s, "/".join(w)) for s, w in tied) or "none within %d m" % PREEMPT))


def add(L, classes, marks, local="twoway"):
    """Put a drawing's junctions and level crossings into its layout."""
    L["junctions"] = find(L["streets"], classes, local)
    L["xings"] = crossings(marks, L["streets"], L["junctions"])
    return L
