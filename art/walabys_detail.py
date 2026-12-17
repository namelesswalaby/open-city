"""Exit 204. Fittings for the existing flagship, facing the forecourt (+Z before placement)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build
import strokes

oc.reset()
b = Build("walabys_detail")
red = oc.mat("oxblood", "#5c161e")
rust = oc.mat("chilli", "#bb3924")
gold = oc.mat("gold", "#efa729")
cream = oc.mat("cream", "#f5e5c7")
lamp = oc.mat("lamp", "#fff0c5")
steel = oc.mat("steel", "#899499", rough=.32)
black = oc.mat("rail", "#252228")
blue = oc.mat("lake", "#276678")
sage = oc.mat("sage", "#557561")
wood = oc.mat("oak", "#975331")

def sign(label,x,y,z,width,height,color=lamp,side=1):
    k=strokes.fit(label,width,height/6)
    strokes.paint(b,color,label,(x,y,z),(side,0),k,k*.86)

# Wide enamel letters and a double pinstripe read from the fuel aisles.
b.box((0,6.138,36.242),(21.22,2.844,.214),red)
for s in (-1,1):
    b.box((0,6.138+s*1.326,36.37),(21.117,.094,.052),gold)
    for i in range(3):
        b.beam((s*(7.96+.778*i),5.182,36.411),(s*(8.73+.778*i),7.082,36.411),.086,.379,(rust,gold,cream)[i])
sign("WALABY'S",0,6.152,36.47,15.174,1.73)
sign("EXIT 204",0,11.4,30.185,5.9,.82,red)
for side in (-1,1):
    b.box((side*4.815,11.375,30.122),(.115,3.362,.164),lamp)
    for j in range(5):
        b.box((side*(1.825+j*1.614),2.742,36.148),(.09,3.25,.142),black)
    b.box((side*35.99,5.02,36.234),(13.48,.862,.13),red)
    sign("COFFEE" if side<0 else "KANGAROO TACOS",side*36,5.022,36.353,11.789,.531)
    for j in range(7):
        x=side*36+(j-3)*1.924
        b.box((x,2.73,36.123),(.107,3.18,.162),black)
        b.box((x,4.362,36.745),(1.933,.097,1.189),gold if j%2 else red)
        b.box((x,4.212,37.305),(1.928,.236,.088),cream if j%2 else red)
# Portico lamps frame the door. Neither edge projects into the clear 5.6 m.
for px,label in ((-18,"ENTRANCE"),(18,"EXIT")):
    sign(label,px,7.244,38.121,6.398,.86)
    for s in (-1,1):
        b.beam((px+s*6.344,5.774,38.073),(px,10.206,38.073),.121,.142,gold)
        b.box((px+s*5.6,2.649,37.91),(.135,2.832,.097),lamp)
        b.box((px+s*2.939,1.702,36.258),(.239,3.43,.231),black)
        b.box((px+s*2.961,1.67,36.39),(.095,.756,.059),gold)
        for i in range(6):
            b.box((px+s*2.128,.058,34.522-i*2.035),(.072,.012,1.742),gold)
    b.box((px,3.529,36.224),(6.17,.237,.217),black)
    b.box((px,3.484,36.346),(5.61,.05,.027),lamp)
# Checkout lanes, lit on both faces. Small stepped piles of paper bags at each till.
for i in range(6):
    x=-8+i*4
    b.box((x,5.94,25),(.065,2.98,.065),steel)
    b.box((x,4.606,25),(.906,.875,.647),gold)
    for s in (-1,1):
        sign(str(i+1),x,4.611,25+s*.376,.531,.514,black,s)
    b.box((x,1.225,24.55),(.345,.238,.04),blue)
    b.box((x,1.043,25.346),(.673,.037,.958),black)
    for j in range(3):
        b.box((x-.251+.23*j,1.248,26.027),(.205,.368+.06*j,.216),cream)
        b.box((x-.251+.23*j,1.242,26.14),(.115,.127,.021),rust)
sign("RESTROOMS",-32,3.698,-13.61,5.767,.32)
sign("JERKY BAR",-3,4.451,6.052,10.861,.447)
sign("KANGAROO TACOS",24,4.454,4.999,14.292,.513)
for i,label in enumerate(("CLASSIC","HOT","EXTRA HOT")):
    x=18.8+i*5.2
    b.box((x,3.463,4.329),(4.951,1.161,.119),black)
    sign(label,x,3.612,4.434,4.315,.319,cream)
    for j in range(i+1):
        b.box((x+.349*(j-i*.5),3.161,4.42),(.241,.101,.04),gold if i<2 else rust)
    for j in range(4):
        bx=21.75+i*1.836+j*.219
        b.box((bx,1.154,10.473),(.127,.313,.129),(gold,rust,sage)[i])
        b.box((bx,1.336,10.473),(.057,.086,.056),cream)
for j in range(9):
    x=-7.69+j*1.165
    b.box((x,1.46,4.83),(.037,.677,.061),steel)
    b.box((x+.437,1.194,4.989),(.462,.173,.042),cream)
# Grouped cartons give the aisles colour without a scene node per package.
for i,(x,name) in enumerate(zip((-40,-34,-28,-22),("DRINKS","SNACKS","TRAVEL","GIFTS"))):
    b.box((x,2.716,10.545),(2.576,.549,.13),red)
    b.box((x,2.183,10.54),(.089,.674,.076),steel)
    sign(name,x,2.719,10.658,2.247,.266)
    for h in range(3):
        for j in range(4):
            b.box((x-.497+.329*j,.366+.396*h,11.59),(.304,.343,.11),(red,blue,sage,cream,rust)[(i+j+h)%5])
        for s in (-1,1):
            b.box((x+s*.776,.28+.508*h,3),(.192,.052,15.883),wood)
            for j in range(8):
                b.box((x+s*.768,.512+.508*h,-3.807+1.937*j),(.119,.357,1.887),(red,blue,sage,gold)[(i+j+h)%4])
# Window booths, table service and suspended red shades.
for z in (14,7,0,-7):
    b.box((42.5,5.033,z),(.044,4.81,.044),black)
    b.box((42.5,2.597,z),(.84,.29,.534),red)
    b.box((42.5,2.447,z),(.76,.062,.496),lamp)
    b.box((43.27,.926,z),(.196,.251,.317),steel)
    b.box((43.27,1.066,z),(.026,.062,.233),cream)
    for s in (-1,1):
        b.box((42.5,.739,z+s*1.304),(2.18,.722,.121),red)
        b.box((42.5,1.071,z+s*1.304),(2.203,.046,.164),cream)
oc.export("walabys_detail",[b.seen],notes="Exit 204 flagship only. Enamel fascia, arrival lamps, six till numbers, stock, food counters and four window booths.")
