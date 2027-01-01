import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from body import *
M={}
# LAUGH: caught out, head back, doubles up, slaps the thigh, comes up for air, wipes an eye
belly=arm([-1,9,18],[17,1,3],[0,0,-10],[-6,-3,-2]);half=arm([-14,14,20],[13,6,8],[3,0,-9],[-5,-4,-2])
thU=arm([27,86,30],[2,-9,14],[-3,-8,-4],[6,2,-4],1);thD=arm([21,70,20],[0,-14,10],[-3,-5,-8],[6,2,-4],1)
thUr=mir(thU);open_=arm([30,12,16],[10,-9,11],[-5,2,7],[4,-3,-6])
eye=arm([-15,51,22],[10,13,-4],[5,-3,-8],[-6,-7,0])
K=[(0,None),(.28,dict(head=[6,4,0],chest=[2,0,0],face=[.3,0,.2,.1])),
 (.62,dict(hip=[1,87,-2],chest=[-9,2,4],head=[10,-20,4],L=open_,R=half,face=[1,.9,.7,.6]))]
t=.62
for i in range(4): # ha ha ha, upright
    t+=.13;K.append((t,dict(hip=[1.5,86.2 if i%2 else 87.2,-2],chest=[-10+(5 if i%2 else 0),3,5],head=[11,-22+(8 if i%2 else 0),5],face=[1,.95 if i%2==0 else .55,.7,.75])))
K.append((1.5,dict(hip=[3,82,-9],pel=[4,6],chest=[26,-3,12],head=[8,2,-4],R=belly,L=thU,face=[1,.9,.5,.9])))
K.append((1.74,dict(hip=[4,79,-12],chest=[38,-4,14],head=[4,10,-6],L=thD,face=[1,1,.4,1])))
t=1.74
for i in range(3):
    t+=.15;K.append((t,dict(hip=[4,80.5,-11],chest=[33,-4,14],head=[6,2,-4],face=[1,.5,.4,1])));t+=.14;K.append((t,dict(hip=[4,78.6,-12],chest=[39,-5,13],head=[2,11,-7],face=[1,.95,.4,1],**({'L':thU} if i==0 else {'L':thD} if i==1 else {}))))
K+=[(2.95,dict(hip=[1,84,-7],pel=[0,0],chest=[18,2,2],head=[-10,-12,3],L=arm([22,2,8],[2,-17,5],[-9,0,-3],[3,0,-5]),face=[.9,.7,.8,.4])),
 (3.35,dict(hip=[-2,87,-2],chest=[-3,3,-4],head=[-14,-8,6],R=arm([-16,40,24],[8,15,1],[4,-3,-8],[-6,-7,0]),face=[.9,.6,.6,.5]))]
K+=[(3.7,dict(hip=[-3,86.8,-1],chest=[5,-2,-4],head=[-6,12,8],R=eye,face=[.9,.3,.5,.95])),(3.95,dict(head=[2,8,6],chest=[2,-2,-3],R=arm([-16,49,22],[9,14,-4],[5,-3,-8],[-6,-7,0]),face=[.9,.55,.5,.95])),
 (4.2,dict(head=[-8,12,8],chest=[6,-1,-3],R=eye,face=[.9,.3,.5,.95])),(4.75,dict(hip=[-1,87.3,0],chest=[-2,0,0],head=[6,-4,0],R=arm([-22,10,14],[0,-15,10],[9,0,-3],[-3,0,-5]),face=[.8,.3,.4,.3])),(5.2,dict(chest=[3,0,0],head=[3,3,0],R=HANG['r'],L=HANG['l'],face=[.7,0,.2,.2])),(5.8,None)]
K[-1]=(5.8,{**STAND,'face':[.5,0,.1,.1]})
M['laugh']=(solve(K,.8,1),)
# ARGUE: leans in and jabs, throws the arms out, turns off in disgust, turns back on them
def jab(y,z,f=20):return arm([-9,y,z],[5,f*.25,17],[3,-9,0],[-6,-5,0])
K=[(0,{**STAND,'face':[-.3,0,-.5,.2]}),(.35,dict(hip=[1,87,-3],chest=[-3,0,-6],head=[0,-4,0],R=arm([-22,22,14],[4,8,15],[5,-7,0],[-4,-5,-4]),face=[-.5,.2,-.9,.4]))]
for t,y in((.62,0),(1.02,-3),(1.5,3)):
    K.append((t,dict(hip=[2,86,5],pel=[-3,8],chest=[15,-3,14],head=[-6+y,-3,3],R=jab(36+y,43),L=arm([24,0,-4],[3,-16,-6],[-8,0,5],[4,0,-5]),face=[-.6,.85,-1,.5])))
    K.append((t+.2,dict(hip=[1.5,86.6,3],chest=[9,-2,10],head=[-4,-8,2],R=jab(40+y,34),face=[-.6,.25,-1,.5])))
wd=arm([44,28,16],[13,8,10],[-2,10,2],[3,-7,-3])
K+=[(2.05,dict(hip=[-2,86.5,-6],pel=[2,-4],chest=[-7,4,-5],head=[6,-6,-8],L=wd,R=mir(wd),face=[-.4,1,.9,0])),(2.35,dict(head=[-3,-2,-10],L=arm([42,23,20],[13,9,10],[-2,10,2],[3,-7,-3]),R=arm([-43,25,18],[-13,8,10],[2,10,2],[-3,-7,-3]),chest=[-3,5,-6],face=[-.5,.7,.8,0])),
 (2.75,dict(hip=[-4,86,-2],chest=[4,-3,-10],head=[-16,6,0],L=arm([21,-5,8],[2,-17,5],[-10,0,0],[3,0,-5]),R=arm([-21,-5,8],[-2,-17,5],[10,0,0],[-3,0,-5]),face=[-.8,.1,-.7,.5])),
 (3.2,dict(hip=[-5,86,-3],pel=[-4,-14],chest=[2,-5,-24],head=[-42,-8,-4],L=arm([26,32,24],[2,16,6],[0,2,-10],[5,-6,-3]),face=[-.9,.3,-.5,.3])),
 (3.45,dict(head=[-46,2,0],L=arm([38,22,26],[13,-4,12],[2,-9,-3],[5,-6,-3]),face=[-.9,.6,-.6,.3])),
 (3.95,dict(head=[-34,8,3],chest=[6,-3,-18],L=HANG['l'],face=[-.9,0,-.8,.4])),
 (4.35,dict(hip=[3,86,4],pel=[3,6],chest=[14,2,8],head=[4,-4,4],L=arm([5,26,16],[-12,8,6],[-2,0,-10],[6,-5,-2]),R=arm([-6,24,17],[11,9,6],[2,0,-10],[-6,-5,-2]),face=[-.5,.9,.8,0])),
 (4.62,dict(chest=[10,2,6],head=[8,-7,7],face=[-.5,.3,.7,0])),(4.85,dict(chest=[15,2,8],head=[2,-2,7],face=[-.5,.9,.8,0])),
 (5.5,{**STAND,'hip':[2,87,0],'head':[6,0,0],'face':[-.7,0,-.8,.4]}),(6.0,{**STAND,'face':[-.5,0,-.7,.3]})]
M['argue']=(solve(K,.8,2),)
# WAITING, hands on hips: slung on one leg, a look round, a sigh that lifts and drops, over onto the other leg
ak=arm([20,8,-1],[-5,-5,15],[-8,-4,-3],[8,1,-4]);akr=mir(ak);ak2=arm([21,10,-3],[-6,-4,14],[-8,-4,-3],[8,1,-6])
K=[(0,{**STAND,'face':[-.2,0,-.2,.1]}),(.45,dict(hip=[3,87,0],pel=[3,0],chest=[0,-3,0],L=arm([30,6,8],[-3,-12,13],[-8,-2,-5],[7,1,-4]))),(.85,dict(hip=[6.5,86.6,0],pel=[7,4],chest=[-3,-7,4],head=[10,0,7],L=ak,R=arm([-22,4,2],[-2,-17,5],[10,0,0],[-3,0,-5]),kr=[-3,0,8],fr=[-14,8,5],face=[-.5,0,-.5,.2])),
 (1.25,dict(R=akr,head=[-30,-2,8])),(1.7,dict(head=[-44,-4,8],hip=[7,86.5,0])),(2.3,dict(head=[-38,2,5])),
 (2.75,dict(head=[-8,-20,6],chest=[-8,-6,2],hip=[6.5,87.2,-1],L=ak2,R=mir(ak2),face=[-.4,.05,.6,.0])),(3.15,dict(head=[10,-24,10],chest=[-10,-6,2],face=[-.4,.25,.6,.5])),
 (3.65,dict(head=[10,16,6],chest=[9,-4,0],hip=[5,85.4,1],L=ak,R=akr,face=[-.8,.35,-.3,.8])),(4.1,dict(head=[6,18,2],chest=[10,0,0],hip=[0,85.8,0],pel=[0,0],face=[-.9,.05,-.5,.5])),
 (4.6,dict(head=[24,2,-6],chest=[-1,7,-5],hip=[-6.5,86.6,0],pel=[-7,-4],fr=[-10.5,8,0],fl=[14,8,5],kl=[3,0,8],face=[-.8,0,-.8,.3])),(5.2,dict(head=[42,-3,-8],hip=[-7,86.5,0])),(5.9,dict(head=[36,0,-4],L=arm([22,0,4],[2,-17,4],[-10,0,0],[3,0,-5]),fl=[14,8,5])),
 (6.6,{**STAND,'fl':[11,8,1],'face':[-.4,0,-.3,.1]}),(6.9,{**STAND,'face':[-.3,0,-.2,.1]})]
M['hands_on_hips']=(solve(K,.8,3),)
# SITTING. Loops; the hips start over the seat (52 up)
S=dict(hip=[0,52,0],fl=[13,8,38],fr=[-13,8,38],kl=[2,8,3],kr=[-2,8,3])
ys=lambda w,f,p=(0,-10,0),h=(6,0,-5):arm(list(w),list(f),list(p),list(h),1)
def sit(k,seed):return solve([(a,{**STAND,**S,**b}) for a,b in k],.35,seed,loop=True)
# back in the seat, legs out, hands loose in the lap
lap=dict(L=ys([7,58,19],[-13,-3,10],(-3,-8,-3)),R=ys([-9,57,18],[14,-4,9],(3,-8,-3),(-6,0,-5)))
b=dict(hip=[0,51,8],chest=[-21,3,0],pel=[0,0],fl=[15,8,62],fr=[-9,8,54],kl=[4,8,2],kr=[-2,8,2],**lap)
M['sit_back']=(sit([(0,{**b,'head':[-8,9,4]}),(1.6,{**b,'head':[-24,5,5]}),(2.9,{**b,'head':[-20,4,5],'chest':[-20,2,0]}),(4.0,{**b,'head':[18,7,-2],'chest':[-22,1,0],'fl':[17,8,62]}),(5.6,{**b,'head':[22,9,-3]}),(7.0,{**b,'head':[-8,9,4]})],4),)
# forward, elbows on the knees, hands hanging together
fw=dict(hip=[0,52,-2],chest=[43,0,2],fl=[19,8,38],fr=[-17,8,32],kl=[5,8,2],kr=[-5,8,2],L=ys([7,56,47],[-7,-13,8],(-8,-2,-4),(7,-6,-2)),R=ys([-5,55,46],[9,-12,8],(8,-2,-5),(-7,-6,-2)))
M['sit_forward']=(sit([(0,{**fw,'head':[0,-6,0]}),(1.8,{**fw,'head':[-14,-20,3]}),(3.0,{**fw,'head':[-18,-18,3],'chest':[40,1,0]}),(4.4,{**fw,'head':[6,8,-3],'chest':[46,0,3]}),(6.0,{**fw,'head':[10,4,-2],'chest':[45,-1,2]}),(7.2,{**fw,'head':[0,-6,0]})],5),)
# one leg over the other, hands on the top knee
cr=dict(hip=[1,52,2],pel=[-3,6],chest=[-5,-3,-6],fl=[3,8,40],fr=[18,25,57],kl=[0,8,4],kr=[3,10,6],L=ys([12,64,30],[-15,-4,8],(-2,-9,-2)),R=ys([-10,67,28],[14,-4,10],(3,-9,-2),(-6,0,-5)))
M['sit_crossed']=(sit([(0,{**cr,'head':[10,4,3]}),(.9,{**cr,'head':[16,2,3],'fr':[18,28,59]}),(1.5,{**cr,'head':[20,2,3]}),(2.1,{**cr,'fr':[18,28,59],'head':[22,0,3]}),(2.8,{**cr,'head':[8,6,4]}),(4.6,{**cr,'head':[-22,2,5],'chest':[-3,-2,-9]}),(6.2,{**cr,'head':[-14,4,5]}),(7.0,{**cr,'head':[10,4,3]})],6),)
# sideways on: an arm along the back of the seat
ar=dict(hip=[0,52,3],pel=[0,12],chest=[-12,-5,16],fl=[18,8,46],fr=[-10,8,34],kl=[5,8,2],kr=[-4,8,2],L=ys([46,86,-10],[15,-8,6],(0,-9,-4),(4,-5,-6)),R=ys([-9,61,24],[11,-6,12],(2,-9,-2),(-6,0,-5)))
M['sit_arm_over']=(sit([(0,{**ar,'head':[20,6,-4]}),(1.7,{**ar,'head':[34,2,-5]}),(3.4,{**ar,'head':[30,4,-5],'chest':[-11,-4,14]}),(4.6,{**ar,'head':[-14,8,2]}),(6.0,{**ar,'head':[-20,6,2]}),(7.4,{**ar,'head':[20,6,-4]})],7),)
up=dict(hip=[0,52,0],chest=[2,0,0],fl=[10,8,40],fr=[-10,8,40],kl=[0,8,2],kr=[0,8,2],L=ys([13,57,27],[-2,-2,17],(0,-10,0)),R=ys([-13,57,27],[2,-2,17],(0,-10,0),(-6,0,-5)))
M['sit_upright']=(sit([(0,{**up,'head':[0,2,0]}),(2.0,{**up,'head':[-20,0,0]}),(4.2,{**up,'head':[20,2,0]}),(6.6,{**up,'head':[0,2,0]})],9),)
# SITTING DOWN AND GETTING UP: a look behind, a hand out for the seat, the last bit is a drop; up again with a push and a catch
back=ys([24,62,-26],[4,-15,-8],(0,-8,5),(6,0,-6));th=lambda z:dict(L=ys([17,61,z],[-5,-9,13],(-2,-9,-3)),R=ys([-17,60,z-1],[5,-9,13],(2,-9,-3),(-6,0,-5)))
K=[(0,None),(.45,dict(head=[48,12,-6],chest=[3,-2,14],hip=[2,86.5,-1],L=arm([25,0,-8],[3,-17,-6],[-8,0,5],[4,0,-5]))),
 (1.05,dict(hip=[2,70,-20],pel=[2,6],chest=[36,-3,10],head=[26,-10,-3],L=back,R=arm([-20,-4,20],[1,-14,12],[6,-5,-5],[-5,0,-5]),kl=[2,0,8],kr=[-3,0,8])),
 (1.4,dict(hip=[1.5,58,-33],chest=[33,-2,6],head=[8,-16,-2])),(1.58,dict(hip=[1,50.6,-38],chest=[22,0,2],head=[2,6,0])),(1.78,dict(hip=[1,52.6,-38.5],chest=[10,1,0],head=[0,2,2],**th(-12))),
 (2.4,dict(hip=[0,52,-37],chest=[-3,2,0],head=[-4,-4,4])),(3.2,dict(head=[-26,0,5],chest=[-5,2,-3])),(4.1,dict(head=[18,3,-3],chest=[-3,-1,3])),
 (4.55,dict(head=[4,4,0],chest=[-8,0,0],hip=[0,52,-37])),(4.95,dict(hip=[0,53,-34],chest=[40,0,0],head=[0,-14,0],**th(-2))),(5.3,dict(hip=[1,68,-16],chest=[42,2,-2],head=[0,-18,2])),
 (5.75,dict(hip=[1,84,4],pel=[0,0],chest=[14,2,-3],head=[-4,-6,2],L=arm([26,0,16],[3,-15,10],[-8,-4,-3],[5,0,-5]),R=arm([-22,-3,8],[-2,-17,5],[10,0,0],[-3,0,-5]))),(6.15,dict(hip=[-1,87.6,-2.5],chest=[-3,-2,0],head=[-10,2,0],L=HANG['l'],R=HANG['r'])),(6.5,dict(hip=[.5,87.4,1],chest=[1,0,0])),(7.0,None)]
M['sit_down']=(solve(K,.7,8),)
# The approved ones: the same arms and heads, with a body under them that has weight (the leg they rest on, the sway, the catch)
import runpy
_a=sys.argv;sys.argv=['x','.','none'];OLD=runpy.run_path(HERE+'/author.py')['M'];sys.argv=_a
def enliven(R,seed,rest,tilt,legs=False):
    A=np.array([[x for p in r[1:] for x in p] for r in R]).reshape(len(R),-1,3);T=[r[0] for r in R];c=Pc(T,A);end=T[-1];n=int(round(end*15))+1
    ph=np.random.default_rng(seed).uniform(0,6.28,6);pos=V(0,0,0);vel=V(0,0,0);out=[];fc=[];w=2*math.pi*1.2;u0=0 if legs else 90.3
    for i in range(n):
        t=i/15;e=min(1,t/.9,(end-t)/.9);e=e*e*(3-2*e)
        for _ in range(8):
            a=c(min(t+.14,end));a0=A[0];arms=((a[7]-a0[7])+(a[8]-a0[8]))*.075*(0 if legs else 1);tg=-arms;tg[1]=0;tg[0]+=rest*e
            vel=vel+(w*w*(tg-pos)-2*.45*w*vel)/120;pos=pos+vel/120
        q=c(t);H=pos+e*V(.8*math.sin(2.1*t+ph[0])+.5*math.sin(3.7*t+ph[1]),0,.7*math.sin(1.8*t+ph[2])+.4*math.sin(4.3*t+ph[3]))*(.5 if legs else 1)
        H[1]=0 if legs else -.28*abs(H[0])-.5*e
        k=H[0]/(rest or 4);side=Rz(H[0]*.9);lean=Rx(-H[2]*.8+.7*math.sin(1.6*t+ph[4])*e)
        hp=(q[13]+q[14])/2 if legs else V(0,0,0);B=side@lean
        up=[hp+V(0,u0,0)+H+B@(p-hp) for p in q[:11]]+[B@p for p in q[11:13]]
        pr=Rz(abs(tilt)*np.sign(rest or 1)*min(1,abs(k))) if not legs else np.eye(3)
        hl,hr=hp+V(0,u0,0)+H+pr@V(10,0,0),hp+V(0,u0,0)+H+pr@V(-10,0,0)
        al,ar=(q[17],q[18]) if legs else (V(10.5,8,0),V(-10.5,8,0))
        if legs: kl,_=ik(hl,al,42,41,q[15]-(q[13]+q[17])/2+V(0,0,.5));kr,_=ik(hr,ar,42,41,q[16]-(q[14]+q[18])/2+V(0,0,.5))
        else: kl,_=ik(hl,al,42,41,V(1,0,8));kr,_=ik(hr,ar,42,41,V(-1,0,8))
        out.append([round(t,3)]+[[round(float(x),1) for x in p] for p in up+[hl,hr,kl,kr,al,ar]]);fc.append([round(t,3),0,0,0,0])
    return out,fc
for n,sd,r,tl in(('sip_coffee',11,4,5),('smoke',12,-5,6),('check_pockets',13,2,2),('read_map',14,4.5,5),('shade_eyes',15,-3,4)): M[n]=(enliven(OLD[n],sd,r,tl),)
M['tie_shoe']=(enliven(OLD['tie_shoe'],16,0,0,True),)
LEG=6
for n,((R,Fc),) in M.items():
    if len(sys.argv)>2 and n not in sys.argv[2:]:continue
    open(sys.argv[1]+'/'+n+'_points.json','w').write('{"order":'+json.dumps(O)+(',"planted":"l","free":"r"' if n=='sit_crossed' else ',"planted":"r"')+',"face":'+json.dumps(Fc)+',"rows":[\n'+',\n'.join(json.dumps(r) for r in R)+'\n]}\n');print(n)
