"""Writes the quarry machines' three placeholder loops into mods/base/sounds/ (P55).

Synthetic stand-ins, made for the game. Replace any with a recording of the same name (mono,
22.05 to 48 kHz, 16-bit .wav; keep its .import file's `edit/loop_mode=2` so it loops) and the
game uses it. All are played by the quarry's drives (core/blocks/quarry_drive.gd, the nodes
QuarryDrive in mods/base/blocks/quarry_crusher.tscn, quarry_bench.tscn and quarry_crane.tscn) on
the "Foley" bus, faded with the machines' speed and stopped once they stand, so nothing sounds
with the lever off or outside the working hours.

  quarry_crusher.wav  4.000 s: the jaw crusher at work: a heavy low rumble (brown noise under
                      180 Hz) beating with the jaw's 3 strokes a second (12 a loop), each stroke
                      a dull crunch (a 250 Hz to 2 kHz burst, 60 ms) and stone chips rattling
                      after it (sparse clicks), over the flywheel's 1.5 Hz hum (a 48 Hz tone).
  quarry_belt.wav     4.000 s: a conveyor running: the belt's hiss over the idlers (noise 300 Hz
                      to 3 kHz, quiet), the idlers' rolling rumble (noise under 200 Hz), and the
                      belt's splice ticking over a drum twice a second (8 ticks a loop).
  quarry_winch.wav    4.000 s: the derrick's winch: a geared whine (a 220 Hz tone with its 2nd
                      and 3rd harmonics, wavering 2 %), a cable creak once a second, and a
                      ratchet's clicks 10 times a second under it.

Run:  python tools/make_quarry_drive_sounds.py

Uses the helpers in tools/make_mill_sounds.py (the loop's 60 ms crossfade, the -6 dBFS peak).
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_mill_sounds as base  # noqa: E402

RATE = base.RATE
OnePole = base.OnePole


def crusher(rng):
    n = 4 * RATE
    stroke = n // 12
    rumble_lp, hi, lo = OnePole(180), OnePole(2000), OnePole(250)
    brown = 0.0
    chips = 0.0
    out = []
    for i in range(n + base.FADE):
        k = i % n
        t = (k % stroke) / RATE
        w = rng.uniform(-1, 1)
        brown = 0.995 * brown + 0.05 * w
        beat = 0.7 + 0.3 * math.cos(2 * math.pi * 3.0 * k / RATE)
        crunch = (hi(w) - lo(w)) * math.exp(-t / 0.06) * 2.2
        if t > 0.05 and rng.random() < 0.002:
            chips = rng.uniform(0.4, 1.0)
        chips *= 0.9
        hum = 0.25 * math.sin(2 * math.pi * 48 * k / RATE) * (0.8 + 0.2 * math.sin(2 * math.pi * 1.5 * k / RATE))
        out.append(beat * 2.4 * rumble_lp(brown) + crunch + chips * w * 0.8 + hum)
    return base.loop(out, n)


def belt(rng):
    n = 4 * RATE
    tick_every = n // 8
    hi, lo, roll_lp = OnePole(3000), OnePole(300), OnePole(200)
    out = []
    for i in range(n + base.FADE):
        k = i % n
        t = (k % tick_every) / RATE
        w = rng.uniform(-1, 1)
        hiss = (hi(w) - lo(w)) * 0.35
        roll = roll_lp(w) * 1.6 * (0.85 + 0.15 * math.sin(2 * math.pi * 7 * k / RATE))
        tick = math.exp(-t / 0.004) * w * 1.5 + math.exp(-t * 30) * math.sin(2 * math.pi * 140 * t) * 0.5
        out.append(hiss + roll + tick)
    return base.loop(out, n)


def winch(rng):
    n = 4 * RATE
    click_every = n // 40
    creak_every = n // 4
    phase = 0.0
    creak_bp_hi, creak_bp_lo = OnePole(900), OnePole(400)
    out = []
    for i in range(n + base.FADE):
        k = i % n
        f = 220 * (1 + 0.02 * math.sin(2 * math.pi * 0.5 * k / RATE))
        phase += 2 * math.pi * f / RATE
        whine = 0.5 * math.sin(phase) + 0.25 * math.sin(2 * phase) + 0.12 * math.sin(3 * phase)
        w = rng.uniform(-1, 1)
        tc = (k % click_every) / RATE
        click = math.exp(-tc / 0.002) * w * 0.6
        tk = (k % creak_every) / RATE
        creak = (creak_bp_hi(w) - creak_bp_lo(w)) * (math.sin(math.pi * min(1.0, tk / 0.25)) if tk < 0.25 else 0.0) * 1.5
        out.append(whine * 0.6 + click + creak)
    return base.loop(out, n)


def main():
    rng = random.Random(55)
    base.write("quarry_crusher.wav", crusher(rng))
    base.write("quarry_belt.wav", belt(rng))
    base.write("quarry_winch.wav", winch(rng))


if __name__ == "__main__":
    main()
