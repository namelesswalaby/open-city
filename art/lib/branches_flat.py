"""Fittings for the repeated Branches plans. Draw the wood, cloth and metal
together in one surface. Keep a separate glowing surface for the shades.
"""
from math import pi, cos, sin
from branches_fit import Fit, rect, shrink
import oc_build as oc


class Flat(Fit):
    def save(self,name,notes,centre,bounds):
        # A and B occur 1,536 times. Carry the dyes on the corners rather
        # than drawing every fabric on every visible floor separately.
        p = self.b.seen
        colours = p.bm.loops.layers.float_color.new("Dyes")
        original = p.bm.faces.layers.int.new("Studio")
        dye = oc.mat("woven","#ffffff")
        graph = dye.node_tree
        vc = graph.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Dyes"
        graph.links.new(vc.outputs["Color"],graph.nodes["Principled BSDF"].inputs["Base Color"])
        index = p._slot(dye)
        for f in p.bm.faces:
            f[original] = f.material_index
            mat = p.slots[f.material_index]
            if mat.name == "lamp":
                for loop in f.loops:
                    loop[colours] = (1,1,1,1)
                continue
            r,g,b,_ = mat.diffuse_color
            for loop in f.loops:
                # Softer at the feet where the ceiling strips reach least.
                k = .63 + .37*min(1,max(0,loop.vert.co.z/.56))
                loop[colours] = (r*k,g*k,b*k,1)
            f.material_index = index
        oc.export(name,[p,self.b.solid],notes=notes)
        # Workbench previews use slot colours. Restore them after GLB export.
        slots = p.mesh.attributes["Studio"].data
        for f in p.mesh.polygons:
            f.material_index = slots[f.index].value
        self.b.solid.obj.hide_render = True
        self.b.solid.obj.hide_viewport = True
        oc.preview(name,bounds,shots=(("front",25,27),("back",205,27)),middle=centre)

    def cabinet(self,x,z,w,d,h=.92,wood="oak",top="stone"):
        p = rect(x,z,w,d)
        self.slab(shrink(p,.92),.002,.12,"shadow")
        self.slab(shrink(p,.976),.11,h-.065,wood)
        self.slab(p,h-.065,h,top)
        self.hit(p,h)

    def desk(self,x,z,w,d=.7):
        self.slab(rect(x,z,w,d),.705,.78,"oak")
        self.cabinet(x-w/2+.29,z,.48,d-.06,.704,"walnut","brass")
        self.slab(rect(x+w/2-.105,z,.087,d-.08),.01,.71,"walnut")
        self.hit(rect(x,z,w,d),.78)
        self.book(rect(x+.19,z+.065,.41,.27,.15),.78,"tile")
        self.slab(rect(x-.47,z-.18,.26,.18),.78,.794,"brass")
        self.slab(rect(x-.47,z-.18,.032,.032),.794,1.06,"walnut")
        self.slab(rect(x-.47,z-.18,.36,.21),1.05,1.12,"lamp")
        self.seat(x,z+d/2+.325,.56,.5,pi,"sage")

    def seat(self,x,z,w=.56,d=.48,angle=0,cloth="sage"):
        # Local back points towards -z.
        def shape(dx,dz,a,b):
            return rect(x+dx*cos(angle)-dz*sin(angle),z+dx*sin(angle)+dz*cos(angle),a,b,angle)
        for dx in (-.38,.38):
            self.slab(shape(w*dx,0,.058,d*.8),.005,.39,"walnut")
        p = shape(0,0,w,d)
        self.slab(p,.37,.405,"brass")
        self.pad(p,.397,.475,cloth,"flax")
        back = shape(0,-d*.43,w,.073)
        self.pad(back,.455,.935,"walnut",cloth)
        self.hit(p,.48)
        self.hit(back,.935,.466)

    def wardrobe(self,x,z,w,n):
        self.cabinet(x,z,w,.55,2.62,"walnut","oak")
        for i in range(n):
            u = x-w*.5+(i+.5)*w/n
            self.slab(rect(u,z+.269,w/n-.026,.028),.135,2.535,"oak")
            self.slab(rect(u+.11*(-1)**i,z+.30,.028,.037),.91,1.37,"brass")

    def panel(self,x,z,w,h,tone="green",at=2.194):
        # Wood veneer relief on the pier between doors. A narrow brass rim
        # and book-matched cuts catch the light even from the dressing room.
        self.slab(rect(x,z,w,.043),at-h/2,at+h/2,"walnut")
        self.slab(rect(x,z+.024,w-.051,.019),at-h/2+.026,at+h/2-.026,"brass")
        self.slab(rect(x,z+.041,w-.074,.019),at-h/2+.042,at+h/2-.042,tone)
        for i in range(6):
            side = (-1 if i%2 else 1)
            u = x+side*w*.143
            y = at+(i-2.5)*h*.112
            self.b.beam((u-side*w*.1,y-h*.066,z+.058),(u+side*w*.1,y+h*.075,z+.058),
                        .017,.063,self.m["flax" if i%3==2 else "brass"])

    def bed(self,x,z,w=2.1,d=2.1,cover="tile"):
        # z at the head of the mattress.
        p = rect(x,z+d/2,w,d)
        self.slab(rect(x,z,w+.26,.2),.01,1.27,"walnut",True)
        self.pad(rect(x,z+.091,w+.145,.08),.43,1.20,cover,"flax")
        self.slab(shrink(p,.88),.008,.27,"walnut")
        self.slab(p,.264,.32,"oak")
        self.pad(p,.309,.54,"linen","flax")
        for side in (-1,1):
            self.pad(rect(x+side*.227*w,z+.36,.40*w,.45),.545,.73,"linen","flax")
            u = x+side*(w*.5+.44)
            self.cabinet(u,z+.27,.56,.56,.52,"walnut","oak")
            self.round(u,z+.27,[(.52,.14),(.56,.12),(.57,.032),(.795,.035)],"brass",6)
            self.round(u,z+.27,[(.73,.156),(.96,.12)],"lamp",6)
        self.pad(rect(x,z+.666*d,w,d*.675),.541,.635,"flax","linen")
        self.slab(rect(x,z+.363*d,w-.07,.15),.634,.656,"linen")
        self.slab(rect(x,z+.82*d,w+.024,.5),.619,.665,cover)
        self.hit(p,.63)

    def basin(self,x,z,w=.64,h=.887):
        self.cabinet(x,z,w,.65,h,"oak","linen")
        self.slab(rect(x,z+.05,w-.103,.398),h,h+.018,"tile")
        self.slab(rect(x,z+.05,w-.15,.341),h+.018,h+.022,"wash")
        self.slab(rect(x,z-.236,.043,.042),h,h+.26,"brass")
        self.slab(rect(x,z-.14,.042,.216),h+.224,h+.26,"brass")
        self.slab(rect(x,z-.31,w-.045,.051),1.14,2.31,"brass")
        self.slab(rect(x,z-.277,w-.09,.017),1.17,2.28,"wash")
        self.slab(rect(x,z-.24,w-.12,.139),2.31,2.35,"lamp")

    def wc(self,x,z):
        self.slab(rect(x,z-.194,.42,.175),0,.827,"linen")
        self.slab(rect(x,z-.195,.14,.06),.825,.836,"brass")
        self.round(x,z+.08,[(.008,.15),(.19,.135),(.35,.215),(.41,.215)],"linen",8,squash=(1,1.2))
        self.round(x,z+.08,[(.411,.216),(.444,.22)],"stone",8,squash=(1,1.2))
        self.hit(rect(x,z+.038,.44,.684),.46)

    def shower(self,x,z):
        self.slab(rect(x,z,1.08,1.08),.006,.04,"linen")
        self.slab(rect(x,z,.97,.98),.038,.045,"wash")
        self.slab(rect(x,z,.12,.12),.043,.05,"shadow")
        self.slab(rect(x,z-.491,.033,.037),.048,2.34,"brass")
        self.slab(rect(x,z-.265,.034,.472),2.31,2.345,"brass")
        self.slab(rect(x,z-.108,.35,.30),2.266,2.31,"silver")
        self.slab(rect(x,z-.467,.27,.086),1.08,1.16,"brass")
        self.slab(rect(x+.531,z,.035,1.08),.04,1.34,"tile",True)
        self.slab(rect(x+.531,z,.052,1.09),1.34,1.37,"brass")
        self.slab(rect(x+.529,z+.488,.051,.05),1.34,2.34,"brass")
        self.slab(rect(x+.529,z,.045,1.05),2.34,2.39,"brass")

    def laundry(self,x,z):
        for side in (-1,1):
            u = x+side*.352
            self.cabinet(u,z,.69,.685,.93,"linen","oak")
            self.slab(rect(u,z+.342,.57,.025),.77,.824,"slate")
            self.slab(rect(u+.15,z+.359,.13,.02),.79,.81,"lamp")
            for radius,forward,col in [(.21,.354,"silver"),(.17,.36,"green")]:
                self.b.beam((u,.441,z+.317),(u,.441,z+forward),radius*2,radius*2,self.m[col])
        self.slab(rect(x,z-.1,1.412,.45),1.5,2.35,"oak")
        self.slab(rect(x,z+.124,.024,.033),1.51,2.34,"shadow")

    def kitchen(self,x,z,w,island,d=.96):
        self.cabinet(x,z,w,.66,.94)
        a,b = x-w*.292, x+w*.32
        self.slab(rect(a,z+.016,.8,.44),.94,.951,"silver")
        self.slab(rect(a,z+.016,.723,.375),.951,.956,"tile")
        self.slab(rect(a,z-.251,.043,.05),.94,1.228,"brass")
        self.slab(rect(a,z-.132,.048,.264),1.186,1.228,"brass")
        self.slab(rect(b,z,.789,.552),.94,.952,"slate")
        for side in (-1,1):
            for depth in (-1,1):
                self.round(b+side*.183,z+depth*.13,[(.952,.107),(.966,.109)],"shadow",8)
        self.slab(rect(b,z+.329,.715,.035),.19,.799,"shadow")
        self.slab(rect(b,z+.353,.56,.021),.63,.685,"silver")
        self.slab(rect(x,z-.136,w,.347),1.694,2.589,"walnut")
        n = round(w/.65)
        for i in range(n):
            self.slab(rect(x+w*((i+.5)/n-.5),z+.041,w/n-.022,.028),1.704,2.562,"oak")
        self.slab(rect(x,z,w*.89,.037),1.672,1.695,"lamp")
        u,v,width,n = island
        self.cabinet(u,v,width-.06,d-.215,.915,"tile","brass")
        self.slab(rect(u,v,width,d),.91,.964,"linen",True)
        for i in range(n):
            self.stool(u+width*((i+1)/(n+1)-.5),v+d/2+.223,.214)
        for side in (-1,1):
            dx = u+side*width*.26
            self.slab(rect(dx,v,.024,.024),2.02,3.8,"brass")
            self.round(dx,v,[(1.98,.245),(2.08,.22),(2.27,.046)],"green",8)
            self.round(dx,v,[(1.944,.191),(1.98,.195)],"lamp",8)

    def dining(self,x,z,w,n,d=1.12):
        self.slab(rect(x,z,w,d),.7,.787,"oak")
        self.slab(rect(x,z,w-.02,d-.034),.667,.71,"brass")
        for side in (-1,1):
            self.slab(rect(x+side*w*.283,z,.137,d*.68),.015,.703,"walnut")
            self.seat(x+side*(w/2+.153),z,.54,.46,side*pi*.5,"linen")
            for i in range(n):
                u = x+w*((i+.5)/n-.5)
                self.seat(u,z+side*(d/2+.19),.57,.48,pi if side>0 else 0,"linen")
                self.round(u,z+side*(d/2-.232),[(.787,.11),(.812,.151)],"linen",8)
        self.hit(rect(x,z,w,d),.785)
        self.slab(rect(x,z,w*.95,.21),.787,.792,"tile")
        for i in (-1,1):
            self.slab(rect(x+i*w*.3,z,.018,.018),2.13,3.8,"brass")
        self.slab(rect(x,z,w*.8,.151),2.1,2.18,"walnut")
        self.slab(rect(x,z,w*.782,.127),2.064,2.1,"lamp")

    def couch(self,x,z,w,d,n=3,angle=0,cloth="sage",body="olive"):
        def q(u,v,a,b):
            return rect(x+u*cos(angle)-v*sin(angle),z+u*sin(angle)+v*cos(angle),a,b,angle)
        p = q(0,0,w,d)
        self.slab(shrink(p,.87),.01,.215,"walnut")
        self.slab(p,.201,.345,body)
        self.pad(q(0,-d*.404,w,.2*d),.34,.85,body,cloth)
        for i in range(n):
            u = (w-.252)*((i+.5)/n-.5)
            size = (w-.252)/n-.008
            self.pad(q(u,.115*d,size,.73*d),.34,.49,cloth,"flax")
            self.pad(q(u,-.226*d,size,.197*d),.463,.827,cloth,body)
        for side in (-1,1):
            self.pad(q(side*(w/2-.064),0,.128,d),.313,.648,body,cloth)
        self.hit(p,.613)
        self.hit(q(0,-d*.365,w,.267*d),.84,.6)

    def plant(self,x,z,r,y,bottom=0):
        # A short ceramic pot, or leaves growing directly from the bed.
        if not bottom:
            bottom = min(.524,y*.46)
            self.round(x,z,[(.01,r*.58),(.102,r*.68),(bottom,r*.87)],"green",7)
            self.hit(rect(x,z,r*1.36,r*1.36),bottom)
        for i in range(5):
            a = x*2+i*2.39
            top = y-.17*(i%3)*(y-bottom)
            self.round(x,z,[(bottom-.021,r*.16),((top+bottom)/2,r*.39),(top,.008)],
                       ("moss","leaf","sage")[i%3],4,lean=(r*.71*cos(a)/(top-bottom),r*.71*sin(a)/(top-bottom)))
