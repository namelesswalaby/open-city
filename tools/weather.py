#!/usr/bin/env python3
"""The weather's expected numbers, made from the files' own text (Iteration 287's design, WS2).

    python3 tools/weather.py            prints one JSON object: every number tools/weathers.gd
                                        (--weathers=sums) compares core/weather.gd against
    python3 tools/weather.py --show     the worked day, the shares and a few records, for a reader

This is a second writing of the sums in core/weather.gd, from the design's words and the files in
mods/base/weather/ (and looks/sky.json's 'clouds'), never through the game's reader: a check that
asks the reader what the reader says passes whatever the reader does (Iteration 222's lesson).
Every draw is the first eight hex digits of SHA-256('weather/<seed>/<weather day>/<spell>') over
2^32, so a Mac, a PC and this script agree to the last digit.
"""
import hashlib
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "mods", "base")

NUMS = ["cloud", "light", "sun", "rain", "sight", "top", "wind", "thunder", "on_foot", "cars", "umbrellas", "seen"]
CLEAR = {"light": 1.0, "sun": 1.0, "rain": 0.0, "sight": 0.0, "top": 0.0, "wind": 0.0, "wets": 0.0, "dries": 0.5,
         "thunder": 0.0, "on_foot": 1.0, "cars": 1.0, "umbrellas": 0.0, "seen": 1.0, "lamps": False}
STEP = 0.1          # the wet is summed in tenths of an hour
BACK = 6            # from six spells back, beginning dry

# The mod the check lays over the base files (one key of chain.json replaced): the check builds the
# same overlay itself; it is the check's input, not an expected number.
MOD_CHAIN = {"start": [["fog", 1]]}


def load(name):
    with open(os.path.join(BASE, "weather", name)) as f:
        return json.load(f)


def sky_clouds():
    try:
        with open(os.path.join(BASE, "looks", "sky.json")) as f:
            return float(json.load(f).get("clouds", 0.28))
    except OSError:
        return 0.28


def draw(text):
    return int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:8], 16) / 4294967296.0


def inside(span, hour):
    if len(span) < 2:
        return True
    a, b = float(span[0]), float(span[1])
    hour = hour % 24.0
    if b - a >= 24.0:
        return True
    if a < b:
        return a <= hour < b
    return a > b and (hour >= a or hour < b)


class W:
    def __init__(self, states, chain, clouds):
        self.states = states
        self.chain = chain
        self.clouds = clouds
        self.spell = float(chain.get("spell", 2))
        self.turn = float(chain.get("turn", 0.5))
        self.anchor = float(chain.get("anchor", 4))
        self.fair = str(chain.get("fair", "clear"))
        self.clear_first = float(chain.get("clear_first", 4))
        self.n = int(math.ceil(24.0 / self.spell - 1e-9))
        self.cache = {}

    def val(self, name, key):
        st = self.states.get("states", {}).get(name, {})
        if key in st:
            return st[key]
        if key == "cloud":
            return self.clouds
        return CLEAR[key]

    def pick(self, pairs, hour, d):
        hours = self.chain.get("hours", {})
        weights = []
        for p in pairs:
            w = float(p[1])
            if p[0] in hours and not inside(hours[p[0]], hour):
                w = 0.0
            weights.append(w)
        total = sum(weights)
        if total <= 0.0:
            return self.fair, d
        x = d * total
        run = 0.0
        for p, w in zip(pairs, weights):
            run += w
            if w > 0.0 and run > x:
                return str(p[0]), d
        for p, w in reversed(list(zip(pairs, weights))):
            if w > 0.0:
                return str(p[0]), d
        return self.fair, d

    def day(self, seed, born, wd):
        key = (seed, born[0], born[1], wd)
        if key in self.cache:
            return self.cache[key]
        born_t = born[0] * 24.0 + born[1]
        out, draws, prev = [], [], ""
        for k in range(self.n):
            s = wd * 24.0 + self.anchor + k * self.spell
            d = draw("weather/%d/%d/%d" % (seed, wd, k))
            draws.append(d)
            if s < born_t + self.clear_first and s + self.spell > born_t:
                st = self.fair
            else:
                pairs = self.chain.get("start", []) if k == 0 else self.chain.get("then", {}).get(prev, [])
                st, _ = self.pick(pairs, (self.anchor + k * self.spell) % 24.0, d)
            out.append(st)
            prev = st
        self.cache[key] = (out, draws)
        return out, draws

    def where(self, t):
        wd = math.floor((t - self.anchor) / 24.0)
        k = min(int(math.floor((t - self.anchor - wd * 24.0) / self.spell)), self.n - 1)
        return wd, k

    def state_of(self, seed, born, wd, k, hold):
        if hold:
            return hold
        while k < 0:
            wd -= 1
            k += self.n
        return self.day(seed, born, wd)[0][k]

    def record(self, seed, born, day, hour, on=True, hold=""):
        if not on:
            return self.clear_record()
        t = day * 24.0 + hour
        wd, k = self.where(t)
        start = wd * 24.0 + self.anchor + k * self.spell
        state = self.state_of(seed, born, wd, k, hold)
        last = self.state_of(seed, born, wd, k - 1, hold)
        blend = 1.0 if (hold or self.turn <= 0.0) else min(max((t - start) / self.turn, 0.0), 1.0)
        r = {"state": state, "last": last, "blend": blend}
        for key in NUMS:
            a, b = float(self.val(last, key)), float(self.val(state, key))
            if key == "sight":          # the fog's thickness goes in a straight line, not the distance
                ia = 1.0 / a if a > 0 else 0.0
                ib = 1.0 / b if b > 0 else 0.0
                i = ia + (ib - ia) * blend
                r[key] = 1.0 / i if i > 0 else 0.0
            elif key == "top":          # a clear side has no air of its own: the other side's top
                sa, sb = float(self.val(last, "sight")), float(self.val(state, "sight"))
                if sa <= 0:
                    a = b
                if sb <= 0:
                    b = a
                r[key] = a + (b - a) * blend
                if r["sight"] <= 0:     # no air of the weather's own: no top
                    r[key] = 0.0
            else:
                r[key] = a + (b - a) * blend
        r["lamps"] = bool(self.val(state if blend >= 0.5 else last, "lamps"))
        r["wipers"] = 0 if r["rain"] < 0.15 else (1 if r["rain"] < 0.6 else 2)
        # the wet: tenths of an hour from six spells back, beginning dry, each step by its spell's state
        wet = 0.0
        per = int(round(self.spell / STEP))
        for back in range(BACK, 0, -1):
            st = self.state_of(seed, born, wd, k - back, hold)
            for _ in range(per):
                wet = self.wet_step(wet, st, STEP)
        done = t - start
        full = int(math.floor(done / STEP))
        for _ in range(full):
            wet = self.wet_step(wet, state, STEP)
        wet = self.wet_step(wet, state, done - full * STEP)
        r["wet"] = wet
        return r

    def wet_step(self, wet, st, dt):
        wets = float(self.val(st, "wets"))
        rate = wets if wets > 0.0 else -float(self.val(st, "dries"))
        return min(max(wet + rate * dt, 0.0), 1.0)

    def clear_record(self):
        r = {"state": "clear", "last": "clear", "blend": 1.0}
        for key in NUMS:
            r[key] = float(self.val("clear", key)) if key != "cloud" else self.clouds
        r["lamps"] = False
        r["wipers"] = 0
        r["wet"] = 0.0
        return r


def merged(files):
    out = {}
    for f in files:
        for k, v in f.items():
            if k == "about" and "about" in out:
                continue
            out[k] = v
    return out


def times():
    """The moments every record is compared at: three days from the first, every 0.37 h, and the
    middle of the turn and the turn's two ends of every spell of days 0 and 1."""
    out = []
    t = 0.0
    while t < 72.0:
        out.append(round(t, 6))
        t += 0.37
    return out


def main():
    states, chain, clouds = load("states.json"), load("chain.json"), sky_clouds()
    w = W(states, chain, clouds)
    born = [0, 16.5]
    worked = [w.day(1, born, 0)[0], w.day(1, born, 1)[0]]
    first_draws = [round(w.day(1, born, 0)[1][0], 6), round(w.day(1, born, 1)[1][0], 6)]
    thirty = [w.day(7, [0, 13.0], d)[0] for d in range(30)]
    # the blend at the middle of a turn: the first spell of day 0 (seed 1) whose state is not the last's
    mid = None
    for k in range(1, w.n):
        a, b = w.state_of(1, born, 0, k - 1, ""), w.state_of(1, born, 0, k, "")
        if a != b:
            h = w.anchor + k * w.spell + w.turn / 2.0
            mid = {"day": 0, "hour": h, "record": w.record(1, born, 0, h)}
            break
    # the wet: after a whole spell of rain, and after a dry spell following rain
    wet_rain, wet_dry = None, None
    for d in range(60):
        sts = w.day(7, [0, 13.0], d)[0]
        for k in range(1, w.n):
            if wet_rain is None and sts[k] in ("rain", "storm") and sts[k - 1] in ("rain", "storm"):
                h = w.anchor + k * w.spell + w.spell / 2.0
                wet_rain = {"day": d, "hour": h, "record": w.record(7, [0, 13.0], d, h)}
            if wet_dry is None and sts[k] == "clear" and sts[k - 1] in ("rain", "storm"):
                h = w.anchor + k * w.spell + 1.0
                wet_dry = {"day": d, "hour": h, "record": w.record(7, [0, 13.0], d, h)}
    # every record at many moments, two seeds
    samples = []
    for seed, b in ((1, born), (7, [0, 13.0])):
        for t in times():
            d = int(t // 24)
            samples.append({"seed": seed, "born": b, "day": d, "hour": round(t - d * 24, 6),
                            "record": w.record(seed, b, d, t - d * 24)})
    # the long run: 20 seeds of 500 days, the share of hours in each state, and any state met outside its hours
    counts, outside, days_rain, days_storm = {}, 0, 0, 0
    hours = chain.get("hours", {})
    for seed in range(1, 21):
        for d in range(500):
            sts = w.day(seed, [0, 16.5], d)[0]
            for k, st in enumerate(sts):
                counts[st] = counts.get(st, 0) + 1
                if st in hours and not inside(hours[st], (w.anchor + k * w.spell) % 24.0):
                    outside += 1
            if any(s in ("rain", "storm") for s in sts):
                days_rain += 1
            if "storm" in sts:
                days_storm += 1
    total = sum(counts.values())
    shares = {k: counts.get(k, 0) / total for k in states.get("states", {})}
    # held: the rule 'Weather: hold' at the storm, and the rule off
    held = w.record(1, born, 0, 13.0, hold="storm")
    off = w.record(1, born, 0, 13.0, on=False)
    # a mod's chain.json naming only 'start'
    wm = W(states, merged([chain, MOD_CHAIN]), clouds)
    modded = {"day0": wm.day(1, [0, 0.0], 0)[0], "spell": wm.spell, "then": wm.chain["then"] == chain["then"]}
    out = {"worked": worked, "first_draws": first_draws, "thirty": thirty, "mid": mid, "wet_rain": wet_rain,
           "wet_dry": wet_dry, "samples": samples, "shares": shares, "outside": outside,
           "days": {"rain": days_rain / 10000.0, "storm": days_storm / 10000.0}, "held": held, "off": off,
           "clear": w.clear_record(), "modded": modded, "mod_chain": MOD_CHAIN, "clouds": clouds,
           "fingerprint_day0": w.day(1, born, 0)[0]}
    if "--show" in sys.argv:
        print("worked day 0:", ", ".join(worked[0]))
        print("worked day 1:", ", ".join(worked[1]))
        print("first draws:", first_draws)
        print("shares:", {k: round(v * 100, 1) for k, v in shares.items()}, "outside hours:", outside)
        print("days with rain %.1f %%, with a storm %.1f %%" % (out["days"]["rain"] * 100, out["days"]["storm"] * 100))
        print("mid:", json.dumps(mid))
        print("wet after rain:", json.dumps(wet_rain))
        print("wet after a dry spell:", json.dumps(wet_dry))
        print("modded:", modded)
        return
    print(json.dumps(out))


if __name__ == "__main__":
    main()
