"""Writes the weather's nine stand-in sounds into mods/base/sounds/ (Ada's design, Iteration 287,
Part 9; built in WS6).

Synthetic stand-ins, made for the game. Replace any of them with a recording of the same name
(mono or stereo, 16-bit .wav, or an .ogg of the same name with the data's name changed in
mods/base/weather/sound.json) and the game uses it: core/weather_sound.gd loads each through
Mods.sound and loops the beds itself, so no .import setting is needed for that.

  rain_light.wav    8 s loop: drizzle. A soft pink wash from 120 Hz to 4 kHz, a sparse patter of
                    small dull drops (bursts of noise under 2.5 kHz, 45 a second) and a few nearer
                    ones (5 a second). No sine rings: those made the first bed "diamonds falling"
                    (walaby, item 215).
  rain_heavy.wav    8 s loop: hard rain in the open. A dense pink wash from 80 Hz to 6 kHz, a
                    patter of 200 drops a second under 2 kHz, nearer drops and a low body of
                    splatter (bursts of noise under 400 Hz, about forty a second).
  rain_roof.wav     8 s loop: rain heard from under a roof. A drumming from 150 to 600 Hz (dense
                    soft knocks), little above 1.2 kHz.
  rain_tin.wav      6 s loop: rain on tin, and on a car's roof. The panel drummed: dense knocks of
                    noise from 250 to 900 Hz over a dull wash under 2 kHz.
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
measured by tools/sounds.py (S6); the rain beds' spectrum, transients and level in the mix by
tools/rain_sound.py. Every rain bed is high-passed at 30 Hz round its loop (no DC). Seeded: the same files every run.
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
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sounds as S      # (a recording is left alone: mods/base/sounds/recordings.json)
    rel = "mods/base/sounds/" + name
    if rel in S.recordings():
        print("kept %s: a recording (mods/base/sounds/recordings.json)" % rel)
        return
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


def pink(rng, n):
    """n samples of pink noise (Paul Kellet's three-pole economy filter on white: within 0.5 dB of
    -3 dB an octave from 40 Hz to 15 kHz)."""
    b0 = b1 = b2 = 0.0
    u = rng.uniform
    out = [0.0] * n
    for i in range(n):
        w = u(-1, 1)
        b0 = 0.99765 * b0 + w * 0.0990460
        b1 = 0.96300 * b1 + w * 0.2965164
        b2 = 0.57000 * b2 + w * 1.0526913
        out[i] = b0 + b1 + b2 + w * 0.1848
    return out


def wash(rng, n, lo, hi, poles=2):
    """A loop of n samples of pink noise high-passed at lo and low-passed at hi (`poles` one-poles each)."""
    x = pink(rng, n + FADE)
    for _ in range(poles):
        hp = OnePole(lo)
        x = [v - hp(v) for v in x]
    return loop(lowpass(x, hi, poles), n)


def drop(buf, at, length, amp, rng, lo, hi):
    """One drop: a short burst of noise high-passed at lo and low-passed twice at hi, a soft attack
    (1.5 ms: no click) and an exponential fall over `length` samples, laid round the loop. Noise,
    never a sine: rings of high sines over thin noise were what made the old bed sound like glass."""
    hp, l1, l2 = OnePole(lo), OnePole(hi), OnePole(hi)
    n = len(buf)
    att = 0.0015 * RATE
    for j in range(length):
        x = rng.uniform(-1, 1)
        x = l2(l1(x - hp(x)))
        buf[(at + j) % n] += amp * x * min(1.0, j / att) * math.exp(-5.0 * j / length)


def dc_block(samples, hz=30.0, poles=2):
    """High-passed at hz (`poles` one-poles), each filter run once round the loop before the pass that
    is kept, so its state at the end meets the start and the join stays clean. Short bursts of noise
    and damped low sines carry DC and drift under 20 Hz (tools/rain_sound.py, R0); this takes it out."""
    for _ in range(poles):
        f = OnePole(hz)
        for x in samples:
            f(x)
        samples = [x - f(x) for x in samples]
    return samples


def patter(rng, n, per_s, lo, hi, ms, amps):
    """`per_s` drops a second round a loop of n samples, each with its own band (lo and hi are
    ranges, Hz), length (ms) and level (amps, squared: many soft drops, few loud)."""
    buf = [0.0] * n
    count = int(per_s * n / RATE)
    for k in range(count):
        drop(buf, spot(rng, k, count, n), int(rng.uniform(*ms) * RATE / 1000), rng.uniform(*amps) ** 2, rng,
             rng.uniform(*lo), rng.uniform(*hi))
    return buf


def rain_light(rng):
    """Drizzle (item 215): a soft pink wash rolled off above 4 kHz, a sparse patter of small dull
    drops (under 2.5 kHz) and a few nearer ones, a little louder."""
    n = 8 * RATE
    bed = norm(wash(rng, n, 120, 4000), 0.55)
    small = norm(patter(rng, n, 45, (250, 600), (1200, 2500), (4, 12), (0.3, 1.0)), 0.35)
    near = norm(patter(rng, n, 5, (300, 700), (1500, 3000), (12, 30), (0.5, 1.0)), 0.4)
    return dc_block([a + b + c for a, b, c in zip(bed, small, near)])


def rain_heavy(rng):
    """Hard rain in the open (item 215): a dense pink wash rolled off above 6 kHz, a dense patter
    (two hundred drops a second, under 2 kHz), splatter under 400 Hz and nearer drops."""
    n = 8 * RATE
    bed = norm(wash(rng, n, 80, 6000), 0.7)
    dense = norm(patter(rng, n, 200, (150, 400), (900, 2000), (5, 15), (0.3, 1.0)), 0.3)
    near = norm(patter(rng, n, 14, (200, 500), (1200, 2500), (15, 35), (0.5, 1.0)), 0.3)
    body = [0.0] * n
    for k in range(40 * 8):
        burst(body, spot(rng, k, 40 * 8, n), int(rng.uniform(0.01, 0.04) * RATE), rng.uniform(0.3, 1.0), rng)
    body = norm(lowpass(body, 400, 2), 0.3)
    return dc_block([a + b + c + d for a, b, c, d in zip(bed, dense, near, body)])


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
    return dc_block([f2(f1(x)) for x in mix])


def rain_tin(rng):
    """Rain on tin and on a car's roof (item 215): the panel drummed (dense knocks of noise from
    250 to 900 Hz, 8 to 25 ms each) over a dull wash under 2 kHz; nothing glassy."""
    n = 6 * RATE
    knocks = norm(patter(rng, n, 160, (250, 500), (500, 900), (8, 25), (0.3, 1.0)), 0.8)
    under = norm(wash(rng, n, 150, 2000), 0.3)
    return dc_block([a + b for a, b in zip(knocks, under)])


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
