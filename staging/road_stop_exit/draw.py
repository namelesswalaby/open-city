import sys,math;sys.path.insert(0,'staging/road_stop_exit')
from plan import *
LAND_C='#dfe3cf';ROAD='#5b5f66';RAMPC='#c8642b';BAD='#c0392b'
def poly(pts,w,c,f,extra=''):
    return '<polyline points="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linejoin="round" %s/>'%(' '.join('%.1f,%.1f'%f(p) for p in pts),c,w,extra)
def sm(pts):   # catmull through the places
    o=[]
    for i in range(len(pts)-1):
        a,b,c,d=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
        for k in range(8):
            t=k/8;o.append(tuple(.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t*t+(3*b[q]-a[q]-3*c[q]+d[q])*t**3) for q in(0,1)))
    return o+[tuple(pts[-1][:2])]
n=[0]
def panel(px,py,w,h,x0,z0,s,new,arrows):
    n[0]+=1;f=lambda p:(px+(p[0]-x0)*s,py+(p[1]-z0)*s);o=['<clipPath id="c%d"><rect x="%g" y="%g" width="%g" height="%g" rx="8"/></clipPath><g clip-path="url(#c%d)"><rect x="%g" y="%g" width="%g" height="%g" fill="%s"/>'%(n[0],px,py,w,h,n[0],px,py,w,h,LAND_C)]
    o.append('<rect x="%g" y="%g" width="%g" height="%g" fill="#c9b99a"/>'%(*f((570,5382)),460*s,400*s))
    for nm in ('col_0_2','walabys_entry'): o.append(poly([p[:2] for p in W[nm]['run']],8*s,ROAD,f))
    wide=29*s
    o.append(poly(ns,wide,ROAD,f));o.append(poly(ns,4*s,'#a9b18f',f))
    def dash(off): o.append(poly([(p[0]+off,p[1]) for p in ns],max(.5,.25*s),'#fff',f,'stroke-dasharray="%.1f %.1f" opacity=".8"'%(6*s,9*s)))
    if s>1:
        for d in (6.2,10.4,-6.2,-10.4): dash(d)
    def arrow(pts,i,c='#fff'):
        a,b=f(pts[i]),f(pts[i+1]);an=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]));z=max(6,4.2*s)
        o.append('<path d="M%g,0 L%g,%g L%g,%g Z" transform="translate(%.1f,%.1f) rotate(%.1f)" fill="%s" stroke="#fff" stroke-width="1"/>'%(z,-z*.7,z*.75,-z*.7,-z*.75,a[0],a[1],an,c))
    row=lambda a,b:poly([(a,Z0),(b,Z0)],9*s,'#3f434a',f)
    rw=max(6.5*s,3.4)
    if not new:
        o.append(row(-700,1200))
        for k in W:
            if k.startswith(('row_3_1_to','north_south_to_row_3_1')):
                q=sm([p[:2] for p in W[k]['run']]);o.append(poly(q,rw,BAD,f));arrow(q,len(q)//2,BAD)
        for z in(4400,5100): o.append('<circle cx="%.1f" cy="%.1f" r="17" fill="none" stroke="%s" stroke-width="3"/>'%(*f((cx(z),z)),BAD))
    else:
        for side in(1,-1):
            for e in(1,0):
                p,(g,end)=ramp_line(side,e);p=p if not e else p[::-1]
                o.append(poly(p,rw,RAMPC,f))
                if arrows:arrow(p,len(p)//2,RAMPC)
        o+=[row(-700,X0-65-R),row(X0-65+R,X0+65-R),row(X0+65+R,1200)]
        for q in(-1,1):
            c=f((X0+q*65,Z0));o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#9db27c" stroke="#3f434a" stroke-width="%.1f"/>'%(*c,R*s,max(5.5*s,3.2)))
            if s>1:
                for a in(45,225):
                    t=math.radians(a);pt=lambda t:(X0+q*65+R*math.cos(t),Z0+R*math.sin(t));arrow([pt(t),pt(t-.15)],0,'#fff')
    return o,f
def T(x,y,t,size=15,c='#23262b',w=400,a='start'):return '<text x="%g" y="%g" font-size="%g" fill="%s" font-weight="%d" text-anchor="%s">%s</text>'%(x,y,size,c,w,a,t)
def tag(x,y,t,a='middle',c='#23262b'):
    wd=len(t)*6.9+14;l=x-wd/2 if a=='middle' else x
    return '<rect x="%g" y="%g" width="%g" height="22" rx="4" fill="#fff" opacity=".92"/>'%(l,y-16,wd)+T(l+wd/2,y,t,13,c,500,'middle')
S=[]
def put(px,title,sub,*a,labels=()):
    o,f=panel(px,92,*a);S.extend(o)
    for x,z,t,c in labels:q=f((x,z));S.append(tag(q[0],q[1],t,c=c))
    S.append('</g>');S.append(T(px,52,title,21,w=600));S.append(T(px,76,sub,14,'#5a5f66'))
K='#23262b';s=.56
put(30,'Now','The ramps cut in from the middle of the highway',440,812,25,4070,s,False,True,labels=[(640,5480,"Walaby's Road Stop",K),(765-75,4722,'To the Road Stop',K),(590,4460,'Ramp starts at the median',BAD)])
put(500,'Planned','Ramps run beside the highway first, then climb to two roundabouts',440,812,25,4070,s,True,True,labels=[(640,5480,"Walaby's Road Stop",K),(765-75,4722,'To the Road Stop',K),(520,4330,'Way on, northbound',RAMPC),(530,5240,'Way off, northbound',RAMPC),(165,4300,'Way off, southbound',RAMPC),(165,5240,'Way on, southbound',RAMPC)])
put(970,'Planned, close up','One roundabout on each side, level with the bridge',600,812,X0-110,Z0-149,2.73,True,True,labels=[(X0,Z0-12,'Country road, over the top',K),(X0,Z0+120,'Highway',K),(X0+68,Z0+36,'From the highway',RAMPC),(X0+68,Z0-34,'To the highway',RAMPC),(X0-68,Z0-34,'From the highway',RAMPC),(X0-68,Z0+36,'To the highway',RAMPC)])
S.append('<line x1="42" y1="888" x2="%g" y2="888" stroke="#23262b" stroke-width="2"/>'%(42+200*s)+T(42,880,'200 m',13))
S.append('<line x1="982" y1="888" x2="%g" y2="888" stroke="#23262b" stroke-width="2"/>'%(982+40*2.73)+T(982,880,'40 m',13))
S.append(T(1470,126,'North is up',13,a='start'))
open(sys.argv[1],'w').write('<body style="margin:0;background:#fff"><svg width="1600" height="930" font-family="Arial,Helvetica,sans-serif">'+''.join(S)+'</svg>')
