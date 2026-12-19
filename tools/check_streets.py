"""The neighbourhoods' rules (mods/base/lore/README.md, "The rules a neighbourhood keeps"), and a
brand's founding against the lore.

    python tools/check_streets.py [--break=streets]

Reads mods/base/lore/city.json and streets.json (and any other "adds" file of the same map in
mods/*/lore/) and holds every neighbourhood to the README's rules 1 to 4: every district, village
and town has one and each names one; in each place they come in the order they were built, within
1700 and the lore's "now"; era, builder kind, plan and survival ids exist, and every "by" and civic
"place" is an id the lore has; something survives and something is odd in each, with a reason.
Then every brand in mods/*/brands/ that gives a "founder" or "founded" must have both in the
lore's page (mods/base/lore/city.md), so the brand and the city's story say the same thing
(item 276: Megacorp's founder, Halden Merrock, 1904).

--break=streets drops the reason from one survival, to show the check can fail.
Ends with STREETS: PASS or STREETS: FAIL (n).
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def main(argv):
    broken = "--break=streets" in argv
    lore = load(os.path.join(ROOT, "mods/base/lore/city.json"))
    adds = []
    for p in sorted(glob.glob(os.path.join(ROOT, "mods/*/lore/*.json"))):
        if p.endswith("city.json") and "/base/" in p.replace("\\", "/"):
            continue
        d = load(p)
        if d.get("adds") and d.get("map") == lore.get("map"):
            adds.append(d)
    kinds, plans, survivals, hoods = {}, {}, {}, []
    for d in adds:
        for k in d.get("builder_kinds", []):
            kinds[k["id"]] = k
        for k in d.get("plans", []):
            plans[k["id"]] = k
        for k in d.get("survivals", []):
            survivals[k["id"]] = k
        # The key is spelled the American way since Windows 473 ("neighborhoods"); the old spelling is
        # still read, so a mod written before then keeps working (item 663, 2026-12-19).
        for n in d.get("neighborhoods", []) + d.get("neighbourhoods", []):
            old = next((h for h in hoods if h["id"] == n["id"]), None)
            if old:
                old.update(n)
            else:
                hoods.append(dict(n))
    if broken and hoods and hoods[0].get("survives"):
        hoods[0]["survives"][0]["why"] = ""

    fails = []

    def check(ok, what):
        if not ok:
            fails.append(what)
            print("  FAIL " + what)

    places = {x["id"] for k in ("districts", "villages", "towns") for x in lore.get(k, [])}
    eras = [e["id"] for e in lore.get("eras", [])]
    known = set(places)
    for k, key in (("waters", "id"), ("roads", "way"), ("gates", "id"), ("landmarks", "place"),
                   ("villages", "id"), ("lines", "id"), ("ferries", "id"), ("ditches", "side")):
        known |= {str(x.get(key)) for x in lore.get(k, [])}
    now = int(lore.get("now", 2000))

    # 1. every place has one, and each names one
    have = {n.get("in") for n in hoods}
    for p in sorted(places - have):
        check(False, "place %s has no neighbourhood" % p)
    ids = set()
    last = {}
    for n in hoods:
        nid = n.get("id", "?")
        check(nid not in ids and nid not in places, "%s: id used twice, or a place's" % nid)
        ids.add(nid)
        check(n.get("in") in places, "%s: 'in' %s is no district, village or town" % (nid, n.get("in")))
        # 2. order and range
        b = n.get("built", [0, 0])
        check(len(b) == 2 and 1700 <= b[0] <= b[1] <= now, "%s: built %s not within 1700 and %d" % (nid, b, now))
        check(b[0] >= last.get(n.get("in"), 0), "%s: built before the one above it in %s" % (nid, n.get("in")))
        last[n.get("in")] = b[0]
        # 3. ids exist
        check(n.get("era") in eras, "%s: era %s" % (nid, n.get("era")))
        check(n.get("builder", {}).get("kind") in kinds, "%s: builder kind %s" % (nid, n.get("builder", {}).get("kind")))
        check(n.get("plan") in plans, "%s: plan %s" % (nid, n.get("plan")))
        for by in n.get("by", []):
            check(by in known, "%s: by %s is no id the lore has" % (nid, by))
        for c in n.get("civic", []):
            check(bool(c.get("kind")) and bool(c.get("name")) and isinstance(c.get("built"), int), "%s: civic %s" % (nid, c))
            if c.get("place"):
                check(c["place"] in known, "%s: civic place %s" % (nid, c["place"]))
        # 4. something survives and something is odd, each with a reason
        sv = n.get("survives", [])
        check(len(sv) > 0, "%s: nothing survives" % nid)
        for s in sv:
            check(s.get("as") in survivals, "%s: survives as %s" % (nid, s.get("as")))
            check(s.get("from") in eras, "%s: survives from %s" % (nid, s.get("from")))
            check(bool(s.get("what")) and bool(s.get("why")), "%s: a survival without a what or a why" % nid)
        od = n.get("oddities", [])
        check(len(od) > 0, "%s: nothing odd" % nid)
        for o in od:
            check(bool(o.get("what")) and bool(o.get("why")), "%s: an oddity without a what or a why" % nid)
        check(bool(n.get("story")) and bool(n.get("homes")) and bool(n.get("shops")), "%s: story, homes or shops empty" % nid)

    # brands against the lore's page
    page = open(os.path.join(ROOT, "mods/base/lore/city.md"), encoding="utf-8").read()
    brands = 0
    for p in sorted(glob.glob(os.path.join(ROOT, "mods/*/brands/*.json"))):
        b = load(p)
        if "founder" in b or "founded" in b:
            brands += 1
            check(bool(b.get("founder")) and str(b.get("founder")) in page,
                  "brand %s: founder %s is not in the lore's page" % (b.get("name"), b.get("founder")))
            check(isinstance(b.get("founded"), int) and str(b.get("founded")) in page,
                  "brand %s: founded %s is not in the lore's page" % (b.get("name"), b.get("founded")))
            for c in b.get("companies", []):
                if "since" in c:
                    check(isinstance(c["since"], int) and b.get("founded", 0) <= c["since"] <= now
                          and str(c["since"]) in page,
                          "brand %s: %s since %s (before the founding, after %d, or not in the page)" % (b.get("name"), c.get("name"), c.get("since"), now))

    print("STREETS: %d neighbourhoods in %d places, %d brands with a founding" % (len(hoods), len(have), brands))
    if fails:
        print("STREETS: FAIL (%d)" % len(fails))
        return 1
    print("STREETS: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
