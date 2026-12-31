"""Writes the metro train's four placeholder sounds into mods/base/sounds/ (Iteration 228, the
metro, Part 3 and step L9).

Synthetic stand-ins, made for the game. Replace any of them with a recording of the same name
(mono, 22.05 to 48 kHz, 16-bit .wav), or point the car file at another: mods/base/trains/
metro_car.json, "sounds". The loops keep their .import file's `edit/loop_mode=2`; the one-shots
`edit/loop_mode=0`. Played from the middle car of each train by core/metro_sound.gd, on the bus
named in the car file ("Engines"), which goes through the "Tunnel" bus while the listener is
under the land.

  train_roar.wav    4.000 s loop: steel wheels on jointed rail at about 18 m/s (the car file's
                    "roar_speed"). A rumble of brown noise under 300 Hz, a band of rail hiss
                    500 Hz to 2.5 kHz, the motors' whine at 420 Hz and 840 Hz (it slides with
                    the pitch the game plays it at), and the rail joints: two pairs of soft
                    knocks (a bogie's two axles) every 1.0 s. The game raises its level and
                    pitch with the train's speed and stops it at a standstill.
  train_squeal.wav  3.000 s loop: flange squeal on a tight bend: three close partials near 3.1,
                    4.6 and 6.2 kHz, each wavering slowly in pitch and level (stick-slip). The
                    game fades it in on a bend tighter than "squeal_radius" at speed.
  train_brake.wav   1.600 s one-shot: the brakes' air let out as the train stands: a hiss
                    (noise 1.5 to 8 kHz) that rises in 40 ms and dies away over 1.5 s.
  train_chime.wav   1.400 s one-shot: the doors-closing chime, two struck notes a fourth apart
                    (E5 then B4), each a bell-like tone with its second and third partials,
                    ringing down.

Run:  python3 tools/make_train_sounds.py

Plain Python (no numpy). The loops are made a little long and their tail crossfaded into the
head (60 ms), so the end meets the start with no click. Peaks: loops -6 dBFS, one-shots -3.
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


def write(name, samples, looped, peak_db):
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sounds as S      # (a recording is left alone: mods/base/sounds/recordings.json)
    rel = "mods/base/sounds/" + name
    if rel in S.recordings():
        print("kept %s: a recording (mods/base/sounds/recordings.json)" % rel)
        return
    peak = 10 ** (peak_db / 20)
    top = max(abs(s) for s in samples) or 1.0
    path = os.path.join(OUT, name)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(32767 * peak * s / top)) for s in samples))
    imp = path + ".import"
    if not os.path.exists(imp):
        # Godot fills in the rest of this file when it imports.
        with open(imp, "w", newline="\n") as f:
            f.write('[remap]\n\nimporter="wav"\ntype="AudioStreamWAV"\n\n[params]\n\nforce/8_bit=false\nforce/mono=false\n'
                    'force/max_rate=false\nforce/max_rate_hz=44100\nedit/trim=false\nedit/normalize=false\n'
                    'edit/loop_mode=%d\nedit/loop_begin=0\nedit/loop_end=-1\ncompress/mode=0\n' % (2 if looped else 0))
    print("TRAINSOUND %s: %.3f s, %d samples, peak %.0f dBFS" % (name, len(samples) / RATE, len(samples), peak_db))


def roar(rng):
    n = 4 * RATE
    rumble = OnePole(300)
    hiss_hi, hiss_lo = OnePole(2500), OnePole(500)
    brown = 0.0
    out = []
    for i in range(n + FADE):
        k = i % n
        w = rng.uniform(-1, 1)
        brown = 0.995 * brown + 0.05 * w
        body = 3.0 * rumble(brown)
        hiss = 0.9 * (hiss_hi(w) - hiss_lo(w))
        tk = k / RATE
        whine = 0.05 * math.sin(2 * math.pi * 420 * tk) + 0.025 * math.sin(2 * math.pi * 840 * tk)
        # Rail joints: a bogie's two axles 2.5 m apart, at 18 m/s 0.14 s apart, every 1.0 s.
        knock = 0.0
        p = tk % 1.0
        for at in (0.0, 0.14):
            u = p - at
            if 0 <= u < 0.12:
                knock += 0.7 * math.exp(-u * 40) * math.sin(2 * math.pi * 95 * u)
        swell = 1 + 0.08 * math.sin(2 * math.pi * 0.5 * tk)
        out.append(swell * (body + hiss) + whine + knock)
    return loop(out, n)


def squeal(rng):
    n = 3 * RATE
    out = []
    ph = [0.0, 0.0, 0.0]
    base = [3100.0, 4600.0, 6200.0]
    lvl = [0.5, 0.35, 0.2]
    for i in range(n + FADE):
        k = i % n
        tk = k / RATE
        s = 0.0
        for j in range(3):
            f = base[j] * (1 + 0.004 * math.sin(2 * math.pi * (1 + j) / 3.0 * tk + j))
            ph[j] += 2 * math.pi * f / RATE
            a = lvl[j] * (0.6 + 0.4 * math.sin(2 * math.pi * (2 + j) / 3.0 * tk + 2 * j) ** 2)
            s += a * math.sin(ph[j])
        out.append(s + 0.02 * rng.uniform(-1, 1))
    return loop(out, n)


def brake(rng):
    n = int(1.6 * RATE)
    hi, lo = OnePole(8000), OnePole(1500)
    out = []
    for i in range(n):
        t = i / RATE
        w = rng.uniform(-1, 1)
        env = min(1.0, t / 0.04) * math.exp(-t * 2.6)
        out.append(env * (hi(w) - lo(w)))
    return out


def chime(_rng):
    n = int(1.4 * RATE)
    notes = [(659.25, 0.0), (493.88, 0.45)]
    out = []
    for i in range(n):
        t = i / RATE
        s = 0.0
        for f, at in notes:
            u = t - at
            if u < 0:
                continue
            env = min(1.0, u / 0.004) * math.exp(-u * 3.2)
            s += env * (math.sin(2 * math.pi * f * u) + 0.4 * math.sin(2 * math.pi * 2 * f * u) * math.exp(-u * 3)
                        + 0.15 * math.sin(2 * math.pi * 3.01 * f * u) * math.exp(-u * 6))
        out.append(s)
    return out


def main():
    rng = random.Random(228)
    write("train_roar.wav", roar(rng), True, -6)
    write("train_squeal.wav", squeal(rng), True, -6)
    write("train_brake.wav", brake(rng), False, -3)
    write("train_chime.wav", chime(rng), False, -3)


if __name__ == "__main__":
    main()
