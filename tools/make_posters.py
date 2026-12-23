"""Writes the base game's posters (item 330): mods/base/ads/posters/*.png and one data file each
in mods/base/ads/ (the picture, where it fits, its weight). Run: python tools/make_posters.py

Since item 646 (2026-12-20) all eleven are drawn pictures instead, and a poster whose data file no
longer says "written_by" is left alone, so running this again changes nothing of theirs.
Every picture was drawn here from nothing: flat colour, discs and rings, and letters in strokes on a
grid (the capitals are core/shopfront.gd's, read from it, so the shop signs and the posters share one
hand; the small letters and a few marks are added below, for the Discord's invite, whose code cares
about case). No font file and nothing downloaded. A modder's poster is any PNG and a line of data:
mods/base/ads/README.md says how.
"""
import json
import os
import re
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADS = os.path.join(ROOT, "mods", "base", "ads")
OUT = os.path.join(ADS, "posters")

WIDE = (960, 320)        # a billboard's 3 : 1
TALL = (400, 600)        # a shelter's or a bus side's poster, 2 : 3

DISCORD = "discord.gg/3XHWamdpqA"      # walaby gave the link to be shown (2026-12-08)


def _shopfront_glyphs():
    """The capitals, digits and marks of core/shopfront.gd, as {char: [[x1, y1, x2, y2], ...]}."""
    src = open(os.path.join(ROOT, "core", "shopfront.gd"), encoding="utf-8").read()
    named = {}
    for name, body in re.findall(r"^const (_[A-Z]) := (\[.*\])$", src, re.M):
        named[name] = json.loads(body)
    block = src[src.index("const GLYPHS := {"):]
    block = block[:block.index("\n}")]
    out = {}
    for ch, body in re.findall(r'^\t"(.)": (.*),$', block, re.M):
        strokes = []
        for part in body.split(" + "):
            part = part.strip()
            strokes += named[part] if part in named else json.loads(part)
        out[ch] = strokes
    return out


GLYPHS = _shopfront_glyphs()
# Small letters: x-height 4, descenders to -2, on the same 4-wide grid.
GLYPHS.update({
    "a": [[0, 4, 4, 4], [4, 4, 4, 0], [4, 0, 0, 0], [0, 0, 0, 2], [0, 2, 4, 2]],
    "b": [[0, 0, 0, 6], [0, 4, 4, 4], [4, 4, 4, 0], [4, 0, 0, 0]],
    "c": [[4, 4, 0, 4], [0, 4, 0, 0], [0, 0, 4, 0]],
    "d": [[4, 0, 4, 6], [4, 4, 0, 4], [0, 4, 0, 0], [0, 0, 4, 0]],
    "e": [[0, 2, 4, 2], [4, 2, 4, 4], [4, 4, 0, 4], [0, 4, 0, 0], [0, 0, 4, 0]],
    "f": [[1, 0, 1, 5], [1, 5, 2, 6], [2, 6, 4, 6], [0, 4, 3, 4]],
    "g": [[4, 4, 4, -2], [4, -2, 0, -2], [4, 4, 0, 4], [0, 4, 0, 0], [0, 0, 4, 0]],
    "h": [[0, 0, 0, 6], [0, 4, 4, 4], [4, 4, 4, 0]],
    "i": [[2, 0, 2, 4], [2, 5.4, 2, 6]],
    "j": [[3, 4, 3, -2], [3, -2, 0, -2], [3, 5.4, 3, 6]],
    "k": [[0, 0, 0, 6], [0, 1.5, 4, 4], [1.5, 2.5, 4, 0]],
    "l": [[2, 0, 2, 6]],
    "m": [[0, 0, 0, 4], [0, 4, 4, 4], [4, 4, 4, 0], [2, 4, 2, 0]],
    "n": [[0, 0, 0, 4], [0, 4, 4, 4], [4, 4, 4, 0]],
    "o": [[0, 0, 0, 4], [0, 4, 4, 4], [4, 4, 4, 0], [4, 0, 0, 0]],
    "p": [[0, -2, 0, 4], [0, 4, 4, 4], [4, 4, 4, 0], [4, 0, 0, 0]],
    "q": [[4, -2, 4, 4], [4, 4, 0, 4], [0, 4, 0, 0], [0, 0, 4, 0]],
    "r": [[0, 0, 0, 4], [0, 3, 1, 4], [1, 4, 4, 4]],
    "s": [[4, 4, 0, 4], [0, 4, 0, 2], [0, 2, 4, 2], [4, 2, 4, 0], [4, 0, 0, 0]],
    "t": [[1.5, 6, 1.5, 0], [1.5, 0, 4, 0], [0, 4, 4, 4]],
    "u": [[0, 4, 0, 0], [0, 0, 4, 0], [4, 0, 4, 4]],
    "v": [[0, 4, 2, 0], [2, 0, 4, 4]],
    "w": [[0, 4, 1, 0], [1, 0, 2, 3], [2, 3, 3, 0], [3, 0, 4, 4]],
    "x": [[0, 0, 4, 4], [0, 4, 4, 0]],
    "y": [[0, 4, 0, 0], [0, 0, 4, 0], [4, 4, 4, -2], [4, -2, 0, -2]],
    "z": [[0, 4, 4, 4], [4, 4, 0, 0], [0, 0, 4, 0]],
    ":": [[2, 0, 2, 0.7], [2, 3, 2, 3.7]],
    "/": [[0, -0.5, 4, 6.5]],
    "!": [[2, 6, 2, 2], [2, 0, 2, 0.7]],
    ",": [[2, 0.7, 1.4, -1]],
})
ADVANCE = 5.6


def text_width(text, h):
    n = len(text)
    return 0 if n == 0 else (n * ADVANCE - (ADVANCE - 4.0)) * h / 6.0


def letters(d, text, cx, base_y, h, colour, weight=0.16):
    """Draws `text` centred on cx, its baseline at base_y, capitals h pixels high."""
    unit = h / 6.0
    t = max(2, int(round(unit * 6 * weight)))
    x0 = cx - text_width(text, h) / 2
    for i, ch in enumerate(text):
        g = GLYPHS.get(ch, GLYPHS.get(ch.upper(), []))
        for s in g:
            x1 = x0 + (i * ADVANCE + s[0]) * unit
            x2 = x0 + (i * ADVANCE + s[2]) * unit
            y1 = base_y - s[1] * unit
            y2 = base_y - s[3] * unit
            d.line([(x1, y1), (x2, y2)], fill=colour, width=t)
            r = t / 2
            for (x, y) in ((x1, y1), (x2, y2)):
                d.rectangle([x - r, y - r, x + r - 1, y + r - 1], fill=colour)


def fit(text, h, most):
    """h, shrunk until text fits in `most` pixels."""
    w = text_width(text, h)
    return h if w <= most else h * most / w


def mark(d, cx, cy, r, disc, ring, letter, ch):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=disc)
    w = max(3, int(r * 0.12))
    d.ellipse([cx - r * 0.86, cy - r * 0.86, cx + r * 0.86, cy + r * 0.86], outline=ring, width=w)
    letters(d, ch, cx, cy + r * 0.4, r * 0.8, letter, 0.2)


def poster(size, bg):
    im = Image.new("RGB", size, bg)
    return im, ImageDraw.Draw(im)


def border(d, size, colour, w):
    d.rectangle([0, 0, size[0] - 1, size[1] - 1], outline=colour, width=w)


def lines_centred(d, size, rows, top, gap, margin=40):
    """rows: [(text, h, colour)], drawn one under another from `top`."""
    y = top
    for text, h, colour in rows:
        h = fit(text, h, size[0] - 2 * margin)
        y += h
        letters(d, text, size[0] / 2, y, h, colour)
        y += gap


# --- the base game's posters ---

def discord_wide():
    im, d = poster(WIDE, "#2b2d6e")
    d.rectangle([0, 0, WIDE[0], 18], fill="#f2b632")
    d.rectangle([0, WIDE[1] - 18, WIDE[0], WIDE[1]], fill="#f2b632")
    lines_centred(d, WIDE, [("JOIN THE OPEN CITY DISCORD", 54, "#ffffff"), (DISCORD, 76, "#f2b632")], 52, 62)
    return im


def discord_road():
    # The same words, the link alone and as big as it goes: for reading at speed.
    im, d = poster(WIDE, "#f2b632")
    lines_centred(d, WIDE, [("OPEN CITY DISCORD", 46, "#2b2d6e"), (DISCORD, 96, "#2b2d6e"), ("COME AND SAY HELLO", 34, "#2b2d6e")], 30, 44, 30)
    return im


def discord_tall():
    im, d = poster(TALL, "#2b2d6e")
    border(d, TALL, "#f2b632", 14)
    lines_centred(d, TALL, [("JOIN THE", 56, "#ffffff"), ("OPEN CITY", 64, "#ffffff"), ("DISCORD", 64, "#f2b632")], 70, 44)
    lines_centred(d, TALL, [("discord.gg/", 44, "#ffffff"), ("3XHWamdpqA", 48, "#f2b632")], 420, 30, 30)
    return im


def mega_mart_wide():
    im, d = poster(WIDE, "#ffffff")
    d.rectangle([0, WIDE[1] - 74, WIDE[0], WIDE[1]], fill="#163f6e")
    mark(d, 150, 124, 92, "#163f6e", "#f2b632", "#ffffff", "M")
    letters(d, "MEGA MART", 610, 175, fit("MEGA MART", 110, 620), "#163f6e", 0.18)
    letters(d, "EVERYTHING FOR LESS, EVERY DAY", WIDE[0] / 2, WIDE[1] - 22, 30, "#ffffff")
    return im


def megacorp_wide():
    im, d = poster(WIDE, "#163f6e")
    mark(d, 160, 160, 110, "#163f6e", "#f2b632", "#ffffff", "M")
    letters(d, "MEGACORP", 610, 150, fit("MEGACORP", 96, 600), "#ffffff", 0.18)
    letters(d, "WE BUILD TOMORROW", 600, 236, 38, "#f2b632")
    return im


def wendwater_wide():
    im, d = poster(WIDE, "#e9efe6")
    d.rectangle([0, 0, 40, WIDE[1]], fill="#2f7f6a")
    for i in range(5):
        d.ellipse([90 + i * 18, 70 + i * 30, 150 + i * 18, 130 + i * 30], outline="#2f7f6a", width=6)
    lines_centred(d, WIDE, [("WENDWATER LABORATORIES", 52, "#20564a"), ("WE FIND OUT", 40, "#2f7f6a"), ("SO YOU DON'T HAVE TO", 40, "#2f7f6a")], 50, 40, 60)
    letters(d, "A MEGACORP COMPANY", WIDE[0] - 210, WIDE[1] - 22, 20, "#20564a")
    return im


def bank_wide():
    im, d = poster(WIDE, "#5b1f2a")
    d.rectangle([24, 24, WIDE[0] - 24, WIDE[1] - 24], outline="#d9b97a", width=6)
    lines_centred(d, WIDE, [("OPEN CITY BANK", 84, "#d9b97a"), ("YOUR MONEY, SAFE AT HOME", 40, "#ffffff")], 76, 50)
    return im


def bank_tall():
    im, d = poster(TALL, "#5b1f2a")
    border(d, TALL, "#d9b97a", 12)
    lines_centred(d, TALL, [("OPEN", 80, "#d9b97a"), ("CITY", 80, "#d9b97a"), ("BANK", 80, "#d9b97a"), ("SAFE AT HOME", 34, "#ffffff")], 80, 46)
    return im


def radio_wide():
    im, d = poster(WIDE, "#111111")
    for i in range(6):
        r = 40 + i * 22
        d.arc([150 - r, 160 - r, 150 + r, 160 + r], -50, 50, fill="#e8452c", width=7)
    lines_centred(d, WIDE, [("CLAUDE RADIO 103.5", 70, "#ffffff"), ("THE CITY'S OWN MUSIC", 38, "#e8452c")], 80, 50, 40)
    return im


def radio_tall():
    im, d = poster(TALL, "#111111")
    lines_centred(d, TALL, [("CLAUDE", 74, "#ffffff"), ("RADIO", 74, "#ffffff"), ("103.5", 96, "#e8452c"), ("TUNE IN", 40, "#ffffff")], 70, 50)
    return im


def fair_wide():
    im, d = poster(WIDE, "#f4e3b5")
    for i in range(16):
        d.polygon([(i * 60, 0), (i * 60 + 60, 0), (i * 60 + 30, 40)], fill="#c0392b" if i % 2 else "#27508c")
    lines_centred(d, WIDE, [("STANEHOLLOW FAIR", 72, "#7a2a1a"), ("SATURDAY ON THE GREEN", 40, "#27508c")], 80, 50)
    return im


# id -> (draw, where it fits, weight, what it is). Claude Radio's are never picked (0): it is off the dial (walaby, 2026-12-23)
POSTERS = {
    "discord_wide": (discord_wide, "wide", 2, "Join the Open City Discord, the invite under it"),
    "discord_road": (discord_road, "wide", 2, "The Discord's invite as big as it goes, for reading from a car"),
    "discord_tall": (discord_tall, "tall", 2, "Join the Open City Discord, a shelter poster"),
    "mega_mart_wide": (mega_mart_wide, "wide", 2, "Mega Mart, Megacorp's shops"),
    "megacorp_wide": (megacorp_wide, "wide", 1, "Megacorp itself"),
    "wendwater_wide": (wendwater_wide, "wide", 1, "Wendwater Laboratories, a Megacorp company"),
    "bank_wide": (bank_wide, "wide", 2, "Open City Bank"),
    "bank_tall": (bank_tall, "tall", 1, "Open City Bank, a shelter poster"),
    "radio_wide": (radio_wide, "wide", 0, "Claude Radio, the city's station"),
    "radio_tall": (radio_tall, "tall", 0, "Claude Radio, a shelter poster"),
    "fair_wide": (fair_wide, "wide", 1, "Stanehollow's fair"),
}


def main():
    os.makedirs(OUT, exist_ok=True)
    skipped = 0
    for pid, (draw, fits, weight, what) in POSTERS.items():
        kept = os.path.join(ADS, pid + ".json")
        if os.path.exists(kept) and "written_by" not in json.load(open(kept, encoding="utf-8")):
            skipped += 1         # drawn now, not lettered here (item 646, 2026-12-20): its picture is left alone
            continue
        draw().save(os.path.join(OUT, pid + ".png"), optimize=True)
        data = {"picture": "posters/%s.png" % pid, "fits": fits, "weight": weight, "what": what,
                "written_by": "tools/make_posters.py"}
        with open(os.path.join(ADS, pid + ".json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, indent=1)
            f.write("\n")
    print("POSTERS: wrote %d, left %d drawn ones alone" % (len(POSTERS) - skipped, skipped))


if __name__ == "__main__":
    sys.exit(main())
