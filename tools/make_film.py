"""Writes the base game's one film (item 796): mods/base/films/last_bus/ (six pictures and a score).

    python3 tools/make_film.py

"The Last Bus": a night-bus driver, a lit window, a wave every night; one night the window is dark,
and she is at the stop. Six shots of 256 x 144 pixels drawn from rectangles and circles, and a score
of plain tones (8-bit, 11025 Hz, mono). Nothing is read from anywhere: everything is drawn here, so
the film is the game's own. The shots' order, times and captions are mods/base/films/last_bus.json.
A modder's film is a JSON file like that one and any PNG pictures and a .wav or .ogg beside it.
"""
import math
import os
import struct
import wave
import zlib

W, H = 256, 144
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mods", "base", "films", "last_bus")

SKY = (18, 22, 48)
SKY2 = (30, 36, 70)
ROAD = (40, 40, 44)
KERB = (90, 90, 96)
BRICK = (92, 46, 40)
BRICK2 = (70, 34, 30)
LAMP = (255, 214, 120)
DARK = (24, 20, 26)
BUS = (196, 64, 40)
BUS2 = (150, 44, 28)
GLASS = (150, 200, 220)
MOON = (236, 232, 210)
COAT = (60, 110, 160)
SKIN = (226, 180, 140)
HAIR = (80, 50, 30)
SIGN = (220, 200, 60)
WHITE = (240, 240, 240)


class Pic:
    def __init__(self, fill):
        self.px = [[fill] * W for _ in range(H)]

    def rect(self, x0, y0, x1, y1, c):
        for y in range(max(0, y0), min(H, y1)):
            row = self.px[y]
            for x in range(max(0, x0), min(W, x1)):
                row[x] = c

    def disc(self, cx, cy, r, c):
        for y in range(max(0, cy - r), min(H, cy + r + 1)):
            for x in range(max(0, cx - r), min(W, cx + r + 1)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.px[y][x] = c

    def sky(self):
        for y in range(H):
            t = y / H
            c = tuple(int(SKY[i] * (1 - t) + SKY2[i] * t) for i in range(3))
            self.rect(0, y, W, y + 1, c)
        for i in range(40):                     # stars, the same every run
            x = (i * 97 + 13) % W
            y = (i * 53 + 7) % 60
            self.rect(x, y, x + 1, y + 1, WHITE)

    def png(self, path):
        raw = b"".join(b"\x00" + bytes(v for p in row for v in p) for row in self.px)
        def chunk(kind, data):
            return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        head = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
        tail = chunk(b"IEND", b"")
        # zlib builds can pack the same scanlines into different bytes: a file that is already this picture stays.
        limit = 2 * len(raw)                            # a file that fills this is not one of ours
        try:
            with open(path, "rb") as f:
                old = f.read(limit)
        except OSError:
            old = b""
        idat = old[len(head) + 8:-(len(tail) + 4)]      # between IDAT's length and type, and its CRC
        if len(old) < limit and old == head + chunk(b"IDAT", idat) + tail:
            z = zlib.decompressobj()
            try:
                same = z.decompress(idat, len(raw) + 1) == raw
            except zlib.error:
                same = False
            if same and z.eof and not z.unused_data:    # one whole stream and nothing after it
                return
        with open(path, "wb") as f:
            f.write(head + chunk(b"IDAT", zlib.compress(raw, 9)) + tail)


def bus(p, x, y, scale=1):
    s = scale
    p.rect(x, y, x + 90 * s, y + 34 * s, BUS)
    p.rect(x, y + 26 * s, x + 90 * s, y + 34 * s, BUS2)
    for i in range(6):
        p.rect(x + (6 + i * 14) * s, y + 5 * s, x + (17 + i * 14) * s, y + 17 * s, GLASS)
    p.rect(x + 86 * s, y + 20 * s, x + 90 * s, y + 24 * s, LAMP)    # headlamp
    p.disc(x + 18 * s, y + 34 * s, 6 * s, DARK)
    p.disc(x + 72 * s, y + 34 * s, 6 * s, DARK)


def street(p):
    p.rect(0, 112, W, H, ROAD)
    p.rect(0, 108, W, 112, KERB)
    for x in range(0, W, 32):
        p.rect(x + 4, 126, x + 20, 128, SIGN)


def house(p, x, lit):
    p.rect(x, 30, x + 70, 108, BRICK)
    for row in range(3):
        for col in range(3):
            wx, wy = x + 8 + col * 21, 40 + row * 22
            p.rect(wx, wy, wx + 12, wy + 14, BRICK2)
    p.rect(x + 29, 62, x + 41, 76, LAMP if lit else DARK)


def person(p, x, y, wave_hand=False, scale=1):
    s = scale
    p.rect(x - 4 * s, y - 22 * s, x + 4 * s, y - 6 * s, COAT)
    p.rect(x - 3 * s, y - 6 * s, x - 1 * s, y, DARK)
    p.rect(x + 1 * s, y - 6 * s, x + 3 * s, y, DARK)
    p.disc(x, y - 26 * s, 4 * s, SKIN)
    p.rect(x - 4 * s, y - 31 * s, x + 4 * s, y - 27 * s, HAIR)
    if wave_hand:
        p.rect(x + 4 * s, y - 34 * s, x + 6 * s, y - 18 * s, COAT)
        p.disc(x + 5 * s, y - 35 * s, 2 * s, SKIN)


def shots():
    out = []
    a = Pic(SKY); a.sky(); a.disc(206, 28, 12, MOON); street(a); bus(a, 70, 74)
    out.append(a)
    b = Pic(SKY); b.sky(); house(b, 92, True); person(b, 127, 76); street(b)
    out.append(b)
    c = Pic(SKY); c.sky(); street(c); bus(c, 20, 36, 2)
    for i in range(3):                            # the bell's two rings
        c.rect(206 + i * 8, 30 - i * 6, 210 + i * 8, 34 - i * 6, SIGN)
    out.append(c)
    d = Pic(BRICK); d.rect(78, 20, 178, 124, BRICK2); d.rect(86, 28, 170, 116, LAMP); person(d, 128, 116, True, 2)
    out.append(d)
    e = Pic(SKY); e.sky(); house(e, 92, False); street(e); bus(e, 160, 74)
    out.append(e)
    f = Pic(SKY); f.sky(); f.disc(40, 26, 12, MOON); street(f)
    f.rect(180, 60, 182, 108, KERB); f.rect(172, 52, 190, 62, SIGN)    # the stop
    person(f, 196, 108, True); bus(f, 40, 74)
    out.append(f)
    return out


def score(path, secs=24.0, rate=11025):
    # A slow waltz in C, one bar a beat of 0.5 s: the tune, then its answer an octave down.
    notes = [60, 64, 67, 64, 65, 69, 72, 69, 67, 64, 60, 62, 64, 62, 60, 55,
             60, 64, 67, 72, 71, 67, 65, 64, 62, 60, 64, 67, 72, 67, 64, 60,
             57, 60, 64, 60, 62, 65, 69, 65, 64, 60, 55, 59, 60, 60, 60, 60]
    beat = 0.5
    n = int(secs * rate)
    frames = bytearray()
    for i in range(n):
        t = i / rate
        k = min(int(t / beat), len(notes) - 1)
        f = 440.0 * 2 ** ((notes[k] - 69) / 12)
        bass = 440.0 * 2 ** ((notes[(k // 3) * 3] - 81) / 12)
        into = (t % beat) / beat
        env = min(1.0, into * 20) * (1.0 - 0.6 * into)
        fade = min(1.0, (secs - t) / 1.5)
        v = (0.45 * math.sin(2 * math.pi * f * t) + 0.2 * math.sin(4 * math.pi * f * t)) * env
        v += 0.25 * math.sin(2 * math.pi * bass * t)
        frames.append(max(0, min(255, int(128 + 100 * v * fade))))
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(1)
        w.setframerate(rate)
        w.writeframes(bytes(frames))


def main():
    os.makedirs(OUT, exist_ok=True)
    for i, p in enumerate(shots()):
        p.png(os.path.join(OUT, "shot_%d.png" % (i + 1)))
    score(os.path.join(OUT, "score.wav"))
    print("wrote", os.path.relpath(OUT))


if __name__ == "__main__":
    main()
