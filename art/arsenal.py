"""Original low-poly hand models and synthesized audio. Run python art/build.py arsenal."""
import math
import os
import random
import struct
import sys
import wave

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc


def metals():
    oc.reset()
    return oc.mat("rail", "#494f55", .43), oc.mat("rubber", "#191d21"), oc.mat("rim", "#85898c", .38)


steel, black, rim = metals()
p = oc.Part("carbine")
p.box((0, -.045, .084), (.066, .245, .088), steel)
p.prism((0, .018, -.07, .042, .052), (0, 0, .047, .05, .063), black)
p.box((0, -.059, .01), (.024, .09, .012), black)
p.prism((0, -.136, -.064, .045, .072), (0, -.124, .056, .05, .079), steel)
p.prism((0, -.157, -.13, .044, .067), (0, -.136, -.064, .045, .072), black)
p.disc((0, .159, .099), .026, .186, steel)
p.loft((.142, .065, .13, .029), (.315, -.022, .131, .031), black)
p.box((0, .321, .054), (.07, .022, .17), steel)
p.disc((0, -.285, .097), .046, .254, black)
for i in range(11):
    p.disc((0, -.173-i*.022, .097), .049, .01, steel)
p.disc((0, -.482, .097), .014, .154, steel)
p.disc((0, -.569, .097), .021, .052, black)
p.box((0, -.145, .144), (.04, .48, .014), steel)
for i in range(12):
    p.box((0, .077-i*.018, .155), (.045, .01, .01), black)
for y in (-.4, -.456):
    p.beam((0, y, .103), (0, -.432, .202), .014, .015, black)
p.box((0, -.034, .169), (.036, .088, .044), black)
p.disc((0, -.033, .208), .036, .095, steel, cap=oc.mat("glass", "#345b68"))
p.box((.034, -.079, .095), (.007, .083, .028), black)
p.box((.04, -.088, .095), (.006, .056, .017), rim)
oc.export("m4", [p], notes="Carbine with ribbed handguard, tapered stock, curved magazine and optic.")

steel, black, rim = metals()
p = oc.Part("torch")
gold = oc.mat("paint", "#e68b1e", .48)
red = oc.mat("tank", "#9c3720")
p.box((0, -.09, .087), (.116, .309, .108), gold)
p.box((0, 0, 0), (.046, .07, .154), black)
p.box((0, -.22, -.01), (.045, .054, .12), black)
p.disc((0, .156, .092), .092, .24, red, cap=steel)
for y in (.08, .215, .274):
    p.disc((0, y, .092), .096, .019, black)
p.disc((0, -.368, .09), .046, .31, steel)
for i in range(6):
    p.disc((0, -.26-i*.035, .09), .052, .014, black)
p.disc((0, -.5, .09), .073, .104, gold)
p.disc((0, -.557, .09), .079, .036, black, cap=rim)
p.disc((0, -.578, .09), .048, .01, black)
p.disc((0, -.072, .16), .042, .03, steel, cap=oc.mat("gauge", "#efdfc4"))
p.box((0, -.053, .166), (.005, .01, .03), red)
for s in (-1, 1):
    p.beam((s*.071, .095, .09), (s*.085, -.29, .031), .022, .022, black)
    p.beam((s*.085, -.29, .031), (s*.043, -.498, .07), .022, .022, black)
    for i in range(4):
        p.box((s*.06, -.046-i*.035, .094), (.007, .018, .061), steel)
oc.export("flamethrower", [p], notes="Short industrial flame projector with enamel tank, pressure dial and shielded nozzle.")


def sound(mod, name, jet):
    rng = random.Random(597)
    hz = 44100
    samples = []
    low = mid = 0.0
    duration = .26 if jet else .36
    for i in range(round(hz * duration)):
        t = i / hz
        noise = rng.uniform(-1, 1)
        low += .023 * (noise - low)
        mid += .23 * (noise - mid)
        if jet:
            env = math.sin(math.pi*t/duration)**1.25
            x = env * (2.1*low + .44*mid + .055*noise + .08*math.sin(465*t))
        else:
            x = (noise*.56 + .85*mid)*math.exp(-73*t)
            x += .76*math.sin(490*t + 10*(1-math.exp(-150*t)))*math.exp(-28*t)
            x += 1.25*low*math.exp(-10*t)
        samples.append(int(30000*math.tanh(x)*min(1, (duration-t)*90)))
    with wave.open(os.path.join(oc.ROOT, "mods", mod, "sounds", name+".wav"), "wb") as f:
        f.setparams((1, 2, hz, 0, "NONE", "none"))
        f.writeframes(struct.pack("<%dh" % len(samples), *samples))


sound("base", "m4", False)
sound("example_weapon", "flame", True)
