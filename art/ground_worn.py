"""The wear on a street: one tile, 8 x 8 m, painted from numbers and a seed. No photo, nothing traced.

Run with:  python3 art/ground_worn.py        (numpy and Pillow; no Blender) writes mods/base/textures/ground_worn.png

core/square.gd multiplies the road's and the sidewalk's own colours by it, so 0.5 is "as it was". It repeats on every side.
    red    asphalt: stones, sealed patches, faded wheel marks
    green  concrete: trowel marks, damp, gum
    blue   cracks and tar lines: 0.5 none, dark a crack, light a pale joint
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

N = 1024
rng = np.random.default_rng(31)


def soft(scale, seed):
    """Noise that repeats, its blobs about 1/scale of the tile across."""
    r = np.random.default_rng(seed)
    f = np.fft.fft2(r.normal(size=(N, N)))
    k = np.hypot(np.fft.fftfreq(N)[:, None] * N, np.fft.fftfreq(N)[None] * N)
    a = np.fft.ifft2(f * np.exp(-((k - scale) / (scale * .6 + 1)) ** 2)).real
    return a / a.std()


def lines(paths, width, blur):
    """Lines drawn on a tile that repeats: 1 on the line."""
    im = Image.new("L", (N * 3, N * 3), 0)
    d = ImageDraw.Draw(im)
    for p, w in paths:
        for i in range(3):
            for j in range(3):
                d.line([(x + i * N, y + j * N) for x, y in p], fill=255, width=max(1, int(width * w)), joint="curve")
    return np.asarray(im.filter(ImageFilter.GaussianBlur(blur)).crop((N, N, N * 2, N * 2)), np.float32) / 255


def crack(x, y, turn, steps, step=17):
    p = [(x, y)]
    for _ in range(steps):
        turn += rng.normal(0, .38)
        x, y = x + np.cos(turn) * step, y + np.sin(turn) * step
        p.append((x, y))
    return p


stones = soft(330, 1) * .5 + soft(170, 2) * .5
road = .5 + stones * .035 + soft(5, 3) * .012 + soft(28, 4) * .006
patch = Image.new("L", (N, N), 0)
d = ImageDraw.Draw(patch)
for x, y, w, h in ((130, 560, 300, 150), (690, 120, 130, 250)):       # two holes dug and filled again, darker and newer
    d.rectangle((x, y, x + w, y + h), fill=255)
m = np.asarray(patch.filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255
road = road * (1 - m) + (.43 + stones * .022) * m
walk = .5 + soft(240, 5) * .014 + soft(60, 6) * .010 + soft(7, 7) * .022
for _ in range(46):                                                   # old gum
    x, y, r = rng.integers(0, N), rng.integers(0, N), rng.uniform(2.0, 4.2)
    yy, xx = np.ogrid[:N, :N]
    walk -= .13 * np.clip(1.4 - np.hypot(xx - x, yy - y) / r, 0, 1).clip(0, 1)
thin = lines([(crack(rng.uniform(0, N), rng.uniform(0, N), rng.uniform(0, 6.3), rng.integers(10, 26)), 1) for _ in range(7)], 2, .7)
tar = lines([(crack(rng.uniform(0, N), rng.uniform(0, N), rng.uniform(0, 6.3), rng.integers(22, 40)), 1) for _ in range(3)], 7, 1.1)
edge = lines([([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], 1) for x, y, w, h in ((130, 560, 300, 150), (690, 120, 130, 250))], 5, 1.0)
marks = .5 - .20 * thin - .17 * np.maximum(tar, edge * .8)
out = np.stack([road, walk, marks], -1)
path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mods", "base", "textures", "ground_worn.png")
os.makedirs(os.path.dirname(path), exist_ok=True)
Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)).save(path, optimize=True)
print("GROUND_WORN: %d x %d, %d bytes" % (N, N, os.path.getsize(path)))
