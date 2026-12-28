"""Three-meter run. Half posts meet at each repeat, with wire visible through the tears."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_levee_build as w


def paint(p):
    w.timber(p)
    r = p.add("galvanized", 0.14, 1.8, 132, "#82847b")
    r.light(r.X < 0.035, w.BONE, 0.45)
    r.fill(w.RUST, (r.Y < 0.47) & (r.noise(0.04, 0.08) > 0.53))
    r = p.add("sheet", 2.6, 1.53, 149)
    w.tarp(r, "#326990")
    r.fill("#9abad1", r.noise(0.2, 0.12) > 0.68, 0.34)
    r.fill("#9b9e89", r.line(1.56, 0.65, 2.04, 1.06, 0.16), 0.87)
    r.fill("#a7afaa", r.line(1.66, 1.09, 1.95, 0.63, 0.12), 0.91)
    r.shade(r.Y < 0.21 * r.noise(0.21, 0.13), "#2c3323", 0.73)


def links(m):
    # Clip both families of diamond wires to the frame. No opaque backing.
    for s in (-1, 1):
        for i in range(-7, 17):
            x = i * 0.191 - 1.43
            lo = max(0, -1.43 - x)
            hi = min(1.35, 1.43 - x)
            if hi <= lo:
                continue
            a, b = s * (x + lo), s * (x + hi)
            y, h = 0.1 + 1.2 * lo, 0.1 + 1.2 * hi
            z = -0.064 + s * 0.005
            face = [(a - 0.009,y,z), (a + 0.009,y,z), (b + 0.009,h,z), (b - 0.009,h,z)]
            m.out.quad(face, m.p["galvanized"].uv())
            m.out.quad(face[::-1], m.p["iron"].uv())


def model(m):
    for a in (-1.5, 1.43):
        m.box("galvanized", a, a + 0.07, 0, 1.8, -0.15, 0.01, sides="NSU" + ("E" if a < 0 else "W") if m.far else "NSEWU", solid=True)
    for y in (0.075, 1.69):
        m.box("iron", -1.43, 1.43, y, y + 0.055, -0.098, -0.026, sides="NSU" if m.far else "NSUD")
    m.hit(-1.43, 1.43, 0.075, 1.745, -0.098, 0.025)
    if not m.far:
        links(m)
    for x in (-1.21, 1.21):
        m.beam("iron", (x, 1.55, 0.043), (x, 1.74, -0.063), 0.026, 0.024)
    if not m.far:
        for x in (-0.76, -0.24, 0.23, 0.74):
            m.beam("iron", (x, 1.52, 0.04), (x, 1.74, -0.063), 0.022, 0.022)
    edge = [(-1.3,0.27),(-0.94,0.18),(-0.82,0.5),(-0.8,0.2),(-0.39,0.29),
            (-0.03,0.23),(0.16,0.3),(0.21,0.94),(0.32,0.46),(0.7,0.25),(1.3,0.42)]
    if m.far:
        edge = [edge[i] for i in (0, 3, 6, 7, 8, 10)]
    for i, ((a, h), (b, k)) in enumerate(zip(edge, edge[1:])):
        pts = [(a,h,0.018 + 0.044 * (i % 2)), (b,k,0.018 + 0.044 * ((i + 1) % 2)),
               (b,1.68 - 0.054 * (1 - abs(b)/1.3),0.01), (a,1.68 - 0.054 * (1 - abs(a)/1.3),0.01)]
        uv = m.p["sheet"].uv(a + 1.3, 0, b + 1.3, 1.53)
        m.out.quad(pts, uv)
        m.out.quad(pts[::-1], w.op.flip(uv))
    m.beam("worn", (-1.4,0.54,0.096), (-0.28,0.69,0.096), 0.06, 0.17, caps=True)
    m.beam("beam", (-1.36,0.87,0.096), (-0.47,0.79,0.096), 0.06, 0.14, caps=True)
    m.beam("rail", (0.67,0.12,0.105), (1.32,1.17,0.105), 0.09, 0.16, caps=True, solid=True)
    m.hit(-1.41, -0.28, 0.46, 0.94, 0, 0.126)


if __name__ == "__main__":
    w.build(__file__, 836, paint, model, (512, 640))
