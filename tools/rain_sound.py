#!/usr/bin/env python3
"""Check: the rain sounds like rain, not "diamonds falling" (item 215; walaby, an audio engineer,
playing, 2026-12-07: "I don't care for that rain sound. It sounds like diamonds falling").

A rain bed is mostly a broadband wash, pink-ish, rolled off above about 8 kHz, with soft low-mid
patter; distinct drops only near the listener and on surfaces, duller and lower; the same under
cover as a muffled roof drum. This measures the four rain beds that tools/make_weather_sounds.py
writes (or the recordings that replace them) and the level they are heard at in the game.

Per file (mono floats, 16-bit .wav read by Python):
  octaves   the energy in each octave band, 125 Hz to 16 kHz, dB under the file's total
  over8k    the energy above 8 kHz, dB under the total (pink noise from 20 Hz to 20 kHz: -8.8)
  centroid  the spectral centroid, Hz (the power spectrum's middle of mass)
  sub       the energy under 20 Hz (DC and drift, which a speaker cannot play and a limiter
            still counts), dB under the total
  glint     how far bright transients stand out: the band 2.5 to 12 kHz in 3 ms frames, the 99.5th
            percentile frame's power over the median frame's, dB. A wash reads 3 to 5 dB; a bed
            of glassy rings (short high sines laid over thin noise) reads 10 and more.

The rules (R0 to R4):
  R0 no DC       sub at most -30 dB in every bed
  R1 rolled off  the open beds (light, heavy): over8k at most -14 dB; a surface (roof, tin): -24
  R2 dull        centroid: the open beds at most 2500 Hz, a surface at most 1200 Hz
  R3 no glass    glint at most 9 dB in every bed
  R4 the mix     heard as tools/sounds.py hears it (K-weighted loudness + the data's gain + the
                 Foley bus as shipped; the beds are flat): the storm in the open at least 3 dB under
                 your car's engine (tools/sounds.py's case), and in a car in a storm (the tin bed
                 and the open bed in_car_db down, summed in power) at least 3 dB under the car
                 radio's loudest song; and the storm at least 8 dB over drizzle (denser and louder:
                 the open bed at each state's rain, by rain_db, rain_law_db and the crossfade of
                 core/weather_sound.gd) (the radio's song read from docs/sounds.md, which tools/sounds.py --write keeps;
                 reported and not judged if the row is not there)

    python3 tools/rain_sound.py [--break=glass|level]
        --break=glass  lays a ring of 4.5 kHz every 80 ms over the light bed, as the old one had
        --break=dc     adds 0.05 of DC to the heavy bed
        --break=level  hears the beds 15 dB louder
Ends RAIN_SOUND: PASS or RAIN_SOUND: FAIL.
"""
import json
import math
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sounds  # noqa: E402  (the house meter and the mix's model)

ROOT = sounds.ROOT
BEDS = {"light": "open", "heavy": "open", "roof": "surface", "tin": "surface"}
OVER8K_MAX = {"open": -14.0, "surface": -24.0}
CENTROID_MAX = {"open": 2500.0, "surface": 1200.0}
GLINT_MAX = 9.0
SUB_MAX = -30.0
UNDER_ENGINE = 3.0
UNDER_RADIO = 3.0
OVER_DRIZZLE = 8.0


def read(path):
    got = sounds.read_wav16(path)
    if got is None:
        raise SystemExit("RAIN_SOUND: FAIL (%s is not a 16-bit .wav this tool can read)" % path)
    a, ch, rate = got
    x = np.frombuffer(a.tobytes(), dtype=np.int16).astype(np.float64) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return x, rate


def spectrum(x, rate):
    """Welch's power spectrum: 4096-point Hann frames, half overlapped."""
    n = 4096
    win = np.hanning(n)
    frames = [x[i:i + n] * win for i in range(0, len(x) - n, n // 2)]
    p = np.mean([np.abs(np.fft.rfft(f)) ** 2 for f in frames], axis=0)
    return np.fft.rfftfreq(n, 1.0 / rate), p


def band(x, rate, lo, hi):
    f = np.fft.rfft(x)
    hz = np.fft.rfftfreq(len(x), 1.0 / rate)
    f[(hz < lo) | (hz > hi)] = 0
    return np.fft.irfft(f, len(x))


def measure(x, rate):
    hz, p = spectrum(x, rate)
    total = p[hz >= 20].sum()
    sub = 10 * math.log10(max(p[hz < 20].sum(), 1e-30) / total)
    db = lambda e: 10 * math.log10(max(e, 1e-30) / total)
    octaves = {}
    for c in (125, 250, 500, 1000, 2000, 4000, 8000, 16000):
        octaves[c] = db(p[(hz >= c / math.sqrt(2)) & (hz < c * math.sqrt(2))].sum())
    hi = band(x, rate, 2500, 12000)
    k = int(0.003 * rate)
    fr = (hi[: len(hi) // k * k].reshape(-1, k) ** 2).mean(axis=1)
    glint = 10 * math.log10(np.percentile(fr, 99.5) / max(np.median(fr), 1e-30))
    return {"octaves": octaves, "over8k": db(p[hz >= 8000].sum()), "centroid": float((hz * p).sum() / p.sum()),
            "glint": glint, "sub": sub, "loud": sounds.kloud(list(x), rate)}


def table_row(what):
    """The heard level (the last column) of the row of docs/sounds.md's mix whose 'what' is `what`."""
    try:
        with open(os.path.join(ROOT, "docs/sounds.md")) as fh:
            for line in fh:
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) >= 9 and cells[1] == what:
                    return float(cells[-1])
    except (OSError, ValueError):
        pass
    return None


def main():
    broken = {a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")}
    conf = json.load(open(os.path.join(ROOT, "mods/base/weather/sound.json")))
    faults = []
    got = {}
    for b, kind in BEDS.items():
        path = "mods/base/" + conf["files"][b]
        x, rate = read(path)
        if b == "light" and "glass" in broken:
            x = x.copy()
            t = np.arange(int(0.03 * rate)) / rate
            ping = 0.4 * np.exp(-t / 0.006) * np.sin(2 * math.pi * 4500 * t)
            for at in range(0, len(x) - len(ping), int(0.08 * rate)):
                x[at:at + len(ping)] += ping
        if b == "heavy" and "dc" in broken:
            x = x + 0.05
        m = got[b] = measure(x, rate)
        oct_s = " ".join("%s %.0f" % (("%dk" % (c // 1000)) if c >= 1000 else c, v) for c, v in m["octaves"].items())
        ok1 = m["over8k"] <= OVER8K_MAX[kind]
        ok2 = m["centroid"] <= CENTROID_MAX[kind]
        ok3 = m["glint"] <= GLINT_MAX
        ok0 = m["sub"] <= SUB_MAX
        print("RAIN %-6s %s: over 8 kHz %.1f dB (%s at most), centroid %.0f Hz (%s), glint %.1f dB (%s), under 20 Hz %.1f dB, loudness %.1f LUFS; octaves %s" % (
            b, path, m["over8k"], OVER8K_MAX[kind], m["centroid"], CENTROID_MAX[kind], m["glint"], GLINT_MAX, m["sub"], m["loud"], oct_s))
        for ok, rule in ((ok0, "R0 no DC"), (ok1, "R1 rolled off"), (ok2, "R2 dull"), (ok3, "R3 no glass")):
            if not ok:
                faults.append("%s: %s" % (rule, b))

    # R4: the mix, as tools/sounds.py models it
    foley = sounds.bus_levels()["Foley"] + (15.0 if "level" in broken else 0.0)
    rain_db, in_car_db, tin_db = float(conf["rain_db"]), float(conf["in_car_db"]), float(conf["tin_db"])
    law = float(conf.get("rain_law_db", 10.0))
    psum = lambda *dbs: 10 * math.log10(sum(10 ** (d / 10) for d in dbs if d > -200))
    ldb = lambda v: 20 * math.log10(v) if v > 1e-9 else -999.0

    def open_at(rain):
        """the open bed in the open, as core/weather_sound.gd's bed_db sets light and heavy"""
        return psum(got["light"]["loud"] + ldb(math.cos(rain * math.pi / 2)),
                    got["heavy"]["loud"] + ldb(math.sin(rain * math.pi / 2))) + rain_db + law * math.log10(rain) + foley

    states = json.load(open(os.path.join(ROOT, "mods/base/weather/states.json")))["states"]
    by = {k: float(states[k].get("rain", 0.0)) for k in ("drizzle", "rain", "storm") if k in states}
    heard = {k: open_at(r) for k, r in by.items()}
    storm_open = open_at(1.0)
    car_tin = got["tin"]["loud"] + tin_db + foley
    car_open = got["heavy"]["loud"] + rain_db + in_car_db + foley
    storm_car = psum(car_tin, car_open)
    drizzle = heard.get("drizzle", open_at(0.25))
    print("RAIN the open bed by the weather (heard): %s" % ", ".join("%s (rain %.2f) %.1f" % (k, by[k], heard[k]) for k in heard))
    car = next(c for c in sounds.mix_cases(None, None) if c[0] == "engine")
    ex, er = read(car[2])
    engine = sounds.heard_db(sounds.kloud(list(ex), er), car[3], sounds.bus_levels()[car[4]], car[5], car[6], car[7])
    radio = table_row("your car radio, its loudest song")
    print("RAIN mix (heard, LUFS before Master): drizzle in the open %.1f, a storm in the open %.1f, a storm in a car %.1f "
          "(the tin %.1f, the open bed %.1f); your car's engine %.1f; the car radio's loudest song %s" % (
              drizzle, storm_open, storm_car, car_tin, car_open, engine, "%.1f" % radio if radio is not None else "not in docs/sounds.md"))
    if storm_open > engine - UNDER_ENGINE:
        faults.append("R4 the mix: a storm in the open %.1f, not %.0f dB under the engine %.1f" % (storm_open, UNDER_ENGINE, engine))
    if storm_open < drizzle + OVER_DRIZZLE:
        faults.append("R4 the mix: a storm %.1f, not %.0f dB over drizzle %.1f" % (storm_open, OVER_DRIZZLE, drizzle))
    if radio is not None and storm_car > radio - UNDER_RADIO:
        faults.append("R4 the mix: a storm in a car %.1f, not %.0f dB under the radio %.1f" % (storm_car, UNDER_RADIO, radio))
    print("RAIN_SOUND: %s%s" % ("FAIL (" + "; ".join(faults) + ")" if faults else "PASS", "" if faults else " (4 beds)"))
    sys.exit(1 if faults else 0)


if __name__ == "__main__":
    main()
