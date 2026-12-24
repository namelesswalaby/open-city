"""The Branches. Study 33 section B-B and measured setbacks. Reuse each
gallery for three storeys. East instances face the other way across the river.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.extend([str(HERE),str(HERE.parent/"tools")])
from branches_homes import Shell, H, STOREY, connection, gallery
import oc_build as oc
from branches_layout import row


def cores():
    # Rotate the pair by half a turn for the far side, keeping positive scales.
    s = Shell("TwinCores")
    for end in (-1,1):
        connection(s,-1,end,12)
    s.save("branches_cores","Two pairs of lifts. 28 flights from station to L12.",
           (-47,19,0),(145,135,85))


def gallery_ring(r, school=False):
    s = Shell("GalleryRing")
    s.m["fern"] = oc.mat("fern","#557b47")
    s.m["shoot"] = oc.mat("shoot","#9cb96b")
    for side in (-1,1):
        a,door,b,end_b = row(r,side>0)
        def box(x,u,v,z,y,h,role,hit=False):
            s.box(*sorted((x*side,u*side)),v,z,y,h,role,hit)
        def paving(x,u,v,z):
            box(x,u,v,z,-.13,0,"stone",True)
            box(x,u,v,z,H,STOREY-.13,"soffit",True)
        # The terrace of A at ground level rests directly on the garden
        # foundation. Give that last 3.36 m its own floor up here.
        box(a,a+3.36,-40,40,-.13,0,"stone",True)
        # A room projects over the lower garden as the row steps back.
        box(a,door,-40,40,-.65,-.13,"soffit",True)
        paving(door,b,-30,30)
        for end in (-1,1):
            def band(x,u,i,j):
                if lawn and x==0 and j<=55:
                    # The taller trees on the school side reach beyond L2.
                    # Leave the same opening as in the garden ceiling.
                    paving(x,2.2,-j,-i)
                    paving(40,u,-j,-i)
                    box(2.2,40,-j,-i,H,STOREY-.13,"soffit",True)
                else:
                    paving(x,u,*sorted((end*i,end*j)))
            lawn = school and side>0 and end<0
            band(door,end_b,30,40)
            band(0,end_b,40,43)
            band(0,41,43,55)
            band(54,end_b,43,55)
            band(0,end_b,55,60)
            # A continuous low rail faces the garden at both ends. Return
            # the rail to the party wall, leaving the two core entries clear.
            v = end*40.10
            if lawn:
                for x in (2.12,40.08):
                    box(x-.08,x+.08,-55.15,-40,0,1.1,"green",True)
                    box(x-.095,x+.095,-55.15,-40,1.1,1.18,"brass")
                box(2.2,40,-55.16,-55,0,1.1,"green",True)
                box(2.2,40,-55.17,-54.98,1.1,1.18,"brass")
            w = 2.2 if lawn else a
            box(0,w,v-.08,v+.08,0,1.1,"green",True)
            box(0,w,v-.095,v+.095,1.1,1.18,"brass")
            for i in range(1,int(w),3):
                box(i,i+.1,v-.10,v+.1,0,1.1,"tile")
            if not lawn:
                # Finish the exposed fascia below the next walk, leaving
                # the open air between rail and ceiling unobstructed.
                def band_face(x,u,a,b,lo,hi,role,hit=False):
                    box(x,u,*sorted((end*a,end*b)),lo,hi,role,hit)
                band_face(0,w,39.925,40,H+.04,H+.91,"oak")
                band_face(0,w,39.88,40,H+.91,H+1.01,"brass")
                band_face(0,w,39.86,40,H+1.01,STOREY,"green")
                for i in range(3,int(w)-2,6):
                    band_face(i-2.88,i+2.88,39.87,39.925,H+.15,H+.79,"walnut")
                    if (i//6+r+side*end)%3==0:
                        continue
                    # The window box hangs outside the rail, over the drop: solid,
                    # so it holds whoever gets over to it.
                    band_face(i-1.97,i+1.97,39.46,40,.20,.61,"tile",True)
                    band_face(i-2,i+2,39.43,40,.61,.66,"brass",True)
                    for j in range(6):
                        x = side*(i+(j-2.5)*.63)
                        h = .77+.09*((j*7+i+end)%4)
                        y = -.18 if j in (1,4) else .52
                        s.b.seen.lathe((x,-end*39.43),[(y,.12),(.68,.42),(h,.18)],5,
                                       [s.m["fern"],s.m["shoot" if j%3 else "fern"]],turn=14*j)
            for x in range(2,55,4):
                box(x-1.5,x+1.5,end*57.7-.1,end*57.7+.1,H-.045,H,"lamp")
            for v in (43,49,55):
                box(54.5,end_b-.6,end*v-.08,end*v+.08,H-.04,H,"lamp")
            for z in (55.8,59.3):
                box(0,54,end*z-.065,end*z+.065,0,.006,"tile")
        for d in (door+1,door+9):
            box(d-.07,d+.07,-40,40,0,.006,"tile")
        for d in (door+2.5,door+7.5):
            box(d-.11,d+.11,-40,40,H-.036,H,"green")
            for v in range(-38,40,4):
                box(d-.07,d+.07,v-1.47,v+1.47,H-.046,H-.036,"lamp")
    s.save("branches_school_r1" if school else "branches_r"+str(r+1),
           "Study 33. Ten metre galleries around the central opening.",
           (0,1,0),(200,145,14))


if __name__=="__main__":
    gallery(tall=True)
    cores()
    for ring in range(4):
        gallery_ring(ring)
