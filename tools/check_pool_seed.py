#!/usr/bin/env python3
"""Does the manager keep the slots fed when Claudia is not looking? (NOW.md item 153)

walaby, 2026-12-07 06:50: the Mac sat idle from about 04:10 to 06:45 because only Claudia refilled the queues.
tools/manage.py now feeds the pool from tools/pool_seed.md when a slot sits idle over ten minutes with its
machine's pool under three lines. This check:

  1. reads tools/pool_seed.md: at least twenty lines, each '[role] **title** ...', no repeated title, none
     holding a failure phrase the watchers log (FAIL_PHRASES in tools/manage.py);
  2. plays forty minutes, a minute at a time, of a NOW.md with an empty pool, an idle Mac slot (its last session
     ended at the start) and an idle PC (its heartbeat says so): each minute the manager runs (seed_moves, from
     idle_now as STATUS.md reads it), then each idle slot takes the top pool line it may take (tools/pool.py's
     look and take, as the watchers do) and works it for 15 minutes. FAIL when any slot is left idle twenty
     minutes while the seed still holds a line it may take;
  3. that each seed line is taken once and marked, numbered on from the highest P number, with one line under
     "Back to Claudia" for each; that the seed run out is said once with [ask], not every minute; that the real
     NOW.md fed once still passes tools/queue_lint.py.

Ends POOL_SEED: PASS or POOL_SEED: FAIL. OC_MANAGE_BREAK=seed (or --break) turns the feeding off, to show it fails.

  python3 tools/check_pool_seed.py
"""
import datetime as dt
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import manage  # noqa: E402
import pool  # noqa: E402
import queue_lint  # noqa: E402

SEED_PATH = os.path.join(HERE, "pool_seed.md")
WORK = 15           # minutes a simulated session takes
LIMIT = 20          # minutes a slot may sit idle with seed left


def now_md(pool_lines=""):
    return ("# Who is doing what, now\n\n## In hand\n\n## Queue for the Mac (Claudia), in order\n\n"
            "## Queue for the PC (Claude), in order\n\n## Pool\n\nWork any idle slot may take.\n%s\n"
            "## Back to Claudia\n\n- 2026-12-07 03:00 · an old note · pool P41 done\n\n## Back to Claude\n\n## Waiting\n") % pool_lines


def play(seed_text, minutes=40, t0=dt.datetime(2026, 12, 7, 4, 10)):
    """Run the manager and two slots (Mac 3 and the PC) a minute at a time. Returns (longest idle with seed left,
    by slot), the final NOW.md, the final seed, every move."""
    text, st, moves = now_md(), {}, []
    ended = {"Mac 3": t0, "PC": t0}          # when each slot last went idle
    busy_until = {}
    longest = {"Mac 3": 0, "PC": 0}
    for k in range(minutes + 1):
        t = t0 + dt.timedelta(minutes=k)
        for who, until in list(busy_until.items()):    # a session ends: its claim comes out, the slot is idle
            if t >= until:
                text = "\n".join(l for l in text.split("\n") if not l.startswith("- %s · pool P" % who))
                ended[who] = t
                del busy_until[who]
        logs = {"Mac 3": (t0, [(t0 - dt.timedelta(minutes=30), ended["Mac 3"], "builder", "1. x")] + (
            [(ended["Mac 3"], None, "builder", "P. x")] if "Mac 3" in busy_until else []))}
        beat = "running Bea (builder: opus, medium) on item 1 (x) since %s" % t.strftime("%H:%M") if "PC" in busy_until \
            else "idle: nothing queued since %s" % ended["PC"].strftime("%H:%M")
        idle = manage.idle_now(text, t, logs, ["Mac 3"], [("PC", (t, beat))])
        text, seed_text, mv = manage.seed_moves(text, seed_text, idle, t, st)
        moves += [(t, m) for m in mv]
        for who, mach, slot in (("Mac 3", "mac", 3), ("PC", "pc", 1)):
            if who in busy_until:
                continue
            kind, line = pool.look(text, mach, slot)
            if kind == "pool":
                new, _ = pool.take(text, mach, slot, line, t.strftime("%Y-%m-%d %H:%M"))
                if new:
                    text = new
                    busy_until[who] = t + dt.timedelta(minutes=WORK)
                    continue
            left = [b for i, used, b in manage.seed_lines(seed_text) if not used and pool.pool_for("P0. " + b, mach)]
            if left:
                longest[who] = max(longest[who], int((t - ended[who]).total_seconds() // 60))
    return longest, text, seed_text, moves


def main():
    if "--break" in sys.argv:       # the same as OC_MANAGE_BREAK=seed
        manage.BREAK.add("seed")
    bad = []

    def check(name, ok, why=""):
        print("  %s %s%s" % ("ok  " if ok else "FAIL", name, (": " + why) if why and not ok else ""))
        if not ok:
            bad.append(name)
    seed = open(SEED_PATH, encoding="utf-8").read()
    lines = manage.seed_lines(seed)
    check("the seed holds at least twenty lines", len(lines) >= 20, "%d" % len(lines))
    faults = manage.seed_faults(seed)
    check("every seed line is '[role] **title** ...', no title twice, no failure phrase", not faults, "; ".join(faults[:4]))
    check("the seed has lines for the Mac and for the PC",
          any(pool.pool_for("P0. " + b, "mac") for i, u, b in lines) and any(pool.pool_for("P0. " + b, "pc") for i, u, b in lines))
    fake = seed.replace("**Fists and melee", "**Fists FAILED TWICE and melee").replace("**Car damage", "**Car STOP: damage")
    check("a failure phrase in the seed is found (the guard can fail)", len([f for f in manage.seed_faults(fake) if "failure phrase" in f]) == 2)

    # 2. forty minutes, the real seed, everything unused
    fresh = re.sub(r"^- \[x\] (.*) \(taken as P\d+, [^)]*\)$", r"- [ ] \1", seed, flags=re.M)
    longest, text, seed2, moves = play(fresh)
    for who, m in longest.items():
        check("%s is never left idle %d min with the seed holding a line for it" % (who, LIMIT), m < LIMIT, "idle %d min" % m)
    fed = [m for t, m in moves if m.startswith("fed the pool")]
    check("the manager fed the pool more than once in forty minutes", len(fed) >= 3, "%d" % len(fed))
    t1 = [t for t, m in moves if m.startswith("fed the pool")]
    check("not before a slot has been idle over ten minutes", t1 and (t1[0] - dt.datetime(2026, 12, 7, 4, 10)).total_seconds() / 60 > manage.SEED_IDLE)
    nums = sorted(int(n) for n in re.findall(r"^- \[x\] .* \(taken as P(\d+), ", seed2, re.M))
    check("each line taken is marked once, numbered on from P41 (the highest in NOW.md), no number twice",
          nums and nums[0] == 42 and len(set(nums)) == len(nums) == len(fed), "%s" % nums)
    notes = [l for l in manage.section(text, "Back to Claudia").splitlines() if "fed the pool from the seed" in l]
    check("one line under Back to Claudia for each", len(notes) == len(fed))
    check("no note or pool line holds a failure phrase", not any(p in text for p in manage.FAIL_PHRASES))

    # 3. the seed run out: said once, with [ask]
    one = "\n".join(l for l in fresh.split("\n") if not manage.SEED_LINE.match(l)) + \
        "\n- [ ] [bea] **Only one** x\n"
    longest1, text1, seed1, moves1 = play(one, minutes=60)
    asks = [l for l in manage.section(text1, "Back to Claudia").splitlines() if "[ask]" in l and "has no line left for the Mac" in l]
    check("a seed run out is said once with [ask], not every minute", len(asks) == 1, "%d" % len(asks))
    check("its one line was taken once and never again", len([1 for i, used, b in manage.seed_lines(seed1) if used]) == 1)

    # the real NOW.md, fed once, still passes the queue lint
    real = open(os.path.join(HERE, "..", "NOW.md"), encoding="utf-8").read()
    t = dt.datetime(2026, 12, 7, 9, 0)
    emptied = "\n".join(l for l in real.split("\n") if not pool.LINE.match(l))
    idle = [("Mac 2", 15, "idle since 08:45")]
    fed_now, _, mv = manage.seed_moves(emptied, fresh, idle, t, {})
    before = set(queue_lint.lint(emptied)[0])
    after = set(queue_lint.lint(fed_now)[0])
    check("the real NOW.md with its pool emptied is fed one line, and the queue lint finds no new fault",
          len(mv) == 1 and len(pool.pool_lines(fed_now, "mac")) == 1 and not (after - before), "; ".join(sorted(after - before))[:200])
    print("POOL_SEED: " + ("PASS" if not bad else "FAIL (%d): %s" % (len(bad), "; ".join(bad))))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
