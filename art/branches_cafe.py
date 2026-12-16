"""Café and lounge at the second pond. z increases from arcade to back wall."""
from pathlib import Path
from math import pi, sin, cos
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import branches_homes
from branches_flat import Flat, rect
from branches_fit import circle
from strokes import paint


def cup(s,x,z,y,tone="linen"):
    s.round(x,z,[(y,.092),(y+.019,.101)],"stone",8)
    s.round(x,z,[(y+.018,.044),(y+.109,.059)],tone,8)
    s.round(x,z,[(y+.109,.048),(y+.111,.048)],"walnut",8)
    s.slab(rect(x+.066,z,.047,.025),y+.042,y+.087,tone)


def coffee_bar(s):
    # Lettering reads from the centre of the gallery. Keep a work aisle
    # between the espresso counter and the shelves.
    s.cabinet(0,24.235,8.438,.921,.899,"walnut","oak")
    s.slab(rect(0,24.731,8.446,.181),.043,3.57,"green")
    paint(s.b,s.m["linen"],"COFFEE",(0,2.806,24.583),(-1,0),.14,.046)
    for i in range(2):
        h = 1.425+i*.536
        s.slab(rect(0,24.39,8.295,.468),h-.064,h,"oak")
        for j in range(16):
            x = (j-7.5)*.482
            s.round(x,24.36,[(h,.134),(h+.289,.134)],("tile","flax","clay")[(j//4+i)%3],6)
            s.round(x,24.36,[(h+.288,.138),(h+.343,.139)],"brass",6)
    for x in (-7.15,0,7.15):
        s.cabinet(x,20.51,6.93,1.245,1.014,"walnut","linen")
        s.slab(rect(x,19.897,6.774,.093),.217,.829,"oak")
        for k in range(15):
            s.slab(rect(x+(k-7)*.439,19.831,.039,.052),.235,.816,"walnut")
        s.slab(rect(x,19.83,6.86,.063),.843,.896,"brass")
        for dx in (-1.681,1.681):
            s.slab(rect(x+dx,20.38,.028,.028),2.166,3.8,"walnut")
            s.round(x+dx,20.38,[(2.08,.332),(2.19,.293),(2.418,.053)],"green")
            s.round(x+dx,20.38,[(2.03,.222),(2.09,.237)],"lamp")
    s.slab(rect(0,20.64,1.806,.69),1.014,1.612,"green")
    s.slab(rect(0,20.622,1.839,.775),1.551,1.619,"brass")
    for i in range(6):
        cup(s,(i-2.5)*.256,20.614,1.62)
    for side in (-1,1):
        x = side*1.842
        s.cabinet(side*9.574,24.28,8.45,.818,.931,"green","stone")
        for j in range(6):
            s.slab(rect(side*9.574+(j-2.5)*1.387,24.41,1.36,.549),1.596,2.712,"oak")
        s.slab(rect(x,20.593,.494,.586),1.012,1.481,"slate")
        s.round(x,20.593,[(1.477,.13),(1.733,.199),(1.785,.188)],"walnut")
        for i in range(2):
            u = side*(5.194+i*3.03)
            s.slab(rect(u,20.429,2.665,.863),1.014,1.079,"oak")
            for j in range(7):
                v = u+.341*(j-3)
                s.round(v,20.392,[(1.078,.116),(1.169,.154),(1.249,.096)],
                        ("boards","apricot","walnut")[(i+j//4)%3],6,squash=(1,1.71))
        for i in range(4):
            s.stool(side*(4.265+1.564*i),19.285,.244)
        s.plant(side*11.812,20.46,.552,1.934)


def two(s,x,z,angle):
    s.round(x,z,[(.013,.384),(.117,.216),(.684,.111),(.71,.652),(.779,.658)],"walnut")
    s.round(x,z,[(.771,.657),(.801,.653)],"boards")
    s.hit(circle(x,z,.654,8),.801)
    for side in (-1,1):
        s.seat(x+side*1.01*cos(angle),z+side*1.01*sin(angle),.591,.558,
               angle+side*pi/2,"tile")
    cup(s,x-.17,z+.19,.802)
    s.book(rect(x+.205,z-.13,.386,.244,angle-.25),.801,"green")


def reading(s,x,z,colour):
    s.slab(rect(x,z,7.142,4.937),.011,.019,colour)
    s.slab(rect(x,z,6.94,4.714),.019,.024,"flax")
    s.couch(x,z+1.77,3.816,1.042,3,pi,"sage",colour)
    s.pedestal(rect(x,z,2.169,.832),.433)
    s.book(rect(x+.524,z+.06,.447,.232,-.17),.433)
    cup(s,x-.465,z-.027,.433)
    for side in (-1,1):
        s.couch(x+side*2.57,z-.293,1.07,.951,1,side*1.25,"apricot","rug")
    s.plant(x-3.26,z+1.87,.393,1.307)


def cafe():
    s = Flat("CafeFurniture")
    coffee_bar(s)
    for side in (-1,1):
        s.slab(rect(side*19.172,24.432,8.389,.55),.026,2.816,"walnut",True)
        for k in range(2):
            h = 1.147+k*.715
            s.slab(rect(side*19.172,24.04,8.32,.448),h-.052,h,"oak")
            for j in range(17):
                s.slab(rect(side*19.172+(j-8)*.45,24.037,.39,.322),h,h+.395+.046*(j%3),
                       ("linen","tile","rust","sage","flax")[(k+j*3)%5])
        reading(s,side*19.14,20.453,"green" if side<0 else "rug")
        reading(s,side*19.14,8.148,"rug" if side<0 else "green")
    for x,z in ((-17.733,14.039),(17.961,14.21)):
        s.dining(x,z,5.874,6)
    for x,z,a in [(-12.43,7.13,.485),(-7.67,7.82,-.31),(-4.01,6.864,.26),
                  (-11.78,12.816,-.406),(-6.87,13.617,.58),(-3.604,15.722,-.72),
                  (4.711,7.697,-.37),(8.243,6.69,.483),(12.039,7.842,-.46),
                  (4.13,12.773,.257),(8.576,14.631,-.46),(12.094,12.91,.76)]:
        two(s,x,z,a)
    s.save("branches_cafe","Study 11A café. Coffee bar, communal tables, window tables and book lounges.",
           (0,-14.5,1.4),(55,27,7))


if __name__=="__main__":
    cafe()
