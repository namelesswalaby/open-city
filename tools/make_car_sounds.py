"""Writes the placeholder car sounds into mods/base/sounds/.

Synthetic stand-ins so the cars are not silent. Replace any file with a real recording of
the same name and the game uses it (mono, any sample rate; .wav, .ogg or .mp3). What each
one has to be is written up in mods/base/sounds/README.txt.
Run:  python tools/make_car_sounds.py

  engine.wav    a steady loop, one second: a four-cylinder held at 3000 rpm (it fires
                100 times a second). The game changes its pitch with the revs.
  skid.wav      a loop: tyres sliding on a dry road.
  horn.wav      a loop: two notes a major third apart, held.
  crash_1.wav   a knock: a bumper on a post.
  crash_2.wav   a crash: panels folding.
  crash_3.wav   a hard crash, with glass.

Loops are peak -6 dBFS, the crashes -1 dBFS. All mono, 44.1 kHz, 16 bit.
"""
import math, os, random, struct, sys, wave

RATE = 44100
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mods", "base", "sounds")
# A stand-in that has been swapped for a recording (named in mods/base/sounds/recordings.json) is left
# alone. To have the stand-in back, take the file's line out of that list and run this again.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sounds as S  # noqa: E402
RECORDED = S.recordings()
TAU = 2.0 * math.pi


def save(name, samples, peak):
    if name in S.synthesised():
        print("kept", name, "(made by", S.synthesised()[name] + ")")
        return
    if "mods/base/sounds/" + name in RECORDED:
        print("%-12s kept (a recording: mods/base/sounds/recordings.json)" % name)
        return
    top = max(abs(s) for s in samples) or 1.0
    g = peak / top
    frames = bytearray()
    for s in samples:
        frames += struct.pack("<h", int(max(-1.0, min(1.0, s * g)) * 32767))
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, name), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(bytes(frames))
    rms = math.sqrt(sum((s * g) ** 2 for s in samples) / len(samples))
    print("%-12s %.2f s, peak %.1f dBFS, RMS %.1f dBFS" % (name, len(samples) / RATE, 20 * math.log10(peak), 20 * math.log10(max(rms, 1e-9))))


def looped(make, seconds, fade=0.06):
    """A loop with no click at the seam: make a little extra, and fade the extra in over
    the start while the start fades out. (For noise; a sum of whole cycles needs none.)"""
    n, f = int(RATE * seconds), int(RATE * fade)
    x = make(n + f)
    return [x[i] * (i / f) + x[n + i] * (1.0 - i / f) if i < f else x[i] for i in range(n)]


def band(x, hz, q):
    """A resonant band-pass (two-pole), for giving noise a note."""
    w = TAU * hz / RATE
    alpha = math.sin(w) / (2.0 * q)
    b0, a0, a1, a2 = alpha, 1.0 + alpha, -2.0 * math.cos(w), 1.0 - alpha
    y, x1, x2, y1, y2 = [], 0.0, 0.0, 0.0, 0.0
    for s in x:
        o = (b0 * s - b0 * x2 - a1 * y1 - a2 * y2) / a0
        x2, x1, y2, y1 = x1, s, y1, o
        y.append(o)
    return y


def low(x, hz):
    k = 1.0 - math.exp(-TAU * hz / RATE)
    y, v = [], 0.0
    for s in x:
        v += (s - v) * k
        y.append(v)
    return y


def engine():
    """One second at 3000 rpm. Everything is a whole number of cycles of 25 Hz (one turn
    of the camshaft), so it loops exactly. The firing note (100 Hz) and its overtones
    carry it; the half and quarter orders underneath are what make it an engine and not
    an organ: four cylinders that are never quite alike."""
    rng = random.Random(42)
    n = RATE
    out = [0.0] * n
    for h in range(1, 73):                       # 25 Hz ... 1800 Hz
        hz = 25.0 * h
        if h % 4 == 0:
            amp = 1.0 / (h / 4.0) ** 1.15          # firing order and its overtones
        elif h % 2 == 0:
            amp = 0.34 / (h / 2.0) ** 1.0          # engine order
        else:
            amp = 0.16 / h ** 0.8                  # the unevenness between cylinders
        amp *= 1.0 + 0.9 * math.exp(-((hz - 420.0) / 180.0) ** 2)      # a bit of exhaust "bark" around 400 Hz
        phase = rng.uniform(0, TAU)
        step = TAU * hz / RATE
        for i in range(n):
            out[i] += amp * math.sin(step * i + phase)
    # Intake and mechanical hiss, pulsing with the firing.
    hiss = looped(lambda m: band([rng.uniform(-1, 1) for _ in range(m)], 1700.0, 0.8), 1.0)
    for i in range(n):
        out[i] += 0.5 * hiss[i] * (0.6 + 0.4 * math.sin(TAU * 100.0 * i / RATE))
    return out


def aero_engine():
    """One second of a light aircraft: a flat four turning a two-blade propeller at 2400 rpm.
    Everything is a whole number of cycles of 20 Hz (one turn of the camshaft), so it loops
    exactly. The engine fires 80 times a second and a blade passes 80 times a second, so
    that note and its overtones carry it, and they fall away slowly (a propeller buzzes);
    the 40 Hz and 20 Hz orders underneath are the paired exhausts, never quite alike. The
    hiss on top is the air off the blades, beating with them."""
    rng = random.Random(77)
    n = RATE
    out = [0.0] * n
    for h in range(1, 81):                       # 20 Hz ... 1600 Hz
        hz = 20.0 * h
        if h % 4 == 0:
            amp = 1.0 / (h / 4.0) ** 0.95          # firing and blade passing, and their overtones
        elif h % 2 == 0:
            amp = 0.5 / (h / 2.0) ** 1.0           # engine order: the two banks of cylinders
        else:
            amp = 0.2 / h ** 0.8
        amp *= 1.0 + 0.8 * math.exp(-((hz - 240.0) / 120.0) ** 2)      # short open exhausts: a bark lower than a car's
        phase = rng.uniform(0, TAU)
        step = TAU * hz / RATE
        for i in range(n):
            out[i] += amp * math.sin(step * i + phase)
    wash = looped(lambda m: band([rng.uniform(-1, 1) for _ in range(m)], 950.0, 0.6), 1.0)
    for i in range(n):
        out[i] += 0.8 * wash[i] * (0.5 + 0.5 * math.sin(TAU * 80.0 * i / RATE))
    return out


def jet_engine():
    """Two seconds of a jet held at 80% power, heard from behind. No cylinders, so nothing
    fires: it is air. A roar (wide noise, heaviest between 150 and 900 Hz, with a slow
    rumble under it), the hiss of the exhaust tearing above 3 kHz, and over them the
    turbine's whine: a thin tone at 2.6 kHz with the compressor's at 1.5 times that, each
    a whole number of cycles so the loop is exact. The game plays it slower at idle (the
    whine falls to 1 kHz, the roar to a rumble) and faster at full power."""
    rng = random.Random(41)
    seconds = 2.0
    n = int(RATE * seconds)
    roar = looped(lambda m: low(band([rng.uniform(-1, 1) for _ in range(m)], 420.0, 0.35), 1400.0), seconds, 0.2)
    rumble = looped(lambda m: band([rng.uniform(-1, 1) for _ in range(m)], 95.0, 1.2), seconds, 0.2)
    tear = looped(lambda m: band([rng.uniform(-1, 1) for _ in range(m)], 4200.0, 0.7), seconds, 0.2)
    top = lambda x: max(abs(v) for v in x) or 1.0
    r, u, t = top(roar), top(rumble), top(tear)
    out = [0.0] * n
    for i in range(n):
        slow = 1.0 + 0.12 * math.sin(TAU * 1.5 * i / RATE) + 0.08 * math.sin(TAU * 4.0 * i / RATE + 1.0)     # the roar is never steady
        out[i] = 1.0 * roar[i] / r * slow + 0.7 * rumble[i] / u + 0.28 * tear[i] / t
        out[i] += 0.11 * math.sin(TAU * 2600.0 * i / RATE) + 0.05 * math.sin(TAU * 3900.0 * i / RATE + 0.7) + 0.03 * math.sin(TAU * 5200.0 * i / RATE + 2.0)
    return out


def skid():
    rng = random.Random(7)
    def make(m):
        noise = [rng.uniform(-1, 1) for _ in range(m)]
        a = band(noise, 1050.0, 9.0)
        b = band(noise, 1420.0, 12.0)
        c = band(noise, 2300.0, 3.0)
        return [a[i] * (1.0 + 0.25 * math.sin(TAU * 7.0 * i / RATE)) + 0.6 * b[i] + 0.25 * c[i] for i in range(m)]
    return looped(make, 1.2)


def horn():
    n = RATE // 2                                 # half a second: 210 and 265 whole cycles
    out = [0.0] * n
    for hz, level in ((420.0, 1.0), (530.0, 0.9)):
        for k in range(1, 15):
            amp = level / k ** 0.9 * (1.6 if k in (5, 6, 7) else 1.0)     # a horn's trumpet rings around 2.5 to 3 kHz
            step = TAU * hz * k / RATE
            for i in range(n):
                out[i] += amp * math.sin(step * i + k * 0.7)
    return out


def crash(seconds, seed, thump, metal, glass):
    rng = random.Random(seed)
    n = int(RATE * seconds)
    noise = [rng.uniform(-1, 1) for _ in range(n)]
    body = low(noise, 2600.0)
    crunch = band(noise, 700.0, 1.2)
    out = [0.0] * n
    rings = [(rng.uniform(260, 2600), rng.uniform(6.0, 22.0), rng.uniform(0.3, 1.0), rng.uniform(0.0, 0.06)) for _ in range(metal)]
    pings = [(rng.uniform(3200, 7800), rng.uniform(25.0, 60.0), rng.uniform(0.15, 0.5), rng.uniform(0.05, seconds * 0.8)) for _ in range(glass)]
    for i in range(n):
        t = i / RATE
        s = body[i] * math.exp(-t * 16.0) * 1.2                           # the hit itself
        s += crunch[i] * math.exp(-t * 6.5) * 0.9 * (0.6 + 0.4 * math.sin(TAU * 31.0 * t))     # panels folding, rattling
        s += thump * math.sin(TAU * (62.0 + 70.0 * math.exp(-t * 40.0)) * t) * math.exp(-t * 11.0)
        for hz, decay, amp, start in rings:
            if t >= start:
                s += 0.22 * amp * math.sin(TAU * hz * (t - start)) * math.exp(-(t - start) * decay)
        for hz, decay, amp, start in pings:
            if t >= start:
                s += 0.2 * amp * math.sin(TAU * hz * (t - start)) * math.exp(-(t - start) * decay)
        out[i] = s
    fade = int(RATE * 0.01)
    for i in range(fade):
        out[n - 1 - i] *= i / fade
    return out


if __name__ == "__main__":
    save("engine.wav", engine(), 0.5)
    save("aero_engine.wav", aero_engine(), 0.5)
    save("jet_engine.wav", jet_engine(), 0.5)
    save("skid.wav", skid(), 0.5)
    save("horn.wav", horn(), 0.5)
    save("crash_1.wav", crash(0.35, 11, 0.9, 3, 0), 0.89)
    save("crash_2.wav", crash(0.7, 12, 1.0, 7, 0), 0.89)
    save("crash_3.wav", crash(1.1, 13, 1.1, 10, 14), 0.89)
