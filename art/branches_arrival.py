"""Study 26. The four garden-floor approaches of one crossing."""
from math import cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from branches_homes import Shell


def landing(s,side,out):
    # Measured from the nearest lift centre. Positive x is toward the bank.
    def point(x,y,z):
        return (side*(58+x),y,out*(4.5+z))

    def box(a,b,c,d,y,h,role,solid=False):
        u,_,v = point(a,0,c)
        w,_,t = point(b,0,d)
        s.box(min(u,w),max(u,w),min(v,t),max(v,t),y,h,role,solid)

    # Seat edge 2.35 m behind the brass line, oak on recessed bearers.
    box(1.75,4.21,1.35,1.46,.04,1.19,"walnut",True)
    for i in range(12):
        a = 1.79+i*.20
        box(a,a+.18,1.335,1.36,.47,1.15,"oak")
    box(1.75,4.21,1.32,1.47,1.15,1.19,"brass")
    for a in (2.11,3.72):
        box(a,a+.17,.915,1.35,.003,.39,"walnut")
        box(a-.01,a+.18,.91,1.35,.04,.068,"brass")
    box(1.99,4.01,.894,1.34,.31,.399,"walnut")
    for i in range(3):
        box(1.95,4.05,.85+i*.168,1.004+i*.168,.39,.46,"oak")
    s.b.hit(point(3,.23,1.10),(2.10,.46,.50))

    # Two leaves, seen from the approach and again on the front jamb.
    # Closed bronze relief in the vertical plane of each face.
    def relief(front,outline,low,high,role):
        bm = s.b.seen.bm
        def vertex(u,y,depth):
            x,_,z = (point(.99+u,y,-1.5-depth) if front
                      else point(1.5+depth,y,-1.05+u))
            return bm.verts.new((x,-z,y))
        def face(v):
            f = bm.faces.new(v)
            f.material_index = s.b.seen._slot(s.m[role])
        ring = [vertex(u,y,low) for u,y in outline]
        cap = [vertex(u,y,high) for u,y in outline]
        face(ring[::-1])
        face(cap)
        for i in range(len(ring)):
            face([ring[i-1],ring[i],cap[i],cap[i-1]])

    box(1.50,1.542,-1.30,-.80,.87,1.88,"brass",True)
    box(1.542,1.552,-1.276,-.824,.90,1.85,"green")
    box(.74,1.24,-1.515,-1.496,.87,1.88,"brass")
    box(.764,1.216,-1.522,-1.515,.90,1.85,"green")
    for radius,depth,role in ((.133,.066,"brass"),(.104,.078,"shadow"),(.086,.092,"lamp")):
        relief(False,[(radius*cos(i*tau/12),1.10+radius*sin(i*tau/12))
                      for i in range(12)],.05,depth,role)
    for front in (True,False):
        base = .022 if front else .052
        for k in (-1,1):
            y = 1.34 if k<0 else 1.43
            if front:
                y -= .17
            relief(front,[(0,y),(.014*k,y+.18),(.174*k,y+.327),
                          (.155*k,y+.129)],base-.003,base+.016,"brass")
            relief(front,[(0,y),(.035*k,y+.062),(.155*k,y+.29)],
                   base+.015,base+.02,"boards")


if __name__ == "__main__":
    s = Shell("GardenLandings")
    for side in (-1,1):
        for out in (-1,1):
            landing(s,side,out)
    s.save("branches_arrival","Study 26. Oak garden seats and the paired leaves at the timed lift.",
           (-60,-4.5,1),(11,11,5))
