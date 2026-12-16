"""Painted letters as strokes, for a model's sign: the game's own alphabet (core/shopfront.gd GLYPHS, the
letters every shop front is drawn with), so a sign built in Blender reads as one painted by the game.
Strokes on a grid 4 wide and 6 high: [x1, y1, x2, y2] each.

    from strokes import paint, wide
    paint(b, m["letter"], "OAK STREET PLAZA", centre=(0, 7, 0.26), right=(1, 0), unit=0.06, stroke=0.05)
"""
_O = [[0, 0, 0, 6], [0, 6, 4, 6], [4, 6, 4, 0], [4, 0, 0, 0]]
_P = [[0, 0, 0, 6], [0, 6, 4, 6], [4, 6, 4, 3], [4, 3, 0, 3]]
_S = [[4, 6, 0, 6], [0, 6, 0, 3], [0, 3, 4, 3], [4, 3, 4, 0], [4, 0, 0, 0]]
GLYPHS = {
    "A": [[0, 0, 2, 6], [2, 6, 4, 0], [1, 3, 3, 3]],
    "B": [[0, 0, 0, 6], [0, 6, 3, 6], [3, 6, 4, 5], [4, 5, 3, 3], [0, 3, 3, 3], [3, 3, 4, 1.5], [4, 1.5, 3, 0], [3, 0, 0, 0]],
    "C": [[4, 6, 0, 6], [0, 6, 0, 0], [0, 0, 4, 0]],
    "D": [[0, 0, 0, 6], [0, 6, 2.5, 6], [2.5, 6, 4, 4], [4, 4, 4, 2], [4, 2, 2.5, 0], [2.5, 0, 0, 0]],
    "E": [[0, 0, 0, 6], [0, 6, 4, 6], [0, 3, 3, 3], [0, 0, 4, 0]],
    "F": [[0, 0, 0, 6], [0, 6, 4, 6], [0, 3, 3, 3]],
    "G": [[4, 6, 0, 6], [0, 6, 0, 0], [0, 0, 4, 0], [4, 0, 4, 3], [4, 3, 2, 3]],
    "H": [[0, 0, 0, 6], [4, 0, 4, 6], [0, 3, 4, 3]],
    "I": [[2, 0, 2, 6], [1, 6, 3, 6], [1, 0, 3, 0]],
    "J": [[4, 6, 4, 0], [4, 0, 0, 0], [0, 0, 0, 2]],
    "K": [[0, 0, 0, 6], [0, 3, 4, 6], [0, 3, 4, 0]],
    "L": [[0, 6, 0, 0], [0, 0, 4, 0]],
    "M": [[0, 0, 0, 6], [0, 6, 2, 3], [2, 3, 4, 6], [4, 6, 4, 0]],
    "N": [[0, 0, 0, 6], [0, 6, 4, 0], [4, 0, 4, 6]],
    "O": _O,
    "P": _P,
    "Q": _O + [[2.5, 1.5, 4.3, -0.3]],
    "R": _P + [[1.5, 3, 4, 0]],
    "S": _S,
    "T": [[0, 6, 4, 6], [2, 6, 2, 0]],
    "U": [[0, 6, 0, 0], [0, 0, 4, 0], [4, 0, 4, 6]],
    "V": [[0, 6, 2, 0], [2, 0, 4, 6]],
    "W": [[0, 6, 1, 0], [1, 0, 2, 4], [2, 4, 3, 0], [3, 0, 4, 6]],
    "X": [[0, 0, 4, 6], [0, 6, 4, 0]],
    "Y": [[0, 6, 2, 3], [4, 6, 2, 3], [2, 3, 2, 0]],
    "Z": [[0, 6, 4, 6], [4, 6, 0, 0], [0, 0, 4, 0]],
    "0": _O + [[0, 0, 4, 6]],
    "1": [[2, 0, 2, 6], [2, 6, 1, 5], [1, 0, 3, 0]],
    "2": [[0, 6, 4, 6], [4, 6, 4, 3], [4, 3, 0, 3], [0, 3, 0, 0], [0, 0, 4, 0]],
    "3": [[0, 6, 4, 6], [4, 6, 4, 0], [4, 0, 0, 0], [1, 3, 4, 3]],
    "4": [[0, 6, 0, 3], [0, 3, 4, 3], [3, 6, 3, 0]],
    "5": _S,
    "6": [[4, 6, 0, 6], [0, 6, 0, 0], [0, 0, 4, 0], [4, 0, 4, 3], [4, 3, 0, 3]],
    "7": [[0, 6, 4, 6], [4, 6, 1.5, 0]],
    "8": _O + [[0, 3, 4, 3]],
    "9": [[4, 0, 4, 6], [4, 6, 0, 6], [0, 6, 0, 3], [0, 3, 4, 3]],
    "&": [[4, 0, 0, 5], [0, 5, 1, 6], [1, 6, 2, 5], [2, 5, 0, 2], [0, 2, 0, 0], [0, 0, 2, 0], [2, 0, 4, 2]],
    "'": [[2, 6, 2, 4.5]],
    "$": _S + [[2, -0.7, 2, 6.7]],          # (a price: the PC's Windows 383, Gully's menu)
    ".": [[2, 0, 2, 0.7]],
    "-": [[1, 3, 3, 3]],
    " ": [],
}
GAP = 1.5                   # between letters, in the grid's units


def wide(text, unit):
    """How wide `text` is, in metres, at `unit` metres a grid square."""
    return (len(text) * 4 + (len(text) - 1) * GAP) * unit if text else 0.0


def fit(text, room, most):
    """The unit that fits `text` into `room` metres, no bigger than `most`."""
    return min(most, room / max(1.0, len(text) * 4 + (len(text) - 1) * GAP))


def paint(b, mat, text, centre, right, unit, stroke):
    """`text` in strokes on a face: `centre` its middle (x, y, z), `right` the reader's right (dx, dz). Letters not in
    the alphabet are left as spaces."""
    w = wide(text, unit)

    def at(u, v):
        a = u * unit - w / 2
        return (centre[0] + right[0] * a, centre[1] + (v - 3) * unit, centre[2] + right[1] * a)

    u0 = 0.0
    for ch in text.upper():
        for x1, y1, x2, y2 in GLYPHS.get(ch, []):
            # (a beam straight up takes X as its across: on a face that looks along Z, an upright stroke's weight is
            # its width, or it comes out 3 cm thin beside level strokes of the full weight: the PC's Windows 383)
            if x1 == x2 and abs(right[0]) > 0.5:
                b.beam(at(u0 + x1, y1), at(u0 + x2, y2), stroke, 0.03, mat)
            else:
                b.beam(at(u0 + x1, y1), at(u0 + x2, y2), 0.03, stroke, mat)
            for uu, vv in ((x1, y1), (x2, y2)):
                b.box(at(u0 + uu, vv), (stroke, stroke, 0.03), mat)
        u0 += 4 + GAP
