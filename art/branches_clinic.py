"""The Branches, study 11A. Clinic entry on the red path.
Five examination bays at the back, waiting on the former through passage.
"""
from pathlib import Path
from math import pi
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import branches_homes
from branches_flat import Flat, rect
from branches_fit import drawing, centre
from strokes import paint


def screen(s,x,z,width,turn=False):
    # Timber feet and opaque linen panels with a narrow gap above the floor.
    a = pi/2 if turn else 0
    def p(u,w,d):
        return rect(x if turn else x+u,z+u if turn else z,w,d,a)
    for side in (-1,1):
        u = side*(width*.5-.061)
        s.slab(p(u,.191,.543),.01,.081,"walnut")
        s.slab(p(u,.064,.064),.07,2.085,"oak")
    s.slab(p(0,width,.081),2.064,2.125,"oak")
    s.slab(p(0,width-.104,.056),.264,2.065,"linen")
    s.slab(p(0,width-.1,.061),.375,.457,"tile")
    s.hit(p(0,width,.105),2.125)


def consulting(s,p,i):
    x,z = centre(p)
    s.slab(p,.01,.016,"tile")
    s.slab(rect(x,z,8.25,4.40),.016,.021,"wash")
    # The opening on the aisle is offset from the couch.
    screen(s,x-4.21,z,4.47,True)
    screen(s,x-1.47,z+2.273,5.46)
    if i==4:
        screen(s,x+4.21,z,4.47,True)
    u = x-2.07
    s.cabinet(u,z-.11,.774,1.91,.606,"stone","silver")
    s.pad(rect(u,z-.11,.914,2.06),.597,.737,"linen","tile")
    s.pad(rect(u,z-.879,.747,.431),.717,.858,"wash","linen")
    s.hit(rect(u,z-.11,.914,2.06),.737,.59)
    s.cabinet(x+.366,z-2.148,2.02,.742,.914,"tile","linen")
    s.basin(x-1.38,z-2.17,1.059)
    # This vanity stands forward of the back wall. Carry its mirror and
    # strip light on a splashback fixed to the cabinet.
    s.slab(rect(x-1.38,z-2.55,1.069,.101),.01,2.409,"tile",True)
    for k in range(3):
        s.slab(rect(x-.216+k*.562,z-2.15,.34,.42),.914,.978,"flax")
        s.slab(rect(x-.216+k*.562,z-2.152,.334,.409),.978,1.022,"linen")
    s.stool(x-.81,z+.27,.215)
    s.desk(x+2.738,z-1.943,2.21)
    s.seat(x+1.136,z+.061,.57,.56,pi/2,"tile")
    s.slab(rect(x+1.012,z+2.336,.53,.076),1.44,1.943,"green")
    paint(s.b,s.m["linen"],str(i+1),(x+1.012,1.691,z+2.405),(1,0),.049,.029)


def check_in(s):
    # Counter faces the red walk, with a low centre and an opening at either end.
    for side in (-1,1):
        z = -11+side*2.18
        s.cabinet(15.27,z,.945,2.23,1.032,"tile","linen")
        s.cabinet(16.693,z+side*.7,1.874,.802,.807,"oak","linen")
        s.seat(16.72,z-side*.307,.586,.533,pi/2,"green")
        s.slab(rect(15.5,z,.325,.396),1.033,1.072,"slate")
        s.slab(rect(15.5,z,.074,.069),1.07,1.44,"slate")
        s.slab(rect(15.526,z,.083,.648),1.211,1.611,"green")
        s.slab(rect(15.575,z,.025,.583),1.252,1.57,"wash")
    s.cabinet(15.27,-11,.952,2.123,.77,"oak","linen")
    s.book(rect(15.183,-11,.283,.457,-.16),.77,"tile")
    s.slab(rect(15.21,-11,.14,4.971),2.318,3.075,"green")
    for z in (-13,-9):
        s.slab(rect(15.21,z,.041,.041),3.075,3.8,"brass")
    paint(s.b,s.m["lamp"],"RECEPTION",(15.096,2.704,-11),(0,1),.066,.038)
    s.plant(14.85,-15.073,.503,1.642)
    s.plant(14.85,-6.883,.508,1.947)


def waiting(s):
    # The 49 x 8 m strip is part of the clinic. The route from the entrance
    # turns into it at x=10 and continues past each group of seats.
    for i,(x,a) in enumerate(((16.1,-.066),(26.726,.122),(37.327,-.083),(47.223,.029))):
        tone = "sage" if i%2 else "tile"
        s.slab(rect(x,.987,7.75,4.536),.01,.018,"stone")
        s.couch(x,2.521,4.434,.926,4,pi,"flax","walnut")
        for side in (-1,1):
            s.couch(x+side*2.782,.629,1.966,.945,2,side*pi/2+a,tone,"green")
        s.pedestal(rect(x,.472,2.203,.855,a),.463)
        s.book(rect(x+.573,.506,.415,.284,a+.11),.463,"tile")
        s.plant(x-3.475,2.394,.473,1.942)
        s.cabinet(x+3.437,2.576,.624,1.432,.621,"tile","walnut")
        for j in range(3):
            s.plant(x+3.437,2.085+j*.484,.241,.991+.243*((j+i)%3),.604)
    for n in range(3):
        x = 25.74+9.5*n
        s.slab(rect(x,-9.91,7.82,6.79),.01,.017,"stone")
        s.couch(x,-11.83,3.864,1.03,3,0,"tile","green")
        s.couch(x,-7.99,3.864,1.03,3,pi,"sage","green")
        s.pedestal(rect(x,-9.91,2.19,.886),.46)
        s.book(rect(x-.5,-9.924,.438,.274,.19),.46,"green")
        s.plant(x+2.99,-10,.535,1.985-.295*n)
        s.cabinet(x-3.168,-9.91,.642,4.716,.683,"oak","walnut")
        for j in range(7):
            s.plant(x-3.168,-11.86+j*.637,.307,1.113+.161*((j+2*n)%4),.671)


def clinic():
    s = Flat("ClinicFurniture")
    p = drawing("school","clinic",430,572,5.612)
    for i in range(5):
        consulting(s,p[3+i*2],i)
    check_in(s)
    waiting(s)
    s.save("branches_care","Study 11A. Five screened bays, reception and the former passage.",
           (28.5,10.5,1.35),(54,34,7))


if __name__=="__main__":
    clinic()
