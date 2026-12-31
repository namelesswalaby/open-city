"""Writes the motorboat's placeholder engine into mods/base/sounds/outboard.ogg.

A synthetic stand-in, made for the game. Replace it with a recording of the same name (mono,
44.1 or 48 kHz; .ogg, .wav or .mp3, and say so in mods/base/car_sounds/boat.json) and the game
uses it.

  outboard.ogg  a seamless 2.000 s loop: a three-cylinder two-stroke outboard held at 3000 rpm
                (150 firings a second: a buzzy pulse train, its harmonics falling off at about
                6 dB an octave), its exhaust bubbling out through the propeller's hub under the
                water (a low burble, 60 to 400 Hz, beating at 25 Hz), and a little hiss of the
                water on the hull. The game plays it faster and slower for every other speed
                ("engine_rpm": 3000 in the sound set; the throttle sets the revs, "revs": "throttle").

Run:  python tools/make_boat_sound.py

It runs itself inside Blender, as tools/make_skateboard_sounds.py does (numpy, and Ogg Vorbis).
Every partial is a whole number of cycles in 2 s and every noise is circular, so the loop's end
meets its start with no crossfade. Peak -6 dBFS, the car sounds' level.
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_skateboard_sounds import launch, INSIDE      # (the Blender finder and runner)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "sounds")
RATE = 44100
LOOP_SECONDS = 2.0
FIRE_HZ = 150.0            # 3000 rpm, three cylinders, a two-stroke fires each one every turn

if INSIDE:
    import aud
    import numpy as np


def shaped_noise(n, shape, rng):
    f = np.fft.rfftfreq(n, 1.0 / RATE)
    spec = shape(f) * np.exp(1j * rng.uniform(0, 2 * np.pi, len(f)))
    spec[0] = 0.0
    x = np.fft.irfft(spec, n)
    return x / (np.abs(x).max() + 1e-12)


def bell(f, centre, width):
    return 1.0 / (1.0 + ((f - centre) / width) ** 2)


def outboard():
    n = int(RATE * LOOP_SECONDS)
    t = np.arange(n) / RATE
    rng = np.random.default_rng(72)
    buzz = np.zeros(n)
    for h in range(1, 40):
        f = FIRE_HZ * h
        if f > 12000:
            break
        # the firing pulses: odd harmonics a little stronger (the two-stroke's rasp), each cylinder a hair apart
        a = (1.0 / h) * (1.25 if h % 2 else 0.8) * (1.0 + 0.4 * math.exp(-((f - 900.0) / 500.0) ** 2))
        buzz += a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28))
    buzz += 0.35 * np.sin(2 * np.pi * (FIRE_HZ / 3.0) * t + 0.4)        # once a turn: the crank's own lump
    buzz /= np.abs(buzz).max() + 1e-12
    burble = shaped_noise(n, lambda f: bell(f, 160.0, 120.0) * (f > 50.0) * (f < 600.0), rng)
    burble *= 1.0 + 0.6 * np.sin(2 * np.pi * 25.0 * t) + 0.3 * np.sin(2 * np.pi * 37.5 * t + 1.3)
    hiss = shaped_noise(n, lambda f: bell(f, 2500.0, 2000.0) * (f < 9000.0), rng)
    return 1.0 * buzz + 0.55 * burble + 0.08 * hiss


def main():
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sounds as S      # (a recording is left alone: mods/base/sounds/recordings.json)
    rel = "mods/base/sounds/outboard.ogg"
    if rel in S.recordings():
        print("kept %s: a recording (mods/base/sounds/recordings.json)" % rel)
        return
    x = outboard()
    x = x * (10.0 ** (-6.0 / 20.0) / (np.abs(x).max() + 1e-12))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "outboard.ogg")
    snd = aud.Sound.buffer(x.astype(np.float32).reshape(-1, 1), RATE)
    snd.write(path, rate=RATE, channels=aud.CHANNELS_MONO, format=aud.FORMAT_FLOAT32,
              container=aud.CONTAINER_OGG, codec=aud.CODEC_VORBIS, bitrate=128000)
    rms = math.sqrt(float((x ** 2).mean()))
    print("BOATSOUND %-14s %.3f s, peak %.1f dBFS, RMS %.1f dBFS, %d bytes" % (
        "outboard.ogg", len(x) / RATE, 20 * math.log10(float(np.abs(x).max())), 20 * math.log10(rms), os.path.getsize(path)))


if __name__ == "__main__":
    if INSIDE:
        main()
    else:
        sys.exit(launch(__file__, "BOATSOUND"))
