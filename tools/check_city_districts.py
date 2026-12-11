"""Item 450: the map names the city's and the mill's districts (tools/make_region.py, CITY_DISTRICTS).

D1: every square of the sections CITY_DISTRICTS lists carries, in mods/base/maps/region.json's "districts", the
letter of the district make_region.city_districts() gives it (the first section to claim a square wins; the
Plat's Statehouse blocks are base:capitol), and the legend names each letter's district once.
D2: the towns keep theirs: every TOWN_PLANS square carries its town's district.
D3: every district the record names has its file in mods/base/districts/.

    python3 tools/check_city_districts.py [--break]     (--break drops the city's letters, as before item 450)
Ends CITY_DISTRICTS: PASS or FAIL.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_region  # noqa: E402


def main():
    m = json.load(open(os.path.join(HERE, "..", "mods", "base", "maps", "region.json"), encoding="utf-8"))
    d = m.get("districts", {}) or {}
    if "--break" in sys.argv:
        d = dict(d)
        d["rows"] = ["".join(c if c in "qf" else "." for c in row) for row in d.get("rows", [])]
    legend, o, rows = d.get("legend", {}), d.get("origin", [0, 0]), d.get("rows", [])

    def district(k):
        j, i = k[1] - int(o[1]), k[0] - int(o[0])
        ch = rows[j][i] if 0 <= j < len(rows) and 0 <= i < len(str(rows[j])) else "."
        return legend.get(ch, "")

    ok = True
    want = make_region.city_districts()
    wrong = [k for k, v in sorted(want.items()) if district(k) != v]
    counts = {}
    for v in want.values():
        counts[v] = counts.get(v, 0) + 1
    twice = len(set(legend.values())) != len(legend)
    good = not wrong and not twice and bool(want)
    ok = ok and good
    print("%s D1 the city's sections: %d squares (%s); %d without their district%s%s" % (
        "PASS" if good else "FAIL", len(want), ", ".join("%s %d" % kv for kv in sorted(counts.items())), len(wrong),
        (" (%s)" % ", ".join("[%d, %d] wants %s" % (k[0], k[1], want[k]) for k in wrong[:8])) if wrong else "",
        "; a district has two letters" if twice else ""))

    towns = [(k, p["district"]) for p in make_region.TOWN_PLANS.values() for k in make_region.plan_squares(p)]
    lost = [k for k, v in towns if district(k) != v]
    ok = ok and not lost
    print("%s D2 the towns: %d squares, %d without their district" % ("PASS" if not lost else "FAIL", len(towns), len(lost)))

    files = os.path.join(HERE, "..", "mods", "base", "districts")
    missing = [v for v in legend.values() if not (v.startswith("base:") and os.path.exists(os.path.join(files, v[5:] + ".json")))]
    ok = ok and not missing
    print("%s D3 every district named has its file%s" % ("PASS" if not missing else "FAIL", (": missing " + ", ".join(missing)) if missing else ""))
    print("CITY_DISTRICTS: %s" % ("PASS" if ok else "FAIL"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
