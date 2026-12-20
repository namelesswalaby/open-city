"""The data for a name that fits the face (NOW.md item 651: walaby, 2026-12-18, "theres someone that looks like a man
but theyre called opal").

    python tools/check_name_fit.py [--break=overlap|unmarked|form]

N1 lists     mods/base/people/names.json has "women", "men" and "either", none empty, no name in two of them
N2 first     the old single "first" list holds every woman's and man's name (nothing lost while core/people.gd still
             reads it)
N3 marked    figures/person.json human_rig.reads marks every street design 01 .. human_rig.count as "woman", "man" or
             "either", and nothing else
N4 forms     no design given a woman's form (human_rig.forms) is marked "man", and every design marked "woman" has one
--break makes a fault on purpose, which must turn it red: a man's name also in "women" (overlap), design 05 left
unmarked (unmarked), design 02 (a bearded man) given a woman's form (form).
Ends NAME_FIT: PASS or NAME_FIT: FAIL.
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")


def main():
    names = json.load(open(os.path.join(ROOT, "mods/base/people/names.json"), encoding="utf-8"))
    rig = json.load(open(os.path.join(ROOT, "mods/base/figures/person.json"), encoding="utf-8"))["human_rig"]
    women, men, either = list(names.get("women", [])), list(names.get("men", [])), list(names.get("either", []))
    reads = dict(rig.get("reads", {}))
    forms = dict(rig.get("forms", {}))
    if BREAK == "overlap":
        women.append(men[0])
    if BREAK == "unmarked":
        reads.pop("05", None)
    if BREAK == "form":
        forms["02"] = 1.0
    faults = []
    lists = {"women": women, "men": men, "either": either}
    for k, v in lists.items():
        if not v:
            faults.append("N1 lists: '%s' is empty or missing" % k)
    for a in lists:
        for b in lists:
            if a < b:
                both = sorted(set(lists[a]) & set(lists[b]))
                if both:
                    faults.append("N1 lists: in both '%s' and '%s': %s" % (a, b, ", ".join(both)))
    lost = sorted((set(women) | set(men)) - set(names.get("first", [])))
    if lost:
        faults.append("N2 first: not in the old 'first' list: %s" % ", ".join(lost))
    count = int(rig.get("count", 0))
    for i in range(1, count + 1):
        k = "%02d" % i
        r = reads.get(k)
        if r not in ("woman", "man", "either"):
            faults.append("N3 marked: design %s reads %r" % (k, r))
        elif float(forms.get(k, 0.0)) > 0.0 and r == "man":
            faults.append("N4 forms: design %s has a woman's form but is marked man" % k)
        elif r == "woman" and float(forms.get(k, 0.0)) <= 0.0:
            faults.append("N4 forms: design %s is marked woman but has no woman's form" % k)
    extra = sorted(k for k in reads if not (k.isdigit() and 1 <= int(k) <= count))
    if extra:
        faults.append("N3 marked: no such design: %s" % ", ".join(extra))
    tally = {r: sum(1 for v in reads.values() if v == r) for r in ("woman", "man", "either")}
    print("NAME_FIT: %d women's names, %d men's, %d either; %d designs: %d women, %d men, %d either"
          % (len(women), len(men), len(either), count, tally["woman"], tally["man"], tally["either"]))
    for f in faults:
        print("  FAULT " + f)
    print("NAME_FIT: %s" % ("FAIL" if faults else "PASS"))
    return not faults


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
