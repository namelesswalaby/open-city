"""Waiting seats and the cart return at West 1. Axes follow study 35B."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import branches_homes  # Set up the local art library.
from branches_fit import Fit, rect


def row(s,v):
    # Two places on either side of a low shelf for a bag.
    box = s.box
    for z in (v-1.46,v+1.46):
        box(39.56,40.19,z-.09,z+.09,.005,.057,"shadow")
        box(39.68,40.09,z-.061,z+.061,.055,.368,"green")
        box(39.66,40.10,z-.066,z+.066,.24,.272,"brass")
    box(39.65,40.12,v-1.8,v+1.8,.286,.391,"green")
    box(39.51,40.17,v-1.81,v+1.81,.366,.401,"brass")
    box(39.51,40.17,v-.345,v+.345,.401,.424,"boards",True)
    for n in (-1,1):
        z = v+n*1.08
        s.hit(rect(39.85,z,.69,1.48),.473)
        box(40.08,40.20,z-.727,z+.727,.4,1.005,"walnut",True)
        box(40.072,40.21,z-.733,z+.733,.98,1.02,"brass")
        for side in (-1,1):
            c = z+side*.362
            s.pad(rect(39.82,c,.615,.706),.40,.48,"tile","green")
            box(40.014,40.09,c-.347,c+.347,.54,.929,"green")
            box(40.008,40.04,c-.35,c+.35,.90,.941,"tile")
            tip = z+side*.738
            box(39.75,39.88,tip-.02,tip+.02,.397,.67,"green")
            box(39.6,40.13,tip-.036,tip+.036,.641,.695,"oak")


def dock(s):
    # Three open bays beside the spur. The carts is in the block scene.
    for x in (44.9,46.1,47.3,48.5):
        for z in (-29.66,-28.48):
            s.box(x-.041,x+.041,z-.044,z+.044,.003,.74,"green",True)
        s.box(x-.05,x+.05,-29.722,-28.42,.73,.807,"brass",True)
        s.box(x-.034,x+.034,-29.68,-28.45,.207,.293,"green",True)
    for x in (45.5,46.7,47.9):
        s.box(x-.54,x+.54,-29.77,-28.32,.003,.007,"tile")
        s.box(x-.4,x+.4,-29.6,-29.54,.007,.009,"brass")


if __name__ == "__main__":
    s = Fit("PlatformSeating")
    for v in (-35,-10,6,30,61):   # (6: clear of the north track's boarding strip)
        row(s,v)
    dock(s)
    s.save("branches_waiting","West 1. Twenty seats facing the track and three open trolley bays.",
           (44,32,1),(15,15,6))
