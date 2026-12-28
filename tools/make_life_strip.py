#!/usr/bin/env python3
"""Writes mods/base/life_strip.png (item 821): the shadows seen behind a lit window now and then.

One picture shared by every house: 256 by 256, four rows of eight frames, each frame 32 wide and
64 tall, white where the shadow is (its alpha is what the window shader reads; core/blocks/
night_glass.gd, LIFE_CODE). Row 0 somebody walking, row 1 a cat on the sill, row 2 somebody
dancing; row 3 is empty, for a mod. A row is played left to right while the figure crosses the
window, so draw a row as one walk cycle facing right. Hand-drawn rows may replace these: keep the
size and the grid, and say in painted.json's "life_rows" how many rows are drawn.

    python3 tools/make_life_strip.py

No libraries: the PNG is written with zlib. Drawn at 4x and averaged down, so the edges are soft.
"""
import math
import struct
import zlib
from pathlib import Path

W, H = 256, 256
FW, FH = 32, 64
SS = 4                       # supersampling
OUT = Path(__file__).resolve().parent.parent / "mods" / "base" / "life_strip.png"


def capsule(px, py, ax, ay, bx, by, r):
    """Is (px, py) within r of the segment a-b?"""
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / max(dx * dx + dy * dy, 1e-9)))
    qx, qy = ax + dx * t - px, ay + dy * t - py
    return qx * qx + qy * qy <= r * r


def walker(f):
    """Shapes of one walking frame (frame coordinates, 0..32 by 0..64, y down)."""
    a = math.sin(f / 8.0 * 2.0 * math.pi)
    hip = (16.0, 38.0)
    neck = (16.5, 17.0)
    s = []
    s.append(("disc", 17.0, 10.0, 5.0))                       # head
    s.append(("cap", *neck, *hip, 5.2))                       # body
    for side in (1, -1):                                       # legs
        knee = (hip[0] + 5.0 * a * side, 50.0)
        foot = (hip[0] + 8.0 * a * side, 62.0)
        s.append(("cap", *hip, *knee, 2.6))
        s.append(("cap", *knee, *foot, 2.3))
        hand = (16.5 - 6.0 * a * side, 36.0)                   # arms swing against the legs
        s.append(("cap", 16.5, 19.0, *hand, 1.9))
    return s


def cat(f):
    """A cat walking along the sill: low in the frame."""
    a = math.sin(f / 8.0 * 2.0 * math.pi)
    s = [("cap", 7.0, 50.0, 23.0, 50.0, 4.2),                 # body
         ("disc", 26.0, 45.0, 3.6),                            # head
         ("cap", 24.5, 42.0, 24.0, 39.0, 1.0),                 # ears
         ("cap", 27.5, 42.0, 28.0, 39.0, 1.0),
         ("cap", 7.0, 49.0, 2.0 + a, 38.0, 1.3)]               # tail
    for x, side in ((9.0, 1), (21.0, -1)):
        s.append(("cap", x, 52.0, x + 2.5 * a * side, 62.0, 1.4))
    return s


def dancer(f):
    """Somebody dancing on the spot, arms up and down; the shader still carries them across."""
    a = math.sin(f / 8.0 * 2.0 * math.pi)
    b = math.cos(f / 8.0 * 2.0 * math.pi)
    hip = (16.0 + 2.0 * a, 38.0)
    s = [("disc", 16.0 + 3.0 * a, 10.0 + abs(b), 5.0),
         ("cap", 16.0 + 2.5 * a, 17.0, *hip, 5.0)]
    for side in (1, -1):
        s.append(("cap", *hip, hip[0] + 6.0 * side, 62.0 - 3.0 * max(0.0, a * side), 2.5))
        up = 4.0 + 10.0 * (0.5 + 0.5 * a * side)
        s.append(("cap", 16.0 + 2.5 * a, 19.0, 16.0 + 11.0 * side, up, 1.9))
    return s


def inside(shapes, x, y):
    for sh in shapes:
        if sh[0] == "disc":
            if (x - sh[1]) ** 2 + (y - sh[2]) ** 2 <= sh[3] ** 2:
                return True
        elif capsule(x, y, *sh[1:]):
            return True
    return False


def main():
    alpha = [[0] * W for _ in range(H)]
    for row, draw in enumerate((walker, cat, dancer)):
        for f in range(8):
            shapes = draw(f)
            for y in range(FH):
                for x in range(FW):
                    n = 0
                    for sy in range(SS):
                        for sx in range(SS):
                            if inside(shapes, x + (sx + 0.5) / SS, y + (sy + 0.5) / SS):
                                n += 1
                    alpha[row * FH + y][f * FW + x] = round(255 * n / (SS * SS))
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            raw += bytes((255, 255, 255, alpha[y][x]))
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0)) \
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    OUT.write_bytes(png)
    print("wrote %s (%d bytes)" % (OUT.relative_to(OUT.parent.parent.parent), len(png)))


if __name__ == "__main__":
    main()
