"""Writes the footsteps into mods/base/sounds/steps/ (pool P91, "footsteps on every surface").

Synthetic stand-ins, made for the game: three takes of one footfall (a heel, then the ball of
the foot) on each surface a body can stand on. Replace any of them with a recording of the same
name (mono, 22.05 to 48 kHz, 16-bit .wav, or .ogg) and the game uses it; or point a surface at
other files, or give it more takes, in mods/base/movement/steps.json (core/footsteps.gd reads it).
All play on the "Foley" bus (Options: "Footsteps"), placed at the feet.

  step_asphalt_1..3.wav   a soft heel thud (noise under 1.1 kHz) and a gritty scuff (2.5 to 5 kHz)
  step_pavement_1..3.wav  a brighter heel click (a band round 2 kHz) on slabs, a little 800 Hz body
  step_grass_1..3.wav     no click: a swish of blades (4 to 7 kHz noise, a 25 ms rise), a dull thump
  step_gravel_1..3.wav    a crunch: some 40 tiny grains (clicks at 2 to 6 kHz) over 160 ms
  step_wood_1..3.wav      a hollow knock: a thud with the board's modes at about 170, 410 and 950 Hz
  step_metal_1..3.wav     a clang: a click and a plate's modes at about 610, 1520 and 2730 Hz, ringing
  step_stone_1..3.wav     a hard short tap (a band round 1.8 kHz, 10 ms) over a 300 Hz knock
  step_water_1..3.wav     a slosh: noise 0.6 to 3 kHz rising over 40 ms, and two bubbles' up-chirps
  step_tiles_1..3.wav     a sharp click (a band round 3.5 kHz, 7 ms) and the tile's ring at 2.4 and 5 kHz

Run:  python3 tools/make_step_sounds.py

Plain Python (no numpy). 22.05 kHz, mono, 16-bit, 0.35 to 0.5 s. Each take is a different draw
of the same recipe, a little apart in pitch and timing, so that a walk does not machine-gun.
Every file's peak is set to -6 dBFS (a landing is the same file played louder and lower:
"land" in steps.json).

A take that has been swapped for a recording (it is named in mods/base/sounds/recordings.json) is
left alone: this script does not write over it. To have the stand-in back, take the file's line out
of that list and run this again.
"""
import array
import math
import os
import random
import sys
import wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sounds as S  # noqa: E402  (recordings(): the files that are recordings)

RATE = 22050
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "sounds", "steps")
PEAK = 10 ** (-6 / 20)

FILES = {
    "asphalt": ["step_asphalt_1.wav", "step_asphalt_2.wav", "step_asphalt_3.wav"],
    "pavement": ["step_pavement_1.wav", "step_pavement_2.wav", "step_pavement_3.wav"],
    "grass": ["step_grass_1.wav", "step_grass_2.wav", "step_grass_3.wav"],
    "gravel": ["step_gravel_1.wav", "step_gravel_2.wav", "step_gravel_3.wav"],
    "wood": ["step_wood_1.wav", "step_wood_2.wav", "step_wood_3.wav"],
    "metal": ["step_metal_1.wav", "step_metal_2.wav", "step_metal_3.wav"],
    "stone": ["step_stone_1.wav", "step_stone_2.wav", "step_stone_3.wav"],
    "water": ["step_water_1.wav", "step_water_2.wav", "step_water_3.wav"],
    "tiles": ["step_tiles_1.wav", "step_tiles_2.wav", "step_tiles_3.wav"],
}


class Biquad:
    """An RBJ biquad: kind "lp", "hp" or "bp" (constant 0 dB peak)."""

    def __init__(self, kind, f, q=0.707):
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
        self.z = [0.0, 0.0, 0.0, 0.0]

    def run(self, xs):
        b0, b1, b2 = self.b
        a1, a2 = self.a
        x1, x2, y1, y2 = self.z
        out = []
        for x in xs:
            y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
            x2, x1, y2, y1 = x1, x, y1, y
            out.append(y)
        self.z = [x1, x2, y1, y2]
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


def chirp(f0, f1, secs, gain):
    out = []
    ph = 0.0
    n = int(secs * RATE)
    for i in range(n):
        f = f0 + (f1 - f0) * i / n
        ph += 2 * math.pi * f / RATE
        out.append(gain * math.sin(ph) * math.sin(math.pi * i / n))
    return out


def footfall(surface, rng, take):
    k = 1.0 + (take - 1) * 0.06 * (1 if take % 2 else -1) + rng.uniform(-0.03, 0.03)   # pitch spread
    gap = rng.uniform(0.055, 0.085)          # heel to the ball of the foot
    s = blank(0.5 if surface in ("metal", "water", "gravel") else 0.38)
    if surface == "asphalt":
        for at, g in ((0.0, 1.0), (gap, 0.6)):
            add(s, burst(rng, 0.12, 0.001, 0.022, [("lp", 1100 * k, 0.8)]), 0.01 + at, g)
            add(s, burst(rng, 0.1, 0.003, 0.03, [("bp", 3600 * k, 0.9)]), 0.012 + at, 0.35 * g)
    elif surface == "pavement":
        for at, g in ((0.0, 1.0), (gap, 0.55)):
            add(s, burst(rng, 0.08, 0.0005, 0.014, [("bp", 2000 * k, 1.4)]), 0.01 + at, g)
            add(s, burst(rng, 0.1, 0.001, 0.025, [("bp", 800 * k, 1.0)]), 0.01 + at, 0.5 * g)
    elif surface == "grass":
        add(s, burst(rng, 0.3, 0.025, 0.07, [("bp", 5200 * k, 0.7), ("hp", 3500, 0.7)]), 0.01, 1.0)
        add(s, burst(rng, 0.25, 0.02, 0.06, [("bp", 5800 * k, 0.8)]), 0.01 + gap, 0.7)
        add(s, burst(rng, 0.1, 0.004, 0.02, [("lp", 300 * k, 0.7)]), 0.012, 0.6)
    elif surface == "gravel":
        add(s, burst(rng, 0.1, 0.002, 0.025, [("lp", 600 * k, 0.7)]), 0.01, 0.5)
        for _ in range(40):
            at = 0.01 + abs(rng.gauss(0.0, 0.06)) + (gap if rng.random() < 0.4 else 0.0)
            grain = burst(rng, 0.01, 0.0002, 0.0018, [("bp", rng.uniform(2000, 6000) * k, 2.0)])
            add(s, grain, at, rng.uniform(0.3, 1.0))
    elif surface == "wood":
        for at, g in ((0.0, 1.0), (gap, 0.5)):
            add(s, burst(rng, 0.06, 0.0005, 0.01, [("lp", 2500 * k, 0.7)]), 0.01 + at, 0.6 * g)
            add(s, modes([170 * k, 410 * k, 950 * k], [0.07, 0.045, 0.02], [1.0, 0.6, 0.3], 0.3, rng), 0.01 + at, 0.7 * g)
    elif surface == "metal":
        for at, g in ((0.0, 1.0), (gap, 0.45)):
            add(s, burst(rng, 0.04, 0.0003, 0.005, [("bp", 3000 * k, 1.0)]), 0.01 + at, 0.7 * g)
            add(s, modes([610 * k, 1520 * k, 2730 * k], [0.18, 0.12, 0.07], [0.6, 0.45, 0.25], 0.45, rng), 0.01 + at, 0.6 * g)
    elif surface == "stone":
        for at, g in ((0.0, 1.0), (gap, 0.5)):
            add(s, burst(rng, 0.05, 0.0003, 0.01, [("bp", 1800 * k, 1.3)]), 0.01 + at, g)
            add(s, modes([300 * k], [0.03], [0.6], 0.15, rng), 0.01 + at, 0.6 * g)
    elif surface == "water":
        add(s, burst(rng, 0.4, 0.04, 0.09, [("bp", 1400 * k, 0.5), ("hp", 600, 0.7)]), 0.01, 1.0)
        add(s, burst(rng, 0.25, 0.01, 0.05, [("bp", 2400 * k, 0.8)]), 0.05 + gap, 0.5)
        add(s, chirp(600 * k, 1400 * k, 0.03, 0.4), rng.uniform(0.08, 0.14))
        add(s, chirp(800 * k, 1700 * k, 0.025, 0.3), rng.uniform(0.16, 0.24))
    elif surface == "tiles":
        for at, g in ((0.0, 1.0), (gap, 0.5)):
            add(s, burst(rng, 0.04, 0.0002, 0.007, [("bp", 3500 * k, 1.5)]), 0.01 + at, g)
            add(s, modes([2400 * k, 5000 * k], [0.04, 0.025], [0.3, 0.15], 0.15, rng), 0.01 + at, g)
    top = max(abs(v) for v in s) or 1.0
    fade = int(0.02 * RATE)
    out = [v / top * PEAK for v in s]
    for i in range(fade):                    # the tail faded to nothing: no click at the end
        out[-1 - i] *= i / fade
    return out


def write(path, sig):
    data = array.array("h", (int(max(-1.0, min(1.0, v)) * 32767) for v in sig))
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data.tobytes())


def main():
    os.makedirs(OUT, exist_ok=True)
    recorded = S.recordings()
    for n, (surface, names) in enumerate(FILES.items()):
        for take, name in enumerate(names, 1):
            if name in S.synthesised():
                print("kept", name, "(made by", S.synthesised()[name] + ")")
                continue
            if "mods/base/sounds/steps/" + name in recorded:
                print("kept mods/base/sounds/steps/%s: a recording (mods/base/sounds/recordings.json)" % name)
                continue
            rng = random.Random(9100 + n * 10 + take)
            write(os.path.join(OUT, name), footfall(surface, rng, take))
            print("wrote mods/base/sounds/steps/" + name)


if __name__ == "__main__":
    main()
