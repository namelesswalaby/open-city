import json,math
m=json.load(open('mods/base/maps/region.json'));W={w['name']:w for w in m['ways']}
H=m['heights'];ox,oz=H['origin'];C=100.
def ramp(u):
    t=max(0,min(1,(u+50-7)/86))
    if t<.14:return t*t/(2*.14*.86)
    if t>.86:return 1-(1-t)**2/(2*.14*.86)
    return (t-.07)/.86
def land(p):
    i,j=math.floor(p[0]/C+.5),math.floor(p[1]/C+.5);g=lambda a,b:H['rows'][b-oz][a-ox]
    tx,tz=ramp(p[0]-i*C),ramp(p[1]-j*C)
    return (g(i,j)*(1-tx)+g(i+1,j)*tx)*(1-tz)+(g(i,j+1)*(1-tx)+g(i+1,j+1)*tx)*tz
ns=[p[:2] for p in W['north_south']['run']]
def cx(z):
    for a,b in zip(ns,ns[1:]):
        if min(a[1],b[1])<=z<=max(a[1],b[1]): return a[0]+(b[0]-a[0])*(z-a[1])/(b[1]-a[1])
ease=lambda u:(lambda u:u*u*(3-2*u))(max(0,min(1,u)))
Z0=4750.;X0=cx(Z0);R=17.5;AP=130.;TOP=19.3
LANE=14.25;LAND=30.;CURVE=400.;DEC=244.;TAP=91.;ACC=375.;MER=183.
def ramp_line(side,exit_):
    # east: exit from the south (+z), entrance to the north (-z); west the other way
    dz = side*(1 if exit_ else -1)
    d_l=AP/2; z_ring=Z0+dz*R; z_l=z_ring+dz*LAND; z_g=z_l+dz*CURVE
    pts=[(X0+side*d_l,z_ring),(X0+side*d_l,z_l)]
    for n in range(1,21):
        z=z_l+dz*CURVE*n/20; d=LANE+(d_l-LANE)*ease(1-n/20); pts.append((cx(z)+side*d,z))
    full=DEC if exit_ else ACC; tap=TAP if exit_ else MER
    pts.append((cx(z_g+dz*full)+side*LANE,z_g+dz*full)); end=z_g+dz*(full+tap)
    return pts,(z_g,end)
if __name__=='__main__':
    print('land at crossing',land((X0,Z0)),'x0',X0)
    for s in (1,-1):
        for e in (1,0):
            p,(g,end)=ramp_line(s,e)
            hi=[q for q in p[1:22] if abs(q[0]-cx(q[1]))>=27]   # climb
            hi=hi[::-1];y1=land(hi[0])+.2;L=abs(hi[-1][1]-hi[0][1])
            print('east' if s>0 else 'west','exit' if e else 'entrance','gore',round(g),'end',round(end),'climb',round(TOP-y1,1),'over',round(L),'steepest %.1f%%'%(150*(TOP-y1)/L),'land',[round(land(q),1) for q in hi[::4]])
    for s in(1,-1):
        print('row land',[(d,round(land((X0+s*d,Z0)),1)) for d in (65,85,120,200,300)])
