"""The Branches. Low-poly fittings in the metre coordinates of the room studies."""
from math import cos, sin, tau
from pathlib import Path
import xml.etree.ElementTree as ET

from branches_homes import Shell
import oc_build as oc


def drawing(study, group, x0, z0, scale):
    """Keep the numbered footprints in their original locations and rotations."""
    path = Path(__file__).resolve().parents[2]/"staging/chatgpt"/("branches_"+study+".svg")
    plate = ET.parse(path).find(".//*[@id='"+group+"']")
    shapes = {}
    for i, item in enumerate(plate):
        if not item.tag.endswith("polygon"):
            continue
        shapes[i] = [(round((float(x)-x0)/scale,3),round((float(z)-z0)/scale,3))
                     for x,z in (pair.split(",") for pair in item.get("points").split())]
    return shapes


def centre(points):
    return tuple((min(row)+max(row))/2 for row in zip(*points))


def shrink(points, scale, about=None):
    x,z = about or centre(points)
    return [(x+(u-x)*scale,z+(v-z)*scale) for u,v in points]


def rect(x,z,w,d,angle=0):
    a,b = cos(angle),sin(angle)
    return [(x+u*a-v*b,z+u*b+v*a)
            for u,v in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]]


def circle(x,z,r,sides=10):
    return [(x+cos(tau*i/sides)*r,z+sin(tau*i/sides)*r) for i in range(sides)]


class Fit(Shell):
    def __init__(self,name):
        super().__init__(name)
        for role,tint in {
            "linen":"#fff0cd","flax":"#d4bd92","olive":"#748547","sage":"#afbb7e",
            "rust":"#b35032","apricot":"#ec9e63","moss":"#497353","leaf":"#91ad53",
            "ochre":"#edb241","clay":"#d16e39","rug":"#8c5944","shade":"#484844"
        }.items():
            self.m[role] = oc.mat(role,tint)

    def slab(self,points,base,top,role,solid=False,seen=True):
        # SVG uses down for positive z. Blender sees the opposite winding.
        if sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1]))>0:
            points = points[::-1]
        self.b.slab(points,base,top,self.m[role],solid=solid,seen=seen)

    def hit(self,points,top,base=0):
        self.slab(points,base,top,"shadow",True,False)

    def round(self,x,z,profile,role,sides=8,**kwargs):
        self.b.seen.lathe((x,-z),profile,sides,self.m[role],**kwargs)

    def carpet(self,p,field,edge):
        self.slab(p,.002,.009,edge)
        self.slab(shrink(p,.972),.008,.012,"flax")
        self.slab(shrink(p,.959),.011,.016,field)

    def pad(self,p,base,top,cloth,welt):
        """A stitched edge and four sloping shoulders catch the ceiling light."""
        if sum(a*d-b*c for (a,b),(c,d) in zip(p,p[1:]+p[:1]))>0:
            p = p[::-1]
        part = self.b.seen
        def face(vertices,role):
            f = part.bm.faces.new(vertices)
            f.material_index = part._slot(self.m[role])
        last = None
        for y,size,tint in [(base,.94,cloth),(base+.015,1,welt),(top-.038,1,cloth),(top,.88,cloth)]:
            ring = [part._v(x,-z,y) for x,z in shrink(p,size)]
            if last:
                for i in range(len(ring)):
                    face((last[i-1],last[i],ring[i],ring[i-1]),tint)
            else:
                face(ring[::-1],cloth)
            last = ring
        face(last,cloth)

    def contact(self,p):
        # The lounge carpets finish at 16 mm. Keep feet grounded without
        # requesting shadow maps for several hundred ceiling fittings.
        self.slab(shrink(p,1.06),.0165,.0185,"shade")
        self.slab(shrink(p,.83),.018,.020,"shadow")

    def book(self,p,base,cover="rust"):
        self.slab(p,base,base+.045,cover)
        self.slab(shrink(p,.95),base+.044,base+.051,"linen")
        a,b,c,d = p
        mid = [((a[0]+b[0])/2,(a[1]+b[1])/2),((c[0]+d[0])/2,(c[1]+d[1])/2)]
        self.b.beam((mid[0][0],base+.052,mid[0][1]),(mid[1][0],base+.052,mid[1][1]),
                    .008,.003,self.m["flax"])

    def pedestal(self,p,top=.46,wood="oak"):
        x,z = centre(p)
        self.slab(p,top-.075,top,wood)
        self.slab(shrink(p,.9),top-.095,top-.074,"brass")
        self.slab(shrink(p,.36),.016,top-.09,"walnut")
        self.hit(p,top)

    def chair(self,p,cushion,back,colour,cloth,height=.925):
        # Six-sided tub, with the first and last corners at the front.
        self.slab(shrink(p,.68),.014,.245,"walnut")
        self.slab(shrink(p,.89),.220,.255,"brass")
        self.slab(p,.24,.37,colour)
        self.pad(cushion,.365,.485,cloth,colour)
        self.pad(back,.365,height,colour,"flax")
        self.pad(shrink(back,.91,centre(cushion)),.47,height-.045,cloth,colour)
        for i,j in ((0,1),(5,4)):
            self.slab([p[i],p[j],cushion[j//4],cushion[3 if i==0 else 2]],.37,.625,colour)
        self.hit(p,.60)
        self.hit(back,height,.595)

    def sofa(self,p,back,cushions,throw,height=.86):
        self.slab(shrink(p,.88),.013,.205,"walnut")
        self.slab(p,.19,.35,"olive")
        self.pad(back,.345,height,"olive","linen")
        for cushion in cushions:
            self.pad(cushion,.35,.478,"sage","flax")
            a,b,c,d = cushion
            def inset(u,v):
                return (u[0]+.13*(v[0]-u[0]),u[1]+.13*(v[1]-u[1]))
            self.pad([a,b,inset(b,c),inset(a,d)],.46,height-.058,"sage","olive")
        a,b,c,d = p
        for l,r,f,g in ((a,b,d,c),(b,a,c,d)):
            def step(u,v):
                return (u[0]+.055*(v[0]-u[0]),u[1]+.055*(v[1]-u[1]))
            self.slab([l,step(l,r),step(f,g),f],.35,.625,"olive")
        self.pad(throw,.48,height-.105,"linen","ochre")
        self.hit(p,.56)
        self.hit(back,height,.55)

    def dining_seat(self,p,back,cloth):
        for u,v in shrink(p,.78):
            self.slab(rect(u,v,.046,.046),0,.39,"walnut")
        self.slab(p,.38,.425,"oak")
        self.pad(shrink(p,.98),.423,.49,cloth,"flax")
        self.pad(back,.46,.96,"walnut","brass")
        self.hit(p,.49)
        self.hit(back,.957,.46)

    def pot(self,x,z,diameter,h,leaf="moss",accent="leaf"):
        r = diameter*.5
        lip = min(h*.48,.61)
        self.round(x,z,[(0,r*.61),(.065,r*.76),(lip-.07,r*.92),(lip,r)],"tile",10)
        self.round(x,z,[(lip-.037,r*1.01),(lip,r*1.01)],"brass",10)
        self.round(x,z,[(lip-.025,r*.91),(lip+.011,r*.91)],"walnut",10)
        self.hit(circle(x,z,.94*r,8),lip)
        for i in range(7):
            t = x+i*2.4
            height = h-(i%3)*(h-lip)*.17
            a,b = r*cos(t),r*sin(t)
            self.round(x+a*.21,z+b*.21,[(lip,.065*r),((height+lip)*.5,.50*r),(height,.035*r)],
                       leaf if i%3 else accent,5,lean=(a*.64/(height-lip),b*.64/(height-lip)),
                       turn=19,squash=(1,.68))

    def stool(self,x,z,r=.20):
        self.round(x,z,[(0,.155),(.09,.12),(.12,.061),(.57,.045),(.60,r)],"walnut")
        self.round(x,z,[(.58,r),(.64,r),(.67,r-.025)],"brass")
        self.round(x,z,[(.64,r-.025),(.69,r-.027)],"olive")
        self.hit(circle(x,z,r,8),.69)


    def tree(self,x,z,r,base,top,leaf="moss",light="leaf"):
        # Low crowns break into fans at different heights. Leave the limbs
        # inside their beds and keep the highest leaf below the ceiling.
        self.round(x,z,[(base,.12),(base+.65,.077),(top-.52,.047)],"walnut",7,lean=(.03,-.025))
        for i in range(5):
            t = 2.4*i+x*.37
            u,v = x+r*.51*cos(t),z+r*.50*sin(t)
            y = top-.13-.285*(i%3)
            self.b.beam((x,base+.79+.11*i,z),(u,y-.4,v),.062,.062,self.m["walnut"])
            self.round(u,v,[(y-.85,.11*r),(y-.56,.54*r),(y-.27,.46*r),(y,.12*r)],
                       leaf if i%3 else light,7,turn=17,squash=(1,.81))
        self.round(x,z,[(top-.65,.45*r),(top-.24,.6*r),(top,.19*r)],light,7,turn=15)
