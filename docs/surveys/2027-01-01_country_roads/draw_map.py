"""Draws today_and_proposed.png from after.json and region.json. Needs numpy and Pillow."""
import json,math,os
import numpy as np
from PIL import Image,ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__))
d=json.load(open(os.path.join(HERE,'..','..','..','mods','base','maps','region.json')))
H=np.array(d['heights']['rows'],float);OX,OZ=d['heights']['origin']
def hgt(x,z):
    u=x/100+.5-OX;v=z/100+.5-OZ
    u=min(max(u,0),H.shape[1]-1.001);v=min(max(v,0),H.shape[0]-1.001)
    i=int(u);j=int(v);a=u-i;b=v-j
    return H[j,i]*(1-a)*(1-b)+H[j,i+1]*a*(1-b)+H[j+1,i]*(1-a)*b+H[j+1,i+1]*a*b
from PIL import ImageFont
A=json.load(open(os.path.join(HERE,'after.json')))['roads']
SS=2;P=1500*SS;G=60*SS;M=70*SS;TOP=190*SS;BOT=330*SS
W=2*P+G+2*M;Ht=TOP+P*1+BOT
sc=P/20900
FP='/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'
f=lambda s,b=0:ImageFont.truetype(FP%('-Bold' if b else ''),s*SS)
n=P
ys=np.linspace(-10450,10450,n);xs=np.linspace(-10450,10450,n)
U=np.clip(np.round(xs/100+.5-OX,6),0,H.shape[1]-1.001);V=np.clip(ys/100+.5-OZ,0,H.shape[0]-1.001)
def smooth(a,k=1):
    for _ in range(k):
        b=np.pad(a,1,'edge');a=(b[1:-1,1:-1]*2+b[:-2,1:-1]+b[2:,1:-1]+b[1:-1,:-2]+b[1:-1,2:])/6
    return a
Hs=smooth(H,3);i=U.astype(int);j=V.astype(int);a=(U-i)[None];b=(V-j)[:,None]
g=lambda dj,di:Hs[np.ix_(j+dj,i+di)]
h=g(0,0)*(1-a)*(1-b)+g(0,1)*a*(1-b)+g(1,0)*(1-a)*b+g(1,1)*a*b
gy,gx=np.gradient(h,20900/n)
sh=np.clip(1-(gx+gy)*2.2,.72,1.15)
lo=np.array([222,229,205]);mid=np.array([236,226,196]);hi=np.array([205,178,145])
t=np.clip(h/50,0,1)[...,None];t2=np.clip((h-50)/90,0,1)[...,None]
rgb=((lo*(1-t)+mid*t)*(1-t2)+hi*t2)*sh[...,None]
land=Image.fromarray(np.clip(rgb,0,255).astype('uint8'))
X=lambda x:(x+10450)*sc;Z=lambda z:(z+10450)*sc
ln=lambda D,r,c,w:D.line([(X(p[0]),Z(p[1])) for p in r],fill=c,width=int(w*SS),joint='curve')
def base():
    im=land.copy();D=ImageDraw.Draw(im)
    for w in d['waters']:
        for q,k in w['cells']:D.rectangle([X(q*100-50),Z(k*100-50),X(q*100+50),Z(k*100+50)],fill='#6fa6cf')
    for r in d['rivers']:ln(D,r['run'],'#6fa6cf',7 if r['width']>20 else 4)
    gx0,gz0=d['grid']['origin'];cs=[tuple(c['at']) for c in d['cells']]
    for y,row in enumerate(d['grid']['rows']):
        for x,ch in enumerate(row):
            if ch in d['legend']:cs.append((gx0+x,gz0+y))
    for q,k in cs:D.rectangle([X(q*100-50),Z(k*100-50),X(q*100+50),Z(k*100+50)],fill='#a9a294')
    for l in d['lines']:
        r=[(X(p[0]),Z(p[1])) for p in l['run']]
        if l['name']=='quarry_line':
            for s in range(0,len(r)-2,8):D.line(r[s:s+5],fill='#7a5a8c',width=2*SS)
    return im,D
mile=lambda w:w['name'][:4] in('row_','col_') and w['kind']=='country'
sw=lambda p:p[0]<-1200 and p[1]>-60 and not(p[0]<-9400 and p[1]<200)
def common(D,ways):
    for w in ways:
        r=w['run']+([w['run'][0]] if w.get('closed') else [])
        k=w['kind']
        if k=='motorway':ln(D,r,'#3d4450',6.5)
        elif k in('ramp','dirt_track','levee_trail'):ln(D,r,'#6b6f76',1.3)
        elif not mile(w):ln(D,r,'#6b6f76',2.6)
# before
B,DB=base();common(DB,d['ways'])
for w in d['ways']:
    if mile(w):ln(DB,w['run'],'#c0392b',4)
# after
C,DC=base()
def near(p,segs):
    return any(abs(p[0]-q[0])<70 and abs(p[1]-q[1])<70 for q in segs.get((int(p[0]//200),int(p[1]//200)),[]))
def dens(r,st=25):
    o=[]
    for u,v in zip(r,r[1:]):
        m=max(1,int(math.dist(u[:2],v[:2])/st))
        o+=[(u[0]+(v[0]-u[0])*t/m,u[1]+(v[1]-u[1])*t/m) for t in range(m)]
    return o+[tuple(r[-1][:2])]
def index(runs):
    S={}
    for r in runs:
        for p in dens(r):
            for dx in(-1,0,1):
                for dz in(-1,0,1):S.setdefault((int(p[0]//200)+dx,int(p[1]//200)+dz),[]).append(p)
    return S
old=index([w['run'] for w in d['ways'] if w['kind'] not in('ramp','motorway')]);new=index([r['run'] for r in A])
# link stretch north of the shift road is removed: draw non-mile ways only where kept
names={r.get('was') for r in A}|{r['name'] for r in A}
for w in d['ways']:
    if w['kind']=='country' and (mile(w) or w['name'] in('mill_town_link',)):
        ps=dens(w['run']);seg=[]
        for p in ps+[None]:
            if p and not near(p,new) and not sw(p):seg.append(p)
            else:
                if len(seg)>6:
                    for s in range(0,len(seg),10):ln(DC,seg[s:s+5],'#d98d80',2.2)
                seg=[]
common(DC,[w for w in d['ways'] if w['name']!='mill_town_link'])
for w in d['ways']:
    if mile(w):
        seg=[]
        for p in dens(w['run'])+[None]:
            if p and sw(p):seg.append(p)
            else:
                if len(seg)>1:ln(DC,seg,'#6b6f76',3)
                seg=[]
tot=dict(kept=0,new=0)
for r in A:
    seg=[];st=None
    for p in dens(r['run'])+[None]:
        s=None if p is None else near(p,old)
        if s!=st:
            if seg:
                if p:seg.append(p)
                ln(DC,seg,'#4b5563' if st else '#0b6e4f',3.4 if st else 5.2);tot['kept' if st else 'new']+=(len(seg)-1)*25
            seg=[p] if p else [];st=s
        else:seg.append(p)
print(tot)
out=Image.new('RGB',(W,Ht),'#fbf9f4');O=ImageDraw.Draw(out)
out.paste(B,(M,TOP));out.paste(C,(M+P+G,TOP))
O.text((M,40*SS),'Country roads, today and proposed',font=f(44,1),fill='#1f2430')
O.text((M,118*SS),'Today',font=f(34,1),fill='#c0392b');O.text((M+P+G,118*SS),'Proposed',font=f(34,1),fill='#0b6e4f')
def lab(px,x,z,t,s=22,b=1,c='#1f2430',an='mm'):
    O.text((px+X(x),TOP+Z(z)),t,font=f(s,b),fill=c,anchor=an,stroke_width=4*SS,stroke_fill='#fbf9f4')
L=M;R=M+P+G
for px in(L,R):
    lab(px,-250,-450,'City',28);lab(px,-5900,8800,'Oxgate',26);lab(px,-5750,-7250,'Tolvermill',24,an='lm')
    lab(px,7300,-5250,'Damhead',24);lab(px,7350,5050,'Stanehollow',24);lab(px,1500,5050,"Walaby's",22,an='lm')
pins=[[1,-8600,-7420],[2,-6450,-5600],[3,6900,-8900],[4,3900,4750],[5,4000,7320],[6,9320,5900]]
for k,x,z in pins:
    cx,cy=R+X(x),TOP+Z(z);q=21*SS
    O.ellipse([cx-q,cy-q,cx+q,cy+q],fill='#14284b',outline='white',width=3*SS);O.text((cx,cy),str(k),font=f(24,1),fill='white',anchor='mm')
y=TOP+P+45*SS
def key(x,c,w,t,dash=0):
    if dash:
        for s in range(3):O.line([x+s*24*SS,y,x+(s*24+14)*SS,y],fill=c,width=int(w*SS))
    else:O.line([x,y,x+66*SS,y],fill=c,width=int(w*SS))
    O.text((x+80*SS,y),t,font=f(24),fill='#1f2430',anchor='lm')
key(M,'#c0392b',5,'Mile roads today')
key(M+340*SS,'#3d4450',7,'Highway')
key(R,'#0b6e4f',6,'New or moved road');key(R+370*SS,'#4b5563',4,'Stays');key(R+560*SS,'#d98d80',4,'Taken out',1);key(R+800*SS,'#7a5a8c',3,'Railroad',1)
O.text((M,y+52*SS),'Oxgate and West Ox stay as they are. A drawing only: nothing in the game has changed.',font=f(24),fill='#5b6270',anchor='lm')
notes=[('River road','follows the river, with fewer bridges'),('Festival road','your four lanes from Oxgate\'s highway'),('Mountain road','winds behind the mountain, down to the lake'),
('Truck road','dead straight, pits to highway, as today'),('Haul road','0.8 miles shorter from the stone mills'),('Quarry hill road','curves round the foot of the hill')]
for k,(a,b_) in enumerate(notes):
    x=M+(k%3)*((W-2*M)//3);yy=y+(115+(k//3)*66)*SS;q=19*SS
    O.ellipse([x,yy-q,x+2*q,yy+q],fill='#14284b');O.text((x+q,yy),str(k+1),font=f(22,1),fill='white',anchor='mm')
    O.text((x+54*SS,yy),a+':',font=f(24,1),fill='#1f2430',anchor='lm')
    O.text((x+54*SS+O.textlength(a+': ',font=f(24,1)),yy),b_,font=f(24),fill='#1f2430',anchor='lm')
out.resize((W//2,Ht//2),Image.LANCZOS).save(os.path.join(HERE,'today_and_proposed.png'));print(out.size)
