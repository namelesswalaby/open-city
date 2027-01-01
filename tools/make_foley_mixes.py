#!/usr/bin/env python3
"""Cuts and mixes the crash, glass, punch, splash, heartbeat and footstep sounds from the game's own foley.

Every take here is built only from files of the Open City foley set (Astra, OpenAI Sound, made for this game:
mods/base/sounds/recordings.json, source "astra-foley-2026-12-26"): a piece is cut, its pitch moved, filtered,
shaped and laid over others. Nothing is synthesised and nothing comes from outside the project, so the results
are under the project's own licence. They take the place of cuts from Pixabay, whose licence does not allow
passing a sound on as a file on its own.

Each take is set to LOUD's gated loudness (tools/sounds.py's "loud"), the level of the cut it replaces, so the
game's gains still hold. The same bytes every time.

    python3 tools/make_foley_mixes.py [name.wav ...]      needs numpy
"""
import array
import os
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sounds as S  # noqa: E402  (measure(): the gated loudness)

RATE = 44100
BASE = os.path.join(S.ROOT, "mods", "base", "sounds")
SOURCE = "astra-foley-2026-12-26"
TOP = 10 ** (-1 / 20)


def read(name):
    """A file of the foley set as floats; anything not in the set is refused."""
    if S.recordings().get("mods/base/sounds/%s.wav" % name, {}).get("source") != SOURCE:
        sys.exit("make_foley_mixes: %s.wav is not in the project's own foley set" % name)
    with wave.open(os.path.join(BASE, name + ".wav"), "rb") as w:
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).mean(axis=1) / 32768.0
        assert w.getframerate() == RATE
    return x


def cut(name, pitch=1.0, lo=0.0, hi=0.0, start=None, secs=None, decay=None, fade=0.02):
    """One piece: from its onset (or `start` seconds), `secs` long, played at `pitch`, kept between lo and hi Hz."""
    x = read(name)
    if start is None:
        start = max(0.0, np.argmax(np.abs(x) > 0.08 * np.abs(x).max()) / RATE - 0.004)
    x = x[int(start * RATE):]
    x = np.interp(np.arange(0, len(x) - 1, pitch), np.arange(len(x)), x)
    if secs:
        x = x[:int(secs * RATE)]
    pad = np.concatenate([x, np.zeros(4096)])
    f = np.fft.rfftfreq(len(pad), 1 / RATE)
    g = np.ones(len(f))
    if lo:
        g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 4)
    if hi:
        g *= 1 / np.sqrt(1 + (f / hi) ** 4)
    x = np.fft.irfft(np.fft.rfft(pad) * g, len(pad))[:len(x)]
    if decay:
        x = x * np.exp(-np.arange(len(x)) / RATE / decay)
    n = min(len(x), int(fade * RATE))
    x[-n:] *= np.linspace(1, 0, n)
    m = min(len(x), int(0.001 * RATE))
    x[:m] *= np.linspace(0, 1, m)
    return x / (np.abs(x).max() or 1.0)


def mix(secs, *layers):
    """Layers of (at seconds, gain, piece) laid into `secs`, the end faded."""
    out = np.zeros(int(secs * RATE))
    for at, gain, x in layers:
        i = int(at * RATE)
        x = x[:max(0, len(out) - i)]
        out[i:i + len(x)] += gain * x
    n = int(0.03 * RATE)
    out[-n:] *= np.linspace(1, 0, n)
    return out


def loud(x):
    return S.measure(array.array("h", (np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()), 1, RATE, 32768.0)["loud"]


def level(x, want):
    """x at `want` dBFS gated loudness; peaks over -1 dBFS are rounded off, not cut."""
    x = x / np.abs(x).max()
    g = 10 ** ((want - loud(x * 0.5)) / 20) * 0.5
    for _ in range(8):
        y = TOP * np.tanh(x * g / TOP)
        g *= 10 ** ((want - loud(y)) / 20)
    return TOP * np.tanh(x * g / TOP)


def pavement(k):
    n, p = k % 3 + 1, (0.86, 0.9, 0.82, 0.96, 0.78, 0.93)[k]
    toe = cut("branches/branches_stone_%d" % ((n % 3) + 1), p * 1.06, 90, 1100, decay=0.05)
    return mix(0.34, (0, 1.0, cut("branches/branches_stone_%d" % n, p, 70, 1300, decay=0.06)),
               (0.0, 0.35, cut("land", 1.2 * p, 60, 500, decay=0.04)), (0.07 + 0.006 * k, 0.4, toe))


def stone(k):
    n, p = k % 3 + 1, (1.0, 1.05, 0.95, 1.12, 1.08, 0.9)[k]
    return mix(0.24, (0, 1.0, cut("branches/branches_stone_%d" % n, p, 120, 4500, decay=0.04)),
               (0.06 + 0.005 * k, 0.35, cut("branches/branches_stone_%d" % ((n + 1) % 3 + 1), p * 1.1, 200, 4000, decay=0.03)))


def tiles(k):
    n, p = k % 3 + 1, (1.25, 1.32, 1.18, 1.38, 1.28, 1.22)[k]
    return mix(0.26, (0, 1.0, cut("branches/branches_stone_%d" % n, p, 220, 2600, decay=0.035)),
               (0, 0.12, cut("impacts/impact_tiles_%d" % n, p * 0.8, 500, 5000, decay=0.02)),
               (0.065 + 0.005 * k, 0.4, cut("branches/branches_stone_%d" % ((n % 3) + 1), p * 1.08, 300, 3000, decay=0.03)))


def glass():
    fall = [(0.0, 1.0, 1, 0.8), (0.02, 0.8, 2, 0.95), (0.17, 0.5, 3, 0.9), (0.31, 0.45, 1, 1.15), (0.44, 0.35, 2, 1.25),
            (0.6, 0.28, 3, 1.3), (0.76, 0.2, 1, 1.45)]
    return mix(1.25, *[(at, g, cut("impacts/impact_glass_%d" % n, p, 300, 11000)) for at, g, n, p in fall],
               (0.0, 0.3, cut("impacts/impact_tiles_1", 0.7, 200, 3000, decay=0.06)))


def splash():
    hits = [(0.0, 0.7, 2, 0.5), (0.05, 1.0, 1, 0.45), (0.12, 0.9, 3, 0.42), (0.3, 0.5, 2, 0.6), (0.5, 0.35, 1, 0.7),
            (0.72, 0.28, 3, 0.75), (1.0, 0.2, 2, 0.85), (1.3, 0.14, 1, 0.9)]
    return mix(2.0, *[(at, g, cut("impacts/impact_water_%d" % n, p, 80, 7000)) for at, g, n, p in hits],
               (0.0, 0.5, cut("bodyfall/bodyfall_soft_2", 0.8, 40, 400, decay=0.12)),
               (0.35, 0.45, cut("steps/step_water_1", 0.7, 150, 4000)), (0.85, 0.3, cut("steps/step_water_3", 0.8, 150, 4000)),
               (1.35, 0.18, cut("steps/step_water_2", 0.9, 150, 4000)))


MAKE = {
    "crash_1.wav": (-18.4, lambda: mix(0.6, (0, 1.0, cut("impacts/impact_car_3", 0.85)), (0, 0.6, cut("car_door_close", 1.0, 0, 3000, 0.25, 0.3)),
                                       (0.01, 0.3, cut("impacts/impact_metal_2", 0.7, 150, 6000)), (0.16, 0.2, cut("impacts/impact_metal_1", 1.1, 400, 8000)))),
    "crash_2.wav": (-22.1, lambda: mix(0.7, (0, 1.0, cut("impacts/impact_car_1", 0.72)), (0, 0.8, cut("bodyfall/bodyfall_metal_1", 0.9, 50, 5000)),
                                       (0.02, 0.4, cut("impacts/impact_metal_3", 0.6, 150, 5000)), (0.2, 0.25, cut("impacts/impact_car_2", 1.1, 200)))),
    "crash_3.wav": (-22.4, lambda: mix(1.5, (0, 1.0, cut("bodyfall/bodyfall_metal_2", 0.62, 40, 6000)), (0, 1.0, cut("impacts/impact_car_2", 0.6)),
                                       (0.03, 0.5, cut("impacts/impact_metal_1", 0.5, 120, 6000)), (0.09, 0.45, cut("impacts/impact_glass_1", 0.9)),
                                       (0.22, 0.5, cut("impacts/impact_car_3", 0.75)), (0.38, 0.35, cut("bodyfall/bodyfall_metal_3", 0.8, 80, 6000)),
                                       (0.45, 0.3, cut("impacts/impact_glass_3", 1.1)), (0.75, 0.25, cut("impacts/impact_metal_2", 0.9, 300)),
                                       (0.95, 0.16, cut("impacts/impact_glass_2", 1.3)))),
    "glass.wav": (-23.9, glass),
    "heartbeat.wav": (-18.3, lambda: mix(0.52, (0.005, 1.0, cut("bodyfall/bodyfall_soft_2", 0.55, 30, 110, secs=0.16, decay=0.05)),
                                         (0.255, 0.6, cut("bodyfall/bodyfall_soft_2", 0.68, 35, 130, secs=0.14, decay=0.04)))),
    "punch.wav": (-15.3, lambda: mix(0.26, (0, 0.8, cut("impacts/impact_body_1", 0.9)), (0, 1.0, cut("bodyfall/bodyfall_soft_2", 0.9, 40, 900, decay=0.06)),
                                     (0, 0.35, cut("bat", 0.8, 200, 3000, decay=0.03)))),
    "splash.wav": (-23.0, splash),
    "steps/step_grass_4.wav": (-21.6, lambda: mix(0.42, (0, 1.0, cut("steps/step_grass_2", 1.08, 150, start=0.02, secs=0.2)),
                                                  (0.13, 0.7, cut("steps/step_grass_3", 0.94, 200, start=0.24, secs=0.24)))),
}
for _i in range(6):
    MAKE["steps/step_pavement_%d.wav" % (_i + 1)] = (-27.5, lambda k=_i: pavement(k))
    MAKE["steps/step_stone_%d.wav" % (_i + 1)] = (-26.4, lambda k=_i: stone(k))
    MAKE["steps/step_tiles_%d.wav" % (_i + 1)] = (-24.8, lambda k=_i: tiles(k))


def main():
    for name in sys.argv[1:] or MAKE:
        want, make = MAKE[name]
        y = level(make(), want)
        with wave.open(os.path.join(BASE, name), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes((y * 32767).astype("<i2").tobytes())
        print("wrote mods/base/sounds/%s: %.2f s, loud %.1f, peak %.1f dBFS" % (name, len(y) / RATE, loud(y), 20 * np.log10(np.abs(y).max())))


if __name__ == "__main__":
    main()
