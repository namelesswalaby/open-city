"""Writes the foley stand-ins (card S01): the sounds walaby will replace with his own recordings.

Synthetic stand-ins, made for the game. Each name is fixed: a recording saved under the same name
(mono, 44.1 kHz, 16-bit .wav) replaces it, and mods/base/sounds/foley.json lists the takes (any
number; one is picked at random). core/foley.gd plays them, all on the "Foley" bus.

A round meeting a surface (mods/base/sounds/impacts/):
  impact_asphalt_1..3.wav   a dull smack (noise under 1.4 kHz) and a spray of grit (3 to 6 kHz)
  impact_pavement_1..3.wav  a bright crack (a band round 2.4 kHz) over an 800 Hz knock, chips after
  impact_stone_1..3.wav     a hard crack (a band round 1.9 kHz, 6 ms) and a scatter of chips
  impact_tiles_1..3.wav     a sharp crack (3.8 kHz) and the tile's ring at 2.6 and 5.2 kHz
  impact_wood_1..3.wav      a thock: a board's modes at about 190, 460 and 1050 Hz and a splinter
  impact_metal_1..3.wav     a ping: a plate's modes at about 900, 2300 and 4100 Hz, ringing
  impact_gravel_1..3.wav    a thud and some 50 stones kicked up (clicks at 2 to 6 kHz)
  impact_grass_1..3.wav     a soft thump into earth (under 500 Hz) and a short swish
  impact_water_1..3.wav     a plop: an up-chirp from 600 Hz, and a splash of noise 1 to 4 kHz
  impact_glass_1..3.wav     a tink: modes at about 3.1, 5.6 and 8.3 kHz, and a crackle
  impact_car_1..3.wav       a sheet-metal tunk: modes at 330, 780 and 1900 Hz and a click
  impact_body_1..3.wav      a wet thud: noise under 350 Hz, a slap round 1.2 kHz
  ricochet_1..3.wav         a crack, then a whine falling from about 3.6 kHz to 1.1 kHz

A car's door and its engine (mods/base/sounds/):
  car_door_open.wav         the handle's two clicks (2.5 and 3.4 kHz), the seal letting go, a hinge's creak
  car_door_close.wav        a thunk (noise under 260 Hz, the door's modes at 95, 190 and 430 Hz), the latch after
  engine_start.wav          a starter whirring (a buzz round 180 Hz pulsing 11 times a second), then the engine
                            catching: firing pulses rising from 14 to 28 a second, settling at idle

A building's door (mods/base/sounds/):
  door_open.wav             the latch's click (2.8 kHz), a hinge's creak gliding 480 to 330 Hz, a soft knock of the leaf
  door_close.wav            a wooden thud (the leaf's modes at 140, 330 and 760 Hz) and the latch catching after it
  door_locked.wav           the handle tried three times: a rattle of clicks (2.2 to 4.5 kHz) and the leaf knocking
                            against its frame (modes at 160 and 380 Hz)

A weapon in the hand (mods/base/sounds/weapons/):
  draw.wav                  cloth and leather (noise 1.5 to 5 kHz, 120 ms) and the weapon's metal clicking clear (4 kHz)
  holster.wav               the same rustle the other way and a soft seat of it (noise under 400 Hz)
  swing.wav                 a whoosh: noise through a band that rises from 350 Hz to 1.4 kHz and falls, 0.3 s
  casing_1..3.wav           a spent case on the ground: a brass tink (modes about 4.6, 7.9 and 11 kHz), and two
                            or three smaller bounces after it

A body meeting the ground (mods/base/sounds/bodyfall/):
  bodyfall_hard_1..3.wav    a heavy thud (noise under 220 Hz, the body's weight), a slap of cloth and skin (1 to
                            2.5 kHz), and a second smaller knock of a limb after it
  bodyfall_soft_1..3.wav    the same weight into earth: a duller thud (under 160 Hz), a scuff of grass or grit
  bodyfall_metal_1..3.wav   the thud and a sheet's modes at about 210, 520 and 1300 Hz ringing under it

Run:  python tools/make_foley_sounds.py

Plain Python (no numpy). 44.1 kHz, mono, 16-bit. Each file is set to an RMS of LEVEL dBFS (the
"one-shot: hit" kind's median in docs/sounds.md is about -18) and its peak held at or under -1 dBFS.
"""
import array
import math
import os
import random
import wave

RATE = 44100
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "sounds")
LEVEL = -18.0
PEAK = 10 ** (-1 / 20)

IMPACTS = ["asphalt", "pavement", "stone", "tiles", "wood", "metal", "gravel", "grass", "water", "glass", "car", "body"]


class Biquad:
    """An RBJ biquad: kind "lp", "hp" or "bp" (constant 0 dB peak)."""

    def __init__(self, kind, f, q=0.707):
        f = min(f, RATE * 0.45)
        w = 2 * math.pi * f / RATE
        a = math.sin(w) / (2 * q)
        c = math.cos(w)
        if kind == "lp":
            b = [(1 - c) / 2, 1 - c, (1 - c) / 2]
        elif kind == "hp":
            b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]
        else:
            b = [a, 0.0, -a]
        a0 = 1 + a
        self.b = [x / a0 for x in b]
        self.a = [-2 * c / a0, (1 - a) / a0]

    def run(self, xs):
        b0, b1, b2 = self.b
        a1, a2 = self.a
        x1 = x2 = y1 = y2 = 0.0
        out = []
        for x in xs:
            y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
            x2, x1, y2, y1 = x1, x, y1, y
            out.append(y)
        return out


def blank(secs):
    return [0.0] * int(secs * RATE)


def add(into, sig, at, gain=1.0):
    i0 = int(at * RATE)
    for i, v in enumerate(sig):
        if i0 + i < len(into):
            into[i0 + i] += v * gain


def burst(rng, secs, rise, decay, filters):
    """Noise through `filters` [(kind, f, q)], shaped by a linear rise and an exponential decay."""
    n = int(secs * RATE)
    sig = [rng.uniform(-1, 1) for _ in range(n)]
    for kind, f, q in filters:
        sig = Biquad(kind, f, q).run(sig)
    out = []
    for i, v in enumerate(sig):
        t = i / RATE
        env = min(1.0, t / rise) if rise > 0 else 1.0
        out.append(v * env * math.exp(-t / decay))
    return out


def modes(freqs, decays, gains, secs, rng):
    out = []
    ph = [rng.uniform(0, 6.28) for _ in freqs]
    for i in range(int(secs * RATE)):
        t = i / RATE
        out.append(sum(g * math.sin(2 * math.pi * f * t + p) * math.exp(-t / d)
                       for f, d, g, p in zip(freqs, decays, gains, ph)))
    return out


def sweep(f0, f1, secs, gain, decay=None):
    """A sine gliding from f0 to f1 (exponentially), faded in and out."""
    out = []
    ph = 0.0
    n = int(secs * RATE)
    for i in range(n):
        x = i / n
        f = f0 * (f1 / f0) ** x
        ph += 2 * math.pi * f / RATE
        env = min(1.0, x * 40) * (math.exp(-i / RATE / decay) if decay else math.sin(math.pi * x))
        out.append(gain * math.sin(ph) * env)
    return out


def grains(rng, into, count, start, spread, lo, hi, gain):
    for _ in range(count):
        at = start + rng.random() ** 1.6 * spread
        add(into, burst(rng, 0.012, 0.0003, 0.0025, [("bp", rng.uniform(lo, hi), 2.0)]), at, gain * rng.uniform(0.3, 1.0))


def impact(surface, rng, take):
    k = 1.0 + (take - 2) * 0.05 + rng.uniform(-0.03, 0.03)     # each take a little apart in pitch
    s = blank(0.6 if surface in ("metal", "glass", "water", "car") else 0.4)
    t0 = 0.004
    if surface == "asphalt":
        add(s, burst(rng, 0.15, 0.0005, 0.03, [("lp", 1400 * k, 0.8)]), t0, 1.0)
        add(s, burst(rng, 0.2, 0.002, 0.05, [("bp", 4200 * k, 0.8)]), t0 + 0.004, 0.35)
        grains(rng, s, 18, t0 + 0.01, 0.12, 3000, 6000, 0.25)
    elif surface == "pavement":
        add(s, burst(rng, 0.08, 0.0003, 0.012, [("bp", 2400 * k, 1.3)]), t0, 1.0)
        add(s, burst(rng, 0.12, 0.001, 0.03, [("bp", 800 * k, 1.0)]), t0, 0.6)
        grains(rng, s, 22, t0 + 0.01, 0.16, 2500, 6500, 0.3)
    elif surface == "stone":
        add(s, burst(rng, 0.06, 0.0002, 0.006, [("bp", 1900 * k, 1.5)]), t0, 1.2)
        add(s, burst(rng, 0.12, 0.001, 0.025, [("bp", 600 * k, 1.0)]), t0, 0.5)
        grains(rng, s, 30, t0 + 0.008, 0.2, 2000, 7000, 0.35)
    elif surface == "tiles":
        add(s, burst(rng, 0.05, 0.0002, 0.005, [("bp", 3800 * k, 1.5)]), t0, 1.1)
        add(s, modes([2600 * k, 5200 * k], [0.05, 0.03], [0.35, 0.2], 0.3, rng), t0, 1.0)
        grains(rng, s, 14, t0 + 0.01, 0.12, 3000, 7000, 0.3)
    elif surface == "wood":
        add(s, burst(rng, 0.1, 0.0004, 0.015, [("lp", 1800 * k, 0.8)]), t0, 0.8)
        add(s, modes([190 * k, 460 * k, 1050 * k], [0.06, 0.04, 0.025], [0.6, 0.45, 0.3], 0.35, rng), t0, 1.0)
        add(s, burst(rng, 0.1, 0.002, 0.02, [("bp", 3500 * k, 1.0)]), t0 + 0.006, 0.3)
    elif surface == "metal":
        add(s, burst(rng, 0.03, 0.0002, 0.003, [("hp", 2000, 0.7)]), t0, 1.0)
        add(s, modes([900 * k, 2300 * k, 4100 * k, 6200 * k], [0.25, 0.18, 0.12, 0.06], [0.45, 0.4, 0.3, 0.15], 0.6, rng), t0, 1.0)
    elif surface == "gravel":
        add(s, burst(rng, 0.12, 0.001, 0.03, [("lp", 900 * k, 0.8)]), t0, 0.9)
        grains(rng, s, 50, t0 + 0.005, 0.22, 2000, 6000, 0.45)
    elif surface == "grass":
        add(s, burst(rng, 0.15, 0.002, 0.035, [("lp", 500 * k, 0.8)]), t0, 1.2)
        add(s, burst(rng, 0.2, 0.01, 0.04, [("bp", 5000 * k, 0.7), ("hp", 3000, 0.7)]), t0, 0.35)
    elif surface == "water":
        add(s, burst(rng, 0.05, 0.0005, 0.008, [("bp", 1500 * k, 1.0)]), t0, 0.6)
        add(s, sweep(600 * k, 1500 * k, 0.07, 0.6), t0 + 0.01)
        add(s, burst(rng, 0.45, 0.015, 0.09, [("bp", 2200 * k, 0.6)]), t0 + 0.005, 0.7)
        add(s, sweep(900 * k, 2000 * k, 0.04, 0.3), t0 + 0.12)
    elif surface == "glass":
        add(s, burst(rng, 0.03, 0.0002, 0.003, [("hp", 4000, 0.7)]), t0, 1.0)
        add(s, modes([3100 * k, 5600 * k, 8300 * k], [0.12, 0.08, 0.05], [0.45, 0.35, 0.25], 0.5, rng), t0, 1.0)
        grains(rng, s, 25, t0 + 0.01, 0.3, 4000, 9000, 0.3)
    elif surface == "car":
        add(s, burst(rng, 0.04, 0.0002, 0.004, [("bp", 2500 * k, 1.0)]), t0, 0.9)
        add(s, modes([330 * k, 780 * k, 1900 * k], [0.09, 0.07, 0.05], [0.6, 0.45, 0.3], 0.5, rng), t0, 1.0)
    elif surface == "body":
        add(s, burst(rng, 0.15, 0.001, 0.03, [("lp", 350 * k, 0.9)]), t0, 1.4)
        add(s, burst(rng, 0.06, 0.0005, 0.01, [("bp", 1200 * k, 1.0)]), t0, 0.5)
    return s


def ricochet(rng, take):
    k = 1.0 + (take - 2) * 0.07 + rng.uniform(-0.03, 0.03)
    s = blank(0.55)
    add(s, burst(rng, 0.05, 0.0002, 0.005, [("bp", 2600 * k, 1.2)]), 0.003, 1.0)
    whine = sweep(3600 * k, 1100 * k, 0.42 + 0.04 * take, 0.5, decay=0.25)
    # a little wobble of the bent round turning over
    whine = [v * (0.75 + 0.25 * math.sin(2 * math.pi * (55 + 10 * take) * i / RATE)) for i, v in enumerate(whine)]
    add(s, whine, 0.015)
    add(s, burst(rng, 0.4, 0.01, 0.12, [("bp", 2400 * k, 2.0)]), 0.015, 0.15)
    return s


def car_door_open(rng):
    s = blank(0.6)
    add(s, burst(rng, 0.03, 0.0002, 0.003, [("bp", 2500, 2.0)]), 0.0, 0.9)
    add(s, burst(rng, 0.03, 0.0002, 0.003, [("bp", 3400, 2.0)]), 0.045, 0.7)
    add(s, burst(rng, 0.12, 0.01, 0.03, [("lp", 700, 0.7)]), 0.07, 0.5)          # the seal
    creak = [v * (0.6 + 0.4 * math.sin(2 * math.pi * 31 * i / RATE)) for i, v in enumerate(sweep(620, 410, 0.32, 0.22))]
    add(s, creak, 0.13)
    add(s, burst(rng, 0.35, 0.05, 0.12, [("bp", 900, 0.5)]), 0.12, 0.12)         # air
    return s


def car_door_close(rng):
    s = blank(0.5)
    add(s, burst(rng, 0.2, 0.001, 0.045, [("lp", 260, 0.8)]), 0.004, 1.6)
    add(s, modes([95, 190, 430], [0.07, 0.05, 0.03], [0.7, 0.45, 0.25], 0.4, rng), 0.004, 1.0)
    add(s, burst(rng, 0.03, 0.0002, 0.004, [("bp", 3000, 1.5)]), 0.02, 0.5)       # the latch
    add(s, burst(rng, 0.2, 0.002, 0.04, [("bp", 1200, 0.8)]), 0.006, 0.2)         # the glass and trim
    return s


def engine_start(rng):
    s = blank(1.9)
    crank = 0.75
    n = int(crank * RATE)
    buzz = Biquad("bp", 180, 1.2).run([rng.uniform(-1, 1) for _ in range(n)])
    for i in range(n):
        t = i / RATE
        pulse = 0.55 + 0.45 * math.sin(2 * math.pi * 11 * t) ** 2
        tone = 0.5 * math.sin(2 * math.pi * 180 * t) + 0.25 * math.sin(2 * math.pi * 360 * t)
        s[i] += (tone + 1.5 * buzz[i]) * pulse * min(1.0, t / 0.02) * 0.6
    # the engine catches: firing pulses, faster then settling at idle
    t = 0.0
    k = 0
    while crank + t < 1.85:
        rate = 14 + 14 * min(1.0, t / 0.25) + 8 * math.exp(-((t - 0.3) / 0.15) ** 2)
        g = min(1.0, t / 0.05 + 0.4) * (0.9 if t < 0.6 else 0.9 - 0.4 * (t - 0.6) / 0.5)
        add(s, burst(rng, 0.06, 0.0005, 0.012, [("lp", 420, 0.9)]), crank + t, g * (1.1 if k % 2 else 0.9))
        add(s, modes([62, 124], [0.02, 0.015], [0.5, 0.3], 0.06, rng), crank + t, g)
        t += 1.0 / rate
        k += 1
    return s


def door_open(rng):
    s = blank(0.7)
    add(s, burst(rng, 0.03, 0.0002, 0.003, [("bp", 2800, 2.0)]), 0.0, 0.9)
    creak = [v * (0.55 + 0.45 * math.sin(2 * math.pi * 23 * i / RATE)) for i, v in enumerate(sweep(480, 330, 0.5, 0.3))]
    add(s, creak, 0.06)
    add(s, modes([140, 330], [0.04, 0.03], [0.3, 0.2], 0.2, rng), 0.03, 0.6)
    return s


def door_close(rng):
    s = blank(0.5)
    add(s, burst(rng, 0.15, 0.001, 0.03, [("lp", 500, 0.8)]), 0.004, 1.2)
    add(s, modes([140, 330, 760], [0.07, 0.05, 0.03], [0.6, 0.4, 0.25], 0.4, rng), 0.004, 1.0)
    add(s, burst(rng, 0.03, 0.0002, 0.003, [("bp", 2800, 2.0)]), 0.035, 0.6)
    return s


def door_locked(rng):
    s = blank(0.9)
    for n, at in enumerate((0.0, 0.24, 0.5)):
        for j in range(rng.randint(3, 5)):
            add(s, burst(rng, 0.02, 0.0002, 0.002, [("bp", rng.uniform(2200, 4500), 2.5)]), at + j * rng.uniform(0.018, 0.03), rng.uniform(0.4, 0.9))
        add(s, modes([160, 380], [0.03, 0.02], [0.5, 0.3], 0.15, rng), at + 0.01, 0.7 - 0.1 * n)
        add(s, burst(rng, 0.08, 0.0005, 0.015, [("lp", 700, 0.8)]), at + 0.01, 0.5)
    return s


def rustle(rng, secs, rise):
    return burst(rng, secs, rise, secs * 0.4, [("bp", 2800, 0.6), ("hp", 1200, 0.7)])


def draw(rng):
    s = blank(0.4)
    add(s, rustle(rng, 0.14, 0.04), 0.0, 0.8)
    add(s, burst(rng, 0.03, 0.0002, 0.003, [("bp", 4000, 2.0)]), 0.13, 0.7)
    add(s, modes([3100, 5300], [0.03, 0.02], [0.25, 0.15], 0.1, rng), 0.13, 1.0)
    return s


def holster(rng):
    s = blank(0.4)
    add(s, rustle(rng, 0.16, 0.08), 0.0, 0.8)
    add(s, burst(rng, 0.1, 0.002, 0.02, [("lp", 400, 0.8)]), 0.15, 1.0)
    return s


def swing(rng):
    n = int(0.32 * RATE)
    noise = [rng.uniform(-1, 1) for _ in range(n)]
    out = []
    # a band that moves: done in short blocks, each through its own filter
    block = 256
    for b0 in range(0, n, block):
        x = b0 / n
        f = 350 + 1050 * math.sin(math.pi * min(1.0, x * 1.1))
        seg = Biquad("bp", f, 1.2).run(noise[max(0, b0 - 64):b0 + block])[-min(block, n - b0):]
        out.extend(seg)
    return [v * math.sin(math.pi * i / n) ** 2 for i, v in enumerate(out)]


def casing(rng, take):
    s = blank(0.5)
    k = 1.0 + (take - 2) * 0.06
    at, g = 0.0, 1.0
    for b in range(2 + take % 2 + 1):
        add(s, modes([4600 * k, 7900 * k, 11000 * k], [0.03, 0.02, 0.012], [0.5, 0.35, 0.2], 0.12, rng), at, g)
        add(s, burst(rng, 0.01, 0.0002, 0.001, [("hp", 3000, 0.7)]), at, 0.5 * g)
        at += rng.uniform(0.07, 0.11) * (0.8 ** b)
        g *= 0.45
    return s


def bodyfall(kind, rng, take):
    k = 1.0 + (take - 2) * 0.05 + rng.uniform(-0.03, 0.03)
    s = blank(0.7 if kind == "metal" else 0.5)
    lp = 160 if kind == "soft" else 220
    add(s, burst(rng, 0.25, 0.002, 0.06, [("lp", lp * k, 0.9)]), 0.004, 1.6)
    if kind == "soft":
        add(s, burst(rng, 0.25, 0.01, 0.06, [("bp", 3500 * k, 0.7)]), 0.004, 0.3)
    else:
        add(s, burst(rng, 0.08, 0.0005, 0.015, [("bp", 1600 * k, 0.8)]), 0.004, 0.45)
    if kind == "metal":
        add(s, modes([210 * k, 520 * k, 1300 * k], [0.2, 0.14, 0.08], [0.5, 0.35, 0.2], 0.6, rng), 0.004, 1.0)
    second = rng.uniform(0.09, 0.16)
    add(s, burst(rng, 0.12, 0.001, 0.025, [("lp", 400 * k, 0.9)]), second, 0.5)
    return s


def trim(s):
    """Cut the tail once it stays under -60 dB of the peak (keeps a 10 ms fade)."""
    p = max(abs(v) for v in s) or 1.0
    end = len(s)
    while end > 1 and abs(s[end - 1]) < p * 0.001:
        end -= 1
    end = min(len(s), end + int(0.01 * RATE))
    s = s[:end]
    fade = int(0.01 * RATE)
    for i in range(min(fade, len(s))):
        s[len(s) - 1 - i] *= i / fade
    return s


def level(s):
    rms = math.sqrt(sum(v * v for v in s) / len(s)) or 1e-9
    g = (10 ** (LEVEL / 20)) / rms
    p = max(abs(v) for v in s) * g
    if p > PEAK:
        g *= PEAK / p
    return [v * g for v in s]


def write(path, s):
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sounds as S      # (a recording is left alone: mods/base/sounds/recordings.json)
    rel = os.path.relpath(path, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")).replace("\\", "/")
    if rel in S.recordings():
        print("kept %s: a recording (mods/base/sounds/recordings.json)" % rel)
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = array.array("h", (max(-32767, min(32767, int(round(v * 32767)))) for v in s))
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data.tobytes())


def report(path, s):
    rms = math.sqrt(sum(v * v for v in s) / len(s))
    p = max(abs(v) for v in s)
    print("%-40s %5.2f s  rms %6.1f dBFS  peak %5.1f dBFS" % (os.path.relpath(path, ROOT).replace("\\", "/"), len(s) / RATE,
                                                            20 * math.log10(rms), 20 * math.log10(p)))


def main():
    made = {}
    for i, surface in enumerate(IMPACTS):
        for take in (1, 2, 3):
            rng = random.Random(1000 + i * 10 + take)
            made["impacts/impact_%s_%d.wav" % (surface, take)] = impact(surface, rng, take)
    for take in (1, 2, 3):
        made["impacts/ricochet_%d.wav" % take] = ricochet(random.Random(2000 + take), take)
    made["car_door_open.wav"] = car_door_open(random.Random(3001))
    made["car_door_close.wav"] = car_door_close(random.Random(3002))
    made["engine_start.wav"] = engine_start(random.Random(3003))
    made["door_open.wav"] = door_open(random.Random(4001))
    made["door_close.wav"] = door_close(random.Random(4002))
    made["door_locked.wav"] = door_locked(random.Random(4003))
    made["weapons/draw.wav"] = draw(random.Random(5001))
    made["weapons/holster.wav"] = holster(random.Random(5002))
    made["weapons/swing.wav"] = swing(random.Random(5003))
    for take in (1, 2, 3):
        made["weapons/casing_%d.wav" % take] = casing(random.Random(5010 + take), take)
    for i, kind in enumerate(("hard", "soft", "metal")):
        for take in (1, 2, 3):
            made["bodyfall/bodyfall_%s_%d.wav" % (kind, take)] = bodyfall(kind, random.Random(6000 + i * 10 + take), take)
    for name, s in made.items():
        path = os.path.join(OUT, name)
        s = level(trim(s))
        write(path, s)
        report(path, s)


if __name__ == "__main__":
    main()
