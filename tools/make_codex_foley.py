#!/usr/bin/env python3
"""Original mono foley. Run with no arguments for all takes, or name individual WAVs.

    python3 tools/make_codex_foley.py hurt.wav steps/step_stone_1.wav

Each take has its own seed. Frame counts come from the original releases, levels
from the sound table. All excitation, resonances and reflections are synthesised.
"""
import argparse
import io
import math
import random
import struct
import wave
from pathlib import Path

import sounds

RATE = 44100
ROOT = Path(sounds.ROOT) / sounds.STANDINS
# Frames, gated dBFS, seed
TAKES = {
    "hurt.wav": (24061, -17.2, 102),
    "crash_3.wav": (67182, -22.4, 203),
    "heartbeat.wav": (22932, -18.3, 402),
    "punch.wav": (11204, -15.3, 502),
    "splash.wav": (165132, -23.0, 602),
    "steps/step_grass_4.wav": (16844, -21.6, 704),
    "steps/step_stone_1.wav": (6962, -26.4, 902),
    "steps/step_stone_2.wav": (6453, -26.4, 903),
    "steps/step_stone_3.wav": (5510, -26.4, 904),
    "steps/step_stone_4.wav": (6542, -26.4, 905),
    "steps/step_stone_5.wav": (7995, -26.4, 906),
    "steps/step_stone_6.wav": (7580, -26.4, 907),
    "steps/step_tiles_1.wav": (8803, -24.8, 1002),
    "steps/step_tiles_2.wav": (5684, -24.8, 1003),
    "steps/step_tiles_3.wav": (12311, -24.8, 1004),
    "steps/step_tiles_4.wav": (10060, -24.8, 1005),
    "steps/step_tiles_5.wav": (12310, -24.8, 1006),
    "steps/step_tiles_6.wav": (6926, -24.8, 1007),
}
# Turned down afterwards, in dB, the sound itself unchanged: a blow, its cry and the player's own
# land together right beside the ear, and at the table's level their sum went over full scale.
TURNED_DOWN = {"hurt.wav": -4.0, "punch.wav": -7.5}


def frames(seconds):
    return round(seconds * RATE)


def envelope(t, rise, decay):
    return min(1, t / rise) * math.exp(-t / decay)


def hurt(track, rng):
    # A short catch of air, a hard closure, then a loose, breathy release.
    # Differentiate the glottal flow for radiation at the lips.
    phase = previous = 0.0
    pitch, strength, opening = 165, 1.0, 0.56
    for i in range(frames(0.39)):
        t = i / RATE
        age = max(0, t - 0.019)
        release = min(1, max(0, (age - 0.145) / 0.095))
        if phase >= 1:
            phase -= 1
            pitch = (98 + 88 * math.exp(-age / 0.082)) * rng.gauss(1, 0.023 + 0.047 * release)
            strength = rng.gauss(1, 0.065 + 0.16 * release)
            opening = rng.uniform(0.49, 0.58) + 0.11 * release
        if phase < opening:
            flow = 0.5 - 0.5 * math.cos(math.pi * phase / opening)
        else:
            flow = math.cos(math.pi * min(1, (phase - opening) / 0.19) / 2)
        phase += pitch / RATE
        voice = (flow - previous) * 34 * strength
        previous = flow
        pressure = envelope(age, 0.017, 0.12) * (1 - release)
        air = 0.12 * envelope(t, 0.009, 0.021) + 0.19 * envelope(age, 0.024, 0.15)
        air += 0.13 * envelope(max(0, age - 0.15), 0.028, 0.068)
        source = voice * pressure + rng.gauss(0, 1) * air
        track[i] = source

    # The jaw opens under pressure, then the tongue and lips relax.
    # Move the poles every millisecond without resetting their histories.
    # Pre-emphasis keeps the low harmonics from masking the vowel.
    source = [x - 0.88 * y for x, y in zip(track, [0] + track)]
    for index, (start, middle, end, width, gain) in enumerate((
            (470, 695, 465, 105, 1.0), (1310, 1120, 970, 135, 0.72),
            (2530, 2390, 2250, 230, 0.33), (3380, 3270, 3170, 360, 0.095))):
        radius = math.exp(-math.pi * width / RATE)
        first = second = 0.0
        for i, sample in enumerate(source):
            if i % 44 == 0:
                t = i / RATE
                jaw = min(1, max(0, (t - 0.014) / 0.068))
                relax = min(1, max(0, (t - 0.082) / 0.175))
                hz = start + jaw * (middle - start) + relax * (end - middle)
                angle = math.tau * hz / RATE
                feedback = 2 * radius * math.cos(angle)
                drive = gain * (1 - radius) * 2 * math.sin(angle)
            first, second = drive * sample + feedback * first - radius ** 2 * second, first
            if index == 0:
                track[i] = first
            else:
                track[i] += first
    for i in range(frames(0.17)):
        t = i / RATE
        track[i] += 0.012 * envelope(t, 0.006, 0.034) * math.sin(math.tau * (85 * t + 0.9 * (1 - math.exp(-t / 0.017))))


def strike(track, at, hz, decay, volume, drop=0, attack=0.001):
    """A damped mode. The initial load can bend its pitch down as it settles."""
    start = frames(at)
    phase = 0.0
    for j in range(min(len(track) - start, frames(decay * 8))):
        t = j / RATE
        phase += math.tau * (hz + drop * math.exp(-t / 0.012)) / RATE
        track[start + j] += volume * envelope(t, attack, decay) * math.sin(phase)


def grit(track, rng, at, duration, low, high, volume, attack=0.002):
    """A band of friction noise between two one-pole cutoffs."""
    start = frames(at)
    slow = fast = 0.0
    a = 1 - math.exp(-math.tau * low / RATE)
    b = 1 - math.exp(-math.tau * high / RATE)
    for j in range(min(len(track) - start, frames(duration * 7))):
        x = rng.gauss(0, 1)
        slow += a * (x - slow)
        fast += b * (x - fast)
        track[start + j] += volume * envelope(j / RATE, attack, duration) * (fast - slow)


def step(track, rng, surface):
    length = len(track) / RATE
    # Time to roll onto the ball and where the weight lands vary independently.
    roll = min(length * 0.54, rng.uniform(0.062, 0.144))
    weight = rng.uniform(0.48, 1.18)
    pitch = rng.uniform(0.82, 1.22)
    heel = 0.005
    if surface == "grass":
        roll = 0.113
        weight = 1.25
    for at, scale in ((heel, 1.0), (heel + roll, weight)):
        root = rng.uniform(83, 137) * pitch
        strike(track, at, root, rng.uniform(0.016, 0.036), scale, root * 0.63, 0.004)
        grit(track, rng, at, 0.022, 60, 420, scale * 1.7)
        if surface == "grass":
            # Stems fold separately under the sole, then brush back up.
            grit(track, rng, at, 0.065, 180, 2100, scale * 0.46, 0.016)
            for _ in range(38):
                when = at + rng.expovariate(21)
                grit(track, rng, when, rng.uniform(0.002, 0.014), 700, 4700, rng.uniform(0.05, 0.24))
            continue
        if surface == "pavement":
            grit(track, rng, at, 0.021, 260, 2800, scale * 0.76)
            for _ in range(11):
                grit(track, rng, at + rng.uniform(0, 0.036), 0.002, 900, 6600, rng.uniform(0.18, 0.54))
        elif surface == "stone":
            # A hard edge on a dense slab, with a short, uneven knock.
            grit(track, rng, at, 0.009, 460, 4600, scale * 0.92)
            for hz in (385, 711, 1310, 1940):
                strike(track, at, hz * pitch * rng.uniform(0.92, 1.08), 0.013, scale * rng.uniform(0.14, 0.47))
        else:
            # A thin glazed face rings above the heel. The ball lands flatter.
            grit(track, rng, at, 0.006, 750, 9600, scale * 1.1)
            for hz in (1120, 2160, 3480, 5130):
                strike(track, at, hz * pitch * rng.uniform(0.96, 1.04), rng.uniform(0.016, 0.043),
                       scale * rng.uniform(0.18, 0.49))
    scuff = heel + roll * rng.uniform(0.67, 1.15)
    low, high, gain = {"grass": (350, 3500, 0.21), "pavement": (430, 4200, 0.63),
                       "stone": (850, 4200, 0.45), "tiles": (1500, 8200, 0.28)}[surface]
    grit(track, rng, scuff, length * 0.15, low, high, gain, 0.012)
    for _ in range(18):
        grit(track, rng, scuff + rng.uniform(0, length * 0.28), 0.003, low, high, gain * rng.uniform(0.2, 0.95))
    # A few short, diffuse returns from the ground and nearby walls.
    dry = track[:]
    for _ in range(12):
        delay = frames(rng.uniform(0.011, 0.077))
        gain = rng.uniform(-0.095, 0.095)
        for i in range(delay, len(track)):
            track[i] += gain * dry[i - delay]


def crash(track, rng, size):
    # A buckling panel changes tension as the folds travel across it.
    strength = (0.68, 0.94, 1.36)[size - 1]
    for at, scale in ((0.004, 1), (0.053, 0.46), (0.119, 0.31)):
        strike(track, at, 108 / strength, 0.052, 1.3 * scale, 105, 0.004)
        grit(track, rng, at, 0.043, 80, 1280, 1.7 * scale)
    for fold in range(5 + size * 3):
        at = 0.006 + 0.022 * fold + rng.uniform(-0.005, 0.005)
        force = rng.uniform(0.35, 1.0) * math.exp(-at * 4)
        grit(track, rng, at, 0.016, 370, 5800 / strength, force * 1.6)
        for j in range(4):
            hz = rng.uniform(230, 1680) / strength
            strike(track, at, hz, rng.uniform(0.011, 0.048), force * 0.44, hz * 0.21)
    # Loose fittings hit the panel in clusters, then smaller pieces skip away.
    for j in range(size * 5):
        at = rng.uniform(0.08, 0.26 + size * 0.07)
        hz = rng.uniform(480, 2550)
        for bounce in range(rng.randint(2, 5)):
            when = at + 0.025 * bounce * rng.uniform(0.8, 1.15)
            gain = 0.31 / (1 + bounce)
            strike(track, when, hz, rng.uniform(0.016, 0.055), gain)
            grit(track, rng, when, 0.006, 600, 6300, gain)
    if size == 3:
        strike(track, 0.22, 63, 0.12, 0.74, 80, 0.009)
        grit(track, rng, 0.18, 0.16, 90, 2300, 0.55, 0.045)
        for j in range(32):
            at = rng.uniform(0.32, 1.28)
            hz = rng.uniform(580, 4400)
            gain = 0.47 * math.exp(-at * 1.6)
            for bounce in range(3):
                strike(track, at, hz, 0.029, gain)
                grit(track, rng, at, 0.009, 500, 7200, gain)
                at += rng.uniform(0.026, 0.06)
                gain *= 0.54


def glass(track, rng):
    # A single crack branches out, then groups of fragments land together.
    grit(track, rng, 0.004, 0.009, 1100, 14700, 2.4)
    for j in range(44):
        at = 0.006 + rng.expovariate(39)
        strike(track, at, rng.uniform(1600, 10200), rng.uniform(0.009, 0.045), rng.uniform(0.11, 0.55))
    for group in (0.11, 0.23, 0.34, 0.56, 0.82):
        for j in range(rng.randint(5, 13)):
            at = group + rng.expovariate(18)
            hz = rng.uniform(1900, 7900)
            gain = rng.uniform(0.12, 0.48) * math.exp(-at * 1.6)
            interval = rng.uniform(0.035, 0.12)
            for bounce in range(3):
                for ratio in (1, 1.57, 2.14):
                    strike(track, at, hz * ratio, rng.uniform(0.012, 0.055), gain / ratio)
                grit(track, rng, at, 0.004, 1700, 11500, gain)
                at += interval
                interval *= 0.6
                gain *= 0.58


def punch(track, rng):
    # A short rush of air before the slap, with a softer body behind it.
    grit(track, rng, 0, 0.022, 180, 1450, 0.52, 0.017)
    grit(track, rng, 0.026, 0.007, 550, 9500, 1.9)
    grit(track, rng, 0.028, 0.033, 75, 830, 1.65)
    strike(track, 0.027, 90, 0.034, 1.4, 125, 0.003)
    strike(track, 0.031, 173, 0.019, 0.63, 55)
    strike(track, 0.047, 67, 0.048, 0.48, 24, 0.007)
    grit(track, rng, 0.056, 0.031, 200, 3800, 0.33, 0.008)


def heartbeat(track, rng):
    # Two valve closures. The second is tighter, higher and quieter.
    for at, hz, level, decay in ((0.009, 49, 1, 0.066), (0.183, 68, 0.69, 0.042)):
        strike(track, at, hz, decay, level, 28, 0.012)
        strike(track, at + 0.013, hz * 1.68, decay * 0.56, level * 0.48, 16, 0.006)
        grit(track, rng, at, decay, 29, 155, level * 1.65, 0.009)


def splash(track, rng):
    # Displacement, a sheet of water folding back, then bubbles and drops.
    strike(track, 0.009, 51, 0.115, 1.1, 89, 0.012)
    for at, decay, gain in ((0.005, 0.13, 1.8), (0.16, 0.26, 1.1), (0.49, 0.38, 0.72),
                             (1.07, 0.58, 0.32), (1.62, 0.62, 0.18)):
        grit(track, rng, at, decay, 90, 1400, gain, decay * 0.26)
        grit(track, rng, at, decay * 0.85, 800, 7300, gain * 0.32, decay * 0.19)
    for j in range(480):
        at = 0.025 + rng.expovariate(1.32)
        if at > 3.55:
            continue
        hz = rng.uniform(240, 4200)
        gain = rng.uniform(0.06, 0.33) * math.exp(-at * 0.93)
        # The growing bubble lowers its resonant frequency.
        strike(track, at, hz, rng.uniform(0.004, 0.021), gain, hz * 0.32)
        grit(track, rng, at, 0.008, 720, 8500, gain * 0.6)


def master(track, target):
    """Remove DC through the fade window, then set the house level with soft peaks."""
    n = len(track)
    fade = [min(1, i / frames(0.002), (n - i - 1) / frames(0.025)) for i in range(n)]
    mean = sum(x * f for x, f in zip(track, fade)) / sum(fade)
    signal = [(x - mean) * f for x, f in zip(track, fade)]
    gain = 10 ** ((target - sounds.measure(signal, 1, RATE, 1)["loud"]) / 20)
    for _ in range(8):
        limited = [0.89 * math.tanh(x * gain / 0.89) for x in signal]
        # Soft saturation can reintroduce a little DC.
        offset = sum(limited) / sum(fade)
        pcm = [round((x - offset * f) * 32768) for x, f in zip(limited, fade)]
        meter = sounds.measure(pcm, 1, RATE, 32768)
        if abs(meter["loud"] - target) < 0.02 and meter["peak"] < -0.9:
            return pcm, meter
        gain *= 10 ** ((target - meter["loud"]) / 20)
    raise ValueError("Cannot reach target level without clipping")


def render(name, check, broken):
    count, level, seed = TAKES[name]
    track = [0.0] * count
    rng = random.Random(seed)
    if name.startswith("steps/"):
        step(track, rng, name.split("_")[1])
    elif name.startswith("crash_"):
        crash(track, rng, int(Path(name).stem.split("_")[1]))
    else:
        voices = {"hurt.wav": hurt, "glass.wav": glass, "heartbeat.wav": heartbeat,
                  "punch.wav": punch, "splash.wav": splash}
        voices[name](track, rng)
    pcm, meter = master(track, level)
    if name in TURNED_DOWN:
        pcm = [round(x * 10 ** (TURNED_DOWN[name] / 20)) for x in pcm]
        meter = sounds.measure(pcm, 1, RATE, 32768)
    if broken:
        pcm[len(pcm) // 2] ^= 1
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as out:
        out.setparams((1, 2, RATE, count, "NONE", ""))
        out.writeframes(struct.pack("<%dh" % count, *pcm))
    path = ROOT / name
    if check:
        if not path.is_file() or path.read_bytes() != buffer.getvalue():
            print("different or missing:", name)
            return False
    else:
        path.write_bytes(buffer.getvalue())
    print("%s: %d frames, loud %.1f, peak %.1f dBFS" % (name, count, meter["loud"], meter["peak"]))
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", metavar="WAV")
    parser.add_argument("--check", action="store_true", help="compare bytes without writing")
    parser.add_argument("--break", dest="broken", action="store_true", help="flip one sample bit in the first comparison")
    args = parser.parse_args()
    if args.broken and not args.check:
        parser.error("--break requires --check")
    names = args.names or list(TAKES)
    for name in names:
        if name not in TAKES:
            parser.error("unknown take: " + name)
    # A file somebody has recorded since (recordings.json, "files") is theirs: never written over, nor compared.
    recorded = sounds.recordings()
    theirs = [name for name in names if "mods/base/sounds/" + name in recorded]
    for name in theirs:
        print("kept mods/base/sounds/%s: a recording (mods/base/sounds/recordings.json)" % name)
    names = [name for name in names if name not in theirs]
    passed = True
    for index, name in enumerate(names):
        if not render(name, args.check, args.broken and index == 0):
            passed = False
    print("FOLEY: %s (%d takes)" % ("PASS" if passed else "FAIL", len(names)))
    return int(not passed)


if __name__ == "__main__":
    raise SystemExit(main())
