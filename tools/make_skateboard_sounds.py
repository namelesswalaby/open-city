"""Writes the skateboard's placeholder sounds into mods/base/sounds/.

Synthetic stand-ins, made for the game. Replace either file with a recording of the same
name (mono, 44.1 or 48 kHz; .ogg, .wav or .mp3, and say so in mods/base/props/skateboard.json)
and the game uses it. What each one has to be is in mods/base/sounds/README.txt.

  skateboard_roll.ogg   a seamless 2.000 s loop: urethane wheels rolling on asphalt at a
                        steady 4.0 m/s (54 mm wheels turning 23.5 times a second). The game
                        raises its level and pitch with speed ("roll_speed" in the data
                        file is the speed it was made at).
  skateboard_grind.ogg  a seamless 2.000 s loop: the trucks' axles sliding along a steel
                        rail or a kerb's edge (a bright metal scrape, 1.5 to 6 kHz, its
                        partials ringing, a chatter at 25 and 37 Hz, and a gritty floor
                        under it). The game plays it while the rider's stance is
                        "skate_grind" (the file and its level are in the board's
                        "ride" > "grind").
  skateboard_land.ogg   a one-shot, 0.60 s: the board coming down flat on the road after a
                        jump (the deck's slap, the wheels' thud, the trucks' rattle).

Run:  python tools/make_skateboard_sounds.py

It runs itself inside Blender, as tools/make_radio.py does, because Blender's Python has
numpy and Blender can write Ogg Vorbis. The loop is made in the frequency domain (every
partial a whole number of cycles in 2 s, every noise a circular one), so its end meets
its start exactly and it needs no crossfade. Loop peak -6 dBFS, the landing -1 dBFS
(the same levels as the car sounds). It prints each file's length, peak and RMS.
"""
import glob, math, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "sounds")
RATE = 44100
LOOP_SECONDS = 2.0
WHEEL_HZ = 23.5            # 4.0 m/s on 54 mm wheels: 4.0 / (pi * 0.054) = 23.6 turns a second, rounded to fit the loop

try:
    import aud
    import numpy as np
    INSIDE = True
except ImportError:
    INSIDE = False


def blender_path():
    places = [
        os.environ.get("OC_BLENDER", ""),
        shutil.which("blender") or "",
        r"G:\Steam\steamapps\common\Blender\blender.exe",
        r"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe",
    ] + sorted(glob.glob(r"C:\Program Files\Blender Foundation\*\blender.exe"), reverse=True) + [
        "/Applications/Blender.app/Contents/MacOS/Blender",
    ]
    return next((p for p in places if p and os.path.exists(p)), None)


def launch(script, tag):
    """Runs `script` inside Blender with no window and prints its lines that start with
    `tag`. Returns Blender's exit code (1 if the script raised or called sys.exit(1))."""
    blender = blender_path()
    if not blender:
        sys.exit("Blender not found. Set OC_BLENDER to the full path of blender.exe.")
    run = subprocess.run([blender, "--background", "--factory-startup", "--python-exit-code", "1",
                          "--python", os.path.abspath(script), "--"] + sys.argv[1:], capture_output=True, text=True)
    lines = [l for l in run.stdout.splitlines() if l.startswith(tag)]
    print("\n".join(lines))
    if not lines:
        print(run.stdout[-3000:])
        print(run.stderr[-3000:])
        return 1
    return run.returncode


def shaped_noise(n, shape, rng):
    """Circular noise: random phases under the magnitude `shape(freqs)`. Periodic in n."""
    f = np.fft.rfftfreq(n, 1.0 / RATE)
    spec = shape(f) * np.exp(1j * rng.uniform(0, 2 * np.pi, len(f)))
    spec[0] = 0.0
    x = np.fft.irfft(spec, n)
    return x / (np.abs(x).max() + 1e-12)


def peak_bell(f, centre, width):
    return 1.0 / (1.0 + ((f - centre) / width) ** 2)


def roll():
    n = int(RATE * LOOP_SECONDS)
    t = np.arange(n) / RATE
    rng = np.random.default_rng(54)
    # The body: the contact patch's rumble on the road, 80-500 Hz, with a dark shelf under it.
    rumble = shaped_noise(n, lambda f: (peak_bell(f, 210.0, 160.0) + 0.35 * peak_bell(f, 70.0, 40.0)) * (f > 35.0), rng)
    # Each turn of the wheels the urethane's flat spots and the trucks' play beat a little.
    turn = 1.0 + 0.16 * np.sin(2 * np.pi * WHEEL_HZ * t) + 0.06 * np.sin(2 * np.pi * 2 * WHEEL_HZ * t + 1.1)
    # The grit: stones in the asphalt, struck at random, each ringing briefly about 1-3 kHz.
    hits = np.zeros(n)
    at = rng.integers(0, n, 900)
    hits[at] = rng.uniform(-1.0, 1.0, len(at)) * rng.uniform(0.2, 1.0, len(at)) ** 2
    k = np.arange(int(0.004 * RATE)) / RATE
    ring = np.exp(-k * 900.0) * np.sin(2 * np.pi * 1700.0 * k)
    grit = np.fft.irfft(np.fft.rfft(hits) * np.fft.rfft(ring, n), n)          # circular, so the loop still meets
    grit /= np.abs(grit).max() + 1e-12
    hiss = shaped_noise(n, lambda f: peak_bell(f, 3200.0, 2200.0) * (f < 9000.0), rng)
    # The bearings: a faint whir, two partials, each a whole number of cycles in the loop.
    whir = 0.6 * np.sin(2 * np.pi * (60 * WHEEL_HZ) * t) + 0.4 * np.sin(2 * np.pi * (121 * WHEEL_HZ) * t + 0.7)
    whir *= 1.0 + 0.3 * np.sin(2 * np.pi * WHEEL_HZ * t)
    x = 1.0 * rumble * turn + 0.30 * grit + 0.12 * hiss + 0.035 * whir
    return x


def land():
    n = int(RATE * 0.60)
    t = np.arange(n) / RATE
    rng = np.random.default_rng(7)
    x = np.zeros(n)

    def at(seconds, sig):
        i = int(seconds * RATE)
        x[i:] += sig[:n - i]

    # The slap: maple deck on four wheels at once. A broadband crack, then the deck's modes.
    noise = rng.uniform(-1, 1, n)
    hp = noise - np.concatenate(([0.0], noise[:-1]))                 # a first difference: tilts the noise bright
    crack = hp * np.exp(-t * 900.0)
    modes = sum(a * np.exp(-t * d) * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28))
                for f, d, a in ((172.0, 28.0, 1.0), (409.0, 38.0, 0.75), (788.0, 50.0, 0.5), (1342.0, 70.0, 0.35), (2410.0, 95.0, 0.22)))
    attack = np.minimum(1.0, t / 0.0006)
    slap = 0.9 * crack + 0.55 * modes * attack
    # The wheels hitting the road: a short, falling thump.
    thump = np.sin(2 * np.pi * 82.0 * (1.0 + 0.8 * np.exp(-t * 60.0)) * t) * np.exp(-t * 22.0)
    # The trucks settling on their bushings 18 ms later: a dry metal tick.
    tick = sum(a * np.exp(-t * 110.0) * np.sin(2 * np.pi * f * t) for f, a in ((3180.0, 1.0), (4710.0, 0.6), (6230.0, 0.3)))
    tick += 0.5 * hp * np.exp(-t * 1500.0)
    at(0.0, slap)
    at(0.0, 0.7 * thump)
    at(0.018, 0.22 * tick)
    at(0.061, 0.28 * slap)                      # the tail settling: a second, smaller slap
    fade = int(0.02 * RATE)
    x[-fade:] *= np.linspace(1.0, 0.0, fade)
    return x


def grind():
    n = int(RATE * LOOP_SECONDS)
    t = np.arange(n) / RATE
    rng = np.random.default_rng(91)
    # The scrape: bright noise, the steel's own band, with a dip below it.
    scrape = shaped_noise(n, lambda f: (peak_bell(f, 2800.0, 1400.0) + 0.5 * peak_bell(f, 5200.0, 900.0)) * (f > 600.0), rng)
    # The metal ringing: inharmonic partials, each a whole number of cycles in the loop.
    ring = sum(a * np.sin(2 * np.pi * (round(f * LOOP_SECONDS) / LOOP_SECONDS) * t + rng.uniform(0, 6.28))
               for f, a in ((1873.0, 1.0), (2611.0, 0.7), (3947.0, 0.5), (5303.0, 0.3)))
    ring *= 1.0 + 0.5 * np.sin(2 * np.pi * 0.5 * t)
    # The chatter: the trucks skipping on the edge.
    chat = 1.0 + 0.35 * np.sin(2 * np.pi * 25.0 * t) + 0.2 * np.sin(2 * np.pi * 37.0 * t + 0.9)
    # Under it, grit and the board's own body.
    floor = shaped_noise(n, lambda f: peak_bell(f, 300.0, 200.0) * (f > 60.0), rng)
    return 1.0 * scrape * chat + 0.08 * ring * chat + 0.35 * floor


def level(x, peak_db):
    return x * (10.0 ** (peak_db / 20.0) / (np.abs(x).max() + 1e-12))


def save(name, x):
    """Mono Ogg Vorbis, 44.1 kHz. The 16-bit-equivalent dither is left to the codec."""
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sounds as S      # (a recording is left alone: mods/base/sounds/recordings.json)
    rel = "mods/base/sounds/" + name
    if rel in S.recordings():
        print("kept %s: a recording (mods/base/sounds/recordings.json)" % rel)
        return
    path = os.path.join(OUT, name)
    os.makedirs(OUT, exist_ok=True)
    snd = aud.Sound.buffer(x.astype(np.float32).reshape(-1, 1), RATE)
    snd.write(path, rate=RATE, channels=aud.CHANNELS_MONO, format=aud.FORMAT_FLOAT32,
              container=aud.CONTAINER_OGG, codec=aud.CODEC_VORBIS, bitrate=128000)
    rms = math.sqrt(float((x ** 2).mean()))
    print("SKATE %-20s %.3f s, peak %.1f dBFS, RMS %.1f dBFS, %d bytes" % (
        name, len(x) / RATE, 20 * math.log10(float(np.abs(x).max())), 20 * math.log10(rms), os.path.getsize(path)))


def main():
    save("skateboard_roll.ogg", level(roll(), -6.0))
    save("skateboard_land.ogg", level(land(), -1.0))
    save("skateboard_grind.ogg", level(grind(), -6.0))


if __name__ == "__main__":
    if INSIDE:
        main()
    else:
        sys.exit(launch(__file__, "SKATE"))
