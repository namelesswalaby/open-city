"""Level seven. python art/build.py stewardship builds both models and their records."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc


def palette():
    global steel, dark, edge, ash, amber, lamp, eye
    steel = oc.mat("plate", "#43526a", .52)
    dark = oc.mat("recess", "#161e2a", .65)
    edge = oc.mat("rim", "#8495a4", .4)
    ash = oc.mat("mark", "#d0d5c8")
    amber = oc.mat("rescue", "#ed7728")
    lamp = oc.mat("arc", "#77edff")
    eye = oc.mat("warning", "#ff4026")


oc.reset()
palette()
h = oc.Part("Keel")
parts = [h]
# Narrow armoured prow, a deep through-deck, two swept engine sponsons.
sections = [(-168, -2, 2, 9), (-135, -10, 11, 28), (-76, -16, 17, 48),
            (18, -17, 18, 57), (107, -12, 15, 41), (133, -6, 9, 33)]
for a, b in zip(sections, sections[1:]):
    h.loft(a, b, steel, {"bottom": dark})
    h.loft((a[0], -2, 1, a[3]+1), (b[0], -2, 1, b[3]+1), dark)
h.loft((-88, 10, 20, 9), (60, 11, 25, 26), steel)
h.loft((28, 18, 34, 13), (67, 17, 32, 17), dark)
h.box((0, 44, 34), (48, 23, 4), steel)
h.box((0, 32, 33.5), (41, 1.4, 1.1), lamp)
for x in (-13, 0, 13):
    h.box((x, 53, 42), (1.1, 1.4, 23 if x == 0 else 16), edge)
# Recessed ventral launch well. The shutters run on the outer rails.
h.box((0, 0, -16), (91, 134, 4), dark)
for side in (-1, 1):
    x = side*67
    h.loft((-104, -4, 4, 4), (-52, -16, 15, 17), steel, cx=x)
    h.loft((-52, -16, 15, 17), (103, -19, 21, 23), steel, {"bottom": dark}, cx=x)
    h.loft((103, -19, 21, 23), (145, -12, 12, 17), dark, cx=x)
    h.loft((-73, -5, 3, 13), (81, -6, 11, 24), steel, cx=side*48)
    h.loft((7, -2, 4, 5), (102, -6, 9, 15), steel, cx=side*93)
    h.loft((-38, -17, -8, 10), (108, -21, -10, 15), steel, cx=x)
    h.box((side*44, 0, -18), (5, 145, 9), steel)
    h.box((side*40.8, 0, -21), (1.6, 126, 1), lamp)
    door = oc.Part("BayL" if side < 0 else "BayR", (side*20, 0, -19))
    parts.append(door)
    door.box((side*20, 0, -19), (39.8, 128, 2), steel)
    door.box((side*2, 0, -20.1), (1.2, 120, .4), amber)
    for j in range(-3, 4):
        door.box((side*21, j*18, -20), (32, 13, .35), dark)
        door.box((side*25, j*18, -20.25), (20, 11, .3), steel)
        door.box((side*10, j*18, -20.3), (3.5, 2, .3), eye)
        y = j*21+12
        h.box((x, y, -17.4), (37, 4, 4), edge)
        h.box((side*48, y, -18), (4, 9, 6), dark)
        h.box((side*48, y, -21.3), (2.5, 6, 1), lamp)
        h.box((side*(87+j*.75), y, 0), (1, 16, 3), dark)
        h.box((side*(88+j*.75), y, .5), (1, 10, .8), lamp)
    for y in (-41, 31, 91):
        for r, z, mat in [(14, -19, dark), (12, -21, edge), (11, -23, dark), (9, -24, lamp), (6, -25, dark)]:
            h.disc((x, y, z), r, 2, mat, "z", 16)
    for i in (-1, 1):
        h.disc((x+i*9, 144, 0), 8, 12, edge, cap=lamp)
    h.loft((-149, -7, -4, 3), (-68, -17, -10, 10), edge, cx=side*16)
    h.box((side*16, -105, -14), (2, 48, 1), lamp)
    for y in (-56, 78):
        h.box((x, y, 4), (41, 5, 27 if y < 0 else 34), amber)
    for j in range(5):
        h.box((side*27, 80+j*6, 17), (18, 3, 2), dark)
oc.export("steward_carrier", parts, notes="Stewardship military carrier. Two sliding bay doors and six lift turbines.")

oc.reset()
palette()
parts = []


def joint(name, origin, parent=None):
    p = oc.Part(name, origin, parent)
    parts.append(p)
    return p


# The person joint names let the existing aim, stride, hits and robot damage work.
hip = joint("hips", (0, 0, .97))
hip.box((0, 0, .936), (.46, .29, .21), dark)
hip.box((0, -.15, .95), (.36, .07, .13), steel)
body = joint("torso", (0, 0, 1.04), hip)
body.prism((0, 0, 1, .34, .26), (0, .02, 1.49, .63, .38), dark)
body.prism((0, -.12, 1.17, .29, .19), (0, -.1, 1.49, .62, .31), steel)
body.disc((0, -.251, 1.35), .092, .045, dark, cap=amber)
body.disc((0, -.28, 1.35), .061, .02, dark, cap=eye)
for i in range(3):
    body.box((0, -.15, 1.05+i*.043), (.33, .09, .023), edge)
head = joint("head", (0, 0, 1.50), body)
head.prism((0, -.071, 1.47, .19, .22), (0, -.09, 1.67, .26, .27), dark)
head.prism((0, -.09, 1.65, .29, .32), (0, -.065, 1.735, .18, .23), steel)
head.box((0, -.23, 1.609), (.215, .027, .038), eye)
for side, tag in ((1, "l"), (-1, "r")):
    x = side*.397
    body.box((side*.19, .22, 1.4), (.19, .24, .46), steel)
    body.disc((side*.19, .22, 1.155), .082, .05, dark, "z", cap=lamp)
    arm = joint("upper_arm_"+tag, (x, 0, 1.44), body)
    arm.disc((x, 0, 1.42), .155, .22, dark, "x", cap=edge)
    arm.box((x, 0, 1.27), (.15, .167, .31), dark)
    arm.prism((x, 0, 1.39, .33, .42), (x, 0, 1.59, .26, .30), steel)
    arm.box((x, -.185, 1.465), (.245, .038, .05), amber)
    arm.disc((x, 0, 1.14), .098, .23, dark, "x", cap=amber)
    fore = joint("forearm_"+tag, (x, 0, 1.14), arm)
    fore.prism((x, 0, .86, .171, .19), (x, 0, 1.094, .222, .255), steel)
    fore.box((x, 0, .815), (.14, .15, .145), dark)
    for j in (-1, 1):
        fore.disc((x+.056*j, -.10, 1), .036, .28, dark, "z", cap=edge)
    x = side*.15
    thigh = joint("thigh_"+tag, (x, 0, .9), hip)
    thigh.prism((x, 0, .48, .16, .18), (x, 0, .9, .24, .265), steel)
    thigh.disc((x, 0, .48), .115, .265, dark, "x", cap=edge)
    leg = joint("shin_"+tag, (x, 0, .48), thigh)
    leg.prism((x, 0, .08, .165, .215), (x, 0, .42, .225, .29), dark)
    leg.prism((x, -.095, .17, .135, .14), (x, -.12, .51, .24, .17), steel)
    leg.box((x, -.178, .412), (.176, .065, .053), amber)
    leg.loft((-.29, .025, .095, .124), (.135, .025, .165, .11), steel, cx=x)
    # Centre the tread on the ankle, including its toe wedge.
    leg.box((x, -.068, .03), (.246, .415, .06), dark)
oc.export("steward_mech", parts, notes="Heavy shotgun android, paired shoulder engines, armoured shins and a red optic.")
