"""Switchback 86. Club liftback on the production running gear. Build with art/build.py switchback."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sedan as car

oc = car.oc
parts = {p.name: p for p in car.parts}
dark = car.trim
body = car.chassis
rim = oc.mat("graphite", "#37373c", rough=.35)
gold = oc.mat("ochre", "#edae39", rough=.42)

# Keep the original hinges, break points, driver eye and wheel centres. Lower
# the roof, carry the rear glass down to a short hatch and black out the apron.
for part in car.parts:
    if part.name.startswith("wheel"):
        continue
    ox, oy, oz = part.origin
    for v in part.bm.verts:
        x, y, h = v.co.x+ox, v.co.y+oy, v.co.z+oz
        if h > .95:
            v.co.z -= .105*(h-.95)
    for f in part.bm.faces:
        if part.slots[f.material_index] == car.paint and (
                part.name.startswith("bumper") or f.calc_center_median().z+oz < .51):
            f.material_index = part._slot(dark)

rear = parts["rear_window"]
rear.bm.clear()
rear.prism((0, 1.92, .971, 1.515, .036), (0, .86, 1.443, 1.39, .034), car.glass)
hatch = parts["boot"]
hatch.box((0, 1.966, .956), (1.626, .165, .072), dark)
hatch.box((0, 2.043, 1.011), (1.705, .073, .082), dark)
body.box((0, -2.094, .697), (1.54, .04, .163), dark)
parts["bumper_f"].box((0, -2.12, .279), (1.79, .17, .056), dark)
for i in range(5):
    h = 1.036+.069*i
    rear.box((0,1.787-.154*i,h),(1.4,.014,.008),dark)
for side, tag in [(1, "l"), (-1, "r")]:
    body.prism((side*.796, 1.57, .932, .078, .825), (side*.706, .834, 1.448, .074, .114), car.roof_paint)
    body.plate(side*.825, [(1.17,.94),(1.9,.94),(.86,1.425)], .022, dark, side)
    # Raised rectangular lamp pods and a low amber band.
    pod = parts["headlight_"+tag]
    pod.bm.clear()
    pod.box((side*.598,-1.877,.862),(.403,.309,.179),dark)
    pod.box((side*.598,-2.037,.87),(.342,.02,.122),car.headlight)
    pod.box((side*.598,-1.873,.962),(.407,.324,.028),car.paint)
    pod.box((side*.676,-2.123,.674),(.232,.024,.066),car.amber)
    for key, a,b in (("door_f",-.877,.13),("door_r",.17,.86)):
        panel=parts[key+tag]
        panel.box((side*.936,(a+b)/2,.443),(.023,b-a,.292),dark)
        panel.box((side*.947,(a+b)/2,.615),(.012,b-a,.024),dark)
    for end,y in (("f",car.AXLE_F),("r",car.AXLE_R)):
        wheel=parts["wheel_"+end+tag]
        wheel.bm.clear()
        wheel.wheel((side*.8,y,car.AXLE_Z),car.WHEEL,.22,car.tyre,car.hub,sides=16,hub_radius=.209,outer=side)
        for i in range(8):
            a=math.tau*i/8
            wheel.plate(side*.916,[(y+r*math.cos(t),car.AXLE_Z+r*math.sin(t))
                        for r,t in ((.038,a),(.188,a-.318),(.188,a+.318))],.012,rim,side)
        wheel.plate(side*.923,[(y+.04*math.cos(i*math.pi/4),car.AXLE_Z+.04*math.sin(i*math.pi/4))
                    for i in range(8)],.01,gold,side)

oc.export("switchback",car.parts,notes="Club liftback, black sills, amber markers, eight-spoke alloys. Production running gear.")
