#!/usr/bin/env python3
"""Runs the sweep's rows that open the old town on the game's own map (--map=base:region), host and guest.
It writes one line of JSON for each run as it ends and skips what the file already holds, so it can be stopped and started again.

  python3 tools/region_sweep.py <out.jsonl> [--faults] [--alone] [--workers=2] <row name> ...

  --faults    each made fault of the row by itself; it must come out FAIL. Run it for the rows that pass.
  --alone     one run at a time, kept apart from the first result: for a row that failed beside another
  --workers   how many games at once (2; a game on this map holds 3 to 5.5 GB). A row with a guest counts as two.

The judge is tools/sweep.py's own. The time limit is twice the row's and 180 s more, because this map is slow to start:
`secs` beside `limit` says what a new row needs. Logs: .test/region_sweep/. Linux or a Mac. `godot` must be on the PATH."""
import sys,os,json,time,shutil,re
wt=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv)<3: sys.exit(__doc__)
out=sys.argv[1]; A=sys.argv[2:]
names=[a for a in A if a[0]!='-']; faults='--faults' in A; again='--alone' in A
W=1 if again else int(next((a.split('=')[1] for a in A if a.startswith('--workers=')),2))
sys.path.insert(0,wt+'/tools'); import sweep
gd=shutil.which('godot'); logs=wt+'/.test/region_sweep'; os.makedirs(logs,exist_ok=True)
rows={c['name']:c for c in sweep.load_checks(wt+'/tools/sweep.json')}
M='--map=base:region'
done={r['key'] for r in map(json.loads,open(out))} if os.path.exists(out) else set()
jobs=[]
for n in names:
    c=rows[n]
    if 'args' not in c or c.get('off') or M in json.dumps(c): print('skip',n); continue
    base=dict(c,args=c['args']+[M],wsecs=c['secs'],secs=min(c['secs']*2+180,1500))
    if c.get('guest'): base['guest']=c['guest']+[M]
    if not faults: v=[('ok'+('_alone' if again else ''),base,False)]
    else:
        v=[]
        for i,b in enumerate(c.get('break',[])): v.append(('host:'+(b if isinstance(b,str) else ' '.join(b)),dict(base,**{'break':[b],'guest_break':[]}),True))
        for b in c.get('guest_break',[]): v.append(('guest:'+b,dict(base,**{'break':[],'guest_break':[b]}),True))
    for tag,x,br in v:
        k=n+'|'+tag
        if k in done: continue
        x=dict(x,name=re.sub(r'\W+','_',k)); jobs.append((k,n,tag,x,br))
def free():
    if not os.path.exists('/proc/meminfo'): return 99   # a Mac: choose --workers by hand
    return int(next(l for l in open('/proc/meminfo') if l.startswith('MemAvailable')).split()[1])/1e6
run=[]; port=26100; last=0
while jobs or run:
    used=sum(2 if r[0].g else 1 for r in run)
    if jobs:
        need=2 if jobs[0][3].get('guest') else 1
        if (not run or (used+need<=max(W,1))) and free()>(5.5*need if run else 3) and time.time()-last>20:
            k,n,t,x,br=jobs.pop(0); port+=1; last=time.time()
            run.append([sweep.Run(x,port,wt,gd,logs,br),k,n,t,x,0])
    for r in list(run):
        R=r[0]; kb=0
        for p in (R.p,R.g):
            if p:
                try: kb+=int(re.search(r'VmRSS:\s+(\d+)',open('/proc/%d/status'%p.pid).read()).group(1))
                except Exception: pass
        r[5]=max(r[5],kb/1e6)
        res=R.poll()
        if res is None: continue
        run.remove(r)
        L=open(R.path,errors='replace').read().splitlines()
        rec=dict(key=r[1],name=r[2],tag=r[3],verdict=res['verdict'],why=res['why'][:200],secs=res['seconds'],limit=r[4]['wsecs'],gb=round(r[5],1),code=R.p.returncode,fails=[l[:230] for l in L if re.search(r'\bFAIL\b|SCRIPT ERROR',l)][:8])
        with open(out,'a') as f: f.write(json.dumps(rec)+'\n')
        print(time.strftime('%H:%M'),r[1],rec['verdict'],rec['secs'],'s',rec['gb'],'GB',rec['why'][:110],flush=True)
    time.sleep(1)
print('ALL DONE')
