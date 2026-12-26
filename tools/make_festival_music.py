"""The tune on Tolvermill's green while the festival is on: mods/base/sounds/place_festival.wav, a stand-in
made here from nothing (plucked strings by the Karplus-Strong way: a burst of noise going round a short,
softened delay). Two guitars and a bass on the bandstand, a slow jig in B flat mixolydian, thirty-two bars,
the last notes ringing over into the first so it loops with no seam. A recording of the same name takes its
place (mods/base/ambience/tolvermill_festival.json says where it is heard).

    python3 tools/make_festival_music.py        writes the same bytes every time
"""
import array
import math
import os
import random
import wave

RATE = 22050
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mods", "base", "sounds", "place_festival.wav")
BEAT = 60.0 / 100 / 3              # an eighth, three to the beat
BARS = 32
N = int(BARS * 6 * BEAT * RATE)
# a chord a bar: its root and its notes (MIDI)
CHORDS = {"Bb": (34, [58, 62, 65, 70]), "Ab": (32, [56, 60, 63, 68]), "Eb": (39, [55, 58, 63, 67]), "Cm": (36, [55, 60, 63, 67]),
          "Fm": (41, [56, 60, 65, 68]), "Gm": (31, [55, 58, 62, 67]), "Bb9": (34, [60, 62, 65, 70])}
PART_A = ["Bb", "Bb9", "Ab", "Eb", "Bb", "Gm", "Ab", "Bb"]
PART_B = ["Cm", "Eb", "Fm", "Ab", "Cm", "Gm", "Ab", "Bb9"]
# the lead speaks now and then, not all the time: bar -> [(eighth, note, eighths long)]
LEAD = {0: [(0, 74, 2), (2, 72, 1), (3, 70, 3)], 2: [(3, 68, 1), (4, 70, 1), (5, 72, 1)], 3: [(0, 70, 5)], 6: [(0, 72, 2), (2, 75, 1), (3, 72, 2), (5, 70, 1)], 7: [(0, 70, 5)],
        17: [(0, 75, 3), (3, 74, 1), (4, 72, 1), (5, 70, 1)], 18: [(0, 72, 5)], 21: [(3, 70, 1), (4, 74, 1), (5, 77, 1)], 22: [(0, 75, 3), (3, 72, 3)], 23: [(0, 72, 5)]}


def pluck(rng, note, secs, amp, bright):
    hz = 440.0 * 2 ** ((note - 69) / 12.0)
    n = max(2, int(RATE / hz - 0.5))
    line = [rng.uniform(-1, 1) for _ in range(n)]
    for _ in range(bright):         # a softer pick
        line = [(line[i] + line[i - 1]) * 0.5 for i in range(n)]
    out = []
    i = 0
    keep = 0.5 * 10 ** (-3.0 / (hz * secs * 1.6))
    for _ in range(int(secs * RATE)):
        x = line[i]
        line[i] = (x + line[(i + 1) % n]) * keep
        out.append(x * amp)
        i = (i + 1) % n
    tail = int(0.02 * RATE)
    for j in range(tail):
        out[-1 - j] *= j / tail
    return out


def main():
    rng = random.Random(1808)
    mix = [0.0] * N

    def lay(eighth, part):
        at = int((eighth * BEAT + rng.uniform(0.0, 0.012)) * RATE)
        for j, x in enumerate(part):
            mix[(at + j) % N] += x
    for bar in range(BARS):
        root, notes = CHORDS[(PART_A + PART_A + PART_B + PART_A)[bar]]
        e = bar * 6
        lay(e, pluck(rng, root, 1.5, 0.55, 5))
        lay(e + 3, pluck(rng, root + 7 if bar % 2 else root, 1.0, 0.4, 5))
        for n, k in enumerate((0, 2, 3, 1, 3, 2) if bar % 4 != 3 else (0, 1, 2, 3, 2, 1)):
            lay(e + n, pluck(rng, notes[k], 1.6, 0.30 if n % 3 == 0 else 0.2, 2))
        for at, note, long in LEAD.get(bar, []):
            lay(e + at, pluck(rng, note, long * BEAT + 0.9, 0.34, 1))
    rms = math.sqrt(sum(x * x for x in mix) / N)
    k = min(10 ** (-22.0 / 20) / rms, 10 ** (-3.0 / 20) / max(abs(x) for x in mix))
    data = array.array("h", (int(round(x * k * 32767)) for x in mix))
    with wave.open(OUT, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data.tobytes())
    print("FESTIVAL_MUSIC: %.1f s, %d KB" % (N / RATE, os.path.getsize(OUT) // 1024))


if __name__ == "__main__":
    main()
