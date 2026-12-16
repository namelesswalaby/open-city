"""Furnish the river lounge. Plan and seat section from study 13."""
from pathlib import Path
import sys
from random import Random

sys.path.insert(0,str(Path(__file__).resolve().parent))
from branches_homes import H
from branches_fit import Fit, centre, drawing, shrink


def plan(group):
    return drawing("lounge",group,1000,349,26.936)


def library(s,p):
    """Ten bays against the gallery wall. Small colour blocks suggest the books."""
    rng = Random(13)
    s.slab(shrink(p[0],.985),0,.065,"walnut")
    s.slab(p[0],.045,.60,"oak",True)
    s.slab(p[0],2.44,2.50,"oak")
    s.box(-16.65,-5.15,.151,.218,.60,2.44,"walnut")
    s.hit(p[0],2.50,.595)
    s.box(-16.62,-5.18,.6,.615,.56,.61,"brass")
    colours = ["green","rust","oak","tile","flax","olive","slate"]
    for row in range(5):
        y = .60+row*.37
        s.box(-16.65,-5.15,.22,.598,y,y+.042,"oak")
    for i in range(2,21,2):
        x = centre(p[i])[0]
        s.box(x-.54,x+.54,.592,.624,.09,.51,"walnut")
        s.box(x-.54,x-.511,.22,.599,.60,2.44,"oak")
        for row in range(5):
            y = .641+row*.37
            u = x-.50
            for j in range(6):
                width = rng.uniform(.08,.179)
                s.box(u,u+width,.25,rng.uniform(.50,.59),y,y+rng.uniform(.20,.31),rng.choice(colours))
                u += width+.008
    s.box(-5.26,-5.15,.15,.599,.60,2.44,"oak")


def plant(s):
    beds = plan("planting")
    rng = Random(31)
    for start,end in [(1,265),(356,577),(608,699),(700,948),(979,1126),(1187,1410)]:
        p = beds[start]
        s.slab(shrink(p,.95),0,.33,"green")
        s.slab(p,.32,.485,"stone")
        s.slab(shrink(p,.987),.482,.505,"brass")
        s.slab(beds[start+2],.502,.54,"moss")
        s.hit(p,.53)
        # Follow clusters on the sheet without turning each leaf into a mesh.
        for j in range(start+7,end,14):
            if j not in beds:
                continue
            x,z = centre(beds[j])
            r = rng.uniform(.15,.43)
            s.round(x,z,[(.49,.45*r),(.64,r),(.67+r*.75,.22*r)],
                    rng.choice(("leaf","moss","olive","sage")),6,turn=14)
    for x,z,r,top in [(-25,7,2.21,3.59),(-20,5,1.44,3.17),(-27.36,4.56,1.04,2.63),
                      (-27.7,14.43,1.45,3.38),(8.61,15.98,2.12,3.59),(22,17,1.39,3.19),
                      (25.1,13.98,.85,2.46),(28.84,3.63,1.19,2.96)]:
        assert top<H
        colours = ("clay","ochre") if x>20 and z>12 else ("moss","leaf")
        s.tree(x,z,r,.52,top,*colours)


def lounge():
    p = plan("furniture")
    assert len(p[51])==6 and p[340][0]==(-11,17.25)
    s = Fit("RiverReadingRoom")
    library(s,p)
    for i in (23,82,106,147,207,258):
        s.carpet(p[i],"tile" if i in (23,106,258) else "rug","green")
    for i in (28,152,167,212,227):
        s.contact(p[i])
        cushions = [p[i+j] for j in ([3,6] if i==227 else [3,6,9])]
        s.sofa(p[i],p[i+2],cushions,p[i+9 if i==227 else i+12])
    for pair,items in [(("olive","sage"),[63,69,87,101,111,117,123,129,320]),
                       (("rust","apricot"),[51,57,190,196,202,239,245,326]),
                       (("oak","flax"),range(263,306,6))]:
        for i in items:
            s.contact(p[i])
            s.chair(p[i],p[i+2],p[i+4],*pair)
    for i in (43,75,93,135,143,182,251,332):
        s.contact(shrink(p[i][::3],.83))
        s.pedestal(p[i][::2])
        if i!=143:
            s.book(p[i+4],.46,"green")
    s.slab(p[310],.685,.77,"walnut")
    s.slab(p[312],.768,.786,"oak")
    for x in (20.14,23.54):
        s.box(x-.12,x+.12,4.46,5.52,.016,.69,"walnut")
        s.box(x-.15,x+.15,4.44,5.54,.01,.09,"brass")
    s.hit(p[310],.785)
    for i in (314,316):
        s.book(p[i],.787)
    # The cushions count towards the finished 450 mm seat height.
    for x in (-10.65,-8.6,-6.55):
        s.box(x-.11,x+.11,17.38,18.22,.002,.25,"walnut")
    s.slab(p[340],.248,.342,"oak")
    for i in range(342,349,2):
        s.pad(p[i],.34,.45,"linen","flax")
    s.hit(p[340],.45)
    plant(s)
    s.save("branches_reading","Study 13. River lounge seats, bookcase and maple beds.",
           (0,-10,1.7),(68,31,10))


if __name__=="__main__":
    lounge()
