"""Writes the placeholder weapon sounds into mods/base/sounds/.

These are synthetic stand-ins (shaped noise plus a low thump) so the game is not silent.
Replace any of the .wav files with a real recording of the same name and the game uses it.
Run:  python tools/make_sounds.py            (all of them)
      python tools/make_sounds.py hurt.wav   (only the ones named)
"""
import math, os, random, struct, sys, wave

ONLY = sys.argv[1:]

RATE = 44100
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mods", "base", "sounds")


def render(seconds, crack, crack_decay, thump_hz, thump, thump_decay, tail, tail_decay, lowpass, seed):
    rng = random.Random(seed)
    n = int(RATE * seconds)
    out = []
    lp = 0.0
    for i in range(n):
        t = i / RATE
        noise = rng.uniform(-1.0, 1.0)
        lp += (noise - lp) * lowpass          # one-pole low-pass for the body of the sound
        s = crack * noise * math.exp(-t * crack_decay)
        s += tail * lp * math.exp(-t * tail_decay)
        hz = thump_hz * (1.0 + 1.5 * math.exp(-t * 60.0))     # pitch drops quickly, like a kick
        s += thump * math.sin(2.0 * math.pi * hz * t) * math.exp(-t * thump_decay)
        out.append(s)
    peak = max(abs(s) for s in out) or 1.0
    fade = int(RATE * 0.005)
    frames = bytearray()
    for i, s in enumerate(out):
        g = 0.89 / peak
        if i > n - fade:
            g *= (n - i) / fade
        frames += struct.pack("<h", int(max(-1.0, min(1.0, s * g)) * 32767))
    return bytes(frames)


def grunt(seconds, hz_from, hz_to, formants, breath, thud, seed, peak_db=-3.0):
    """A short voiced "uh": a buzz that falls in pitch, shaped by a few mouth resonances
    (formants: [centre Hz, width Hz, level]), with some breath and a dull body thud under it."""
    rng = random.Random(seed)
    n = int(RATE * seconds)
    out = []
    phase = 0.0
    lp = 0.0
    for i in range(n):
        t = i / RATE
        x = t / seconds
        hz = hz_from + (hz_to - hz_from) * x
        phase += hz / RATE
        env = min(1.0, t / 0.012) * math.exp(-x * 3.2)        # 12 ms in, then dying away
        s = 0.0
        k = 1
        while hz * k < 3500.0:
            f = hz * k
            g = sum(level / (1.0 + ((f - centre) / width) ** 2) for centre, width, level in formants)
            s += g / k * math.sin(2.0 * math.pi * phase * k)
            k += 1
        lp += (rng.uniform(-1.0, 1.0) - lp) * 0.2
        s = s * env + breath * lp * env
        s += thud * math.sin(2.0 * math.pi * 75.0 * (1.0 + 1.2 * math.exp(-t * 70.0)) * t) * math.exp(-t * 30.0)
        out.append(s)
    peak = max(abs(s) for s in out) or 1.0
    g = 10.0 ** (peak_db / 20.0) / peak
    fade = int(RATE * 0.01)
    frames = bytearray()
    for i, s in enumerate(out):
        a = g * ((n - i) / fade if i > n - fade else 1.0)
        frames += struct.pack("<h", int(max(-1.0, min(1.0, s * a)) * 32767))
    return bytes(frames)


def splash(seconds, seed, peak_db=-3.0):
    """Someone going into water: a low thump as they break the surface, a rush of water
    that dies away, and a fizz of spray on top that dies sooner."""
    rng = random.Random(seed)
    n = int(RATE * seconds)
    out, lp, lp2 = [], 0.0, 0.0
    for i in range(n):
        t = i / RATE
        white = rng.uniform(-1.0, 1.0)
        lp += (white - lp) * 0.08                       # the body of the water: under about 600 Hz
        lp2 += (white - lp2) * 0.5
        rush = lp * min(1.0, t / 0.012) * math.exp(-t * 5.0) * 2.2
        spray = (white - lp2) * min(1.0, t / 0.03) * math.exp(-t * 9.0) * 0.5
        thump = math.sin(2.0 * math.pi * (55.0 + 60.0 * math.exp(-t * 25.0)) * t) * math.exp(-t * 16.0) * 0.8
        out.append(rush + spray + thump)
    peak = max(abs(s) for s in out) or 1.0
    g = 10.0 ** (peak_db / 20.0) / peak
    fade = int(RATE * 0.03)
    frames = bytearray()
    for i, s in enumerate(out):
        frames += struct.pack("<h", int(max(-1.0, min(1.0, s * g * ((n - i) / fade if i > n - fade else 1.0))) * 32767))
    return bytes(frames)


def save(name, data):
    if ONLY and name not in ONLY:
        return
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, name), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data)
    print("wrote", name, len(data) // 2, "samples")


save("pistol.wav", render(0.35, 1.0, 55.0, 90.0, 0.7, 28.0, 0.5, 14.0, 0.25, 1))
save("smg.wav", render(0.22, 1.0, 80.0, 120.0, 0.5, 40.0, 0.35, 22.0, 0.35, 2))
save("shotgun.wav", render(0.7, 1.0, 30.0, 60.0, 1.0, 14.0, 0.8, 7.0, 0.12, 3))
save("punch.wav", render(0.16, 0.25, 90.0, 110.0, 1.0, 35.0, 0.6, 40.0, 0.06, 4))
# What a player hears when they are hurt themselves (hud/hurt.json points at it).
save("hurt.wav", grunt(0.24, 150.0, 95.0, [[560.0, 110.0, 1.0], [1050.0, 160.0, 0.55], [2400.0, 300.0, 0.15]], 0.35, 0.9, 5))
# Someone going into the water (movement/on_foot.json points at it).
save("splash.wav", splash(0.9, 6))
# Someone landing hard on their feet (movement/on_foot.json points at it).
save("land.wav", render(0.24, 0.18, 70.0, 62.0, 1.0, 24.0, 0.8, 26.0, 0.045, 7))
# A bat landing (a woody knock over a thump) and a knife (a short hiss, little body).
save("bat.wav", render(0.2, 0.45, 75.0, 190.0, 1.0, 32.0, 0.5, 38.0, 0.14, 8))
save("knife.wav", render(0.13, 0.7, 70.0, 150.0, 0.35, 50.0, 0.6, 34.0, 0.4, 9))
