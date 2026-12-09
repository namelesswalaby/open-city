"""Item 354: a line may run under a river in a sealed bore, and not out of one. Writes three small
maps to .test/bore/ (flat land at 6 m with a river 4 m deep across it, its water at 0), each with one
metro line straight across under the river, and runs tools/check_lines.py on each:
  bored    the line "under" all the way, its floor at -15 m (the river's bed 5.5 m over its roof):
           check_lines passes, and says the places under the water in a bore
  open     the same line lying "open": refused by name, "FAIL  water"
  shallow  "under" at -6 m, its roof above the river's bed: refused by name, "FAIL  cover" (the bed over
           a bore is solid, so a bore must lie under it)
Plain Python, reading only the files.

Run:  python3 tools/check_bore.py [--break]
--break  the bored map's line is written "open" too, so its case must FAIL.
Ends with "CHECK_BORE: PASS" or "CHECK_BORE: FAIL" (and exits 1).
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, ".test", "bore")
BREAK = "--break" in sys.argv[1:]


def write_map(name, floor, lie):
    rows = []
    for j in range(-4, 5):                      # corners [i, j] at x = (i - 0.5) * 100, z = (j - 0.5) * 100
        rows.append([-4.0 if i == 0 else 6.0 for i in range(-6, 7)])
    run = [[x, 0.0, floor] for x in range(-400, 401, 50)]
    m = {"cell_size": 100, "water_level": 0, "seabed": -6,
         "heights": {"origin": [-6, -4], "rows": rows},
         "lines": [{"name": "bore_line", "title": "The Bore Line", "kind": "metro", "run": run,
                    "lie": [[lie, 0, len(run) - 1]], "stations": []}]}
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(m, f)
    return path


def run_check(path):
    r = subprocess.run([sys.executable, os.path.join(HERE, "check_lines.py"), path], capture_output=True, text=True)
    return r.returncode, r.stdout


failed = 0
cases = [("bored", -15.0, "open" if BREAK else "under", True, None),
         ("open", -15.0, "open", False, "FAIL  water"),
         ("shallow", -6.0, "under", False, "FAIL  cover")]
for name, floor, lie, should_pass, refusal in cases:
    code, text = run_check(write_map(name, floor, lie))
    lines = text.splitlines()
    water_line = next((l for l in lines if l.split()[1:2] == ["water"]), "(no water line)")
    if should_pass:
        ok = code == 0 and "CHECK_LINES: PASS" in text and "under the water in a bore" in water_line
    else:
        ok = code != 0 and any(l.startswith(refusal) for l in lines)
    print("%s  %-8s floor %.0f m, lying %s: %s" % ("ok  " if ok else "FAIL", name, floor, lie,
          ("passed" if code == 0 else "refused") + "; " + water_line.strip()[:200]))
    if not ok:
        failed += 1
        print("\n".join("        " + l for l in lines[-8:]))
print("CHECK_BORE: %s (%d of %d cases%s)" % ("FAIL" if failed else "PASS", len(cases) - failed, len(cases), "; --break: the bored line written open" if BREAK else ""))
sys.exit(1 if failed else 0)
