"""The Branches, study 03 sheet 04, fitted to the study 32 family shell."""
from math import pi
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import branches_homes
from branches_flat import Flat, rect
from branches_fit import circle


def suites(s):
    s.shower(.699,.699)
    s.wc(1.72,.483)
    s.basin(3.5,.52,.842)
    s.cabinet(.755,4.32,1.06,1.67,.558,"tile","linen")
    s.slab(rect(.755,4.32,.853,1.439),.551,.568,"wash")
    s.slab(rect(.755,3.705,.125,.126),.567,.576,"silver")
    s.slab(rect(.245,3.83,.069,.071),.54,.82,"brass")
    s.slab(rect(.349,3.83,.246,.058),.78,.82,"brass")
    s.wardrobe(5.8,.458,3.2,6)
    s.carpet(rect(3.5,8.45,4.35,3.82),"tile","green")
    s.panel(3.85,5.621,1.24,1.36)
    s.bed(3.5,7.29,2.35,2.1,"green")
    s.desk(2.05,12.45,2.38)
    s.couch(5.05,12.83,1.9,1.04,3,cloth="flax",body="walnut")
    s.plant(6.74,13.87,.38,1.62)
    for u,b,d,v,col in ((21,18,1,18.51,"sage"),(27,27,-1,24.51,"rust")):
        s.shower(b+.68,6.682)
        s.wc(b+1.72,6.45)
        s.basin(b+2.47,6.52)
        # Shallow wardrobes opposite the hall doors stop before each bath.
        s.cabinet(u+d*.362,7.23,.608,1.94,2.504,"walnut","oak")
        for i in (-1,0,1):
            s.slab(rect(u+d*.662,7.23+.631*i,.032,.61),.145,2.412,"oak")
            s.slab(rect(u+d*.693,7.42+.631*i,.041,.031),.86,1.4,"brass")
        s.carpet(rect(u,12.21,3.89,3.28),"flax",col)
        s.bed(u,10.567,2.15,2.1,col)
        s.plant(v,14.32,.281,1.28 if d>0 else 1.09)


def back_rooms(s):
    s.kitchen(10.03,.516,4.3,(10.03,2.49,3.645,3))
    # Walk-in store to the right of the entrance.
    for x,z,w,d in [(16.46,.368,2.75,.42),(17.685,1.303,.408,1.405)]:
        s.cabinet(x,z,w,d,.804)
        for i in range(3):
            s.slab(rect(x,z,w,d),1.181+.412*i,1.229+.412*i,"walnut")
    for i in range(5):
        x = 15.41+i*.441
        s.round(x,.405,[(1.23,.104),(1.449,.104),(1.462,.075)],("linen","tile","sage")[i%3],6)
        s.round(x,.405,[(1.462,.076),(1.501,.078)],"brass",6)
    s.wc(15.99,2.48)
    s.basin(17.28,2.511,.858)
    s.laundry(19.5,.517)
    s.cabinet(18.4,2.35,.532,2.69,1.0,"green","linen")
    s.desk(23,.732,2.3)
    s.slab(rect(23,.215,.875,.065),.9,1.443,"shadow")
    s.slab(rect(23,.257,.796,.019),.944,1.405,"tile")
    s.slab(rect(23,.24,.081,.086),.775,.915,"brass")
    s.cabinet(24.656,2.235,.505,2.94,2.152,"walnut","oak")
    for i in range(4):
        for j in range(8):
            z = 1.04+.337*j
            h = .355+i*.43
            s.slab(rect(24.383,z,.164,.279),h,h+.26+.028*((i+j)%3),
                   ("tile","rust","flax","green","linen")[(j*3+i*2)%5])
    # Walk in behind the picture and around the open end on the right.
    s.couch(27.52,1.02,2.8,1.04,3,cloth="tile",body="green")
    s.carpet(rect(27.52,1.6,3.93,2.39),"slate","green")
    s.slab(rect(27.07,2.812,3.99,.155),.008,3.8,"walnut",True)
    s.slab(rect(27.52,2.705,2.82,.08),.756,2.43,"shadow")
    for x in (25.32,25.41,25.5,25.59,25.68):
        s.slab(rect(x,2.697,.062,.1),.032,3.69,"oak")
    s.slab(rect(28.96,2.88,.043,.044),.34,2.115,"lamp")
    # Still of a dinghy crossing a bright bay, drawn for this room.
    verts = s.b.seen.bm.verts
    start = len(verts)
    for i,col in enumerate(("tile","green","apricot","clay")):
        s.slab(rect(0,.19+i*.38,2.684,.38),0,.01,col)
    s.slab(circle(.62,1.04,.244,14),.012,.018,"lamp")
    s.slab([(-1.34,.75),(-1.34,1.13),(-.57,.91),(-.485,1.01),(.34,.75)],.016,.024,"slate")
    s.slab([(-.75,.3),(-.656,.21),(.074,.21),(.23,.3)],.02,.03,"shadow")
    s.slab([(-.417,.347),(-.417,1.243),(-.008,.347)],.034,.042,"linen")
    s.slab([(-.449,.358),(-.449,1.156),(-.718,.358)],.034,.042,"ochre")
    verts.ensure_lookup_table()
    for i in range(start,len(verts)):
        v = verts[i]
        x,y,h = v.co
        v.co = (27.52+x,-2.661+h,.836-y)


def family():
    s = Flat("FamilyFurniture")
    suites(s)
    back_rooms(s)
    s.dining(11.73,6.47,3.52,4)
    s.carpet(rect(12.75,11.65,6.50,3.70),"tile","slate")
    s.couch(12.75,10.30,4.94,1.04,cloth="flax",body="walnut")
    for x,a in ((11,.38),(14.5,-.38)):
        s.couch(x,13.05,.98,.90,1,pi+a,"sage","olive")
    s.pedestal(rect(12.75,11.83,1.64,.76))
    s.book(rect(12.42,11.76,.41,.29,-.27),.46,"tile")
    s.plant(8.19,13.90,.38,1.59)
    s.plant(17.33,9.98,.33,1.91)
    for x in (.405,29.595):
        s.cabinet(x,16.99,.56,3.682,.49,"green","walnut")
        for i in range(8):
            s.plant(x,15.36+i*.455,.261,1.09+(int(x)+3*i)%5*.13,.48)
    for x in (1.72,11.2,18.4,28.42):
        s.plant(x,17.12,.358,1.4+x*.014)
    s.dining(6.8,17.07,3.52,4)
    for x in (21.12,25.81):
        s.couch(x,17.26,2.83,1.04,cloth="sage",body="green")
    s.save("branches_inside_b","Study 03 B. Three fitted suites, office, screening room, dining and full terrace.",
           (15,-9.5,1.35),(36,23,8))


if __name__=="__main__":
    family()
