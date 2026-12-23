# The Borg 220's cab inside: dash, instruments, mirror, visors, and the wheel a parked truck shows. Run by art/borg220.py,
# in its names. The cab and the wheel are drawn within 30 m (mods/base/figures/borg_220.json, "near").
cab = new("cab", (0, -.30, WAIST))
DY, DZ = SEAT[1] - .56, 1.305                                                             # the dash's near edge, and its top
cab.grid([[(-.88, -1.34, 1.300), (0, -1.42, 1.312), (.88, -1.34, 1.300)], [(-.90, DY, DZ), (0, DY, DZ), (.90, DY, DZ)]], (0, 0, 1), facia)
q = [(.87, DY, DZ), (-.87, DY, DZ), (-.87, DY + .045, .905), (.87, DY + .045, .905)]
cab.face(q, (0, 1, 0), [spot(DASH, u, v) for u, v in ((0, .40), (1.74, .40), (1.74, 0), (0, 0))])
cab.face([(.87, DY + .045, .905), (-.87, DY + .045, .905), (-.87, DY - .20, .80), (.87, DY - .20, .80)], (0, .3, -1), facia)
x0, x1 = SEAT[0] - .20, SEAT[0] + .20                                            # the hood over the dials
lo = [(x0, DY + .012, DZ - .004), (x1, DY + .012, DZ - .004), (x1 - .02, DY - .14, DZ - .004), (x0 + .02, DY - .14, DZ - .004)]
cab.slab(lo, [(x, y - (.012 if y > DY - .1 else 0), DZ + .062) for x, y, z in lo], facia, skip="n0")
cab.face([(x1 - .01, DY - .050, 1.185), (x0 + .01, DY - .050, 1.185), (x0 + .01, DY - .075, 1.355), (x1 - .01, DY - .075, 1.355)], (0, 1, 0), on(DIALS), role="marking")
cab.box((-.135, -.545, 1.672), (.135, -.520, 1.747), lambda p: spot(MIRROR, .1 + (p[0] + .135) * .1, .05 + (p[2] - 1.672) * 1.5), skip="f")     # the mirror on the screen
cab.tube((0, -.53, 1.72), (0, -.56, 1.80), .010, .010, 4, facia)
for x, down in ((SEAT[0], False), (-SEAT[0], True)):                              # sun visors: the passenger's is down
    q = [(x - .26, -.43, 1.772), (x + .26, -.43, 1.772), (x + .26, -.29, 1.775), (x - .26, -.29, 1.775)] if not down else \
        [(x - .26, -.435, 1.775), (x + .26, -.435, 1.775), (x + .26, -.475, 1.635), (x - .26, -.475, 1.635)]
    cab.slab(q, [(a, b + (.012 if down else 0), c - (0 if down else .014)) for a, b, c in q], lining)

# the steering wheel, lying flat like a plate before it is leaned towards the driver (art/driver.py says why)
HUB = (SEAT[0], SEAT[1] - .44, SEAT[2] + .02)
steering = new("steering_wheel", HUB, "chassis", lean=-70.0)
N, RIM = 14, .19
pts = [(HUB[0] + math.cos(math.tau * i / N) * RIM, HUB[1] + math.sin(math.tau * i / N) * RIM, HUB[2]) for i in range(N)]
for i in range(N):
    steering.tube(pts[i], pts[(i + 1) % N], .019, .019, 5, facia)
for deg in (0, 180, 55, 125):                                                     # +Y is the bottom of the wheel
    a = math.radians(deg)
    w = .026 if deg in (0, 180) else .017
    p0, p1 = (HUB[0] + math.cos(a) * .05, HUB[1] + math.sin(a) * .05, HUB[2]), (HUB[0] + math.cos(a) * (RIM - .01), HUB[1] + math.sin(a) * (RIM - .01), HUB[2])
    steering.tube(p0, p1, w, w, 4, facia, squash=.45)
steering.tube((HUB[0], HUB[1] + .008, HUB[2] - .02), (HUB[0], HUB[1] + .008, HUB[2] + .034), .078, .066, 10, facia, squash=.82)
steering.face([(HUB[0] + math.cos(math.tau * k / 10) * .066, HUB[1] + .008 + math.sin(math.tau * k / 10) * .054, HUB[2] + .034) for k in range(10)], (0, 0, 1),
              lambda p: spot(BADGE, .12 + (p[0] - HUB[0]) * 1.55, .12 - (p[1] - HUB[1] - .008) * 1.9))
steering.tube((HUB[0], HUB[1], HUB[2] - .02), (HUB[0], HUB[1], HUB[2] - .24), .032, .032, 6, facia)
