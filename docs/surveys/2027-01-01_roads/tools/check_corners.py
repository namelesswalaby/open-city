# independent check: degree-2 ends between the ways only, with street corners of roads/main_roads
import json,math,collections
d=json.load(open('region.json'))
key=lambda p:(round(p[0]),round(p[1]))
adj=collections.defaultdict(dict)
def add(a,b,n):
    a,b=key(a),key(b)
    if a!=b: adj[a][b]=n; adj[b][a]=n
for w in d['ways']:
    r=w['run']; r=r+[r[0]] if w.get('closed') else r
    for a,b in zip(r,r[1:]): add(a,b,w['name'])
c=lambda k:((k[0]-.5)*100,(k[1]-.5)*100)
for src in('roads','main_roads'):
    for r in d[src]:
        r=r['run'] if isinstance(r,dict) else r
        for a,b in zip(r,r[1:]):
            n=max(abs(b[0]-a[0]),abs(b[1]-a[1]))
            for t in range(n): add(c([a[0]+(b[0]-a[0])*t/n,a[1]+(b[1]-a[1])*t/n]),c([a[0]+(b[0]-a[0])*(t+1)/n,a[1]+(b[1]-a[1])*(t+1)/n]),src)
# built squares
o=[]
gx,gz=d['grid']['origin'];built=set()
for j,row in enumerate(d['grid']['rows']):
    for i,ch in enumerate(row):
        if ch!='.': built.add((gx+i,gz+j))
for q in d['cells']: built.add(tuple(q['at']))
for p,n in adj.items():
    if len(n)==2:
        (a,na),(b,nb)=n.items()
        t=math.degrees(abs((math.atan2(b[1]-p[1],b[0]-p[0])-math.atan2(p[1]-a[1],p[0]-a[0])+math.pi)%(2*math.pi)-math.pi))
        if t>=35:
            near=[q for q in built if abs(q[0]*100-p[0])<=60 and abs(q[1]*100-p[1])<=60]
            o.append((round(t),p,na,nb,len(near),round(math.dist(a,p)),round(math.dist(b,p))))
for x in sorted(o,reverse=True):print(x)
print(len(o))
