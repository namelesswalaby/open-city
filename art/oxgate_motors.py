"""Oxgate Motors on the west side of Elm Street. Overlay for kit_showroom only."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build
import strokes

oc.reset()
b = Build("oxgate_motors")
navy = oc.mat("marine", "#122e49")
blue = oc.mat("blue", "#116193")
dark = oc.mat("rubber", "#192535")
orange = oc.mat("saffron", "#ed682e")
lamp = oc.mat("lamp", "#fff3ce")
ice = oc.mat("lamp_show", "#d4f3ff")
steel = oc.mat("satin", "#98aab8", rough=.29)
paper = oc.mat("porcelain", "#f2eddb")
oak = oc.mat("ash", "#b78355")
glass = oc.mat("monitor", "#357898")
def word(text, x, y, z, w, h, mat=lamp, rear=False):
    k=strokes.fit(text,w,h/6)
    strokes.paint(b,mat,text,(x,y,z),(-1 if rear else 1,0),k,k*.79)

def badge(x,y,z,k):
    # Split diamond, with the lower half breaking forward like the fascia stripe.
    for i, (a,c) in enumerate([((-1,0),(-.12,.52)), ((-.12,.52),(1,0)),
                               ((1,0),(.12,-.52)), ((.12,-.52),(-1,0))]):
        b.beam((x+a[0]*k,y+a[1]*k,z),(x+c[0]*k,y+c[1]*k,z),.13*k,.12*k,ice if i<2 else orange)
    b.box((x,y,z),(.85*k,.118*k,.09*k),lamp)

# Channel letters sit proud of a folded blue enamel sign with a silver return.
b.box((0,6.08,10.166),(22.15,1.38,.082),steel)
b.box((0,6.08,10.235),(22.05,1.278,.082),navy)
for side in (-1,1):
    for i in range(3):
        b.beam((side*(9.35+i*.426),5.55,10.31),(side*(9.75+i*.426),6.61,10.31),
               .05,.22, (orange,blue,ice)[i])
    b.box((side*13.95,5.365,10.121),(5.87,.056,.07),ice)
word("OXGATE   MOTORS",0,6.075,10.337,17.29,.935)
badge(0,7.405,10.162,.985)
for side in (-1,1):
    b.box((side*2.61,7.405,10.089),(2.71,.049,.049),blue)
    b.box((side*2.46,7.285,10.089),(2.41,.036,.049),steel)
# Shadow lines and cast jambs, clear of both the 4.2 m car portal and pedestrian entry.
for x in (-13.71,-9.29,-1.35,1.35):
    h=3.49 if x<-5 else 3.15
    b.box((x,h/2,10.063),(.195,h,.142),navy)
    b.box((x,h/2+.05,10.15),(.057,h-.27,.034),ice)
    b.box((x,.176,10.127),(.208,.28,.18),steel)
b.box((-11.5,3.817,10.121),(4.63,.658,.128),blue)
word("DELIVERY",-11.5,3.812,10.218,4.15,.377)
b.box((0,3.268,10.75),(6.36,.276,.084),blue)
b.box((0,3.132,10.636),(5.89,.04,.118),ice)
word("SALES",0,3.68,10.152,2.85,.355,ice)
b.box((0,.069,8.24),(2.34,.017,1.62),navy)
for x in (-1.07,1.07):
    b.box((x,.08,8.24),(.036,.01,1.60),orange)
# Suspended valances repeat the same lines over each of the three flush pads.
for index, x in enumerate((-11.5,-3.5,9.5),1):
    for s in (-1,1):
        for z in (-.53,4.93):
            b.box((x+s*1.87,5.072,z),(.034,1.52,.034),steel)
        b.box((x+s*1.87,4.312,2.2),(.169,.137,5.65),dark)
        b.box((x+s*1.87,4.242,2.2),(.114,.035,5.49),ice)
        b.box((x+s*2.311,.071,2.2),(.049,.008,7.08),blue)
        for z in (-1.25,5.64):
            b.box((x+s*1.935,.073,z),(.828,.009,.095),orange)
    b.box((x,4.30,5.015),(3.96,.195,.169),steel)
    b.box((x,4.254,5.121),(1.21,.632,.046),navy)
    word("0"+str(index),x,4.25,5.17,.868,.364)
# Reception, brochures, desk lamps, stock books, monitor backs and paperwork.
for i,(x,y,z) in enumerate([(3.2,1.18,4.20)]+[(x,.85,-6.60) for x in (-11.5,-6.2,-.9,4.4)]):
    b.box((x,y+.04,z),(.36,.078,.28),dark)
    b.box((x,y+.203,z),(.084,.328,.082),steel)
    b.box((x,y+.342,z),(.637,.391,.062),dark)
    b.box((x,y+.342,z-.038),(.583,.337,.019),glass)
    b.box((x,y+.332,z+.038),(.128,.052,.021),steel)
    b.box((x+.633,y+.018,z+.083),(.308,.031,.404),paper)
    b.box((x+.618,y+.038,z+.154),(.215,.009,.045),blue)
    b.box((x-.672,y+.192,z-.113),(.039,.385,.039),steel)
    b.box((x-.672,y+.399,z-.047),(.276,.074,.189),blue)
    b.box((x-.672,y+.365,z-.047),(.241,.018,.151),lamp)
    for j in range(3):
        b.box((x-.83+j*.065,y+.119,z+.213),(.062,.232+.031*j,.175),(orange,navy,oak)[j])
b.box((3.2,.67,4.676),(2.56,.77,.061),navy)
badge(3.2,.666,4.72,.49)
for x,label in [(-7.7,"TRADE IN"),(1.7,"SALES")]:
    b.box((x,2.777,-9.616),(6.375,.915,.137),blue)
    word(label,x,2.78,-9.511,5.648,.504)
oc.export("oxgate_motors",[b.seen],notes="Oxgate Motors. Split diamond, enamel fascia, delivery portal, three numbered light rails, desk accessories. All existing openings kept.")
