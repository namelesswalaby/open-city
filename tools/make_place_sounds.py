"""Writes the places' ambience beds into mods/base/sounds/ (pool P50, "the sound of each place").

Synthetic stand-ins, made for the game: one loop per place, every layer of the place mixed into
it. Replace any of them with a recording of the same name (mono, 22.05 to 48 kHz, 16-bit .wav,
or .ogg) and the game uses it; the file that names it, its level and its range is the place's
file in mods/base/ambience/ (core/place_sound.gd reads them). All play on the "Ambience" bus
(Options: "Ambience"), flat, faded by the listener's distance from the place.

  place_mill.wav    8.000 s: the mill race (water running fast in a stone channel: broadband
                    noise 250 Hz to 4 kHz with a slow 0.25 Hz swell and a 120 Hz gurgle under
                    it), the drive belt's slap (a dry knock twice a second, 16 a loop, a little
                    uneven in level) and the frame's creak (a rough 170 to 210 Hz tone, twice
                    in the loop, 0.6 s each). The wheel and the stones are the mill's own placed
                    sounds (mill_wheel.wav, mill_stones.wav); this is the yard round them.
  place_quarry.wav  8.000 s: the crusher far off (brown noise under 180 Hz thudding 1.5 times a
                    second, 12 a loop), wind in the pit (a resonant band wandering 250 to 700 Hz)
                    and a bird (two short calls, each three falling chirps from 4.2 to 3.1 kHz).
  place_metro.wav   8.000 s: a platform under the land: the hall's hum (50 Hz mains and its
                    second and third harmonics, under a faint air-handling hiss), a train far
                    down the tunnel (a low rumble swelling from 2 s to 6 s), and footsteps
                    crossing the hall (a heel's click every 0.55 s for 2.2 s, each with a
                    1.4 s low-passed noise tail: the hall's reverb, baked in).
  place_pub.wav     8.000 s: people talking inside (speech-band noise, 250 Hz to 1.8 kHz, its
                    level moving at a syllable's rate, 3 to 6 Hz, in four overlapping voices),
                    a glass set down now and then (rings at 2.6 and 3.9 kHz, 5 in the loop),
                    heard through the walls (all of it low-passed at 3 kHz).
  place_chapel.wav  8.000 s: the stillness round a stone chapel (a soft low wind, 80 to 400 Hz),
                    a single bell's strike (partials at 0.5, 1, 1.2, 1.5 and 2 times 392 Hz,
                    a 1.6 s decay, struck at 1.5 s) and pigeons cooing on the roof (a 380 Hz
                    warble, three coos).
  place_farm.wav    8.000 s: wind in the grass (band noise 600 Hz to 5 kHz, a slow swell), hens
                    clucking (short 700 to 950 Hz pulses in little runs), one cow's low call
                    (a 110 Hz buzz through a 500 Hz formant, 1.4 s, at 3.5 s) and a far
                    songbird (quick 2.8 to 4.5 kHz trills).

Run:  python3 tools/make_place_sounds.py

Plain Python (no numpy). Every loop is made 250 ms long and its tail crossfaded into its head at
equal power (cos and sin), as the weather's beds are, so the end meets the start with no click
and no dip (a layer that turns a whole number of times in the loop, the metro's hum, is added after
the crossfade instead: summed with itself there it would rise 3 dB) (tools/sounds.py S6 measures it: the kind "place: bed" is in its JOINED). Every event
(a creak, a call, a step) lies well inside the loop, away from the join. Each file is set to an
RMS of -24 dBFS, its peak held no higher than -3 dBFS.
"""
import array
import math
import os
import random
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "sounds")
RATE = 22050
FADE = int(0.25 * RATE)
LOOP_S = 8.0
N = int(LOOP_S * RATE)
M = N + FADE


def set_rate(rate):
    """Make every later sound at this rate (a sound script calls it before it imports RATE, N, M)."""
    global RATE, FADE, N, M
    RATE = rate
    FADE = int(0.25 * RATE)
    N = int(LOOP_S * RATE)
    M = N + FADE
RMS_DB = -24.0
PEAK_DB = -3.0
TAU = 2 * math.pi


class OnePole:
    def __init__(self, hz):
        self.a = math.exp(-TAU * hz / RATE)
        self.b = 1 - self.a
        self.y = 0.0

    def __call__(self, x):
        self.y = self.b * x + self.a * self.y
        return self.y


def band_noise(rng, n, lo, hi, poles=2):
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
    return [s * to / top for s in samples]


def loop(samples):
    """Equal-power crossfade of the FADE samples past N into the first FADE; keep N."""
    out = samples[:N]
    for i in range(FADE):
        t = (i + 0.5) / FADE
        out[i] = samples[N + i] * math.cos(t * math.pi / 2) + samples[i] * math.sin(t * math.pi / 2)
    return out


def periodic(i, cycles):
    """A phase that turns a whole number of times in the loop (so it meets itself at the join)."""
    return TAU * cycles * i / N


def add(buf, at_s, part):
    """Lay `part` into buf from at_s seconds (no wrap: events stay inside the loop)."""
    at = int(at_s * RATE)
    for j, x in enumerate(part):
        if at + j < len(buf):
            buf[at + j] += x


def ring(hz, decay, amp, length_s=None):
    n = int(RATE * (length_s if length_s else decay * 6))
    w = TAU * hz / RATE
    k = 1.0 / (RATE * decay)
    return [amp * math.exp(-j * k) * math.sin(w * j) for j in range(n)]


def burst(rng, length_s, amp, lo=None, hi=None, fall=4.0):
    n = int(length_s * RATE)
    hp = OnePole(lo) if lo else None
    lp = OnePole(hi) if hi else None
    out = []
    for j in range(n):
        x = rng.uniform(-1, 1)
        if hp:
            x = x - hp(x)
        if lp:
            x = lp(x)
        env = min(1.0, j / (0.002 * RATE)) * math.exp(-fall * j / n)
        out.append(amp * env * x)
    return out


def tone(hz_of, length_s, amp, env_of, rough=0.0, rng=None):
    """A tone whose pitch (hz_of(t)) and level (env_of(t), t from 0 to 1) move over its length."""
    n = int(length_s * RATE)
    ph = 0.0
    out = []
    for j in range(n):
        t = j / n
        ph += TAU * hz_of(t) / RATE
        x = math.sin(ph)
        if rough and rng:
            x = x * (1 - rough) + rough * x * rng.uniform(0.0, 2.0)
        out.append(amp * env_of(t) * x)
    return out


def hann(t):
    return 0.5 - 0.5 * math.cos(TAU * t)


def mill(rng):
    race = band_noise(rng, M, 250, 4000)
    race = norm(race)
    gurgle = norm(lowpass([rng.uniform(-1, 1) for _ in range(M)], 120, 2))
    bed = [0.6 * race[i] * (1 + 0.2 * math.sin(periodic(i, 2))) + 0.5 * gurgle[i] for i in range(M)]
    bed = loop(bed)
    for k in range(16):
        at = 0.45 + k * 0.5
        if at > LOOP_S - 0.5:
            break
        add(bed, at, burst(rng, 0.06, 0.9 * rng.uniform(0.7, 1.0), lo=300, hi=2500, fall=6.0))
    for at, hz in ((2.2, 190), (5.6, 175)):
        add(bed, at, tone(lambda t, h=hz: h + 25 * t, 0.6, 0.35, hann, rough=0.6, rng=rng))
    return bed


def quarry(rng):
    crush = norm(lowpass([rng.uniform(-1, 1) for _ in range(M)], 180, 2))
    thud = [0.55 + 0.45 * max(0.0, math.sin(periodic(i, 12))) ** 4 for i in range(M)]
    low = band = 0.0
    q = 0.35
    wind = [0.0] * M
    for i in range(M):
        mid = 450 + 200 * math.sin(periodic(i, 1) + 0.7) + 60 * math.sin(periodic(i, 3))
        f = 2 * math.sin(math.pi * mid / RATE)
        high = rng.uniform(-1, 1) - low - q * band
        band += f * high
        low += f * band
        wind[i] = band
    wind = norm(wind)
    bed = loop([0.7 * crush[i] * thud[i] + 0.35 * wind[i] for i in range(M)])
    for call in (1.8, 5.3):
        for c in range(3):
            add(bed, call + c * 0.16, tone(lambda t: 4200 - 1100 * t, 0.1, 0.25, hann))
    return bed


def metro(rng):
    hiss = norm(band_noise(rng, M, 800, 6000))
    hum = [0.5 * math.sin(periodic(i, 50 * LOOP_S)) + 0.25 * math.sin(periodic(i, 100 * LOOP_S))
           + 0.12 * math.sin(periodic(i, 150 * LOOP_S)) for i in range(N)]
    # (the hum turns a whole number of times in the loop, so it meets itself already: it is added
    # after the crossfade, which would sum it with itself at the join and lift it 3 dB there)
    hiss = loop([0.12 * h for h in hiss])
    bed = [hum[i] + hiss[i] for i in range(N)]
    rumble = norm(lowpass([rng.uniform(-1, 1) for _ in range(int(4 * RATE))], 140, 3))
    add(bed, 2.0, [0.9 * rumble[j] * hann(j / len(rumble)) for j in range(len(rumble))])
    for k in range(5):
        at = 0.9 + k * 0.55
        step = burst(rng, 0.03, 0.8, lo=900, hi=5000, fall=8.0)
        tail = burst(rng, 1.4, 0.18, lo=300, hi=2500, fall=5.0)
        add(bed, at, step)
        add(bed, at + 0.01, tail)
    return bed


def pub(rng):
    voices = [0.0] * M
    for v in range(4):
        speech = norm(band_noise(rng, M, 250, 1800))
        rate = rng.uniform(3.0, 6.0)
        p = rng.uniform(0, TAU)
        phrase = rng.uniform(0, TAU)
        for i in range(M):
            t = i / RATE
            syl = max(0.0, math.sin(TAU * rate * t + p)) ** 2
            ph = 0.5 + 0.5 * math.sin(periodic(i, 1 + v) + phrase)
            voices[i] += speech[i] * syl * (0.3 + 0.7 * ph)
    bed = loop(voices)
    for at in (1.1, 2.7, 4.0, 5.2, 6.6):
        add(bed, at, [a + b for a, b in zip(ring(2600 * rng.uniform(0.95, 1.05), 0.12, 0.6), ring(3900, 0.08, 0.4))])
    return lowpass(bed, 3000)


def chapel(rng):
    air = norm(band_noise(rng, M, 80, 400))
    bed = loop([0.4 * air[i] * (1 + 0.3 * math.sin(periodic(i, 1))) for i in range(M)])
    strike = [0.0] * int(RATE * 5.5)
    for mult, amp, dec in ((0.5, 0.5, 2.2), (1.0, 0.8, 1.6), (1.2, 0.4, 1.0), (1.5, 0.3, 0.8), (2.0, 0.25, 0.6)):
        r = ring(392 * mult, dec, amp, length_s=5.5)
        for j in range(len(strike)):
            strike[j] += r[j]
    fade = len(strike)
    add(bed, 1.5, [strike[j] * min(1.0, (fade - j) / (0.5 * RATE)) for j in range(fade)])
    for at in (2.4, 4.6, 6.1):
        add(bed, at, tone(lambda t: 380 + 40 * math.sin(TAU * 6 * t), 0.55, 0.2, hann))
    return bed


def farm(rng):
    grass = norm(band_noise(rng, M, 600, 5000))
    bed = loop([0.35 * grass[i] * (1 + 0.35 * math.sin(periodic(i, 1) + 1.2)) for i in range(M)])
    for run in (0.8, 2.6, 5.9):
        for c in range(rng.randint(3, 5)):
            hz = rng.uniform(700, 950)
            add(bed, run + c * 0.14, tone(lambda t, h=hz: h - 150 * t, 0.07, 0.35, hann, rough=0.3, rng=rng))
    n = int(1.4 * RATE)
    moo = [0.0] * n
    ph = 0.0
    form = OnePole(500)
    for j in range(n):
        t = j / n
        ph += TAU * (110 + 15 * math.sin(math.pi * t)) / RATE
        saw = 2 * ((ph / TAU) % 1.0) - 1
        moo[j] = form(saw) * hann(t)
    add(bed, 3.5, [0.9 * x for x in norm(moo)])
    for trill in (1.4, 6.6):
        for c in range(6):
            add(bed, trill + c * 0.07, tone(lambda t: 2800 + 1700 * t, 0.05, 0.12, hann))
    return bed


def write(name, samples):
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sounds as S      # (a recording is left alone: mods/base/sounds/recordings.json)
    rel = "mods/base/sounds/" + name
    if rel in S.recordings():
        print("kept %s: a recording (mods/base/sounds/recordings.json)" % rel)
        return
    path = os.path.join(OUT, name)
    rms = math.sqrt(sum(s * s for s in samples) / len(samples)) or 1.0
    k = 10 ** (RMS_DB / 20) / rms
    top = max(abs(s) for s in samples) * k
    if top > 10 ** (PEAK_DB / 20):
        k *= 10 ** (PEAK_DB / 20) / top
    data = array.array("h", (max(-32767, min(32767, int(round(s * k * 32767)))) for s in samples))
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data.tobytes())
    imp = path + ".import"
    if not os.path.exists(imp):
        with open(imp, "w", newline="\n") as f:
            f.write('[remap]\n\nimporter="wav"\ntype="AudioStreamWAV"\n\n[params]\n\nforce/8_bit=false\nforce/mono=false\n'
                    'force/max_rate=false\nforce/max_rate_hz=44100\nedit/trim=false\nedit/normalize=false\n'
                    'edit/loop_mode=2\nedit/loop_begin=0\nedit/loop_end=-1\ncompress/mode=2\n')
    print("PLACESOUND %s: %.3f s, %d samples" % (name, len(samples) / RATE, len(samples)))


MAKERS = [("place_mill.wav", mill), ("place_quarry.wav", quarry), ("place_metro.wav", metro),
          ("place_pub.wav", pub), ("place_chapel.wav", chapel), ("place_farm.wav", farm)]


def main():
    for i, (name, make) in enumerate(MAKERS):
        write(name, make(random.Random(5000 + i)))


if __name__ == "__main__":
    main()
