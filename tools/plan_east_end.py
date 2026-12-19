"""The east end of East-West, drawn for walaby (NOW item 647): a full diamond with the country road
col_6_2, cut down in a hurry to a T. Writes art/map/plan_east_end.svg and checks the drawing's own rules.

walaby, 2026-12-18 evening: "this interchange should look like a 4 way that was hastily modified into a T
with the barricades and explosives they had when it all went down." He picked Gemini's concept 3, the view
from above (staging/gemini_desktop/concepts/east_end_3_above.webp), on 2026-12-19: the western exit and
entrance kept, barriers sealing the underpass, both eastern ramps and the six lanes beyond blown at their roots.

Where things are comes from the map, not from this file's guesses:
- East-West's line and its end at (9882, -392.6): mods/base/maps/region.json.
- col_6_2 at x 9550, its bridge from z -554 to -192 (deck 16.4 m at the crossing): the same.
- The four ramps: tools/make_region.py's own interchange() for this crossing with partial=True and the
  diamond's lengths (240 m along the country road, 350 m along the motorway), run in a scratch copy on
  2026-12-19; the run's places are copied below. Only the two western ones are kept.
Nothing in the game changes until walaby approves this drawing.

python tools/plan_east_end.py        (prints PLAN_EAST_END: PASS or FAIL)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "art", "map", "plan_east_end.svg")

EW = [(7758, -261), (7876, -268), (7994, -275), (8112, -282), (8230, -290), (8348, -297), (8466, -304),
      (8584, -312), (8702, -319), (8820, -326), (8938, -334), (9056, -341.1), (9174.1, -348.4),
      (9292.1, -355.8), (9410.1, -363.2), (9528.0, -370.5), (9646.0, -377.9), (9764.0, -385.3), (9882.0, -392.6)]
EW_END = (9882.0, -392.6)
COL_X = 9550.0
BRIDGE = (-554.4, -191.9)          # z of the country road's raised stretch
MAP_EDGE_X = 9950.0                # extent 99 at 100 m a square: the region's east edge
LANES, LANE_W, MEDIAN, SHOULDER = 3, 3.5, 4.0, 3.0

# make_region's interchange(), partial=True, at this crossing (scratch run 2026-12-19)
RAMPS = {
    "SW exit, eastbound off to the country road (kept)": ("kept", [(9200.7, -350.1), (9255.2, -341.3), (9309.4, -330.1), (9362.6, -315.4), (9414.0, -295.2), (9461.7, -267.4), (9502.5, -230.4), (9532.5, -184.2), (9550.0, -131.9)]),
    "NW entrance, country road on to westbound (kept)": ("kept", [(9550.0, -611.9), (9529.1, -549.3), (9493.0, -494.1), (9444.3, -449.6), (9387.6, -415.7), (9326.9, -389.6), (9264.2, -368.5), (9200.7, -350.1)]),
    "SE entrance, on to eastbound (cut)": ("cut", [(9550.0, -131.9), (9571.0, -194.5), (9607.0, -249.7), (9655.7, -294.2), (9712.4, -328.1), (9773.1, -354.2), (9835.8, -375.3), (9899.3, -393.7)]),
    "NE exit, westbound off (cut)": ("cut", [(9899.3, -393.7), (9844.8, -402.5), (9790.6, -413.7), (9737.4, -428.4), (9686.0, -448.6), (9638.3, -476.3), (9597.5, -513.4), (9567.5, -559.6), (9550.0, -611.9)]),
}
DIVERGE_X = 9200.7

# The eastbound lanes funnel into the exit. MUTCD (2009, Section 6C.08 and Table 6C-4; the same formula in
# Part 3's lane reductions): a merging taper L = W x S for 45 mph or more, W the lane's width in feet, S the
# speed in mph. 3.5 m is 11.5 ft; the motorway's speed is 31 m/s, 70 mph: L = 804 ft = 245 m. Two lanes close,
# the median one first. Between two merging tapers a tangent of 2L is the practice of state manuals
# (Maryland MD 104.01); that it is the MUTCD's own number is NOT checked.
W_FT, S_MPH = LANE_W / 0.3048, 70.0
L = W_FT * S_MPH * 0.3048           # metres
RIGHT_ONLY_BY = DIVERGE_X - 90.0    # one lane left 90 m before the exit's nose
TAPER2 = (RIGHT_ONLY_BY - L, RIGHT_ONLY_BY)
TAPER1 = (TAPER2[0] - 2 * L - L, TAPER2[0] - 2 * L)
SEAL_X = COL_X - 18.0               # Jersey barriers across both carriageways at the underpass's west face
BLAST_X = COL_X + 22.0              # the blown edge, just past the bridge's east face
RUBBLE_TO = BLAST_X + 45.0
STUB = 40.0                         # what is left of each cut ramp at the country road, behind barricades

# A roundabout at each ramp top, so both directions of the country road reach both ramps and the exit can turn
# either way (walaby, 2026-12-19: "we need to start making highway ramps accessible from both lanes of traffic.
# why dont you start putting roundabouts at the top"; "many places in indiana do figure 8s"). Single lane.
# Inscribed circle diameter: NCHRP Report 672's typical single-lane range is 105 to 150 ft as SCDOT's criteria
# table quotes it (90 to 180 ft in CDOT's guide); 40 m is 131 ft. Traffic goes round anticlockwise seen from above.
ICD = 40.0
CIRCLE_R = ICD / 2 - 2.5             # the circulating lane's middle line, half a 5 m lane in from the outer edge
CIRCLES = {"north": (COL_X, -611.9), "south": (COL_X, -131.9)}
RAMP_TOP = 120.0                     # how much of each kept ramp's top is bent to meet its circle square on

SIGNS = [   # (x, side, words, what) ; side +1 south (eastbound), -1 north (westbound)
    (TAPER1[0] - 460, 1, "ROAD CLOSED AHEAD", "W20-3, warning, about 1500 ft before the first taper"),
    (TAPER1[0] - 150, 1, "LEFT LANE ENDS", "W9-1, before the first taper"),
    (TAPER2[0] - 150, 1, "LEFT LANE ENDS", "W9-1, before the second taper"),
    (TAPER2[0] + 60, 1, "EXIT ONLY / col road", "guide sign over the one lane left"),
    (SEAL_X - 8, 1, "ROAD CLOSED", "R11-2 on Type 3 barricades with amber lamps, at the seal"),
    (SEAL_X - 8, -1, "ROAD CLOSED", "R11-2 on Type 3 barricades, at the seal"),
]


def ew_z(x):
    for (x0, z0), (x1, z1) in zip(EW, EW[1:]):
        if x0 <= x <= x1:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0)
    return EW[-1][1] if x > EW[-1][0] else EW[0][1]


def poly_len(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def cut_poly(pts, keep):
    """The first keep metres of a line."""
    out, left = [pts[0]], keep
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b)
        if d >= left:
            t = left / d
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            return out
        out.append(b)
        left -= d
    return out


def bezier(p0, p1, p2, p3, n=16):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def to_circle(line, centre):
    """The ramp's line with its top (the end at the country road) bent to meet the circle's edge square on,
    on the circle's side the ramp comes from. Returns the line from the motorway to the circle."""
    if math.dist(line[0], centre) < math.dist(line[-1], centre):
        line = list(reversed(line))                 # from the motorway to the top
    total = poly_len(line)
    keep = cut_poly(line, total - RAMP_TOP)
    p0, before = keep[-1], keep[-2]
    tx, tz = p0[0] - before[0], p0[1] - before[1]
    tl = math.hypot(tx, tz)
    tx, tz = tx / tl, tz / tl
    ux, uz = p0[0] - centre[0], p0[1] - centre[1]
    ul = math.hypot(ux, uz)
    ux, uz = ux / ul, uz / ul                         # from the centre towards where the ramp comes from
    q = (centre[0] + ux * ICD / 2, centre[1] + uz * ICD / 2)
    k = RAMP_TOP * 0.4
    return keep[:-1] + bezier(p0, (p0[0] + tx * k, p0[1] + tz * k), (q[0] + ux * k, q[1] + uz * k), q)


def entry_angle(line, centre):
    """Degrees between the ramp's last stretch and the line to the circle's centre (0: square on)."""
    a, b = line[-2], line[-1]
    d = (b[0] - a[0], b[1] - a[1])
    r = (centre[0] - b[0], centre[1] - b[1])
    c = (d[0] * r[0] + d[1] * r[1]) / (math.hypot(*d) * math.hypot(*r))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def to_carriageway(line, side):
    """The map stores a ramp's motorway end on the motorway's middle line; drawn, it leaves from its own
    carriageway's outer edge (side +1 the eastbound, south; -1 the westbound, north), blended over 200 m."""
    off = (MEDIAN / 2 + LANES * LANE_W) * side
    out, d = [], 0.0
    for i, p in enumerate(line):
        if i:
            d += math.dist(line[i - 1], p)
        f = max(0.0, 1.0 - d / 200.0)
        out.append((p[0], p[1] + off * f))
    return out


def kept_lines():
    out = {}
    for k, (how, line) in RAMPS.items():
        if how == "kept":
            c = min(CIRCLES.values(), key=lambda q: min(math.dist(line[0], q), math.dist(line[-1], q)))
            bent = to_circle(line, c)
            out[k] = (to_carriageway(bent, 1 if "eastbound" in k else -1), c)
    return out


def checks():
    bad = []
    kept = [k for k, (how, _) in RAMPS.items() if how == "kept"]
    if sorted(kept) != sorted(["SW exit, eastbound off to the country road (kept)", "NW entrance, country road on to westbound (kept)"]):
        bad.append("E1 the kept ramps are not the western exit and entrance")
    for k, (how, pts) in RAMPS.items():
        if how == "kept" and max(p[0] for p in pts) > COL_X + 0.1:
            bad.append("E2 a kept ramp reaches east of the bridge: " + k)
    if not (TAPER1[1] - TAPER1[0] >= L - 0.1 and TAPER2[1] - TAPER2[0] >= L - 0.1):
        bad.append("E3 a merging taper is shorter than L = WS (%.0f m)" % L)
    if not (TAPER1[1] <= TAPER2[0] - 2 * L + 0.1):
        bad.append("E4 less than 2L between the two tapers")
    if not (RIGHT_ONLY_BY < DIVERGE_X):
        bad.append("E5 the lanes are not down to one before the exit's nose")
    if not (DIVERGE_X < SEAL_X < COL_X < BLAST_X < EW_END[0]):
        bad.append("E6 the order along the road is wrong (exit, seal, bridge, blown edge, old end)")
    if not (105 * 0.3048 - 0.1 <= ICD <= 150 * 0.3048 + 0.1):
        bad.append("E8 the roundabout's inscribed circle (%.0f m) is outside NCHRP 672's 105 to 150 ft" % ICD)
    for k, (line, c) in kept_lines().items():
        if entry_angle(line, c) > 20.0:
            bad.append("E9 %s meets its circle %.0f degrees off square" % (k, entry_angle(line, c)))
    for name, c in CIRCLES.items():
        if not (c[1] + ICD / 2 < BRIDGE[0] or c[1] - ICD / 2 > BRIDGE[1]):
            bad.append("E10 the %s roundabout stands on the bridge" % name)
    if TAPER1[0] < EW[0][0] + 300:
        bad.append("E7 the first sign falls off the drawing")
    return bad


def svg():
    x0, x1, z0, z1 = 7700.0, 9990.0, -480.0, -160.0
    s = 0.62
    W, H = (x1 - x0) * s, (z1 - z0) * s
    # the detail: the crossing, larger
    dx0, dx1, dz0, dz1 = 9150.0, 9990.0, -700.0, -80.0
    ds = 1.25
    DW, DH = (dx1 - dx0) * ds, (dz1 - dz0) * ds
    pad, head = 30.0, 120.0
    total_w = max(W, DW) + 2 * pad
    total_h = head + H + 70 + DH + 330
    o = []
    o.append('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Arial, Helvetica, sans-serif">' % (total_w, total_h, total_w, total_h))
    o.append('<rect width="100%" height="100%" fill="#f4f1e8"/>')
    o.append('<text x="%d" y="34" font-size="22" font-weight="bold">The east end of East–West: a diamond cut down in a hurry to a T, a roundabout at each ramp top (item 647)</text>' % pad)
    o.append('<text x="%d" y="58" font-size="13">Draft 3, Claude on the PC, 2026-12-19, from Gemini\'s concept 3 (walaby\'s pick). North is up. Places from mods/base/maps/region.json and tools/make_region.py\'s own ramps.</text>' % pad)
    o.append('<text x="%d" y="78" font-size="13">For walaby to approve before anything is built. Nothing in the game has changed.</text>' % pad)

    def panel(ox, oy, px0, pz0, sc, detail):
        P = lambda x, z: (ox + (x - px0) * sc, oy + (z - pz0) * sc)
        pts = lambda line: " ".join("%.1f,%.1f" % P(x, z) for x, z in line)
        half = LANES * LANE_W + MEDIAN / 2 + SHOULDER
        xs = [p[0] for p in EW]
        # regrowth past the blown edge, and the map's edge
        ex, ez = P(MAP_EDGE_X, -800)
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#cfd8c0"/>' % (P(RUBBLE_TO, 0)[0], oy, (MAP_EDGE_X - RUBBLE_TO) * sc, 2000))
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#2f5d2f" stroke-width="2" stroke-dasharray="8 5"/>' % (ex, oy, ex, oy + 2000))
        # the motorway: two carriageways, up to the blown edge
        for side in (1, -1):
            inner = MEDIAN / 2 * side
            outer = (MEDIAN / 2 + LANES * LANE_W + SHOULDER) * side
            top = [(x, ew_z(x) + inner) for x in xs if x <= BLAST_X] + [(BLAST_X, ew_z(BLAST_X) + inner)]
            bot = [(BLAST_X, ew_z(BLAST_X) + outer)] + [(x, ew_z(x) + outer) for x in reversed(xs) if x <= BLAST_X]
            o.append('<polygon points="%s" fill="#5b5b5b"/>' % pts(top + bot))
        # what is left of the old lanes past the blown edge: rubble, then the old line in the trees
        o.append('<polygon points="%s" fill="#8a8170" opacity="0.9"/>' % pts([(BLAST_X, ew_z(BLAST_X) - half), (RUBBLE_TO, ew_z(RUBBLE_TO) - half + 4), (RUBBLE_TO, ew_z(RUBBLE_TO) + half - 3), (BLAST_X, ew_z(BLAST_X) + half)]))
        o.append('<polyline points="%s" fill="none" stroke="#7d7d7d" stroke-width="%.1f" stroke-dasharray="3 6" opacity="0.6"/>' % (pts([(RUBBLE_TO, ew_z(RUBBLE_TO)), EW_END]), 2 * half * sc))
        # the blown edge, ragged
        rag = []
        n = 14
        for i in range(n + 1):
            z = -half + 2 * half * i / n
            rag.append((BLAST_X + (4.0 if i % 2 else -3.0), ew_z(BLAST_X) + z))
        o.append('<polyline points="%s" fill="none" stroke="#c0392b" stroke-width="3"/>' % pts(rag))
        # the closed stretch of the eastbound carriageway past the exit, and of the westbound past the entrance
        for side in (1, -1):
            inner = MEDIAN / 2 * side
            outer = (MEDIAN / 2 + LANES * LANE_W) * side
            poly = [(DIVERGE_X, ew_z(DIVERGE_X) + inner), (SEAL_X, ew_z(SEAL_X) + inner), (SEAL_X, ew_z(SEAL_X) + outer), (DIVERGE_X + 40, ew_z(DIVERGE_X + 40) + outer)]
            o.append('<polygon points="%s" fill="url(#hatch)" opacity="0.85"/>' % pts(poly))
        # the two merging tapers on the eastbound (south) carriageway: lane 1 (median side), then lane 2
        for (a, b), lane in ((TAPER1, 1), (TAPER2, 2)):
            zi = MEDIAN / 2 + (lane - 1) * LANE_W
            zo = MEDIAN / 2 + lane * LANE_W
            tri = [(a, ew_z(a) + zi), (b, ew_z(b) + zo), (b, ew_z(b) + zi)]
            o.append('<polygon points="%s" fill="#f39c12" opacity="0.85"/>' % pts(tri))
        clo = [(TAPER1[1], ew_z(TAPER1[1]) + MEDIAN / 2), (DIVERGE_X, ew_z(DIVERGE_X) + MEDIAN / 2), (DIVERGE_X, ew_z(DIVERGE_X) + MEDIAN / 2 + LANE_W), (TAPER1[1], ew_z(TAPER1[1]) + MEDIAN / 2 + LANE_W)]
        o.append('<polygon points="%s" fill="url(#hatch)"/>' % pts(clo))
        clo2 = [(TAPER2[1], ew_z(TAPER2[1]) + MEDIAN / 2 + LANE_W), (DIVERGE_X, ew_z(DIVERGE_X) + MEDIAN / 2 + LANE_W), (DIVERGE_X, ew_z(DIVERGE_X) + MEDIAN / 2 + 2 * LANE_W), (TAPER2[1], ew_z(TAPER2[1]) + MEDIAN / 2 + 2 * LANE_W)]
        o.append('<polygon points="%s" fill="url(#hatch)"/>' % pts(clo2))
        # the median line
        o.append('<polyline points="%s" fill="none" stroke="#e9e3c9" stroke-width="1"/>' % pts([(x, ew_z(x)) for x in xs if x <= BLAST_X] + [(BLAST_X, ew_z(BLAST_X))]))
        # the country road and its bridge
        cw = 9.0
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#7a7a7a"/>' % (P(COL_X - cw / 2, 0)[0], oy, cw * sc, 2000))
        bx, bz = P(COL_X - cw / 2 - 1.5, BRIDGE[0])
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#9b8f7a" stroke="#3b3b3b" stroke-width="1"/>' % (bx, bz, (cw + 3) * sc, (BRIDGE[1] - BRIDGE[0]) * sc))
        # the ramps
        for name, (how, line) in RAMPS.items():
            if how == "kept":
                line = kept_lines()[name][0]          # from the motorway up to the circle
                if min(math.dist(RAMPS[name][1][0], c) for c in CIRCLES.values()) < 1.0:
                    line = list(reversed(line))       # an entrance: traffic runs from the circle down to the motorway
                o.append('<polyline points="%s" fill="none" stroke="#d35400" stroke-width="%.1f" stroke-linecap="round"/>' % (pts(line), max(3.0, 6.0 * sc)))
                # arrows painted on it, two along its length
                for t in (0.2, 0.5, 0.8):
                    seg = cut_poly(line, poly_len(line) * t)
                    a, b = seg[-2], seg[-1]
                    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
                    cx, cy = P(*b)
                    o.append('<path d="M -10 -8 L 11 0 L -10 8 z" fill="#ffffff" stroke="#a04000" stroke-width="1.5" transform="translate(%.1f,%.1f) rotate(%.1f)"/>' % (cx, cy, ang))
            else:
                stub = cut_poly(line if line[0][0] == COL_X else list(reversed(line)), STUB + ICD / 2)[1:]
                c0 = min(CIRCLES.values(), key=lambda q: math.dist(q, stub[0]))
                stub = [(c0[0] + ICD / 2 * 0.8, c0[1] + (stub[0][1] - c0[1]) * 0.3)] + stub
                o.append('<polyline points="%s" fill="none" stroke="#9e9e9e" stroke-width="%.1f" stroke-dasharray="6 6" opacity="0.7"/>' % (pts(line), max(2.0, 5.0 * sc)))
                o.append('<polyline points="%s" fill="none" stroke="#6d6d6d" stroke-width="%.1f"/>' % (pts(stub), max(3.0, 6.0 * sc)))
                bxx, bzz = P(*stub[-1])
                o.append('<rect x="%.1f" y="%.1f" width="10" height="10" fill="#c0392b" transform="rotate(45 %.1f %.1f)"/>' % (bxx - 5, bzz - 5, bxx, bzz))
        # the two roundabouts at the ramp tops: an island, the ring, the way round
        for cname, (cx0, cz0) in CIRCLES.items():
            ccx, ccz = P(cx0, cz0)
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#6a6a6a"/>' % (ccx, ccz, ICD / 2 * sc))
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#9cbf7a" stroke="#e9e3c9" stroke-width="1"/>' % (ccx, ccz, (ICD / 2 - 5.0) * sc))
            if detail:
                for a in (30, 150, 270):
                    r = CIRCLE_R * sc
                    ax, az = ccx + r * math.cos(math.radians(a)), ccz - r * math.sin(math.radians(a))
                    o.append('<path d="M -5 -4 L 6 0 L -5 4 z" fill="#ffffff" transform="translate(%.1f,%.1f) rotate(%.1f)"/>' % (ax, az, -a - 90))
        # the seal across both carriageways at the underpass
        sx, sz0 = P(SEAL_X, ew_z(SEAL_X) - half)
        _, sz1 = P(SEAL_X, ew_z(SEAL_X) + half)
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ecf0f1" stroke-width="5"/>' % (sx, sz0, sx, sz1))
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c0392b" stroke-width="5" stroke-dasharray="5 5"/>' % (sx, sz0, sx, sz1))
        # signs
        for x, side, words, _ in SIGNS:
            if px0 <= x <= px0 + 5000:
                z = ew_z(x) + side * (half + 6)
                cx, cy = P(x, z)
                o.append('<circle cx="%.1f" cy="%.1f" r="4" fill="#f1c40f" stroke="#000" stroke-width="1"/>' % (cx, cy))
                if detail or words in ("ROAD CLOSED AHEAD", "LEFT LANE ENDS"):
                    o.append('<text x="%.1f" y="%.1f" font-size="%d" text-anchor="middle">%s</text>' % (cx, cy + (16 if side > 0 else -8), 11 if detail else 10, words))
        # labels
        def lab(x, z, t, size=12, anchor="start", color="#000"):
            cx, cy = P(x, z)
            o.append('<text x="%.1f" y="%.1f" font-size="%d" text-anchor="%s" fill="%s">%s</text>' % (cx, cy, size, anchor, color, t))
        if detail:
            lab(9555, -650, "col_6_2, country road, north", 12)
            lab(9555, -90, "south", 12)
            lab(9250, -470, "ON: north-west entrance, down to westbound, to the city", 12, color="#a04000")
            lab(9250, -250, "OFF: south-west exit, up from eastbound", 12, color="#a04000")
            lab(9560, -505, "bridge, deck 16.4 m", 11)
            lab(9576, -640, "roundabout, 40 m across", 11)
            lab(9576, -100, "roundabout, 40 m across", 11)
            lab(9615, -560, "NE exit: stub 40 m, barricaded", 11, color="#555")
            lab(9615, -170, "SE entrance: stub 40 m, barricaded", 11, color="#555")
            lab(SEAL_X - 4, ew_z(SEAL_X) - 62, "Jersey barriers seal the underpass", 11, "end")
            lab(BLAST_X + 6, ew_z(BLAST_X) + 34, "blown edge, rubble", 11, color="#c0392b")
            lab(9700, ew_z(9700) - 20, "old lanes in the young trees", 11, color="#2f5d2f")
            lab(EW_END[0], EW_END[1] + 34, "old end (9882, -393)", 10, "end")
            lab(MAP_EDGE_X - 4, -660, "map edge", 10, "end", "#2f5d2f")
            lab(9230, ew_z(9230) + 48, "closed, hatched", 11)
        else:
            lab(7790, ew_z(7790) - 60, "East–West from the city: eastbound on the south side, westbound on the north", 12)
            lab(TAPER1[0], ew_z(TAPER1[0]) + 48, "taper 1: the median lane ends (%.0f m)" % L, 11)
            lab(TAPER2[0], ew_z(TAPER2[0]) + 48, "taper 2: the middle lane ends", 11)
            lab(DIVERGE_X, ew_z(DIVERGE_X) + 70, "the one lane left exits", 11, "middle")
    o.append('<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#5b5b5b"/><line x1="0" y1="0" x2="0" y2="6" stroke="#f39c12" stroke-width="2.5"/></pattern></defs>')
    oy1 = head
    o.append('<text x="%d" y="%.0f" font-size="15" font-weight="bold">1. The approach, %.2f px a metre: the eastbound lanes funnel into the one exit</text>' % (pad, oy1 - 8, s))
    o.append('<g clip-path="url(#c1)">')
    o.append('<clipPath id="c1"><rect x="%d" y="%.1f" width="%.1f" height="%.1f"/></clipPath>' % (pad, oy1, W, H))
    panel(pad, oy1, x0, z0, s, False)
    o.append('</g><rect x="%d" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#333"/>' % (pad, oy1, W, H))
    # scale bar
    o.append('<line x1="%d" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="3"/><text x="%d" y="%.1f" font-size="11">500 m</text>' % (pad + 10, oy1 + H - 12, pad + 10 + 500 * s, oy1 + H - 12, pad + 10, oy1 + H - 18))
    oy2 = oy1 + H + 70
    o.append('<text x="%d" y="%.0f" font-size="15" font-weight="bold">2. The crossing, %.2f px a metre: the T that is left</text>' % (pad, oy2 - 8, ds))
    o.append('<clipPath id="c2"><rect x="%d" y="%.1f" width="%.1f" height="%.1f"/></clipPath><g clip-path="url(#c2)">' % (pad, oy2, DW, DH))
    panel(pad, oy2, dx0, dz0, ds, True)
    o.append('</g><rect x="%d" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#333"/>' % (pad, oy2, DW, DH))
    o.append('<line x1="%d" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="3"/><text x="%d" y="%.1f" font-size="11">100 m</text>' % (pad + 10, oy2 + DH - 12, pad + 10 + 100 * ds, oy2 + DH - 12, pad + 10, oy2 + DH - 18))
    ny = oy2 + DH + 30
    notes = [
        "How it works: from the city you drive east, the median lane ends, then the middle one; the one lane left becomes the exit up to the south roundabout: yield, go round,",
        "and leave north over the bridge or south. From the country road, either way, the north roundabout takes you on to the north-west ramp, westbound to the city. Past the exit both carriageways are closed, sealed at the bridge.",
        "Under the bridge the old lanes run 22 m to the blown edge, then rubble and young trees to the map's edge. The eastern ramps are 40 m stubs behind barricades.",
        "Roundabouts: one lane, 40 m (131 ft) across, inside NCHRP 672's single-lane 105 to 150 ft (SCDOT's table); each kept ramp's top bent to meet it square on.",
        "Numbers: merging taper L = W x S = 11.5 ft x 70 mph = 804 ft (245 m), MUTCD 2009 6C.08; 2L between the two tapers is state practice (Maryland), not checked in the MUTCD.",
        "Signs, words as on the MUTCD's signs, recalled and not checked against its text: ROAD CLOSED AHEAD (W20-3), LEFT LANE ENDS (W9-1), ROAD CLOSED (R11-2) on Type 3 barricades.",
        "The ramps are drawn to the motorway's middle line, as the map stores them; in the game they join at the outer lane.",
        "LEFT OUT, not yet drawn: the ramps' grades and heights (the map tool makes them); lights, guardrail ends and drainage; the scorch marks of the explosives;",
        "whether the traffic can close lanes one by one (today the game closes a whole stretch of road; lane closures would be the Mac's); the barricade, Jersey barrier and",
        "blown-edge models (Gemini in Antigravity's pack, items 3 to 5, not yet made); what the police or anyone does there; the south end of North–South (next).",
    ]
    for i, t in enumerate(notes):
        o.append('<text x="%d" y="%.1f" font-size="12.5">%s</text>' % (pad, ny + i * 19, t))
    o.append('</svg>')
    return "\n".join(o)


def main():
    bad = checks()
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg())
    print("taper L %.0f m; taper 1 %.0f to %.0f; taper 2 %.0f to %.0f; exit nose %.0f; seal %.0f; bridge %.0f; blown edge %.0f; old end %.0f" % (
        L, TAPER1[0], TAPER1[1], TAPER2[0], TAPER2[1], DIVERGE_X, SEAL_X, COL_X, BLAST_X, EW_END[0]))
    for b in bad:
        print(b)
    print("PLAN_EAST_END: %s" % ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
