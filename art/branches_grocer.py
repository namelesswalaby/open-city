"""The Branches. Five market bays behind the shop window in study 11A.
x is measured from the four metre shop door. z=0 is the middle of the arcade.
"""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import branches_homes
from branches_flat import Flat, rect
from strokes import paint


def back_counter(s,x,i,word,tint):
    s.slab(rect(x,-24.49,8.45,.423),.01,3.62,"walnut",True)
    s.slab(rect(x,-24.219,8.22,.153),.86,3.53,tint)
    paint(s.b,s.m["linen"],word,(x,3.003,-24.113),(1,0),.116,.037)
    s.cabinet(x,-23.939,8.45,.843,.912,"green","oak")
    for j in range(3):
        h = 1.24+j*.415
        s.slab(rect(x,-23.958,8.41,.515),h-.044,h,"boards")
        for k in range(16):
            u = x+(k-7.5)*.49
            col = ("sage","tile","flax","linen","ochre","clay")[(i+j+k//4)%6]
            if i==2:
                s.round(u,-23.911,[(h,.144),(h+.19,.181),(h+.258,.091)],"boards",6,squash=(1.2,.775))
            else:
                s.slab(rect(u,-23.928,.429,.37),h,h+.261+.037*((i+k//4)%2),col)
                s.slab(rect(u,-23.738,.243,.025),h+.113,h+.159,"linen" if col!="linen" else tint)
    s.cabinet(x,-19.974,7.96,1.033,.926,"oak","linen")
    s.slab(rect(x,-19.458,7.815,.039),.26,.769,tint)
    s.slab(rect(x,-19.401,7.77,.078),.77,.803,"brass")
    for side in (-1,1):
        u = x+side*3.69
        s.slab(rect(u,-19.91,.047,.063),.926,1.57,"brass")
    s.slab(rect(x,-19.918,7.64,.49),1.55,1.603,"brass")
    s.slab(rect(x,-19.81,7.48,.039),1.52,1.556,"lamp")
    for k in range(6):
        u = x+(k-2.5)*1.195
        s.slab(rect(u,-19.99,1.08,.724),.926,.982,"walnut")
        for n in range(3):
            if i==2:
                s.round(u-.331+n*.331,-19.964,[(.982,.092),(1.09,.131),(1.177,.093)],
                        "boards",6,squash=(1,2.34))
            else:
                s.slab(rect(u-.334+n*.334,-19.994,.296,.594),.981,1.109,
                       ("flax","tile","boards","linen","sage")[i])


def shelf(s,x,index):
    z = -13.91
    s.cabinet(x,z,1.39,6.25,.224,"green","oak")
    s.slab(rect(x,z,.133,6.14),.222,1.739,"walnut")
    for j in range(3):
        base = .223+j*.495
        s.slab(rect(x,z,1.37,6.216),base,base+.058,"boards")
        for k in range(8):
            v = z+.742*(k-3.5)
            colour = ("tile","sage","ochre","linen","clay","apricot","rug")[(k//2+j+index)%7]
            s.slab(rect(x,v,1.211,.705),base+.058,base+.35+(k%3)*.041,colour)
            for side in (-1,1):
                s.slab(rect(x+side*.611,v,.021,.424),base+.191,base+.269,"flax" if colour!="linen" else "green")
    s.slab(rect(x,z,1.361,6.23),1.696,1.75,"oak")
    s.hit(rect(x,z,1.376,6.25),1.75,.214)


def produce(s,x,side):
    for i in range(3):
        z = -15.88+i*1.917
        height = 1.074-i*.133
        s.cabinet(x,z,3.165,1.797,height,"green","oak")
        for j in range(3):
            u = x+(j-1)*.993
            s.slab(rect(u,z,.923,1.544),height,height+.11,"boards")
            s.slab(rect(u,z,.834,1.476),height+.108,height+.136,"walnut")
            colour = ("sage","ochre","leaf","clay","rust","apricot")[(i+j+side*2)%6]
            for k in range(8):
                a = u+.376*(k%2-.5)
                b = z+.344*(k//2-1.5)+.039*((j+k)%2)
                s.round(a,b,[(height+.135,.114),(height+.246,.168),(height+.366,.095)],colour,5)
            s.slab(rect(u,z+.775,.285,.051),height+.097,height+.231,"linen")


def till(s,x):
    s.cabinet(x,-7.96,4.188,1.13,.904,"tile","stone")
    s.slab(rect(x+.59,-7.96,2.382,.835),.905,.928,"green")
    s.slab(rect(x-1.27,-7.96,.576,.496),.905,.954,"walnut")
    s.slab(rect(x-1.27,-7.96,.102,.136),.95,1.348,"shadow")
    s.slab(rect(x-1.27,-7.96,.682,.076),1.11,1.513,"green")
    s.slab(rect(x-1.27,-8.002,.625,.029),1.14,1.484,"wash")
    s.slab(rect(x-1.27,-7.912,.511,.032),1.236,1.377,"shadow")
    s.stool(x-1.21,-9.096,.244)


def grocer():
    s = Flat("MarketFurniture")
    for i,(word,col) in enumerate(zip(("CHILLED","DELI","BREAD","PANTRY","JUICE"),
                                      ("tile","rug","green","rug","tile"))):
        back_counter(s,(i-2)*9.6,i,word,col)
    for side in (-1,1):
        produce(s,side*3.621,side)
        till(s,side*5.61)
        for i,u in enumerate((9.01,14.61,20.16)):
            shelf(s,side*u,i+side)
            x = side*(u+1.642)
            s.cabinet(x,-6.509,3.309,1.798,.632,"green","walnut")
            for k in range(5):
                s.plant(x+.591*(k-2),-6.472,.367,1.071+.172*((k+i)%4),.604)
    s.save("branches_market","Study 11A. Five counters, produce, shelves, tills and window plants.",
           (0,14.5,1.6),(56,27,8))


if __name__=="__main__":
    grocer()
