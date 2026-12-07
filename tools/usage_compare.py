#!/usr/bin/env python3
"""Builder sessions before and after a change, from .test/usage.csv (item 194).

    python3 tools/usage_compare.py --since "2026-12-07 16:40" [--before 20] [--after 10] [--role builder] [--machine mac]

For the last N sessions of the role that ended before --since and the first M that ended after it:
the cost per session (mean and median, list price) and the cache read per turn (all cache read over
all turns, and the median of each session's own). A session with no cost or turns (killed, nojson)
is left out and counted. Prints USAGE_COMPARE lines; it changes nothing.
"""
import csv
import os
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def opt(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def summary(rows):
    good = [r for r in rows if (r.get("cost_usd") or "") and (r.get("turns") or "0") not in ("", "0")]
    if not good:
        return "no sessions"
    cost = [float(r["cost_usd"]) for r in good]
    turns = [int(r["turns"]) for r in good]
    cr = [int(r.get("cache_read") or 0) for r in good]
    per = [c / t for c, t in zip(cr, turns)]
    return ("%d sessions (%d left out): cost $%.2f mean, $%.2f median, $%.2f in all; turns %.0f mean; "
            "cache read per turn %.0fk over all, %.0fk median" %
            (len(good), len(rows) - len(good), statistics.mean(cost), statistics.median(cost), sum(cost),
             statistics.mean(turns), sum(cr) / sum(turns) / 1000, statistics.median(per) / 1000))


def main(argv):
    since = opt(argv, "--since")
    if not since:
        print(__doc__)
        return 1
    path = opt(argv, "--csv", os.path.join(ROOT, ".test", "usage.csv"))
    role, machine = opt(argv, "--role", "builder"), opt(argv, "--machine", "mac")
    nb, na = int(opt(argv, "--before", "20")), int(opt(argv, "--after", "10"))
    rows = [r for r in csv.DictReader(open(path, encoding="utf-8")) if r["role"] == role and r["machine"] == machine]
    before = [r for r in rows if r["time"][:16] < since][-nb:]
    after = [r for r in rows if r["time"][:16] >= since][:na]
    print("USAGE_COMPARE: %s on the %s, the %d before %s: %s" % (role, machine, nb, since, summary(before)))
    print("USAGE_COMPARE: %s on the %s, the first %d after: %s" % (role, machine, na, summary(after)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
