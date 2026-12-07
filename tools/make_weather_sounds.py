"""Writes the weather's nine stand-in sounds into mods/base/sounds/ (Ada's design, Iteration 287,
Part 9; built in WS6).

Synthetic stand-ins, made for the game. Replace any of them with a recording of the same name
(mono or stereo, 16-bit .wav, or an .ogg of the same name with the data's name changed in
mods/base/weather/sound.json) and the game uses it: core/weather_sound.gd loads each through
Mods.sound and loops the beds itself, so no .import setting is needed for that.

  rain_light.wav    8 s loop: drizzle on paving. Thin noise from 2 to 9 kHz, with single drops
                    (short rings from 2.5 to 6 kHz, about twelve a second).
  rain_heavy.wav    8 s loop: hard rain in the open. Noise from 400 Hz to 10 kHz, with a low body
                    of splatter (bursts of noise under 400 Hz, about forty a second).
  rain_roof.wav     8 s loop: rain heard from under a roof. A drumming from 150 to 600 Hz (dense
                    soft knocks), little above 1.2 kHz.
  rain_tin.wav      6 s loop: rain on tin, and on a car's roof. Dense short rings from 1 to 4 kHz.
  wind.wav         12 s loop: noise through a resonant band that wanders from 300 to 900 Hz, with
                    gusts of 4 dB every 3 to 10 s.
  tyres_wet.wav     4 s loop: a car on a wet road. A hiss from 2 to 8 kHz.
  thunder_near.wav  4 s: a crack and its roll.
  thunder_mid.wav   6 s: the roll.
  thunder_far.wav   8 s: a rumble, nothing above 300 Hz.

Run:  python3 tools/make_weather_sounds.py

The house form: plain Python (no numpy), mono, 44.1 kHz, 16-bit, peak -6 dBFS. A noise bed is
made 250 ms long and its tail crossfaded into its head at equal power (cos and sin: a straight
crossfade of noise dips 3 dB at the join, and the ear finds it); events (drops, knocks, rings,
gusts) are laid round the loop, one in each even slot of time, so one that crosses the end comes back at the start. The joins are
measured by tools/sounds.py (S6). Seeded: the same files every run.
"""
import array
import math
import os
import random
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "sounds")
RATE = 44100
FADE = int(0.25 * RATE)
PEAK = 10 ** (-6 / 20)
TAU = 2 * math.pi


class OnePole:
    """A one-pole low-pass at `hz`."""

    def __init__(self, hz):
        self.a = math.exp(-TAU * hz / RATE)
        self.b = 1 - self.a
        self.y = 0.0

    def __call__(self, x):
        self.y = self.b * x + self.a * self.y
        return self.y


def band_noise(rng, n, lo, hi, poles=2):
    """n samples of white noise high-passed at lo and low-passed at hi (each `poles` one-poles)."""
    lows = [OnePole(hi) for _ in range(poles)]
    highs = [OnePole(lo) for _ in range(poles)]
    u = rng.uniform
    out = [0.0] * n
    for i in range(n):
        x = u(-1, 1)
        for f in highs:
            x = x - f(x)
        for f in lows:
            x = f(x)
        out[i] = x
    return out


def lowpass(samples, hz, poles=1):
    for _ in range(poles):
        f = OnePole(hz)
        samples = [f(x) for x in samples]
    return samples


def norm(samples, to=1.0):
    top = max(abs(s) for s in samples) or 1.0
    k = to / top
    return [s * k for s in samples]


def loop(samples, n):
    """Equal-power crossfade of the FADE samples past n into the first FADE; keep n."""
    out = samples[:n]
    for i in range(FADE):
        t = (i + 0.5) / FADE
        out[i] = samples[n + i] * math.cos(t * math.pi / 2) + samples[i] * math.sin(t * math.pi / 2)
    return out


def spot(rng, k, count, n):
    """The k-th of `count` events round a loop of n samples: one in each of `count` even slots, at
    random within it (rain is even: a clump at the join would read as a fault in the join)."""
    return int((k + rng.random()) * n / count) % n


def ring(buf, at, hz, decay, amp, wrap=True):
    """A damped sine laid into buf from sample `at` (round the loop if wrap)."""
    n = len(buf)
    length = int(RATE * decay * 6)
    w = TAU * hz / RATE
    k = 1.0 / (RATE * decay)
    for j in range(length):
        i = at + j
        if i >= n:
            if not wrap:
                break
            i %= n
        buf[i] += amp * math.exp(-j * k) * math.sin(w * j)


def burst(buf, at, length, amp, rng, filt=None, wrap=True):
    """A short burst of noise with a fast attack and an exponential fall, through `filt`."""
    n = len(buf)
    for j in range(length):
        i = at + j
        if i >= n:
            if not wrap:
                break
            i %= n
        env = min(1.0, j / (0.002 * RATE)) * math.exp(-4.0 * j / length)
        x = rng.uniform(-1, 1)
        buf[i] += amp * env * (filt(x) if filt else x)


def write(name, samples):
    path = os.path.join(OUT, name)
    top = max(abs(s) for s in samples) or 1.0
    k = 32767 * PEAK / top
    data = array.array("h", (int(round(s * k)) for s in samples))
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data.tobytes())
    imp = path + ".import"
    if not os.path.exists(imp):
        # Godot fills in the rest of this file when it imports (the game reads the .wav itself).
        with open(imp, "w", newline="\n") as f:
            f.write('[remap]\n\nimporter="wav"\ntype="AudioStreamWAV"\n\n[params]\n\nforce/8_bit=false\nforce/mono=false\n'
                    'force/max_rate=false\nforce/max_rate_hz=44100\nedit/trim=false\nedit/normalize=false\n'
                    'edit/loop_mode=%d\nedit/loop_begin=0\nedit/loop_end=-1\ncompress/mode=2\n' % (0 if name.startswith("thunder") else 2))
    print("WEATHERSOUND %s: %.3f s, %d samples" % (name, len(samples) / RATE, len(samples)))


def rain_light(rng):
    n = 8 * RATE
    bed = loop(band_noise(rng, n + FADE, 2000, 9000), n)
    bed = norm(bed, 0.35)
    drops = [0.0] * n
    for k in range(12 * 8):
        ring(drops, spot(rng, k, 12 * 8, n), rng.uniform(2500, 6000), rng.uniform(0.004, 0.012), rng.uniform(0.2, 0.6))
    return [a + b for a, b in zip(bed, drops)]


def rain_heavy(rng):
    n = 8 * RATE
    bed = norm(loop(band_noise(rng, n + FADE, 400, 10000), n), 0.6)
    body = [0.0] * n
    for k in range(40 * 8):
        burst(body, spot(rng, k, 40 * 8, n), int(rng.uniform(0.01, 0.04) * RATE), rng.uniform(0.3, 1.0), rng)
    body = norm(lowpass(body, 400, 2), 0.35)
    return [a + b for a, b in zip(bed, body)]


def rain_roof(rng):
    n = 8 * RATE
    knocks = [0.0] * n
    for k in range(90 * 8):
        ring(knocks, spot(rng, k, 90 * 8, n), rng.uniform(150, 600), rng.uniform(0.008, 0.02), rng.uniform(0.2, 1.0))
    knocks = norm(knocks, 0.8)
    under = norm(loop(band_noise(rng, n + FADE, 150, 600), n), 0.25)
    mix = [a + b for a, b in zip(knocks, under)]
    # little above 1.2 kHz: two more poles there, run twice round the loop so the filter's state
    # at the end meets the start
    f1, f2 = OnePole(1200), OnePole(1200)
    for x in mix:
        f2(f1(x))
    return [f2(f1(x)) for x in mix]


def rain_tin(rng):
    n = 6 * RATE
    rings = [0.0] * n
    for k in range(160 * 6):
        ring(rings, spot(rng, k, 160 * 6, n), rng.uniform(1000, 4000), rng.uniform(0.006, 0.02), rng.uniform(0.2, 1.0))
    hiss = norm(loop(band_noise(rng, n + FADE, 1000, 5000), n), 0.15)
    return [a + b for a, b in zip(norm(rings), hiss)]


def wind(rng):
    n = 12 * RATE
    m = n + FADE
    # a resonant band (a state-variable filter) whose middle wanders from 300 to 900 Hz
    low = band = 0.0
    q = 0.35
    out = [0.0] * m
    u = rng.uniform
    p1, p2 = rng.uniform(0, TAU), rng.uniform(0, TAU)
    for i in range(m):
        t = i / RATE
        mid = 600 + 300 * (0.6 * math.sin(TAU * t / 12.0 + p1) + 0.4 * math.sin(TAU * t / 4.0 + p2))
        f = 2 * math.sin(math.pi * mid / RATE)
        x = u(-1, 1)
        high = x - low - q * band
        band += f * high
        low += f * band
        out[i] = band
    bed = loop(out, n)
    # gusts of 4 dB, 3 to 10 s apart, round the loop (each a smooth swell of about 2 s)
    # (none within 1.5 s of the join, so its measure, tools/sounds.py S6, reads the join and not a gust)
    gain = [1.0] * n
    at = rng.uniform(3, 5)
    while at < 12:
        c = int(at * RATE)
        width = int(rng.uniform(1.5, 2.5) * RATE)
        top = 10 ** (4 / 20) - 1
        for j in range(-width, width):
            gain[(c + j) % n] += top * 0.5 * (1 + math.cos(math.pi * j / width))
        at += rng.uniform(3, 10)
        if at > 12 - 3.5:
            break
    return [a * g for a, g in zip(bed, gain)]


def tyres_wet(rng):
    n = 4 * RATE
    bed = loop(band_noise(rng, n + FADE, 2000, 8000), n)
    wob = [1 + 0.15 * math.cos(TAU * 2 * i / n) - 0.1 * math.cos(TAU * 5 * i / n) for i in range(n)]   # (flat at the join)
    return [a * g for a, g in zip(bed, wob)]


def rumble(rng, n, hz, poles, swells, attack, fall):
    """Low noise, swelling at random, rising over `attack` s and falling away over the length."""
    base = lowpass([rng.uniform(-1, 1) for _ in range(n)], hz, poles)
    env = [0.0] * n
    for _ in range(swells):
        c = rng.uniform(0.0, 0.7) * n
        w = rng.uniform(0.15, 0.6) * RATE
        a = rng.uniform(0.4, 1.0)
        lo, hi = max(0, int(c - 3 * w)), min(n, int(c + 3 * w))
        for i in range(lo, hi):
            env[i] += a * math.exp(-((i - c) / w) ** 2)
    out = []
    for i in range(n):
        t = i / RATE
        shape = min(1.0, t / attack) * math.exp(-fall * i / n)
        out.append(base[i] * (0.4 + env[i]) * shape)
    return out


def thunder_near(rng):
    n = 4 * RATE
    crack = [0.0] * n
    hp = OnePole(800)
    for _ in range(6):
        burst(crack, int(rng.uniform(0.0, 0.08) * RATE), int(rng.uniform(0.03, 0.09) * RATE), rng.uniform(0.6, 1.0), rng,
              filt=lambda x: x - hp(x), wrap=False)
    roll = norm(rumble(rng, n, 1500, 2, 10, 0.08, 3.5), 0.8)
    out = [a + b for a, b in zip(norm(crack), roll)]
    tail = int(0.3 * RATE)
    for j in range(tail):
        out[n - tail + j] *= 0.5 * (1 + math.cos(math.pi * j / tail))
    return out


def thunder_mid(rng):
    n = 6 * RATE
    out = rumble(rng, n, 900, 2, 12, 0.35, 3.0)
    tail = int(0.5 * RATE)
    for j in range(tail):
        out[n - tail + j] *= 0.5 * (1 + math.cos(math.pi * j / tail))
    return out


def thunder_far(rng):
    n = 8 * RATE
    out = rumble(rng, n, 180, 4, 10, 0.8, 2.5)      # four poles at 180 Hz: nothing above 300 Hz to speak of
    tail = int(0.8 * RATE)
    for j in range(tail):
        out[n - tail + j] *= 0.5 * (1 + math.cos(math.pi * j / tail))
    return out


MAKERS = [("rain_light.wav", rain_light), ("rain_heavy.wav", rain_heavy), ("rain_roof.wav", rain_roof),
          ("rain_tin.wav", rain_tin), ("wind.wav", wind), ("tyres_wet.wav", tyres_wet),
          ("thunder_near.wav", thunder_near), ("thunder_mid.wav", thunder_mid), ("thunder_far.wav", thunder_far)]


def main():
    for i, (name, make) in enumerate(MAKERS):
        write(name, make(random.Random(2870 + i)))


if __name__ == "__main__":
    main()
