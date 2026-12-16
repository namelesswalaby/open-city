"""The west span estate. Use the assembled sheet (study 22), including
the revised kitchen corner, door swings and guest terrace plan.
"""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from branches_homes import H
from branches_fit import Fit, circle, rect, centre, drawing, shrink


def study(group):
    return drawing("west_estate","study-"+group,102.13,376,1795.74/48)


def bench(s,p,cushions):
    s.slab(shrink(p,.85),0,.30,"walnut")
    s.slab(p,.29,.35,"oak")
    for pillow in cushions:
        s.pad(pillow,.347,.45,"linen","flax")
    s.hit(p,.45)


def cabinet(s,p,height,body="oak",top="stone"):
    s.slab(shrink(p,.92),.002,.12,"shadow")
    s.slab(shrink(p,.978),.11,height-.064,body)
    s.slab(p,height-.064,height,top)
    s.hit(p,height)


def basin(s,x,z,y,w,d):
    for h,r,role in ((.05,.48,"linen"),(.06,.41,"silver"),(.062,.34,"wash")):
        s.round(x,z,[(y-.002,r),(y+h,r)],role,12,squash=(w,d))
    s.round(x,z,[(y+.06,.025),(y+.066,.025)],"slate")


def foyer(s):
    p = study("21-foyer-rooms")
    # Stone strips at the private lift, then the two-place oak bench.
    for i in (100,102):
        s.slab(p[i],0,.009,"green")
        s.slab(p[i+1],0,.009,"brass")
    bench(s,p[106],[p[109],p[113]])
    s.round(26.66,3.57,[(.35,.125),(.49,.16),(.635,.09),(.72,.08)],"tile",9)
    for i in range(4):
        s.b.beam((26.66,.70,3.57),(26.66+.054*(i-2),1.08+i*.058,3.52+(i%2)*.14),
                 .016,.017,s.m["olive"])
        s.round(26.66+.054*(i-2),3.52+(i%2)*.14,[(1.07+i*.058,.061),(1.17+i*.058,.038)],
                "linen" if i%2 else "ochre",6)
    # Coat room, seat and mirror.
    cabinet(s,p[20],.88,"walnut","oak")
    s.box(18.17,18.8,.82,2.57,0,2.30,"walnut",True)
    for i in range(3):
        z = .84+i*.576
        s.box(18.80,18.828,z,z+.55,.12,2.27,"oak")
        s.box(18.826,18.87,z+.44,z+.46,.91,1.23,"brass")
    s.slab(p[44],.46,2.29,"brass")
    s.box(19.37,20.55,.186,.205,.51,2.24,"wash")
    bench(s,p[47],[p[49],p[51]])
    # The screen is full-height to 2.05 m. The plan hides the WC at the door.
    s.slab(p[78],0,2.034,"oak")
    s.slab(p[78],2.034,2.05,"brass")
    s.hit(p[78],2.05)
    cabinet(s,p[67],.835,"walnut","linen")
    basin(s,20.18,5.14,.836,.45,.31)
    s.box(20.12,20.161,5.296,5.366,.837,1.016,"brass")
    s.box(20.12,20.161,5.18,5.366,1.006,1.03,"brass")
    s.box(19.64,20.71,5.37,5.41,1.14,2.24,"wash")
    s.box(18.46,18.94,5.2,5.38,.12,.78,"linen",True)
    s.round(18.70,4.96,[(.01,.14),(.29,.165),(.37,.21),(.43,.205)],"linen",10,squash=(1,1.2))
    s.round(18.70,4.96,[(.425,.18),(.455,.165)],"stone",10,squash=(1,1.2))
    s.hit(rect(18.70,4.96,.42,.48),.455)


def prep(s):
    p = study("20-service-rooms")
    # This is the actual five-corner cabinet, not the old square end marked
    # in red. Its 500 mm cut gives the pantry turn its 1.02 m diagonal.
    assert p[124][-2:] == [(31.75,.87),(31.25,.37)]
    cabinet(s,p[124],.92,"green","linen")
    for x in (32.6,33.44,34.80):
        s.box(x-.18,x+.18,.86,.89,.72,.742,"brass")
    for x in (32.17,34.31):
        s.box(x-.18,x+.18,.30,.755,.92,.935,"slate")
        for z in (.41,.65):
            s.round(x,z,[(.934,.082),(.941,.08)],"shadow")
    basin(s,35.05,.54,.921,.28,.45)
    s.box(35.13,35.16,.49,.535,.92,1.19,"brass")
    s.box(35.00,35.16,.49,.535,1.17,1.20,"brass")
    s.box(31.25,35.32,.15,.56,1.57,2.36,"oak",True)
    for i in range(5):
        x = 31.26+i*.81
        s.box(x,x+.795,.557,.59,1.58,2.35,"walnut")
        s.box(x+.31,x+.485,.585,.625,1.62,1.65,"brass")
    cabinet(s,p[142],.92,"oak","linen")
    s.slab(p[144],.92,.926,"stone")
    for x in (32.14,33.26,34.38):
        s.stool(x,3.15)
    for x in (31.76,32.24):
        s.round(x,2.45,[(.926,.152),(.97,.178),(.986,.14)],"linen",12)

    # Pantry. Two perpendicular worktops and an open rack.
    for i in (56,61):
        cabinet(s,p[i],.92,"walnut","oak")
    for i in range(80,95,2):
        s.slab(p[i],.92,1.15,("stone","tile","rust")[(i//2)%3])
        s.slab(shrink(p[i],1.02),1.15,1.18,"brass")
    for i in range(4):
        y = .25+.525*i
        s.slab(p[51],y,y+.05,"oak")
        for j in range(7):
            z = .34+j*.34
            h = y+.27+.045*((i+j)%4)
            s.round(27.4,z,[(y+.05,.092),(h-.04,.092),(h,.065)],("tile","flax","green")[(i+j)%3])
            s.round(27.4,z,[(h,.068),(h+.03,.068)],"walnut")
    for z in (.18,1.53,2.56):
        s.box(27.17,27.66,z-.019,z+.019,.002,2.25,"walnut")
    s.hit(p[51],2.25)
    # Laundry, paired machines and the utility sink on the left.
    cabinet(s,p[96],.91,"slate","stone")
    for i in (101,106):
        s.slab(p[i],.91,.934,"linen")
        x,z = centre(p[i])
        s.round(x,z,[(.934,.23),(.949,.23)],"silver",12)
        s.round(x,z,[(.949,.186),(.96,.186)],"wash",12)
        s.box(27.85,27.914,z-.29,z+.29,.15,.83,"linen")
        s.box(27.913,27.92,z-.25,z-.08,.73,.79,"slate")
    basin(s,27.51,4.92,.913,.5,.53)
    cabinet(s,p[113],.91,"oak","linen")
    for i in (120,122):
        s.slab(p[i],.91,.985,"wash")
        s.slab(shrink(p[i],.93),.985,1.075,"linen")


def dining(s,p,terrace):
    # Each plan carries twelve side seats plus the two end chairs.
    first,table = (320,362) if terrace else (209,251)
    x,z = centre(p[table])
    for i in range(first,first+42,3):
        s.dining_seat(p[i],p[i+2],"tile" if terrace else "linen")
    for foot in (x-1.74,x+1.74):
        s.box(foot-.16,foot+.16,z-.41,z+.41,0,.69,"walnut")
        s.box(foot-.18,foot+.18,z-.415,z+.415,.05,.104,"brass")
    s.slab(p[table],.68,.756,"walnut")
    s.slab(p[table+2],.755,.774,"oak")
    s.slab(p[table+3],.774,.782,"flax")
    s.hit(p[table],.78)
    for u in [x-2.2+i*.88 for i in range(6)]:
        for sign in (-1,1):
            v = z+sign*.30
            s.round(u,v,[(.775,.148),(.79,.17),(.799,.169)],"linen",10)
            s.round(u,v,[(.797,.134),(.804,.129)],"stone",10)
            s.round(u+.235*sign,v-sign*.12,[(.775,.039),(.81,.03),(.889,.042)],"wash",6)
    for u in (x-2.46,x+2.46):
        s.round(u,z,[(.775,.14),(.79,.15),(.805,.134)],"linen",10)
    for u in (x-1.13,x,x+1.13):
        s.round(u,z,[(.781,.06),(.851,.09),(.932,.042)],"green",8)


def kitchen(s):
    p = study("16-plan")
    # Continue the brushed stone strip from the foyer to the slider.
    for i in (113,115):
        strip = p[i]
        strip = [(x,max(z,5.50)) for x,z in strip]
        s.slab(strip,0,.009,"green")
    cabinet(s,p[134],.79,"walnut","oak")
    s.slab(p[136],.787,.806,"boards")
    cabinet(s,p[117],.92,"green","stone")
    s.box(32.53,33.32,8.62,9.16,.918,.934,"slate")
    for x in (32.75,33.11):
        for z in (8.75,9.02):
            s.round(x,z,[(.933,.096),(.939,.091)],"shadow")
    basin(s,36.43,8.88,.919,.8,.39)
    s.box(36.41,36.45,8.60,8.66,.915,1.202,"brass")
    s.box(36.41,36.45,8.60,8.89,1.16,1.20,"brass")
    for x in (33.57,34.34,35.11,35.88,36.65):
        s.box(x-.29,x+.29,9.216,9.24,.748,.774,"brass")
    cabinet(s,p[129],.92,"walnut","linen")
    for x in (33.96,34.74,35.52):
        s.stool(x,11.75,.23)


def living(s):
    p = study("16-furniture")
    s.carpet(p[0],"tile","green")
    s.carpet(p[96],"rug","oak")
    s.sofa(p[5],p[7],[p[i] for i in (8,11,14,17)],p[20])
    s.sofa(p[512],p[514],[p[i] for i in (515,518,521)],p[524])
    for i in (23,29,101,115,167,173,432):
        cloth = ("green","tile") if i in (167,173) else ("rust","apricot")
        s.chair(p[i],p[i+2],p[i+4],*cloth)
    for i in (35,43,107,179,438,527):
        s.pedestal(p[i][::2])
        if i not in (43,438):
            s.book(p[i+4],.46)
    s.slab(p[70],0,.42,"walnut",True)
    for row in range(4):
        y = .42+row*.36
        s.slab(p[70],y,y+.056,"oak")
        for i in range(72,96):
            s.slab(p[i],y+.056,y+.279+.03*(i%3),("tile","linen","rust","green")[(row+i)%4])
    s.hit(p[70],1.866,.42)
    s.slab(p[70],1.854,1.90,"oak")
    for z in (10.36,11.66,12.96,14.21):
        s.box(18.08,18.37,z-.025,z+.025,.42,1.88,"walnut")
    for x,z,d,h in [(18.75,9.77,.93,1.64),(26.51,10.65,.83,1.38),(29.26,16.19,.86,1.48),
                    (18.77,16.13,.93,1.54),(18.76,22.14,.86,1.34),(21.93,20.01,.95,1.54),
                    (26.49,22.16,.81,.95),(37.39,22.14,.93,1.26)]:
        s.pot(x,z,d,h)
    dining(s,p,False)
    dining(s,p,True)


def gym(s,p):
    # Section A. A tinted panel suggests the mirror, with the oak rail
    # low enough to leave the upper reflection of the room unobstructed.
    s.box(.44,5.69,.145,.184,.23,3.23,"oak")
    s.box(.57,5.56,.182,.203,.368,3.115,"wash")
    s.box(.57,5.56,.203,.209,.37,.55,"silver")
    for x in (1.06,1.41,3.9):
        s.b.beam((x,.55,.211),(x+1,3.1,.211),.075,.005,s.m["silver"])
    s.box(.66,5.47,.31,.39,.965,1.05,"oak",True)
    for x in (.87,3.04,5.18):
        s.box(x-.037,x+.037,.2,.38,.885,1.02,"brass")
    for i in (40,68,96):
        s.slab(p[i],0,.015,"green")
        s.slab(p[i+2],.015,.019,"wash" if i==68 else "tile")
        s.slab(p[i+24],.019,.05,"linen")
    s.slab(p[124],.33,.414,"walnut")
    for x in (.56,3.16):
        s.box(x-.10,x+.1,4.77,5.26,0,.34,"oak")
    for i in (126,128,130,132):
        s.slab(p[i],.414,.45,"oak")
    s.hit(p[124],.45)
    for i in (134,136,138):
        s.pad(p[i],.45,.525,"linen","flax")
        s.pad(shrink(p[i],.95),.525,.605,"linen","flax")
    s.pot(.48,3.78,.49,.96)


def library(s,p):
    # Section B. Five shelves sit above the doors of the low cupboards.
    for i,levels in ((163,5),(210,3)):
        a,b = sorted({x for x,z in p[i]})
        c,d = sorted({z for x,z in p[i]})
        front,back = (b,a) if i==163 else (a,b)
        h = .85+.51*levels
        s.hit(p[i],h)
        s.slab(p[i],0,.85,"oak")
        s.box(back-.024,back+.024,c,d,.85,h,"walnut")
        n = 5 if i==163 else 3
        width = (d-c)/n
        for j in range(n+1):
            u = c+j*width
            s.box(a,b,u-.027,u+.027,.85,h,"oak")
            if j==n:
                continue
            s.box(front-.03,front+.03,u+.035,u+width-.035,.085,.748,"walnut")
            s.box(front-.056,front+.056,u+.11,u+.134,.31,.57,"brass")
        for k in range(levels+1):
            y = .85+k*.51
            s.slab(p[i],y-.062,y,"oak")
            if k==levels:
                continue
            for j in range(n):
                for m in range(5):
                    v = c+width*j+.06+m*.166
                    height = .30+.03*((j*2+k+m*3)%5)
                    role = ("tile","rust","linen","olive","flax","green")[(j*2+k*3+m)%6]
                    s.box(a+.049,b-.049,v,v+.151,y,y+height,role)
    s.slab(p[257],.682,.77,"oak")
    for x in (8.08,10.49):
        s.box(x-.105,x+.105,.48,1.13,0,.69,"walnut")
    s.hit(p[257],.77)
    s.slab(p[259],.77,.779,"green")
    s.book(rect(9.223,.84,.36,.219,.094),.78)
    s.carpet(p[276],"flax","rug")
    for i in (271,281):
        s.chair(p[i],p[i+2],p[i+4],"walnut","apricot")
    s.pedestal(p[287][::2])
    s.book(p[291],.46,"green")
    s.pot(11.38,.68,.63,1.34)


def screening(s,p):
    # Section C, including the original mountain illustration on the screen.
    s.slab(p[317],0,3.55,"walnut",True)
    for i in range(15):
        x = 12.39+i*.35
        s.box(x,x+.31,.59,.605,.05,3.52,"oak")
    s.box(12.98,17.02,.60,.646,.58,2.94,"shadow",True)
    s.carpet(p[334],"slate","walnut")
    s.sofa(p[339],p[341],[p[i] for i in (342,345,348)],p[351])
    for x in (12.70,17.29):
        s.box(x-.09,x+.09,.604,.635,.455,3.025,"walnut")
        s.box(x-.031,x+.031,.631,.641,.55,2.91,"brass")

    picture = drawing("private_rooms","detail-C",179,1267,673.4/6)
    # Draw the flat picture at the local elevation coordinates. Rotate just
    # these vertices into the frame. The landscape faces the centre cushion.
    part = s.b.seen
    start = len(part.bm.verts)
    for i,key in enumerate(("apricot","clay","rug","slate","green","shadow")):
        s.slab(rect(15,-.86-i*.36,3.84,.36),.644,.65,key)
    for i,x,y,r,key in [(0,15.73,2.11,.47,"ochre"),(1,15.85,2.23,.34,"lamp")]:
        s.slab(circle(x,-y,r,16),.65+i*.003,.653+i*.003,key)
    for i,key in enumerate(("rug","slate","green")):
        ridge = [(12+x,min(z,-.685)) for x,z in picture[156+i][:-2:2]]
        s.slab(ridge+[(16.92,-.68),(13.08,-.68)],.657+i*.005,.662+i*.005,key)
    upright(part,start)


def upright(part,start):
    """Rotate newly built elevation details about X into their wall plane."""
    part.bm.verts.ensure_lookup_table()
    for i in range(start,len(part.bm.verts)):
        v = part.bm.verts[i]
        x,y,z = v.co
        v.co = (x,-z,y)


def gallery_rooms(s):
    p = study("19-club")
    gym(s,p)
    library(s,p)
    screening(s,p)


def bed(s,p,pillows,cover,fold,foot,colour):
    s.slab(shrink(p,.91),0,.275,"walnut")
    s.slab(p,.26,.336,"oak")
    s.pad(p,.324,.54,"linen","stone")
    for pillow in pillows:
        s.pad(pillow,.546,.704,"linen","flax")
    s.pad(cover,.54,.618,"flax","linen")
    s.slab(fold,.617,.638,"linen")
    s.slab(foot,.611,.647,colour)
    s.hit(p,.615)


def nightstand(s,p):
    x,z = centre(p)
    cabinet(s,p,.52,"walnut","oak")
    s.round(x,z,[(.52,.119),(.55,.124),(.56,.036),(.797,.03)],"brass")
    s.round(x,z,[(.723,.165),(.931,.121)],"lamp",8)


def guests(s):
    p = study("18-wing")
    for n,shift,colours in [(0,0,("green","tile")),(1,218,("rust","apricot")),(2,441,("olive","sage"))]:
        a = n*6
        def item(i):
            return p[i+shift]
        # Five wardrobe doors and the bathroom inside the entrance.
        cabinet(s,item(87),2.54,"walnut","oak")
        for i in range(5):
            z = 8.57+.68*i
            s.box(a+.696,a+.731,z-.327,z+.327,.14,2.46,"oak")
            s.box(a+.729,a+.75,z+.216,z+.243,.88,1.22,"brass")
        cabinet(s,item(119),.85,"oak","linen")
        basin(s,a+3.44,8.55,.851,.46,.33)
        s.box(a+3.42,a+3.46,8.25,8.29,.85,1.1,"brass")
        s.box(a+3.42,a+3.46,8.26,8.51,1.08,1.115,"brass")
        s.box(a+3.04,a+3.84,8.079,8.11,1.10,2.12,"wash")
        s.slab(item(124),.12,.785,"linen",True)
        s.round(a+4.29,8.62,[(0,.133),(.25,.168),(.375,.21),(.431,.21)],"linen",10,squash=(1,1.4))
        s.round(a+4.29,8.64,[(.427,.176),(.449,.18)],"stone",10,squash=(1,1.36))
        s.hit(rect(a+4.29,8.62,.42,.59),.45)
        s.slab(item(128),.002,.032,"tile")
        s.round(a+5.33,8.67,[(.032,.051),(.039,.049)],"silver")
        s.box(a+4.79,a+4.84,8.13,9.21,0,2.16,"clear",True)
        s.box(a+4.79,a+4.84,8.13,9.21,2.14,2.20,"brass")
        s.box(a+4.79,a+4.84,9.18,9.21,.03,2.15,"brass")
        s.box(a+5.29,a+5.34,8.13,8.22,.80,2.28,"silver")
        s.box(a+5.29,a+5.34,8.15,8.68,2.22,2.26,"silver")
        s.round(a+5.33,8.67,[(2.18,.144),(2.23,.15)],"silver")
        cabinet(s,item(136),.81,"walnut","oak")
        for i in (138,140,142,144):
            s.pad(item(i),.81,.91,"linen","wash")
        # The bedroom furniture is handed the same way at all three doors.
        s.carpet(item(157),"tile" if n==0 else "rug","walnut")
        s.slab(item(161),0,1.22,"walnut",True)
        s.slab(item(163),1.215,1.243,"brass")
        bed(s,item(176),[item(178),item(181)],item(184),item(186),item(188),colours[0])
        for i in (164,170):
            nightstand(s,item(i))
        s.chair(item(192),item(194),item(196),*colours)
        s.pedestal(item(198)[::2])
        s.book(item(202),.46)
        s.pot(a+.54,14.44,.51,.96)
    # Each set of sliders opens onto a different part of the same terrace.
    cabinet(s,p[243],.33,"walnut","oak")
    for i in (245,250):
        s.pad(p[i],.33,.449,"linen","flax")
        s.pad(p[i+2],.45,.56,"flax","linen")
        s.slab(p[i+4],.448,.465,"tile")
    s.hit(p[243],.449,.33)
    for i in (462,468):
        s.chair(p[i],p[i+2],p[i+4],"rust","apricot")
    s.pedestal(p[474][::2])
    s.sofa(p[684],p[686],[p[i] for i in (687,690,693)],p[696])
    s.pedestal(p[699][::2])
    for x,z,d,h in [(.62,21.54,.57,1.01),(6.42,20.43,.62,.93),(12.29,21.63,.65,1.1)]:
        s.pot(x,z,d,h)


def dressing(s,p):
    for i in (65,67):
        cabinet(s,p[i],2.71,"oak","walnut")
    for i in range(6):
        x = 38.17+i*.777
        s.box(x,x+.745,.722,.764,.09,2.55,"walnut")
        s.box(x+.62,x+.648,.751,.79,.95,1.26,"brass")
    for i in range(6):
        z = 1.04+i*.651
        s.box(38.99,39.041,z,z+.622,.11,2.56,"walnut")
        s.box(39.04,39.065,z+.457,z+.483,.95,1.26,"brass")
    cabinet(s,p[105],.88,"walnut","oak")
    s.slab(p[107],.879,.89,"flax")
    s.slab(p[112],0,2.37,"oak",True)
    s.box(42.621,42.662,1.68,4.6,.21,2.29,"wash")
    cabinet(s,p[114],.86,"oak","linen")
    for x in (43.86,45.11):
        basin(s,x,.51,.86,.74,.40)
        s.box(x-.018,x+.018,.228,.268,.853,1.133,"brass")
        s.box(x-.018,x+.018,.228,.506,1.1,1.135,"brass")
        s.box(x-.44,x+.44,.146,.185,1.193,2.36,"wash")
    s.slab(p[120],0,.03,"tile")
    s.box(46.06,46.11,.14,2.13,.025,2.29,"clear",True)
    s.box(46.06,46.11,.14,2.13,2.27,2.30,"brass")
    s.box(46.06,46.11,2.09,2.13,.024,2.31,"brass")
    s.round(46.95,1.13,[(.03,.071),(.041,.067)],"slate")
    s.round(46.95,1.13,[(2.29,.218),(2.33,.22)],"brass",10)
    s.round(46.95,1.13,[(2.30,.022),(H,.023)],"silver")
    s.slab(p[128],.13,.78,"linen",True)
    s.round(43.66,2.43,[(0,.17),(.3,.25),(.436,.25)],"linen",10,squash=(1.39,1))
    s.round(43.66,2.43,[(.436,.23),(.457,.22)],"stone",10,squash=(1.39,1))
    s.hit(rect(43.66,2.43,.67,.45),.452)
    s.slab(p[131],0,2.05,"green",True)
    cabinet(s,p[132],.515,"tile","linen")
    s.round(46.59,5.2,[(.51,.79),(.57,.85),(.61,.845)],"linen",16,squash=(1,.52))
    s.round(46.59,5.2,[(.61,.70),(.615,.69)],"wash",16,squash=(1,.45))
    s.box(47.47,47.51,5.18,5.22,.51,.818,"brass")
    s.box(47.19,47.51,5.18,5.22,.808,.84,"brass")


def headboard(s,p):
    s.carpet(p[154],"flax","green")
    s.slab(p[158],0,1.47,"oak",True)
    s.box(40.79,44.41,9.194,9.23,.36,1.416,"green")
    for i in range(13):
        x = 40.84+i*.269
        s.box(x,x+.248,9.221,9.254,.39,1.375,"tile")
    s.slab(shrink(p[162],.94),0,.31,"walnut")
    s.slab(p[162],.286,.343,"oak")
    s.pad(p[162],.34,.60,"linen","flax")
    s.hit(p[162],.65)
    for i in (164,170):
        nightstand(s,p[i])
    for i in (176,180):
        s.pad(p[i],.6,.775,"linen","flax")
    s.pad(p[184],.60,.68,"wash","linen")
    s.slab(p[186],.68,.7,"linen")
    s.slab(p[188],.677,.704,"green")
    # The door to the dressing room is behind the bed. The leaves on
    # the pier between doors come from the elevation on study 17.
    s.box(41.64,43.56,6.57,6.629,.15,3.6,"walnut")
    for i in range(25):
        x = 41.66+i*.076
        s.box(x,x+.055,6.629,6.654,.15,3.6,"oak")
    s.box(41.73,43.47,6.65,6.693,1.66,3.27,"brass")
    s.box(41.775,43.425,6.69,6.706,1.70,3.23,"green")
    pattern = drawing("suite_bed","bedroom-elevation",62,768,134.68)
    part = s.b.seen
    start = len(part.bm.verts)
    for i,poly in pattern.items():
        if 239<=i<=275 and len(poly)==8:
            s.slab([(38+x,z) for x,z in poly],6.706,6.714,"brass" if i%3 else "flax")
    upright(part,start)
    s.slab(p[191],0,2.40,"walnut",True)
    for i in range(17):
        z = 7.975+i*.16
        s.box(39.539,39.725,z,z+.065,.06,2.34,"oak")


def suite(s):
    p = study("17-suite")
    dressing(s,p)
    headboard(s,p)
    cabinet(s,p[309],.83,"walnut","oak")
    s.carpet(p[221],"tile","green")
    s.sofa(p[226],p[228],[p[i] for i in (229,232,235,238)],p[241],height=.72)
    for i in (252,258):
        # The other hand faces straighter downriver from the pillows.
        s.chair(p[i],p[i+2],p[i+4],"rust","apricot",height=.75)
    s.pedestal(p[244][::2])
    s.book(p[248],.46,"green")
    s.pot(47.23,12.96,.76,1.41)
    s.pot(39,16.06,.82,1.35)

    # Keep the 70 mm break at the rail base and the east planting below
    # 350 mm, including the leaves, for the two pillow sightlines.
    s.slab(p[322],0,.187,"oak",True)
    s.slab(shrink(p[322],.961),.184,.20,"walnut")
    for i in range(21):
        x,z = 47.606+(i%3)*.044,18.39+i*.257
        s.round(x,z,[(.197,.122),(.262,.191),(.35-.018*(i%4),.083)],
                ("moss","leaf","olive")[i%3],6,turn=(i%4)*7)
    cabinet(s,p[408],.29,"walnut","oak")
    for i in (410,415):
        s.pad(p[i],.29,.394,"linen","stone")
        s.pad(p[i+2],.39,.45,"flax","linen")
        s.slab(p[i+4],.391,.412,"tile")
    s.hit(p[408],.45,.29)
    s.pedestal(p[421][::2])
    s.chair(p[426],p[428],p[430],"oak","flax")
    s.pot(38.76,22.04,.73,1.11)


def estate(east):
    s = Fit("EstateFurniture")
    foyer(s)
    prep(s)
    kitchen(s)
    living(s)
    gallery_rooms(s)
    guests(s)
    suite(s)
    # Bake the opposite hand into the mesh, including collision. A reflected
    # physics body would leave the walk dependent on negative scaling.
    name = "branches_private"
    if east:
        name += "_east"
        for part in (s.b.seen,s.b.solid):
            for v in part.bm.verts:
                v.co.x = 48-v.co.x
            for face in part.bm.faces:
                face.normal_flip()
    s.save(name,"Study 22. Furnished estate including the four bedrooms and terrace.",
           (24,-12,1.7),(56,32,9))


if __name__=="__main__":
    estate(False)
    estate(True)
