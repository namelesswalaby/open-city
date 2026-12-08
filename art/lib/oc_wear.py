"""Age and decay for a kit's parts (the PC's item 274; walaby, 2026-12-08: "it also makes sense to
have older looking and maybe even some derelict structures, if thats not too difficult").

One kit, three wears: the same parts come out
  "new"       as built: clean paint, true lines, glass in every pane;
  "old"       weathered: paint faded towards the bare stuff under it, a patch of newer boards, a
              ridge that sags, a cracked pane, a dark band of damp at the foot of a wall;
  "derelict"  given up: ground windows boarded, upper ones broken (a dark hole and a shard), the
              door off and lying in the yard, part of the roof fallen in (its pieces solid, where
              they fell), weeds.
A model script builds each part once per wear (`for wear in WEARS`) and names it <part>_<wear>;
a block scene picks one per building from the town's data (mods/base/districts/<town>.json,
"buildings"). Nothing here touches Blender: these are numbers and colours, and helpers that draw
with a Build (art/lib/oc_game.py).
"""

WEARS = ("new", "old", "derelict")

# How far each wear moves a painted colour towards its weathered one (0 new, 1 all the way).
FADE = {"new": 0.0, "old": 0.45, "derelict": 0.85}
WEATHERED = "#8a857a"          # bare, greyed timber and dust: where paint fades to


def _rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def mix(a, b, t):
    """The colour t of the way from a to b, both "#rrggbb"."""
    ca, cb = _rgb(a), _rgb(b)
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(ca, cb))


def paint(colour, wear, to=WEATHERED):
    """A painted colour at this wear: faded towards `to`."""
    return mix(colour, to, FADE[wear])


def grime(colour, wear):
    """A wall's own colour (brick, stone) at this wear: darker and duller, not faded."""
    return mix(colour, "#3a3631", {"new": 0.0, "old": 0.15, "derelict": 0.3}[wear])


def sag(wear):
    """How far (m) a long ridge or eaves line drops at its middle."""
    return {"new": 0.0, "old": 0.12, "derelict": 0.25}[wear]


def window(b, m, wear, face, at, mid, width, sill, head, boarded=False, out=1.0):
    """A window in a wall face: face "x" (a wall along x, at z = at) or "z" (along z, at x = at).
    m holds "glass", "frame", "board" and "dark" materials. `out` is +1 when the outside is
    towards +z (or +x), -1 when towards -z (-x). New and old: a pane (solid) and a frame cross;
    old adds a crack. Derelict: boarded (planks across, solid) if `boarded`, else broken: a dark
    hole with one shard, still solid so nobody falls out of an upper floor."""
    def p(u, y, off=0.0):
        return (mid + u, y, at + off * out) if face == "x" else (at + off * out, y, mid + u)

    def s(du, dy, dd):
        return (du, dy, dd) if face == "x" else (dd, dy, du)

    yc, hh = (sill + head) / 2, head - sill
    if wear == "derelict" and boarded:
        b.box(p(0, yc, 0.0), s(width, hh, 0.05), m["dark"])
        b.hit(p(0, yc, 0.0), s(width, hh, 0.12))
        n = max(3, int(hh / 0.28))
        for k in range(n):
            y = sill + 0.12 + k * (hh - 0.24) / (n - 1)
            b.box(p(0.03 * (k % 2), y, 0.12), s(width + 0.25, 0.2, 0.04), m["board"])
        b.beam(p(-width / 2, sill + 0.1, 0.15), p(width / 2, head - 0.1, 0.15), 0.18, 0.04, m["board"])
        return
    if wear == "derelict":
        b.box(p(0, yc, -0.05), s(width, hh, 0.04), m["dark"])
        b.hit(p(0, yc, 0.0), s(width, hh, 0.12))
        b.beam(p(-width / 2 + 0.05, sill + 0.05, 0.0), p(-width / 2 + 0.3, sill + hh * 0.45, 0.0), 0.02, 0.14, m["glass"])
        b.beam(p(width / 2 - 0.05, head - 0.05, 0.0), p(width / 2 - 0.25, head - hh * 0.35, 0.0), 0.02, 0.12, m["glass"])
        b.beam(p(-width / 2 + 0.12, sill + 0.08, 0.08), p(width / 2 - 0.2, head - 0.1, 0.08), 0.05, 0.04, m["frame"])   # the sash bar, askew
        b.box(p(0, sill + 0.03, 0.06), s(width, 0.06, 0.04), m["frame"])
        return
    b.box(p(0, yc, 0.0), s(width, hh, 0.05), m["glass"])
    b.hit(p(0, yc, 0.0), s(width, hh, 0.12))
    b.box(p(0, yc, 0.06), s(0.06, hh, 0.04), m["frame"])
    b.box(p(0, sill + hh * 0.55, 0.06), s(width, 0.05, 0.04), m["frame"])
    if wear == "old":
        b.beam(p(width * 0.1, sill + hh * 0.6, 0.04), p(width * 0.42, sill + hh * 0.9, 0.04), 0.02, 0.025, m["frame"])


def weeds(b, mat, spots, solid=False):
    """Clumps of weeds and long grass at [(x, z, size), ...]: not solid (walked through)."""
    for x, z, size in spots:
        b.box((x, size * 0.35, z), (size, size * 0.7, size * 0.8), mat, solid=solid)
        b.box((x + size * 0.3, size * 0.5, z - size * 0.2), (size * 0.4, size, size * 0.4), mat, solid=solid)
