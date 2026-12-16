"""Branches study 11A. Five work bays and a garden reading edge.
Coordinates relative to the centre of the red and green paths.
"""
from pathlib import Path
from math import pi, cos, sin
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import branches_homes
from branches_flat import Flat, rect
from branches_fit import circle, drawing, centre
from strokes import paint


def cubbies(s,x,z,colour,count=5):
    w = count*.49
    s.cabinet(x,z,w,.49,1.08,"walnut","oak")
    for i in range(count):
        u = x+(i-(count-1)/2)*.49
        for j in range(2):
            y = .144+.443*j
            s.slab(rect(u,z+.244,.449,.039),y,y+.387,"shadow")
            if (i+j)%3:
                s.slab(rect(u,z+.25,.409,.087),y,y+.288,colour if j else "flax")
                s.slab(rect(u,z+.304,.132,.018),y+.13,y+.184,"linen")


def chalk(s,x,i,word):
    s.slab(rect(x,4.213,4.732,.125),.933,2.665,"oak")
    s.slab(rect(x,4.287,4.60,.032),1.019,2.596,"green")
    s.slab(rect(x,4.351,4.54,.182),.951,1.019,"oak")
    paint(s.b,s.m["linen"],word,(x,2.23,4.34),(1,0),.058,.026)
    # Chalk diagrams of leaf, stream, ridge, sun and rain.
    def line(a,b,col):
        s.b.beam((x+a[0],a[1],4.343),(x+b[0],b[1],4.343),.019,.025,s.m[col])
    if i==0:
        for n in range(3):
            u = (n-1)*.94
            line((u,1.16),(u,1.81),"leaf")
            for sign in (-1,1):
                a,b,c = (u,1.23),(u+sign*.36,1.45),(u+sign*.38,1.71)
                for p,q in ((a,b),(b,c),(c,a)):
                    line(p,q,"sage")
    if i==1:
        for n in range(2):
            for k in range(10):
                u = k*.286-1.43
                h = 1.256+n*.273
                line((u,h+.14*(k%2)),(u+.286,h+.14*((k+1)%2)),"wash")
    if i==2:
        for n in range(3):
            a,b,c = (-1.45+n*.89,1.21),(-.94+n*.89,1.75+.102*(n%2)),(-.36+n*.89,1.21)
            for p,q in ((a,b),(b,c),(c,a)):
                line(p,q,"apricot")
    if i==3:
        for n in range(10):
            def ray(t,r):
                return cos(t*pi/5)*r,1.55+sin(t*pi/5)*r
            line(ray(n,.192),ray(n+1,.192),"ochre")
            line(ray(n,.258),ray(n,.375),"ochre")
    if i==4:
        for n in range(6):
            u = n*.489-1.12
            line((u,1.65),(u-.15,1.291),"wash")
            line((u+.128,1.823),(u+.082,1.71),"linen")


def work_table(s,x,z,tone,n=3,angle=0):
    def at(a,b):
        return x+cos(angle)*a-sin(angle)*b,z+sin(angle)*a+cos(angle)*b
    w = n*.92
    p = rect(x,z,w,1.18,angle)
    s.slab(p,.642,.721,"boards")
    s.hit(p,.721)
    for side in (-1,1):
        s.slab(rect(*at(side*(w*.5-.24),0),.13,.986,angle),.01,.65,tone)
        for j in range(n):
            u = (j-(n-1)*.5)*.924
            s.seat(*at(u,side*.915),.456,.429,angle+(pi if side>0 else 0),tone)
            if (j+side)%3:
                s.book(rect(*at(u,side*.32),.39,.265,angle+u*.22),.721,
                       "rug" if side<0 else "tile")
    s.round(x,z,[(.721,.082),(.887,.097)],tone,6)
    for i,c in enumerate(("rust","leaf","ochre")):
        s.b.beam((x,.814,z),(x-.085+i*.081,.974+i*.016,z+.039),.017,.017,s.m[c])


def school():
    s = Flat("SchoolFurniture")
    sheet = drawing("school","school",430,572,5.612)
    # Teaching wall and activity tables stop well behind the cross aisle at
    # z=19. The west bay keeps a straight approach from the four metre door.
    for i,(word,tone) in enumerate(zip(("LEAF","RIVER","RIDGE","SUN","RAIN"),
                                   ("sage","tile","rust","ochre","tile"))):
        x,_ = centre(sheet[2+i*2])
        chalk(s,x,i,word)
        cubbies(s,x-3.38,4.424,tone,3)
        cubbies(s,x+3.38,4.424,tone,3)
        s.slab(rect(x,7.693,8.39,4.42),.01,.017,tone)
        s.slab(rect(x,7.693,8.284,4.318),.017,.023,"flax")
        work_table(s,x,7.82,tone)
        s.plant(x-3.89,8.05,.351,1.21+i*.137)
        if i:
            work_table(s,x-1.94,13.05,tone,2,.12)
            work_table(s,x+1.88,14.35,tone,2,-.224)
        else:
            s.desk(x-2.426,13.78,2.88)
            cubbies(s,x-2.471,16.9,"tile",6)
    # Low islands for reading and potting by the garden windows.
    for i,(x,a) in enumerate(((16,.12),(24.68,-.13),(35.21,.24),(46.45,-.09))):
        z = (21.89,22.33,21.73,22.06)[i]
        s.slab(rect(x,z,6.375,3.36,a),.009,.016,("tile","rug","sage","tile")[i])
        s.couch(x,z-.746,3.76,.847,3,a,"flax","walnut")
        s.pedestal(rect(x-.231,z+.541,1.86,.751,a),.431)
        s.book(rect(x-.611,z+.538,.366,.251,a-.36),.431,"green" if i%2 else "rust")
        s.plant(x+2.73,z+.238,.477,1.19+.33*(i%3))
        s.cabinet(x-2.704,z,.677,1.87,.602,"green","walnut")
        for k in range(3):
            s.plant(x-2.704,z+(k-1)*.588,.304,.926+.211*((i+k)%3),.58)
    s.save("branches_classroom","Study 11A. Five school bays opening onto the second west garden.",
           (28.5,-14.5,1.65),(55,27,7))


if __name__=="__main__":
    school()
