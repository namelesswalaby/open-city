# how long is a country block between junctions, on the mile roads (pieces of row_/col_ ways)
import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('check_corners.py').read())
L=[];on=ln=0
for w in d['ways']:
    if not w['name'].startswith(('row_','col_')):continue
    s=0
    for a,b in zip(w['run'],w['run'][1:]):
        g=math.dist(a[:2],b[:2]);s+=g;ln+=g;on+=g*(min(abs(a[0]-b[0]),abs(a[1]-b[1]))<.5)
        if len(adj[key(b)])!=2 or b==w['run'][-1]: L.append(s);s=0
L.sort();print('blocks',len(L),'middle',round(L[len(L)//2]),'about a mile %.0f%%'%(100*sum(1450<=x<=1750 for x in L)/len(L)),'over 500 m only %.0f%%'%(100*sum(1450<=x<=1750 for x in L)/sum(x>500 for x in L)),'km',round(ln/1000),'on the compass %.0f%%'%(100*on/ln))
