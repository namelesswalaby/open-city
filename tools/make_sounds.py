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
# A stand-in that has been swapped for a recording (named in mods/base/sounds/recordings.json) is left
# alone. To have the stand-in back, take the file's line out of that list and run this again.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sounds as S  # noqa: E402
RECORDED = S.recordings()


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


def siren(seconds, low, high, shape, peak_db=-3.0):
    """A siren, as a loop that meets itself: a reedy tone (odd harmonics strongest, as from
    a horn) whose pitch goes between `low` and `high` Hz once in `seconds`. shape "wail"
    slides up and down; "hi_lo" holds the high note for half the time and the low for the
    other. The pitch is counted in whole turns over the loop, so the end meets the start."""
    n = int(RATE * seconds)
    out = []
    phase = 0.0
    mean = (low + high) * 0.5
    mean = round(mean * seconds) / seconds           # a whole number of turns in the loop
    half = (high - low) * 0.5
    for i in range(n):
        x = i / n
        if shape == "wail":
            hz = mean - half * math.cos(2.0 * math.pi * x)
        else:
            edge = 0.02                                # 2% of the loop to move between the notes: no click
            y = x % 0.5 / 0.5
            turn = min(1.0, y / (edge * 2.0)) if x < 0.5 else 1.0 - min(1.0, y / (edge * 2.0))
            hz = mean - half + 2.0 * half * (turn if x < 0.5 else turn)
            hz = mean + half * (2.0 * turn - 1.0)
        phase += hz / RATE
        s = 0.0
        k = 1
        while hz * k < 6000.0:
            s += (1.0 if k % 2 else 0.35) / k * math.sin(2.0 * math.pi * phase * k)
            k += 1
        out.append(s)
    peak = max(abs(s) for s in out) or 1.0
    g = 10.0 ** (peak_db / 20.0) / peak
    return b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s * g)) * 32767)) for s in out)


def glass(seconds, seed, peak_db=-3.0):
    """A pane breaking: a sharp crack, then a spray of small bright rings (each sliver
    ringing at its own pitch between 2.5 and 9 kHz) that thins out as they fall."""
    rng = random.Random(seed)
    n = int(RATE * seconds)
    out = [0.0] * n
    hp = 0.0
    for i in range(int(RATE * 0.06)):                 # the crack: noise with the lows taken out
        t = i / RATE
        white = rng.uniform(-1.0, 1.0)
        hp += (white - hp) * 0.25
        out[i] += (white - hp) * math.exp(-t * 70.0) * 1.2
    for _ in range(46):                               # the slivers
        start = int(RATE * (rng.random() ** 1.8) * seconds * 0.7)
        hz = rng.uniform(2500.0, 9000.0)
        decay = rng.uniform(25.0, 70.0)
        level = rng.uniform(0.15, 0.6) * (1.0 - start / n)
        for i in range(start, min(n, start + int(RATE * 0.18))):
            t = (i - start) / RATE
            out[i] += level * math.sin(2.0 * math.pi * hz * t) * math.exp(-t * decay)
    peak = max(abs(s) for s in out) or 1.0
    g = 10.0 ** (peak_db / 20.0) / peak
    fade = int(RATE * 0.02)
    return b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s * g * ((n - i) / fade if i > n - fade else 1.0))) * 32767)) for i, s in enumerate(out))


def fire(seconds, seed, peak_db=-6.0):
    """A car alight, as a loop that meets itself: a roar (noise between about 60 and 450 Hz
    whose level wanders a few times a second, as flames do), a crackle (some fourteen short
    snaps a second, each a few milliseconds of noise with the lows taken out, most of them
    quiet and a few loud) and a little hiss. The last quarter second is cross-faded into
    the first at equal power, so the end meets the start with no click."""
    rng = random.Random(seed)
    over = int(RATE * 0.25)
    n = int(RATE * seconds) + over
    out = [0.0] * n
    lp_hi = lp_lo = flutter = hiss_lp = 0.0
    for i in range(n):
        white = rng.uniform(-1.0, 1.0)
        lp_hi += (white - lp_hi) * 0.062            # one pole at about 450 Hz
        lp_lo += (white - lp_lo) * 0.0085           # ...and at about 60 Hz, taken away
        flutter += (rng.uniform(-1.0, 1.0) - flutter) * 0.0009      # wanders at a few Hz
        hiss_lp += (white - hiss_lp) * 0.4
        out[i] = (lp_hi - lp_lo) * 4.0 * (0.65 + 14.0 * flutter) + (white - hiss_lp) * 0.035
    at = 0.0
    while True:                                     # the snaps
        at += rng.expovariate(14.0)
        start = int(at * RATE)
        if start >= n:
            break
        level = 0.12 + 0.9 * rng.random() ** 4      # most are small
        decay = rng.uniform(250.0, 900.0)
        ring = rng.uniform(900.0, 3200.0)           # a little of the wood's (here, the paint's) own note
        hp = 0.0
        for k in range(min(n - start, int(RATE * 0.02))):
            t = k / RATE
            white = rng.uniform(-1.0, 1.0)
            hp += (white - hp) * 0.3
            out[start + k] += level * ((white - hp) + 0.5 * math.sin(2.0 * math.pi * ring * t)) * math.exp(-t * decay)
    n -= over
    for i in range(over):                           # the tail, folded into the head
        x = i / over
        out[i] = out[i] * math.sin(x * math.pi * 0.5) + out[n + i] * math.cos(x * math.pi * 0.5)
    out = out[:n]
    peak = max(abs(v) for v in out) or 1.0
    g = 10.0 ** (peak_db / 20.0) / peak
    return b"".join(struct.pack("<h", int(max(-1.0, min(1.0, v * g)) * 32767)) for v in out)


def heartbeat(seconds, seed, peak_db=-3.0):
    """One heartbeat, lub then dub: two low sine thumps with a falling pitch and a breath of
    low-passed noise, the second softer and higher. Played over and over by hud/hurt.json."""
    rng = random.Random(seed)
    n = int(RATE * seconds)
    out = [0.0] * n
    for start, hz, gain, decay in [(0.0, 52.0, 1.0, 22.0), (0.16, 64.0, 0.7, 28.0)]:
        lp = 0.0
        s0 = int(start * RATE)
        for i in range(s0, n):
            t = (i - s0) / RATE
            env = (1.0 - math.exp(-t * 400.0)) * math.exp(-t * decay)
            if env < 1e-4 and t > 0.05:
                break
            lp += (rng.uniform(-1.0, 1.0) - lp) * 0.02
            f = hz * (1.0 + 0.6 * math.exp(-t * 30.0))
            out[i] += gain * env * (math.sin(2.0 * math.pi * f * t) + 0.25 * lp)
    peak = max(abs(v) for v in out) or 1.0
    g = 10.0 ** (peak_db / 20.0) / peak
    return b"".join(struct.pack("<h", int(max(-1.0, min(1.0, v * g)) * 32767)) for v in out)


def save(name, data):
    if ONLY and name not in ONLY:
        return
    if name in S.synthesised():
        print("kept", name, "(made by", S.synthesised()[name] + ")")
        return
    if "mods/base/sounds/" + name in RECORDED:
        print("kept", name, "(a recording: mods/base/sounds/recordings.json)")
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
# A pane of glass breaking (a figure's file points at it: "glass_sound").
save("glass.wav", glass(0.9, 11))
# Sirens, as loops (a vehicle's file points at one: "siren": "sounds/siren_wail.wav").
save("siren_wail.wav", siren(3.0, 650.0, 1350.0, "wail", -6.0))
save("siren_hi_lo.wav", siren(1.2, 520.0, 700.0, "hi_lo", -6.0))
save("siren_yelp.wav", siren(0.32, 650.0, 1450.0, "wail", -6.0))      # the second tone, the horn's (item 298)
# The power fist landing (a deep thump with a long body), the launcher (a hollow thoomp) and a
# grenade bursting (a crack, a very low thump and a long rumble). Weapon files point at them.
save("power_fist.wav", render(0.5, 0.5, 45.0, 52.0, 1.0, 11.0, 0.8, 9.0, 0.05, 12))
save("launcher.wav", render(0.4, 0.3, 60.0, 85.0, 1.0, 16.0, 0.5, 14.0, 0.06, 13))
save("explosion.wav", render(1.9, 1.0, 14.0, 36.0, 1.0, 4.5, 1.0, 2.6, 0.035, 14))
# A vehicle alight, as a loop (a vehicle's file can point at another: "burn": {"sound": ...}).
save("fire.wav", fire(4.0, 15))
# A heartbeat, heard when your health is low (hud/hurt.json "low_sound" points at it).
save("heartbeat.wav", heartbeat(0.5, 16))
