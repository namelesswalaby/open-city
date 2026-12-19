"""East riverwalk junction in North/Bridge coordinates. The two abutment
faces follow the riverbank, x = station + .173*z. Elevations here are
absolute, so the opening and its fittings share the path's survey datum."""
import math

# The outlined faces are mounted by tools/make_branches_faces.py.

BASE = 49.59
CENTRE = -19
SKEW = .173
# North/Bridge local x, z, world height at the verge.
VERGE = [(142.24,-22.34,4.26), (143.38,-17.73,4.30),
         (146.26,-22.04,4.58), (147.39,-17.44,4.66),
         (150.23,-21.73,4.91), (151.38,-17.12,5.00),
         (154.26,-21.42,5.16), (155.39,-16.84,5.25),
         (169.82,-21.36,6.19), (171.37,-16.65,6.28)]
CAIRN = (142.57, -23.59, 4.09)


def at(station, z, y):
    return station+z*SKEW, y-BASE, z


def passage_liner_12m(s):
    # The deck slopes up towards the hollow. Follow it with the lintel
    # below the spring at the west face. Recess the two lights into stone.
    def head(d):
        return 8.0 + .85*d/12 - BASE
    for d in (0,4,8):
        edges = [-21,-20.48,-20.34,-17.66,-17.52,-17]
        for k, (a,b) in enumerate(zip(edges,edges[1:])):
            slot = k in (1,3)
            corners = [(160+x+z*SKEW,z) for x,z in ((d,a),(d,b),(d+4,b),(d+4,a))]
            ys = [head(d)]*2 + [head(d+4)]*2
            s.b.slab(corners,0,-.68,s.m["vein"],bottom_y=[y+(.04 if slot else 0) for y in ys],solid=True)
            if slot:
                s.b.slab(corners,0,0,s.m["lamp"],bottom_y=[y+.034 for y in ys],top_y=[y+.04 for y in ys])
        for sign in (-1,1):
            z = CENTRE+sign*1.996
            for offset, height, role in ((0,.28,"green"),(.142,.022,"brass")):
                p = at(160+d,z,6.34+.071*d+offset)
                q = at(164+d,z,6.34+.071*(d+4)+offset)
                s.b.beam(p,q,.012,height,s.m[role])


def sign_blade_2sided(s, station, side, floor):
    z = CENTRE-2.25
    x = station + z*SKEW
    y = floor+2.84-BASE
    for dy in (-.15,.15):
        s.b.box((x+.12*side,y+dy,z),(.33,.05,.055),s.m["brass"])
    x += .67*side
    s.b.box((x,y,z),(.9,.48,.05),s.m["brass"])
    s.b.box((x,y,z),(.864,.444,.056),s.m["green"])



def portal_frame_4m(s, side):
    station,head,floor = (160,8.0,5.30) if side<0 else (172,8.85,6.12)
    # The text faces the approaching walker on each face of the skew wall.
    def p(along, y, out=.022):
        return at(station+side*out,CENTRE-side*along,y)
    def band(a,b,y,t,role,off=.022,w=.04):
        s.b.beam(p(a,y,off),p(b,y,off),w,t,s.m[role])
    band(-2.39,2.39,head+.46,.92,"green")
    for edge in (head+.012,head+.908):
        band(-2.4,2.4,edge,.024,"brass",.045,.012)
    for direction in (-1,1):
        h = head+.92-(floor-1.65)
        band(direction*2,direction*2.39,head+.92-h/2,h,"green",.019,.035)
        for u in (2.015,2.376):
            band(direction*(u-.012),direction*(u+.012),head+.92-h/2,h,"brass",.045,.012)

    sign_blade_2sided(s,station,side,floor)


def landmark_branch_cairn(s):
    x,z,h = CAIRN
    y = h-BASE
    def drum(rings,role,sides=8):
        s.b.seen.lathe((x,-z),[(y+v,r) for v,r in rings],sides,s.m[role])
    drum([(-.44,.375),(.14,.375),(.18,.34)],"green")
    drum([(.18,.34),(.86,.258),(.94,.242)],"stone")
    drum([(.94,.26),(1.06,.255)],"green")
    drum([(1.06,.26),(1.09,.26),(1.13,.12),(1.39,.085)],"brass")
    s.b.hit((x,y+.66,z),(.67,1.32,.67))
    for k in range(4):
        a = math.pi/2*k+.40
        def point(r,h):
            return x+r*math.cos(a),y+h,z+r*math.sin(a)
        s.b.beam(point(.025,1.35),point(.322,1.78),.073,.086,s.m["brass"])
        s.b.beam(point(.322,1.78),point(.21,2.20),.055,.062,s.m["brass"])
    drum([(1.64,.10),(1.68,.155),(1.96,.155),(2,.10)],"lamp")
    for b in (1.625,1.97):
        drum([(b,.172),(b+.052,.172)],"brass")
    for side in (-1,1):
        s.b.box((x+side*.3,y+.575,z),(.068,.46,.394),s.m["green"])



def light_verge_bollard(s,x,z,h):
    y = h-BASE
    for a,b,r,role in ((-1.2,.174,.09,"green"),(.174,.24,.078,"lamp"),(.24,.28,.09,"brass")):
        s.b.seen.lathe((x,-z),[(y+a,r),(y+b-.01,r),(y+b,.91*r)],8,s.m[role])


def dress(s):
    passage_liner_12m(s)
    for side in (-1,1):
        portal_frame_4m(s,side)
    landmark_branch_cairn(s)
    for v in VERGE:
        light_verge_bollard(s,*v)
