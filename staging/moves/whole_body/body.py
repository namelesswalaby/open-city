"""Whole-body key poses -> points files. Weight goes before the limb that needs it, overshoots a little and is caught."""
import json,math,sys,numpy as np
from scipy.interpolate import PchipInterpolator as Pc
O=['nose','ear_l','ear_r','shoulder_l','shoulder_r','elbow_l','elbow_r','wrist_l','wrist_r','fingers_l','fingers_r','palm_l','palm_r','hip_l','hip_r','knee_l','knee_r','ankle_l','ankle_r']
V=lambda *a:np.array(a,float)
def U(a):return a/np.linalg.norm(a)
def Rx(d):c,s=math.cos(math.radians(d)),math.sin(math.radians(d));return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(d):c,s=math.cos(math.radians(d)),math.sin(math.radians(d));return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(d):c,s=math.cos(math.radians(d)),math.sin(math.radians(d));return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def ik(a,b,A,B,hint):
    v=b-a;d=np.linalg.norm(v)
    if d>(A+B)*.997:b=a+v*(A+B)*.997/d;v=b-a;d=np.linalg.norm(v)
    u=v/d;x=(A*A-B*B+d*d)/(2*d);h=math.sqrt(max(0,A*A-x*x));p=hint-u*np.dot(hint,u)
    return a+u*x+U(p)*h,b
HANG={'l':([21,-5,4],[1,-18,2],[-10,0,0],[2,0,-5]),'r':([-21,-5,4],[-1,-18,2],[10,0,0],[-2,0,-5])}
STAND=dict(hip=[0,87.5,0],pel=[0,0],chest=[0,0,0],head=[0,0,0],L=HANG['l'],R=HANG['r'],fl=[10.5,8,0],fr=[-10.5,8,0],kl=[1,0,8],kr=[-1,0,8],face=[0,0,0,0])
F=list(STAND)
def flat(v):return np.array([x for p in v for x in (p if isinstance(p,(list,tuple)) else [p])],float)
def solve(keys,weight=1.0,seed=0,loop=False,lag=.06,fps=15,settle=True):
    cur=dict(STAND);T=[];tab={f:[] for f in F}
    for t,k in keys:
        if k is None: cur=dict(STAND)
        else: cur={**cur,**k}
        T.append(t)
        for f in F: tab[f].append(flat(cur[f]))
    c={f:Pc(T,np.array(tab[f])) for f in F};end=T[-1]
    q=lambda f,t:c[f](min(max(t,T[0]),end) if not loop else t%end)
    n=int(round(end*fps))+1;dt=1/fps
    rng=np.random.default_rng(seed);ph=rng.uniform(0,6.28,8)
    win=lambda t:1.0 if loop else min(1,t/.5,(end-t)/.5)
    def arms(t,j): # where the arms' weight is, away from hanging
        w=0
        for s in 'LR':
            p=q(s,t)[:3];w=w+(p-np.array(HANG[s.lower()][0]))*.055
        ch=q('chest',t);w=w+V(-ch[1]*.16,0,ch[0]*.30);return w
    # the hips answer the weight: seen .12 s ahead, a loose spring that overshoots and is caught
    pos=V(0,0,0);vel=V(0,0,0);H=[];sub=8
    for i in range(n):
        t=i*dt
        for _ in range(sub):
            tgt=-arms(t+.12,0);tgt[1]=0;w=2*math.pi*1.25
            vel=vel+(w*w*(tgt-pos)-2*.42*w*vel)*dt/sub;pos=pos+vel*dt/sub
        sway=V(.9*math.sin(2.3*t+ph[0])+.5*math.sin(3.9*t+ph[1]),0,.7*math.sin(1.9*t+ph[2])+.5*math.sin(4.7*t+ph[3]))
        H.append((pos+sway)*weight*win(t))
    rows=[];face=[]
    for i in range(n):
        t=i*dt;hip=q('hip',t)+H[i];hip[1]+=2.9*min(1,max(0,(hip[1]-60)/20));pel=q('pel',t);ch=q('chest',t)
        br=.6*math.sin(1.7*t+ph[4])*win(t)*weight
        PR=Ry(pel[1])@Rz(pel[0]);side=V(10,0,0)
        hl,hr=hip+PR@side,hip-PR@side
        CR=Ry(ch[2]+.8*H[i][0]*.5)@Rx(ch[0]+br-H[i][2]*.5)@Rz(-(ch[1]-H[i][0]*.55))
        neck=hip+CR@V(0,48,0);sl,sr=hip+CR@V(18,48,0),hip+CR@V(-18,48,0)
        hd=q('head',t+.07);HR=Ry(hd[0]+ch[2]*.5)@Rx(hd[1]+ch[0]*.35)@Rz(-hd[2]+H[i][0]*.3)
        e=neck+CR@V(0,8,1)+HR@V(0,9,1)
        out=[e+HR@V(0,-2,9),e+HR@V(7,0,0),e+HR@V(-7,0,0),sl,sr]
        W={};E={};G={};Pm={}
        for s,sh,sg in(('L',sl,1),('R',sr,-1)):
            a=q(s,t);b=q(s,t-lag);world=len(a)>12 and a[12]>.5
            fr=np.eye(3) if world else CR;o=V(0,0,0) if world else hip
            wr=o+fr@a[:3];el,wr=ik(sh,wr,28,26,fr@a[9:12]);W[s]=wr;E[s]=el;G[s]=wr+fr@(b[3:6]);Pm[s]=fr@a[6:9]
        out+=[E['L'],E['R'],W['L'],W['R'],G['L'],G['R'],Pm['L'],Pm['R'],hl,hr]
        kl,al=ik(hl,q('fl',t),42,41,q('kl',t));kr,ar=ik(hr,q('fr',t),42,41,q('kr',t))
        out+=[kl,kr,al,ar]
        rows.append([round(t,3)]+[[round(float(x),1) for x in p] for p in out]);face.append([round(t,3)]+[round(float(x),3) for x in q('face',t)])
    return rows,face
def arm(w,f,p,h,world=0):return (w,f,p,h,[world])
for s in 'lr':HANG[s]=tuple(HANG[s])+([0],)
STAND['L']=HANG['l'];STAND['R']=HANG['r']
def mir(a):m=lambda v:[-v[0],*v[1:]];return tuple(m(x) for x in a[:4])+(a[4],)
