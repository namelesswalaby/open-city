# My own count of the fast junctions with no rule, against the table. Run beside region.json: check_fast_junctions.py <check_corners.py> <road_audit.csv>
import sys,io,contextlib,csv,collections
with contextlib.redirect_stdout(io.StringIO()): exec(open(sys.argv[1]).read())
S={w['name']:w for w in d['ways']}
R=[r for r in csv.DictReader(open(sys.argv[2]))]
U={(round(float(r['x'])),round(float(r['z']))):r for r in R if r['check']=='uncontrolled' and r['in_flight']=='False'}
c=collections.Counter()
mine=set()
for p,nb in adj.items():
    if len(nb)>=3 and all(S.get(v,{}).get('kind')=='country' for v in nb.values()):
        rk={S[v].get('rank',1) for v in nb.values()}
        if len(rk)==1 and max(S[v]['speed'] for v in nb.values())>=20: mine.add((round(p[0]),round(p[1])));c[len(nb)]+=1
print('mine',len(mine),dict(c),'codex',len(U),'both',len(mine&set(U)))
print('only codex',[(k,U[k]['road'],U[k]['measured'],U[k]['severity']) for k in U if k not in mine][:12]);print('only mine',list(mine-set(U))[:12])
print(collections.Counter((r['check'],r['in_flight'],r['severity']) for r in R if r['check'] in('speed','town speed','rail','bank','roadside','dead end','arms','angle','kink','taper','grade','grade break','crest sight')))
print(sorted(collections.Counter(r['check'] for r in R).items()))
for k in('dead end','arms'):
  for r in R:
    if r['check']==k:print(k,r['x'],r['z'],r['road'][:50],r['measured'],r['in_flight'],r['severity'])
