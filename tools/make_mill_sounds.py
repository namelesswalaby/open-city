"""Writes the mill village's three placeholder loops into mods/base/sounds/ (Windows 90).

Synthetic stand-ins, made for the game. Replace any of them with a recording of the same name
(mono, 22.05 to 48 kHz, 16-bit .wav; keep its .import file's `edit/loop_mode=2` so it loops)
and the game uses it. Each is placed in the world by mods/base/sets/mill_falls.tscn or
mods/base/blocks/mill.tscn, on the "Foley" bus (Options: "Footsteps, city air").

  mill_falls.wav   4.000 s: the dam's falls, a low even sheet over a straight crest landing on
                   an apron. Broadband noise, its spectrum about flat from 150 Hz to 2 kHz and
                   rolling off above at about 6 dB an octave (the hiss of the sheet), with a
                   brown-noise floor under 150 Hz (the water landing), and a slow random swell
                   (0.2 to 0.6 Hz) of 2 dB. Played from three points along the crest, it falls
                   off with distance as each point does.
  mill_wheel.wav   5.000 s: the water wheel at 6 rpm, 16 buckets: a bucket passes the breast
                   every 0.625 s, so eight soft beats a loop (a damped 70 Hz knock of wet timber
                   with a short band of splash noise, 400 Hz to 3 kHz), and the axle's creak, a
                   rough 180 Hz tone swelling once a loop.
  mill_stones.wav  4.000 s: the runner stone at 120 rpm on the bed stone: low rumble (brown
                   noise under 250 Hz) beating twice a second as the stone turns (8 beats a
                   loop), with the gear's 32 Hz and 64 Hz hum under it.

Run:  python tools/make_mill_sounds.py

Plain Python (no numpy): every loop is made a little long and its tail crossfaded into its
head (60 ms), so the end meets the start with no click; every beat is a whole number of times
in the loop. Peak -6 dBFS.
"""
import math
import os
import random
import struct
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "sounds")
RATE = 22050
FADE = int(0.06 * RATE)
PEAK = 10 ** (-6 / 20)


class OnePole:
    """A one-pole low-pass at `hz`."""

    def __init__(self, hz):
        self.a = math.exp(-2 * math.pi * hz / RATE)
        self.y = 0.0

    def __call__(self, x):
        self.y = (1 - self.a) * x + self.a * self.y
        return self.y


def loop(samples, n):
    """Crossfade the FADE samples past n into the first FADE, and keep n."""
    out = samples[:n]
    for i in range(FADE):
        t = i / FADE
        out[i] = samples[n + i] * (1 - t) + samples[i] * t
    return out


def write(name, samples):
    top = max(abs(s) for s in samples) or 1.0
    path = os.path.join(OUT, name)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(32767 * PEAK * s / top)) for s in samples))
    imp = path + ".import"
    if not os.path.exists(imp):
        # Looped from the start: Godot fills in the rest of this file when it imports.
        with open(imp, "w", newline="\n") as f:
            f.write('[remap]\n\nimporter="wav"\ntype="AudioStreamWAV"\n\n[params]\n\nforce/8_bit=false\nforce/mono=false\n'
                    'force/max_rate=false\nforce/max_rate_hz=44100\nedit/trim=false\nedit/normalize=false\n'
                    'edit/loop_mode=2\nedit/loop_begin=0\nedit/loop_end=-1\ncompress/mode=2\n')
    print("MILLSOUND %s: %.3f s, %d samples" % (name, len(samples) / RATE, len(samples)))


def falls(rng):
    n = 4 * RATE
    hiss_hi, hiss_lo, floor_lp = OnePole(2000), OnePole(150), OnePole(150)
    brown = 0.0
    out = []
    for i in range(n + FADE):
        w = rng.uniform(-1, 1)
        band = hiss_hi(w) - hiss_lo(w)               # about flat 150 Hz to 2 kHz
        brown = 0.995 * brown + 0.05 * rng.uniform(-1, 1)
        swell = 1 + 0.12 * math.sin(2 * math.pi * 0.25 * i / RATE) + 0.08 * math.sin(2 * math.pi * 0.5 * i / RATE + 1.3)
        out.append(swell * (2.2 * band + 0.6 * floor_lp(brown)))
    return loop(out, n)


def wheel(rng):
    n = 5 * RATE
    beat = n // 8
    splash_hi, splash_lo = OnePole(3000), OnePole(400)
    out = []
    for i in range(n + FADE):
        k = i % n
        t = (k % beat) / RATE
        knock = math.exp(-t * 14) * math.sin(2 * math.pi * 70 * t) * 0.9
        w = rng.uniform(-1, 1)
        splash = (splash_hi(w) - splash_lo(w)) * (math.exp(-((t - 0.05) / 0.08) ** 2)) * 1.6
        u = k / n
        creak = 0.12 * math.sin(math.pi * u) ** 6 * math.sin(2 * math.pi * 180 * k / RATE + 0.4 * math.sin(2 * math.pi * 7 * k / RATE))
        drip = 0.08 * (splash_hi(w) - splash_lo(w))
        out.append(knock + splash + creak + drip)
    return loop(out, n)


def stones(rng):
    n = 4 * RATE
    lp = OnePole(250)
    brown = 0.0
    out = []
    for i in range(n + FADE):
        k = i % n
        brown = 0.995 * brown + 0.05 * rng.uniform(-1, 1)
        beat = 0.7 + 0.3 * (0.5 + 0.5 * math.cos(2 * math.pi * 2.0 * k / RATE))
        hum = 0.25 * math.sin(2 * math.pi * 32 * k / RATE) + 0.12 * math.sin(2 * math.pi * 64 * k / RATE)
        out.append(beat * (3.0 * lp(brown)) + hum)
    return loop(out, n)


def main():
    rng = random.Random(89)
    write("mill_falls.wav", falls(rng))
    write("mill_wheel.wav", wheel(rng))
    write("mill_stones.wav", stones(rng))


if __name__ == "__main__":
    main()
