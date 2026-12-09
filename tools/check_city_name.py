#!/usr/bin/env python3
"""The city's old name is gone from what the game and its docs say (item 328, Iteration 499).

walaby, 2026-12-08, of the city's first name: "I hate that name"; it became Port Accord, "the AC".
This check reads every text file under mods/, core/ and docs/ and fails on any line that still
says the old name or its short form. The DEVLOG is not read: past entries keep the old name; nor is
docs/archive/, where NOW.md's old inbox lines are kept as written (item 297, Iteration 526).
It also checks that city.json's city carries the new name and short name, and that its present
day says the courts are run by AI (walaby, 2026-12-08).

  python3 tools/check_city_name.py            ends with CITY_NAME: PASS or FAIL
  python3 tools/check_city_name.py --break    reads an old line as if it were in the files (must FAIL)
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRS = ("mods", "core", "docs")
EXTS = (".gd", ".json", ".md", ".txt", ".tscn", ".tres", ".cfg", ".csv", ".py")
OLD = re.compile(r"Fen" + r"moot|\bthe M" + r"oot\b", re.I)   # split, so this file passes its own grep


def main():
    bad = []
    for d in DIRS:
        for dirpath, _dirs, files in os.walk(os.path.join(ROOT, d)):
            if os.path.relpath(dirpath, ROOT).replace(os.sep, "/").startswith("docs/archive"):
                continue
            for f in files:
                if not f.endswith(EXTS):
                    continue
                p = os.path.join(dirpath, f)
                try:
                    with open(p, encoding="utf-8") as fh:
                        for n, line in enumerate(fh, 1):
                            if OLD.search(line):
                                bad.append("%s:%d" % (os.path.relpath(p, ROOT), n))
                except UnicodeDecodeError:
                    pass
    if "--break" in sys.argv:
        line = "the city of Fen" + "moot"
        if OLD.search(line):
            bad.append("(--break) %s" % line)
    lore = json.load(open(os.path.join(ROOT, "mods", "base", "lore", "city.json"), encoding="utf-8"))
    city = lore.get("city", {})
    if city.get("name") != "Port Accord":
        bad.append("city.json city.name is %r" % city.get("name"))
    if city.get("people_say") != "the AC":
        bad.append("city.json city.people_say is %r" % city.get("people_say"))
    now = " ".join(city.get("now", []))
    if "AI" not in now or "court" not in now:
        bad.append("city.json city.now does not say the courts are run by AI")
    for b in bad[:40]:
        print("CITY_NAME: old name at %s" % b)
    print("CITY_NAME: %s (%d found)" % ("FAIL" if bad else "PASS", len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
