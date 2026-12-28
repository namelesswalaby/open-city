"""Faded plaid porch loveseat, low in the middle, with a red picnic cooler."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_levee_build as w


def paint(p):
    p.add("feet", 0.14, 0.1, 210, "#473729")
    p.add("lid", 0.42, 0.37, 230, "#ece3c8")
    p.add("trim", 0.2, 0.1, 220, "#703b2b")
    r = p.add("cooler", 0.42, 0.32, 270, "#bc4431")
    r.shade(r.Y > 0.28, w.INK, 0.62)
    r.raised(0.022, 0.03, 0.398, 0.24, 0.012, sunk=True)
    r.fill("#eddca9", r.box(0.168, 0.238, 0.252, 0.32))
    for key, width, height in (("seat", 0.61, 0.65), ("back", 1.55, 0.54), ("welt", 0.76, 0.19), ("side", 0.85, 0.73)):
        r = p.add(key, width, height, 246, "#aa6742")
        for t in (r.X, r.Y):
            r.fill("#633730", t % 0.162 < 0.048, 0.52)
            r.fill("#dca86b", (t + 0.04) % 0.162 < 0.016, 0.71)
            r.fill("#395552", (t + 0.015) % 0.162 < 0.009, 0.8)
        r.mottle(0.012, 0.017, 0.23)
        r.light(r.oval(width / 2, height / 2, width * 0.37, height * 0.28, 0.08), "#dbc59d", 0.41)
        r.shade((r.Y < 0.017) | (r.Y > height - 0.017), w.INK, 0.77)
        if key == "back":
            for x in (0.29, 0.61, 0.94, 1.26):
                for y in (0.15, 0.36):
                    r.shade(r.oval(x, y, 0.063, 0.046, 0.017), w.INK, 0.62)
                    r.fill("#552f29", r.oval(x, y, 0.018, 0.018))
        if key == "seat":
            r.fill("#634831", r.line(0.087, 0.12, 0.17, 0.23, 0.029))
            for i in range(6):
                x, y = 0.081 + 0.016 * i, 0.127 + 0.019 * i
                r.fill(w.BONE, r.line(x, y, x + 0.04, y - 0.025, 0.007))


def model(m):
    # Follow the broken springs at the join, with the piping dropping with the cushions.
    m.box("welt", -0.99, 0.525, 0.085, 0.276, -0.415, 0.416, solid=True)
    for x in (-0.87, 0.41):
        for z in (-0.34, 0.34):
            if not m.far:
                m.box("feet", x - 0.045, x + 0.045, 0, 0.085, z - 0.04, z + 0.04, sides="NSEW")
    if m.far:
        m.box("side", -1, 0.54, 0.26, 0.9, -0.45, -0.17, faces={"S": "back"})
        m.box("welt", -0.82, 0.36, 0.276, 0.428, -0.17, 0.45, faces={"U": "seat"})
        for x in (-1, 0.36):
            m.box("side", x, x + 0.18, 0, 0.617, -0.17, 0.43, faces={"U": "welt"})
    else:
        def cushion(xs, profile, cloth):
            # Eight corners around the end of the roll, from front hem over the top.
            rings = [[(x, y + sag, z) for y, z in profile] for x, sag in xs]
            for n, (a, b) in enumerate(zip(rings, rings[1:])):
                for i in range(8):
                    j = (i + 1) % 8
                    r = m.p[cloth.get(i, "welt")]
                    uv = r.uv(r.mw * n / (len(xs) - 1), 0, r.mw * (n + 1) / (len(xs) - 1), r.mh)
                    m.out.quad([a[i], b[i], b[j], a[j]], uv)
            # Project the roll ends in the YZ plane so the plaid continues across the bevels.
            u, v, right, top = m.p["side"].uv()
            for end in (rings[0], rings[-1][::-1]):
                for i in (1, 3, 5):
                    pts = [end[0], end[i], end[i + 1], end[i + 2]]
                    m.out.quad_uv(pts, [(u + (z + 0.45) / 0.9 * (right - u), v + y / 0.9 * (top - v))
                                        for x, y, z in pts])
        cushion([(-1, 0), (-0.23, -0.035), (0.54, 0)],
                [(0.24,-0.24),(0.36,-0.16),(0.8,-0.215),(0.9,-0.275),
                 (0.9,-0.405),(0.845,-0.45),(0.26,-0.44),(0.2,-0.37)], {1: "back", 5: "side"})
        m.hit(-1, 0.54, 0.22, 0.88, -0.45, -0.19)
        for x in (-1, 0.36):
            cushion([(x, 0), (x + 0.09, 0.032), (x + 0.18, 0)],
                    [(0.19,0.425),(0.51,0.443),(0.58,0.391),(0.59,-0.184),
                     (0.55,-0.26),(0.23,-0.26),(0.15,-0.18),(0.13,0.35)], {2: "side"})
            m.hit(x, x + 0.18, 0.12, 0.6, -0.23, 0.43)
        for ends in ([(-0.82,0),(-0.54,-0.016),(-0.237,-0.065)], [(-0.223,-0.065),(0.1,-0.025),(0.36,0)]):
            cushion(ends, [(0.313,0.45),(0.407,0.45),(0.46,0.398),(0.46,-0.17),
                           (0.42,-0.207),(0.31,-0.207),(0.27,-0.15),(0.27,0.397)], {2: "seat" if ends[0][0] < -0.5 else "side"})
            m.hit(ends[0][0], ends[-1][0], 0.276, 0.425, -0.17, 0.45)
    m.box("cooler", 0.602, 0.988, 0, 0.32, -0.071, 0.34, sides="NSEW")
    m.box("lid", 0.59, 1, 0.32, 0.382, -0.085, 0.355)
    m.hit(0.59, 1, 0, 0.382, -0.085, 0.355)
    if not m.far:
        m.box("trim", 0.65, 0.94, 0.19, 0.22, 0.341, 0.372)
        for x in (0.65, 0.91):
            m.box("trim", x, x + 0.03, 0.22, 0.29, 0.328, 0.372)


if __name__ == "__main__":
    w.build(__file__, 835, paint, model)
