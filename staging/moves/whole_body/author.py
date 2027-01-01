import math,json,sys
def sub(a,b):return [x-y for x,y in zip(a,b)]
def add(a,b):return [x+y for x,y in zip(a,b)]
def ln(a):return math.sqrt(sum(x*x for x in a))
def sc(a,k):return [x*k for x in a]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def arm(sh,wr,hint):
    v=sub(wr,sh);d=ln(v)
    if d>53: wr=add(sh,sc(v,53/d));v=sub(wr,sh);d=53
    u=sc(v,1/d);a=(28*28-26*26+d*d)/(2*d);h=math.sqrt(max(0,784-a*a))
    p=sub(hint,sc(u,dot(hint,u)));p=sc(p,1/ln(p))
    return add(add(sh,sc(u,a)),sc(p,h)),wr
def yaw(p,deg,c=(0,0,0)):
    a=math.radians(deg);x,y,z=sub(p,c);return add([x*math.cos(a)+z*math.sin(a),y,-x*math.sin(a)+z*math.cos(a)],c)
O=['nose','ear_l','ear_r','shoulder_l','shoulder_r','elbow_l','elbow_r','wrist_l','wrist_r','fingers_l','fingers_r','palm_l','palm_r']
SH={'l':[18,48,0],'r':[-18,48,0]}
REST={'l':([21,-5,4],[22,-23,6],[-10,0,0],[2,0,-5]),'r':([-21,-5,4],[-22,-23,6],[10,0,0],[-2,0,-5])}
def head(yw=0,down=0,at=(0,65,2)):
    "yaw + is to their own left; down in cm of the nose"
    c=list(at);n=yaw([0,-2-down,9-abs(down)*.25],yw);
    return [add(c,n),add(c,yaw([7,0,0],yw)),add(c,yaw([-7,0,0],yw))]
def row(t,hd=None,l=None,r=None,sh=SH,legs=None):
    hd=hd or head();l=l or REST['l'];r=r or REST['r']
    el,wl=arm(sh['l'],l[0],l[3]);er,wr=arm(sh['r'],r[0],r[3])
    return [t]+[[round(c,1) for c in p] for p in [*hd,sh['l'],sh['r'],el,er,wl,wr,add(wl,sub(l[1],l[0])),add(wr,sub(r[1],r[0])),l[2],r[2],*(legs or [])]]
M={}
# laugh
def bend(z,y,tw=0):return {'l':[18,y,z-tw],'r':[-18,y,z+tw]}
def lh(dy,z0=30,y0=35):
    return row, head(0,3+dy,(0,y0+15+dy*.5,z0+8)), bend(z0,y0+dy*.8)
belly=([-2,8,24],[14,15,29],[0,2,-10],[-6,-3,-2]);knee=([18,-15,16],[16,-31,15],[-4,2,-9],[6,0,-3])
R=[row(0),row(.3),row(.9,head(0,-5,(0,65,-4)),None,None,{'l':[18,49,-3],'r':[-18,49,-3]}),
 row(1.5,head(0,-4,(0,66,-3)),([30,8,18],[33,-6,28],[-4,-9,0],[4,-2,-5]),([-3,10,17],[13,11,19],[0,0,-10],[-6,-3,-2]),{'l':[18,49,-1],'r':[-18,49,-1]})]
for i in range(7):
    dy=2.2 if i%2 else -1.2
    R.append(row(2.2+i*.22,head(0,4-dy,(0,50+dy,36)),knee,([-3,7+dy*.4,23],[13,8+dy*.4,25],[0,2,-10],[-6,-3,-2]),bend(30,35+dy)))
R+=[row(4.2,head(0,0,(0,62,14)),None,([-4,10,18],[12,10,20],[0,0,-10],[-6,-3,-2]),{'l':[18,46,8],'r':[-18,46,8]}),row(4.9)]
M['laugh']=R
# argue
def both(w,f,p,h):m=lambda a:[-a[0],a[1],a[2]];return (w,f,p,h),(m(w),m(f),m(p),m(h))
up=both([33,66,26],[31,83,30],[-9,0,-4],[5,-4,0]);op=both([46,34,24],[59,42,32],[-3,9,-2],[1,-6,-3]);op2=both([44,30,26],[57,37,35],[-3,9,-2],[1,-6,-3])
pt=lambda y,z:([-10,y,z],[-8,y+2,z+18],[3,-9,0],[-5,-6,0])
R=[row(0),row(.25),row(.7,head(0,0),*up),row(1.15,head(0,1,(0,63,6)),*op,{'l':[18,47,3],'r':[-18,47,3]}),row(1.5,head(8,0,(0,63,6)),*op2,{'l':[18,47,3],'r':[-18,47,3]}),row(1.9,head(-6,1,(0,63,6)),*op,{'l':[18,47,3],'r':[-18,47,3]}),
 row(2.5,head(8,0),([46,12,24],[59,8,36],[-3,8,3],[2,-5,-4])),
 row(3.0,head(0,1,(0,64,6)),None,pt(40,42),{'l':[17,47,-1],'r':[-17,47,6]}),row(3.25,head(0,1,(0,64,6)),None,pt(33,44),{'l':[17,47,-1],'r':[-17,47,6]}),row(3.5,head(0,1,(0,64,6)),None,pt(41,43),{'l':[17,47,-1],'r':[-17,47,6]}),row(3.8,head(0,1,(0,64,7)),None,pt(33,44),{'l':[17,47,-1],'r':[-17,47,7]}),row(4.2,head(0,0),None,pt(38,42),{'l':[17,47,-1],'r':[-17,47,5]}),row(4.9)]
M['argue']=R
# coffee: the cup is in hand from the start and stays there, so it can go round and round
hold=([-10,20,25],[3,23,36],[7,1,-5],[-5,-5,-3]);mid=([-11,40,26],[2,45,37],[7,1,-5],[-6,-5,0]);sip=([-12,53,24],[2,60,30],[6,-3,-8],[-8,-4,2]);tip=([-12,57,23],[2,66,27],[5,-5,-8],[-8,-3,3])
M['sip_coffee']=[row(0),row(.6,None,None,hold),row(1.0,head(0,1),None,mid),row(1.5,head(0,-1),None,sip),row(2.0,head(0,-5,(0,65,0)),None,tip),row(2.7,head(0,-5,(0,65,0)),None,tip),row(3.2,head(0,0),None,sip),row(3.7,head(0,1),None,mid),row(4.2,head(0,0),None,hold),row(5.0,head(22,0),None,hold),row(5.9,head(5,0),None,hold),row(6.6)]
# smoke
lips=([-10,52,23],[-1,65,16],[5,1,-9],[-7,-7,0]);chest=([-6,28,22],[9,33,25],[1,-3,-9],[-6,-6,-3])
M['smoke']=[row(0),row(.7,None,None,([-12,38,25],[-3,52,26],[6,0,-8],[-6,-6,0])),row(1.1,None,None,lips),row(2.3,head(0,-1),None,lips),row(2.9,head(18,-1),None,chest),row(3.8,head(28,-4),None,chest),row(4.6,head(18,0),None,([-7,25,22],[8,28,25],[1,-3,-9],[-6,-6,-3])),row(5.4,head(0,0))]
# keys
p1=both([20,4,9],[15,-12,13],[-8,-2,-5],[7,0,-7]);p2=both([25,7,10],[20,-8,16],[-8,-3,-5],[7,0,-7]);b1=both([19,3,-10],[14,-13,-13],[-6,0,7],[8,2,-4])
ch=([-9,29,18],[7,35,18],[0,0,-10],[-8,-5,-2]);ch2=([-9,30,23],[6,35,24],[0,0,-10],[-8,-5,-2])
dn=head(0,6,(0,63,6))
M['check_pockets']=[row(0),row(.5,head(0,1),*p1),row(.7,head(0,2),*p2),row(.9,head(8,6,(0,63,6)),*p1),row(1.1,head(10,6,(0,63,6)),*p2),row(1.3,head(0,6,(0,63,6)),*p1),row(1.9,head(-25,4),*b1),row(2.3,head(-25,5),*b1),row(2.8,dn,None,ch),row(3.0,dn,None,ch2),row(3.2,dn,None,ch),row(3.4,dn,None,ch2),row(3.6,dn,None,ch),row(4.0,head(0,0),None,ch),row(4.6)]
# map
lo=both([17,14,26],[15,16,43],[-9,4,0],[4,-6,-2]);hi=both([17,26,27],[15,33,43],[-9,4,0],[5,-6,-2])
M['read_map']=[row(0),row(.6,head(0,3),*lo),row(1.2,head(0,6,(0,64,5)),*hi),row(1.9,head(8,6,(0,64,5)),*hi),row(2.7,head(-6,7,(0,64,5)),*hi),row(3.3,head(-45,0),*lo),row(4.0,head(-52,0),*lo),row(4.8,head(45,0),*lo),row(5.4,head(52,0),*lo),row(6.0,head(0,6,(0,64,5)),*hi),row(6.9,head(5,7,(0,64,5)),*hi),row(7.6)]
# shade the eyes
def sh(y):
    c=(0,65,2);return (yaw([-19,69,20],y*.8,c),yaw([-2,71,16],y*.8,c),[0,-10,-2],[-8,0,2])
def tw(y):return {'l':yaw([18,48,0],y*.35),'r':yaw([-18,48,0],y*.35)}
M['shade_eyes']=[row(0),row(.35,None,None,([-26,30,22],[-20,45,28],[5,-3,-7],[-6,-4,0])),row(.9,head(-15),None,sh(-15),tw(-15)),row(1.5,head(-28),None,sh(-28),tw(-28)),row(2.1,head(-28),None,sh(-28),tw(-28)),row(3.6,head(35),None,sh(35),tw(35)),row(4.2,head(35),None,sh(35),tw(35)),row(4.9)]
# hands on hips
ak=both([20,13,1],[13,7,15],[-8,-4,-3],[8,0,-3]);sgh=lambda d:{'l':[18,48+d,0],'r':[-18,48+d,0]}
M['hands_on_hips']=[row(0),row(.7,None,*ak),row(1.3,head(-35),*ak),row(2.3,head(-38),*ak),row(2.9,head(0,-3),*ak,sgh(1.5)),row(3.5,head(0,3),*ak,sgh(-1)),row(4.2,head(35),*ak),row(5.0,head(35),*ak),row(5.7)]
# legs
def lrow(t,hips,kl,kr,al,ar,neck,hd,l,r,twist=0):
    shd={'l':add(neck,[17,-twist*.6,twist]),'r':add(neck,[-17,twist*.6,-twist])}
    return row(t,hd,l,r,shd,[add(hips,[10,0,0]),add(hips,[-10,0,0]),kl,kr,al,ar])
def up3(t,y=0):
    f=lambda a:(add(a[0],[0,88,0]),add(a[1],[0,88,0]),a[2],a[3])
    return lrow(t,[0,88,0],[10,48,1],[-10,48,1],[10,8,0],[-10,8,0],[0,136,0],head(y,0,(0,153,2)),f(REST['l']),f(REST['r']))
def bow(t,a,b):return lrow(t,[0,70,-16],[10,36,-6],[-10,46,16],[10,14,-38],[-10,8,0],[0,112,14],head(0,5,(0,126,24)),([26,62,16],[25,45,20],[-9,0,3],[3,0,-6]),([-26,62,18],[-24,45,22],[9,0,3],[-3,0,-6]))
def tie(t,w,y):
    return lrow(t,[0,50,-36],[10,8,-36],[-10,48,6],[10,20,-74],[-10,8,0],[-4,74,9],head(0,7,(-5,86,22)),([-4+w,26+y,15],[-9+w,11+y,18],[-10,-2,0],[5,3,-4]),([-17-w,25+y,13],[-12-w,9+y,17],[10,-2,0],[-5,3,-4]),5)
M['tie_shoe']=[up3(0),bow(.55,0,0),tie(1.1,0,0),tie(1.5,5,4),tie(1.8,0,0),tie(2.1,-1,1),tie(2.45,7,5),tie(2.8,0,0),tie(3.1,0,1),tie(3.5,8,4),tie(3.9,1,0),bow(4.5,0,0),up3(5.2)]
def sit(t,hy,hz,ny,nz,hd,l,r):
    kz=max(1,(42**2-(hy-48)**2))**.5+hz; kz=min(kz,6)
    return lrow(t,[0,hy,hz],[11,48,kz],[-11,48,kz],[10,8,0],[-10,8,0],[0,ny,nz],hd,l,r)
la=both([18,56,-4],[14,56,13],[0,-10,0],[6,0,-5]);ho=both([24,62,2],[23,47,12],[-6,-3,-6],[4,2,-6])
se=lambda t,y=0,d=0:sit(t,52,-37,100,-33,head(y,d,(0,117,-30)),*la)
M['sit_down']=[up3(0),sit(.6,72,-24,113,-2,head(0,4,(0,127,6)),*ho),sit(1.05,54,-36,98,-15,head(0,3,(0,113,-8)),*la),se(1.5),se(2.3,-20),se(3.4,20),se(4.0),sit(4.5,55,-34,96,-8,head(0,2,(0,110,1)),*la),sit(5.0,72,-22,113,2,head(0,2,(0,128,8)),*ho),up3(5.7)]
LEG=['hip_l','hip_r','knee_l','knee_r','ankle_l','ankle_r']
for n,R in M.items():
    if len(sys.argv)>2 and n not in sys.argv[2:]: continue
    L=len(R[0])>14;h='{"order":'+json.dumps(O+(LEG if L else []))+(',"planted":"r"' if L else '')+',"rows":[\n'
    open(sys.argv[1]+'/'+n+'_points.json','w').write(h+',\n'.join(json.dumps(r) for r in R)+'\n]}\n')
    print(n)
