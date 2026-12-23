# The Borg 220's one picture: every piece of it, painted from numbers. Run by art/borg220.py, in its names.
# Pieces are painted in metres, y up. White is where the car's own paint shows; car.coat says where the gloss coat is.
sheet = op.Sheet(1024, 512, ss=3, seed=22, base="#f4f4f4")
BRAND = borg_badge.colours()
WHITE, GAP, RUBBER, PLASTIC, DIRT = "#f5f5f5", "#050506", "#1b1c1e", "#17181b", "#8d7d66"


def piece(w, h, mw, mh, name, gloss=0.0, colour=None):
    r = sheet.place(w, h, mw, mh, name=name)
    car.coat(r, 1.0, gloss)
    if colour:
        r.fill(colour)
    return r


SIDE = piece(768, 128, 5.90, 1.0, "side, nose at the left", 1, WHITE)
FRONT = piece(80, 48, .98, .60, "behind the lamps, one half", 1, WHITE)
FLARE = piece(96, 64, 1.0, .70, "flare")
HOOD = piece(72, 136, .85, 1.66, "bonnet, one half", 1, WHITE)
ROOFTOP = piece(64, 112, .84, 1.50, "roof, one half", 1, WHITE)
MESH = piece(184, 64, 1.20, .42, "grille, behind the bars")
BADGE = piece(72, 72, .24, .24, "badge", 1)
NAME = piece(64, 24, .24, .09, "220", 1, WHITE)
FOURBY = piece(96, 48, .46, .23, "4x4", 1, WHITE)
TAILGATE = piece(224, 64, 1.72, .50, "tailgate", 1, WHITE)
HEADL = piece(88, 88, .28, .29, "headlamp", 1)
AMBER = piece(72, 88, .26, .29, "headlamp's amber end", 1)
TAILL = piece(40, 104, .19, .51, "tail lamp", 1)
BUMPF = piece(176, 48, 1.36, .36, "front bumper, one half", 1)
BUMPR = piece(176, 40, 1.36, .27, "back bumper, one half", 1)
WHEELF = piece(176, 176, .82, .82, "wheel")
TREAD = piece(96, 32, 1.0, .24, "tread")
SEATB = piece(72, 88, .52, .66, "seat")
BENCH = piece(160, 56, 1.6, .50, "back seat")
CARD = piece(120, 80, 1.15, .78, "inside of a door")
UNDER = piece(56, 168, 1.9, 5.9, "underside")
ENGINE = piece(104, 128, 1.20, 1.50, "engine bay")
BEDFLOOR = piece(80, 96, 1.72, 2.06, "bed floor")
BEDSIDE = piece(96, 24, 2.1, .47, "bed side")
PLATE = piece(56, 28, .30, .15, "number plate")
MIRROR = piece(32, 32, .215, .21, "mirror glass", 1)
DASH = piece(232, 56, 1.74, .40, "dashboard")
DIALS = piece(96, 40, .38, .15, "dials")
FARCAB = piece(112, 32, 1.90, .50, "far side windows")
SATIN, LINER, CARPET, LINING, FACIA, CLOTH = (piece(24, 24, .4, .4, n) for n in ("black trim", "wheel housing", "carpet", "roof lining", "dark plastic", "seat cloth"))
GLOSS = piece(24, 24, .4, .4, "plain paint", 1, WHITE)
DARKGLASS = piece(24, 24, .4, .4, "far glass", 1, "#16191d")
CHROME = piece(24, 48, .4, .4, "chrome", 1)

EDGE = [(-2.90, 1.170)] + TOP[:-1] + [(SCREEN - .001, 1.338), (SCREEN + .001, 1.225)] + DOOR_TOP[1:] + [(CAB + .001, 1.305), (CAB + .022, RAIL), (3.0, RAIL)]


def gap(r, mask, glow=None):
    """A panel gap: a dark line, and a little light on its lower or back edge."""
    car.matt(r, GAP, mask, .95, .1)


# ---------------------------------------------------------------- the side
r = SIDE
Yc, Z = r.X - 2.90, r.Y + .40
top = np.interp(Yc, [e[0] for e in EDGE], [e[1] for e in EDGE])[None, :] if Yc.ndim == 1 else np.interp(Yc[0], [e[0] for e in EDGE], [e[1] for e in EDGE])[None, :]
d = top - Z
r.mottle(.6, .3, .02, warm=False)
car.sheen(r, op.ramp(d, .20, .07) * op.ramp(d, .005, .05) * (.75 + .25 * r.noise(.5, .1)), amount=.30)      # the sky along the shoulder
car.sheen(r, op.ramp(d, .30, .22) * op.ramp(d, .16, .21) * .5, amount=.14)                                   # its thin echo, a house or a tree line
car.sheen(r, ((Z > .652) & (Z < .668)) * 1.0, amount=.22)                                                    # the crease low on the doors catches light
r.shade(((Z > .622) & (Z < .652)) * 1.0, "#9a9ba3", .8)
car.sheen(r, op.ramp(Z, .86, .70) * op.ramp(Z, .60, .68) * .55, "#e0d6c6", .12)                              # the road, warm, low down
car.matt(r, PLASTIC, (Z < .572) * 1.0, 1, .22)                                                               # the black band along the foot
car.sheen(r, ((Z > .556) & (Z < .572)) * 1.0, "#c9ccd2", .10)
for at in (AXLE_F, AXLE_R):
    dd = ((np.abs(Yc - at) / .52) ** 2.6 + (np.maximum(Z - AXLE_Z, 0) / .60) ** 2.6) ** (1 / 2.6)
    car.matt(r, "#0a0a0b", (dd < 1.0) * 1.0)                                                                 # the wheel's own dark (the far shape shows it)
    car.dust(r, (1 - op.ramp(dd, 1.15, 1.75)) * (1 - op.ramp(Z, .70, 1.10)) * (.25 + .75 * r.noise(.12, .09)) * (dd >= 1.0) * (Yc > at - .2), DIRT, .55)
car.dust(r, (1 - op.ramp(Z + .10 * r.noise(.3, .3), .58, .80)) * (.25 + .75 * r.noise(.08, .12)), DIRT, .42)    # road film, thicker low down
for y0, lo, hi in ((SCREEN + .016, SKIRT, 1.30), (SPLIT, SKIRT, 1.31), (CAB - .080, SKIRT, 1.31)):                                          # the doors' gaps
    car.sheen(r, (np.abs(Yc - y0 - .012) < .007) * (Z > .58) * (Z < top) * 1.0, amount=.16)
    gap(r, (np.abs(Yc - y0) < .005) * (Z > lo) * (Z < hi) * 1.0)
gap(r, (np.abs(d - .050) < .0045) * (Yc < SCREEN + .016) * (Yc > -2.62) * 1.0)                                # where the bonnet shuts on the wing
fy, fz = 1.135, 1.075
dd = np.sqrt((Yc - fy) ** 2 + (Z - fz) ** 2)
gap(r, (np.abs(dd - .088) < .005) * 1.0)                                                                     # fuel flap
car.sheen(r, (np.abs(dd - .078) < .005) * (Z < fz) * 1.0, amount=.14)
hy, hz = SPLIT - .165, 1.105
car.matt(r, "#08080a", r.oval(hy + 2.90, hz - .40, .105, .042))                                              # the hollow behind the handle
gap(r, (np.abs(Yc - (hy + .135)) < .011) * (np.abs(Z - hz) < .011) * 1.0)                                    # lock
for _ in range(14):                                                                                          # stone chips behind the wheels
    at = (AXLE_F, AXLE_R)[_ % 2]
    car.dust(r, r.oval(at + r.rng.uniform(.58, .95) + 2.90, r.rng.uniform(.60, .82) - .40, .008, .006), "#b9b4aa", .9)
a = r.rng.uniform(1.4, 2.0)
car.dust(r, r.line(a + 2.90, .52, a + 3.25, .56, .006), "#c8c8c8", .5)                                       # one scratch on the bed

# ---------------------------------------------------------------- panels seen from above
r = HOOD
car.sheen(r, .55 + .25 * r.noise(.5, .5), "#cdd9ea", .20)                                                     # it lies under the sky
car.sheen(r, op.ramp(r.Y, .22, .02) * .8, amount=.2)
for x0 in (.40,):
    car.sheen(r, (np.abs(r.X - x0 + .016) < .012) * (r.Y > .10) * 1.0, "#ffffff", .30)                        # the dome's edge
    r.shade((np.abs(r.X - x0 - .012) < .016) * (r.Y > .10) * 1.0, "#8d8f98", .7)
car.matt(r, "#0b0b0d", r.oval(.27, 1.44, .022, .012) + r.oval(.02, 1.44, .022, .012))                         # washer jets
car.dust(r, op.ramp(r.noise(.12, .12), .62, .85) * .5 + op.ramp(r.Y, 1.45, 1.62) * .5, DIRT, .35)
r = ROOFTOP
car.sheen(r, .6 + .25 * r.noise(.5, .5), "#cdd9ea", .22)
for x0 in (.22, .50):
    r.shade((np.abs(r.X - x0) < .014) * (r.Y > .22) * (r.Y < 1.25) * 1.0, "#9799a2", .6)                      # the roof's pressed ribs
    car.sheen(r, (np.abs(r.X - x0 + .020) < .008) * (r.Y > .22) * (r.Y < 1.25) * 1.0, "#ffffff", .22)
car.dust(r, op.ramp(r.noise(.15, .15), .60, .85) * .6, DIRT, .3)
r = FRONT
r.shade(1 - op.ramp(r.Y, 0, .12), "#77787e", .8)
r = GLOSS
r.mottle(.2, .2, .015, warm=False)
r = TAILGATE
Zt = r.Y + .86
car.sheen(r, op.ramp(Zt, 1.24, 1.30) * (.7 + .3 * r.noise(.4, .1)), amount=.30)                               # the lip at the top
car.sheen(r, ((Zt > 1.090) & (Zt < 1.104)) * 1.0, amount=.24)                                                 # its one crease
r.shade(((Zt > 1.104) & (Zt < 1.122)) * 1.0, "#8d8f98", .8)
car.matt(r, "#08080a", r.box(.86 - .135, 1.195 - .86, .86 + .135, 1.275 - .86, soft=.006))                    # the hollow round the handle
car.dust(r, (1 - op.ramp(Zt + .06 * r.noise(.2, .2), .88, 1.02)) * (.3 + .7 * r.noise(.07, .07)), DIRT, .5)
gap(r, 1 - r.box(.012, .012, 1.708, .49))

# ---------------------------------------------------------------- black plastic, rubber, cloth
for r, c, m in ((SATIN, PLASTIC, .08), (LINER, "#121213", .25), (CARPET, "#25262a", .2), (LINING, "#8b8a86", .04), (FACIA, "#2c2d31", .08), (CLOTH, "#3a393e", .09)):
    r.fill(c)
    r.mottle(.06, .06, m, warm=False)
car.coat(SATIN, 1, .22)
r = FLARE
r.fill(PLASTIC)
r.mottle(.08, .08, .07, warm=False)
car.coat(r, 1, .2)
r.light(op.ramp(r.Y, .52, .62) * .5, "#9aa0aa", .35)
car.dust(r, (1 - op.ramp(r.Y, .05, .32)) * (.3 + .7 * r.noise(.06, .06)), DIRT, .5)
r = CHROME                                                                                                     # the sky above, the road below, a dark line between
r.fill("#eef3f8")
r.fill("#9fb4cf", op.ramp(r.Y, .40, .22))
r.fill("#2c2d30", (np.abs(r.Y - .20) < .022) * 1.0)
r.fill("#8f8676", (r.Y < .178) * 1.0)
r.fill("#d9d3c6", op.ramp(r.Y, .16, .02) * (r.Y < .178))
r = MESH
r.fill("#060607")
u, v = (r.X / .034) % 1, (r.Y / .034) % 1
r.fill("#2b2d31", ((np.abs(u - .5) > .36) | (np.abs(v - .5) > .36)) * 1.0, .9)
r.shade(op.ramp(r.Y, .30, .42), "#3a3a3c", .8)
car.coat(r, 1, .3)

# ---------------------------------------------------------------- Borg's own marks
r = BADGE
c, h = .12, .200
dd = np.sqrt((r.X - c) ** 2 + (r.Y - c) ** 2)
r.fill("#101012")
r.fill(BRAND["steel"], (dd < .116) * 1.0)
r.shade((dd < .116) * (dd > .100) * op.ramp(r.Y, .20, .04), "#70747c", .8)
r.fill(BRAND["field"], (dd < .096) * 1.0)
r.light((dd < .096) * op.ramp(r.Y - r.X * .3, .10, .20), "#ff9a8a", .22)
blk = lambda u, v, w, hh: r.box(c + (u - w / 2) * h, c + (v - hh / 2) * h, c + (u + w / 2) * h, c + (v + hh / 2) * h)
m = blk(0, -.10, .50, .30)
for s_ in (-1, 1):
    m = np.maximum(m, blk(s_ * .20, -.02, .16, .46))
    for k in (-1, 1):
        m = np.maximum(m, blk(s_ * .20 + k * .05, .25, .05, .08))
for u in (-.08, 0, .08):
    m = np.maximum(m, blk(u, .09, .05, .08))
r.fill("#5d6068", np.roll(m, (2, 2), (0, 1)), .6)
r.fill(BRAND["steel"], m)
r.light(m * op.ramp(r.Y, .09, .16), "#ffffff", .5)
r.fill(BRAND["gate"], np.maximum(blk(0, -.17, .12, .16), r.oval(c, c - .09 * h, .06 * h, .06 * h)))
for r, word, hh in ((NAME, "220", .058), (FOURBY, "4X4", .105)):
    if word == "4X4":
        for y0 in (.025, .185):
            car.matt(r, "#9aa0a8", r.box(.02, y0, .44, y0 + .022), 1, .3)
    m = r.letters(word, r.mw / 2 + .004, (r.mh - hh) / 2 - .004, hh, "#33353a", thick=.24, thin=.20, serif=False, gap=.26)
    car.coat(r, m, .3)
    m = r.letters(word, r.mw / 2, (r.mh - hh) / 2, hh, "#d8dce0" if word == "220" else "#9aa0a8", thick=.24, thin=.20, serif=False, gap=.26)
    car.coat(r, m, .25)
r = PLATE
r.fill("#e9e4d0")
r.fill(BRAND["field"], r.box(0, .118, .30, .15))
for i in range(6):
    if i != 2:
        r.fill("#26272c", r.box(.034 + i * .041, .030, .062 + i * .041, .098))
r.fill("#8b8573", 1 - r.box(.008, .008, .292, .142), .8)
car.coat(r, 1, .35)

# ---------------------------------------------------------------- lamps
r = HEADL                                                                                                      # inner end at the left; lit by the game
r.fill("#3e4248")
r.fill("#b4bac2", r.box(.008, .008, .272, .282))
r.shade(op.ramp(r.Y, .10, .0), "#6d7078", .8)
for cx, cy, rx, ry in ((.150, .190, .105, .082), (.150, .062, .100, .046)):
    r.fill("#787e86", r.oval(cx, cy, rx + .008, ry + .008))
    r.fill("#e4e8ea", r.oval(cx, cy, rx, ry))
    for k in range(9):
        r.shade(r.line(cx - rx + (k + .5) * rx * 2 / 9, cy - ry, cx - rx + (k + .5) * rx * 2 / 9, cy + ry, .006) * r.oval(cx, cy, rx, ry), "#9aa1a9", .7)
    r.shade(r.oval(cx, cy + ry * .45, rx * .9, ry * .5, soft=.5), "#aab2ba", .6)
r.fill("#fdfcf0", r.oval(.150, .190, .040, .040))
r.fill("#ffffff", r.oval(.150, .190, .022, .022))
r.fill("#f2c27a", r.oval(.150, .062, .026, .022))
r.fill("#24262a", r.box(0, 0, .085, .075))
r.light(r.line(.03, .262, .25, .262, .010), "#ffffff", .8)
r.light(r.line(.05, .03, .11, .27, .014), "#ffffff", .22)
r = AMBER
r.fill("#3e4248")
r.fill("#e2871c", r.box(.006, .010, .254, .280))
for i in range(16):
    r.shade(r.box(.012 + i * .0152, .010, .018 + i * .0152, .280), "#a35a12", .7)
r.fill("#f6b24a", r.oval(.10, .16, .05, .07, soft=.5), .6)
r.light(r.line(.01, .262, .25, .262, .010), "#ffffff", .6)
r = TAILL
r.fill("#3a0907")
r.fill("#a3140f", r.box(.008, .008, .182, .502))
for i in range(22):
    r.shade(r.box(.008, .014 + i * .0222, .182, .020 + i * .0222), "#701a16", .55)
r.fill("#e3ddd6", r.box(.008, .215, .182, .300))
for i in range(11):
    r.shade(r.box(.014 + i * .0152, .215, .019 + i * .0152, .300), "#a39d97", .6)
r.fill("#3a0907", r.box(.008, .207, .182, .215) + r.box(.008, .300, .182, .308))
for cy in (.40, .12):
    r.light(r.oval(.095, cy, .06, .07, soft=.6), "#ff8a70", .5)
r.light(r.line(.03, .03, .03, .49, .010), "#ffffff", .35)
r = MIRROR
r.fill("#1c1d20")
r.fill("#7f97a6", r.box(.012, .012, r.mw - .012, r.mh - .012))
r.light(op.ramp(r.Y, .05, .20) * r.box(.012, .012, r.mw - .012, r.mh - .012), "#cfe0ee", .5)
r = DARKGLASS
r.light(op.ramp(r.Y, .1, .4), "#7f98a8", .25)
r = FARCAB                                                                                                     # the cab's side from far off: glass in its frames
r.fill(WHITE)
for x0, x1 in ((.10, 1.14), (1.24, 1.78)):
    m = r.poly([(x0 + (.02 if x0 > 1 else 0), .02), (x1, .02), (x1 - (.05 if x0 > 1 else 0), .455), (x0 + (.02 if x0 > 1 else .50), .455)])
    r.fill("#16191d", m)
    r.light(m * op.ramp(r.Y, .1, .45), "#7f98a8", .3)
    car.coat(r, m, 0)

# ---------------------------------------------------------------- bumpers: x from the middle to the end, y up the bar
r = BUMPF
r.fill("#0e0f12")
r.mottle(.2, .1, .04, warm=False)
r.light(op.ramp(r.Y, .29, .34) * .6, "#aab4c4", .3)
car.matt(r, "#1d1e21", r.box(.215, .135, .575, .285, soft=.006), 1, .15)                                       # the pads
car.matt(r, "#0c0c0e", (r.box(.215, .135, .575, .285) - r.box(.224, .144, .566, .276)) > .5, .9, .1)
car.matt(r, "#050506", r.box(0, .020, .50, .100, soft=.006), 1, .1)                                            # the opening under the plate
for y0 in (.040, .060, .080):
    r.fill("#26282c", r.box(0, y0 - .004, .49, y0 + .004))
car.matt(r, "#16171a", r.oval(.735, .125, .085, .075, soft=.05), 1, .15)                                       # fog lamp in its pocket
r.fill("#9da2a9", r.oval(.735, .125, .052, .052))
r.fill("#eceadb", r.oval(.735, .125, .042, .042))
r.light(r.oval(.722, .140, .016, .012), "#ffffff", .9)
car.coat(r, r.oval(.735, .125, .052, .052), 1)
car.matt(r, "#161719", (r.Y < .118) * (r.X > .52) * 1.0, 1, .15)                                               # the valance
car.dust(r, (1 - op.ramp(r.Y + .05 * r.noise(.15, .15), .03, .20)) * (.3 + .7 * r.noise(.06, .06)), DIRT, .5)
for _ in range(12):
    car.dust(r, r.oval(r.rng.uniform(.05, 1.2), r.rng.uniform(.12, .32), .007, .005), "#a39f96", .7)
r = BUMPR
r.fill("#0e0f12")
r.mottle(.2, .1, .04, warm=False)
car.matt(r, "#1b1c1f", (r.Y > .215) * 1.0, 1, .12)                                                             # the step pad on top
for i in range(40):
    r.shade(r.box(.02 + i * .034, .222, .034 + i * .034, .262), "#0a0a0b", .6)
car.matt(r, "#060607", r.box(0, .050, .19, .215, soft=.005), 1, .1)                                            # the plate's hollow
r.fill("#d9dadd", r.box(.02, .200, .12, .212))
r.light(op.ramp(r.Y, .16, .21) * (r.Y < .214) * (r.X > .2) * .5, "#aab4c4", .25)
car.dust(r, (1 - op.ramp(r.Y + .05 * r.noise(.15, .15), .0, .13)) * (.3 + .7 * r.noise(.06, .06)), DIRT, .55)

# ---------------------------------------------------------------- wheel and tyre
r = WHEELF
c = .41
dd = np.sqrt((r.X - c) ** 2 + (r.Y - c) ** 2)
ang = np.arctan2(r.Y - c, r.X - c)
r.fill(RUBBER)
r.mottle(.1, .1, .08, warm=False)
r.light((np.abs(dd - .372) < .004) + (np.abs(dd - .300) < .003), "#9a9a9c", .22)
r.light(((dd > .325) & (dd < .356) & (np.sin(ang * 11) > .35)) * 1.0, "#a8a8a8", .13)                          # the maker's raised letters, unreadable
r.shade((dd > .392) * 1.0, "#5a5a5a", .6)
rim = (dd < .264) * 1.0
r.fill("#0b0c0e", rim)
r.fill("#c5c9cf", ((dd > .236) & (dd < .264)) * 1.0)
r.shade(((dd > .236) & (dd < .244)) * 1.0, "#5a5c62", .8)
r.fill("#4f4b48", ((dd < .185) & (dd > .085)) * 1.0)                                                           # brake disc behind
r.fill("#3a3735", ((dd < .185) & (dd > .085)) * (np.sin(ang * 40) > .7) * 1.0, .4)
spokes = np.zeros_like(dd * ang)
for k in range(6):
    t = math.tau * k / 6 + math.pi / 2
    ax, ay, bx_, by_ = c + math.cos(t) * .03, c + math.sin(t) * .03, c + math.cos(t) * .245, c + math.sin(t) * .245
    r.fill("#878b93", r.line(ax, ay, bx_, by_, .098) * rim)
    r.fill("#c9cdd3", r.line(ax, ay, bx_, by_, .080) * rim)
    r.fill("#e6e8eb", r.line(ax - .006, ay + .008, bx_ - .006, by_ + .008, .034) * rim)
    spokes = np.maximum(spokes, r.line(ax, ay, bx_, by_, .098) * rim)
r.fill("#bfc3c9", (dd < .082) * 1.0)
r.shade(((dd < .082) & (dd > .072)) * 1.0, "#62656c", .8)
for k in range(6):
    t = math.tau * k / 6 + math.pi / 2 + math.pi / 6
    r.fill("#2b2d31", r.oval(c + math.cos(t) * .058, c + math.sin(t) * .058, .011, .011))
r.fill("#d5d8dc", (dd < .040) * 1.0)
r.fill(BRAND["field"], (dd < .029) * 1.0)
r.fill(BRAND["steel"], r.box(c - .014, c - .012, c + .014, c + .004) + r.box(c - .018, c - .012, c - .008, c + .014) + r.box(c + .008, c - .012, c + .018, c + .014))
car.coat(r, np.maximum(spokes, ((dd > .236) & (dd < .264)) | (dd < .082)), .85)
car.dust(r, rim * (.25 + .75 * r.noise(.05, .05)) * (1 - op.ramp(r.Y, .15, .62)), "#6f5c48", .5)               # brake dust
car.dust(r, (1 - rim) * op.ramp(r.noise(.07, .07), .45, .72), DIRT, .3)
r = TREAD
r.fill("#19191b")
for y0 in (.045, .095, .145, .195):
    r.fill("#070708", r.box(0, y0 - .007, 1.0, y0 + .007))
for i in range(20):
    x0 = (i + .5) / 20
    for y0, y1, w in ((.0, .04, .008), (.20, .24, -.008), (.105, .135, .006), (.055, .085, -.006), (.155, .185, .006)):
        r.fill("#070708", r.line(x0 - w, y0, x0 + w, y1, .007))
r.light(op.ramp(r.noise(.05, .05), .5, .8), "#8a7a62", .14)

# ---------------------------------------------------------------- inside
for r in (SEATB, BENCH):
    w, h = r.mw, r.mh
    r.fill("#333237")
    r.mottle(.03, .03, .08, warm=False)
    n = 1 if r is SEATB else 3
    for k in range(n):
        x0, x1 = w * (k + .16) / n, w * (k + .84) / n
        r.fill("#48474d", r.box(x0, h * .07, x1, h * .93))
        for i in range(1, 5):
            y0 = h * (.07 + .172 * i)
            r.shade(r.box(x0, y0 - .005, x1, y0 + .004), "#1b1a1d", .85)
            r.light(r.box(x0, y0 + .004, x1, y0 + .011), "#b9b7c2", .18)
        for x_ in (x0, x1):
            r.shade(r.box(x_ - .006, 0, x_ + .006, h), "#151416", .9)
    r.shade(1 - r.box(.02, .02, w - .02, h - .02, soft=.03), "#3a393e", .6)
r = CARD
r.fill("#2a2b2f")
r.mottle(.2, .2, .05, warm=False)
r.fill("#35363b", r.box(0, .50, 1.15, .78))
r.fill("#151517", r.box(0, .488, 1.15, .504))
r.fill("#414046", r.box(.16, .27, 1.0, .47))
r.raised(.16, .27, 1.0, .47, .012, lit="#8a8a94", dark="#101012", a=.5)
r.fill("#19191b", r.box(.42, .52, .92, .585))
r.light(r.box(.42, .575, .92, .585), "#b9b9c4", .25)
r.fill("#b4b7bc", r.box(.12, .62, .27, .65))
r.fill("#121213", r.box(.10, .05, .66, .19))
r.fill("#0f0f10", r.oval(.86, .13, .085, .085))
r.fill("#2c2c2f", r.oval(.86, .13, .066, .066))
for i in range(5):
    r.fill("#0f0f10", r.box(.80, .085 + i * .022, .92, .092 + i * .022) * r.oval(.86, .13, .066, .066))
r.fill("#3f4046", r.box(.30, .60, .58, .67))
for i in range(4):
    r.fill("#17171a", r.box(.315 + i * .066, .612, .360 + i * .066, .658))
r.shade(1 - op.ramp(r.Y, 0, .2), DIRT, .4)
r = DASH                                                                                                       # seen from the seats: the driver is at the picture's left
r.fill("#2a2b2f")
r.mottle(.1, .1, .05, warm=False)
r.fill("#34353a", r.box(0, .30, 1.74, .40))
r.light(r.box(0, .385, 1.74, .40), "#b5b5c0", .2)
r.fill("#141416", r.box(0, .292, 1.74, .302))
for x0 in (.05, 1.57):
    r.fill("#8c8f95", r.oval(x0 + .06, .235, .052, .052))
    r.fill("#0c0c0d", r.oval(x0 + .06, .235, .043, .043))
    for dy in (-.018, .018):
        r.fill("#3a3b40", r.box(x0 + .022, .232 + dy, x0 + .098, .238 + dy))
r.fill("#17171a", r.box(.70, .04, 1.04, .29))                                                                   # the stack: vents, radio, heater
for x0 in (.72, .905):
    r.fill("#0b0b0c", r.box(x0, .225, x0 + .115, .28))
    for i in range(3):
        r.fill("#404147", r.box(x0 + .006, .233 + i * .016, x0 + .109, .239 + i * .016))
r.fill("#0b0c0d", r.box(.745, .135, .995, .21))
r.fill("#23463f", r.box(.795, .150, .945, .198))
r.fill("#6fd2b4", r.box(.81, .168, .87, .180), .8)
for x0 in (.762, .978):
    r.fill("#a5a8ad", r.oval(x0, .172, .015, .015))
for i in range(6):
    r.fill("#5c5d63", r.box(.795 + i * .026, .139, .815 + i * .026, .147))
for x0 in (.78, .87, .96):
    r.fill("#9a9da2", r.oval(x0, .085, .024, .024))
    r.fill("#1c1c1e", r.oval(x0, .085, .016, .016))
    r.fill("#d8d8d8", r.line(x0, .085, x0 + .008, .100, .004))
r.fill("#a82a22", r.box(.862, .215, .882, .224))
r.shade((r.box(1.12, .05, 1.66, .20) - r.box(1.128, .058, 1.652, .192)) > .5, "#0c0c0d", .9)                   # glovebox
r.fill("#a5a8ad", r.box(1.36, .172, 1.42, .182))
r.fill("#34353a", r.box(1.12, .215, 1.50, .285))
r.fill("#19191b", r.box(.10, .02, .62, .11))                                                                    # the knee panel under the wheel
r = DIALS                                                                                                      # lit by the game with the lamps
r.fill("#0c0c0e")
for x0, s_, n in ((.105, .060, 13), (.275, .060, 9), (.190, .024, 3)):
    y0 = .075 if s_ > .03 else .118
    r.fill("#4a4c52", r.oval(x0, y0, s_ + .004, s_ + .004))
    r.fill("#08090a", r.oval(x0, y0, s_, s_))
    for i in range(n):
        a = math.radians(210 - i * 240 / (n - 1))
        r.fill("#eef2ff", r.line(x0 + math.cos(a) * s_ * .72, y0 + math.sin(a) * s_ * .72, x0 + math.cos(a) * s_ * .93, y0 + math.sin(a) * s_ * .93, .005))
    a = math.radians(200 if x0 < .2 else 150)
    r.fill("#3f86ff", r.line(x0, y0, x0 + math.cos(a) * s_ * .8, y0 + math.sin(a) * s_ * .8, .006))
    r.fill("#8a8c92", r.oval(x0, y0, .008, .008))
r.fill("#2a3a34", r.box(.165, .020, .215, .050))

# ---------------------------------------------------------------- what is seen from above and below
r = BEDFLOOR
r.fill("#1d1e21")
r.mottle(.1, .1, .12, warm=False)
for i in range(12):
    x0 = .06 + i * .145
    r.light(r.box(x0, .03, x0 + .07, r.mh - .03), "#8b8d96", .16)
    r.shade(r.box(x0 + .07, .03, x0 + .085, r.mh - .03), "#000000", .5)
for _ in range(14):
    x0, y0 = r.rng.uniform(.1, 1.6), r.rng.uniform(.1, 1.9)
    r.light(r.line(x0, y0, x0 + r.rng.uniform(-.1, .1), y0 + r.rng.uniform(.1, .5), .008), "#a8a8a8", .22)
r.shade(op.ramp(r.noise(.3, .3), .4, .75), DIRT, .45)
r = BEDSIDE
r.fill("#1d1e21")
r.mottle(.1, .1, .12, warm=False)
for i in range(9):
    r.shade(r.box(.1 + i * .23, .04, .115 + i * .23, .43), "#000000", .4)
r.light(r.box(0, .44, 2.1, .47), "#8b8d96", .2)
r = UNDER                                                                                                      # front at the bottom
r.fill("#242322")
r.mottle(.4, .4, .12)
for x0 in (.55, 1.35):
    r.fill("#34322f", r.box(x0 - .05, .15, x0 + .05, 5.8))
r.fill("#44423f", r.box(.70, .55, 1.20, 1.45))
r.fill("#3b3937", r.box(.82, 1.45, 1.08, 2.4))
r.fill("#55514d", r.line(.95, 2.4, .95, 4.75, .08))
r.fill("#5f4f42", r.line(1.42, 1.5, 1.52, 5.6, .07))
r.fill("#141414", r.oval(.95, 5.25, .36, .36))
r.fill("#3a3938", r.oval(.95, 5.25, .19, .19))
r.shade(op.ramp(r.noise(.3, .3), .4, .7), DIRT, .5)
r = ENGINE                                                                                                     # from above, the front at the bottom
r.fill("#1c1c1e")
r.mottle(.1, .1, .12, warm=False)
r.fill("#35363a", r.box(.08, .03, 1.12, .15))
for i in range(32):
    r.fill("#131315", r.box(.10 + i * .032, .04, .108 + i * .032, .14))
r.fill("#4f5156", r.box(.30, .40, .90, 1.30))
r.fill("#222326", r.box(.42, .50, .78, 1.20))
r.raised(.42, .50, .78, 1.20, .016, lit="#7c7e86", dark="#0c0c0d", a=.5)
r.fill(BRAND["field"], r.box(.52, .78, .68, .92))
for x0 in (.34, .86):
    for i in range(4):
        r.fill("#111112", r.oval(x0, .52 + i * .22, .028, .028))
r.fill("#151516", r.box(.06, 1.10, .26, 1.40))
r.fill("#b23a2a", r.oval(.10, 1.34, .02, .02))
r.fill("#cdd3cf", r.box(.94, .30, 1.12, .52))
r.fill("#0e0e0f", r.line(.26, .22, .30, .50, .04))
r.fill("#0e0e0f", r.line(.94, .20, .86, .44, .04))
r.shade(op.ramp(r.noise(.15, .15), .45, .75), "#6a5a48", .5)

car.save(sheet, SHEET_PNG)
car.save(sheet, FAR_PNG, shrink=4)
