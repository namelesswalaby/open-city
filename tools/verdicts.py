#!/usr/bin/env python3
"""No DEVLOG entry says PASS over a run that ended in FAIL (Emmett, 2026-12-23, after Iteration 1099).
Nobody types a verdict: a run script keeps a record of each run, the entry names the run, and the landing script
puts in that run's own last line, or refuses.

  In the script that runs a check, before and after it:
    python3 tools/verdicts.py start <folder> <run>
    python3 tools/verdicts.py end <folder> <run> <exit[,guest's exit]> <output> [<guest's output>]
  In the landing script, in the tree that lands, all of it committed or staged, before the entry goes into the DEVLOG:
    python3 tools/verdicts.py entry <body in> <body out> [<iteration number>]     (exit 9: refused, push nothing)
  In the entry's body:
    {{PASS run}}        it ended in its own PASS, exit 0 on both sides, no script error, on exactly the files that land
    {{RED run | why}}   it ended red on exactly the files that land, and why it lands all the same
    {{FAIL run}}        a made fault, or the old state: it ended in FAIL (on any tree)
  python3 tools/verdicts.py --selftest      thirteen made entries: VERDICTS: PASS or FAIL

"The files that land": the change's own files, byte for byte, without the DEVLOG, NOW.md, project.godot, docs/, staging/ and
tools/sweep.json. Main may move underneath; if a rebase changes one of the change's files, that run is owed again.
The records are kept in the clone's .git/verdicts (OC_VERDICTS: another folder), never in the repository."""
import sys,subprocess,re,json,os,time,hashlib
L=''
def git(w,*a): return subprocess.run(['git','-C',w,*a],capture_output=True,text=True,check=True).stdout
def folder(w):
    global L
    L=os.environ.get('OC_VERDICTS') or os.path.join(os.path.realpath(os.path.join(w,git(w,'rev-parse','--git-common-dir').strip())),'verdicts')
    os.makedirs(L,exist_ok=True)
SKIP=re.compile(r'^(DEVLOG\.md|NOW\.md|project\.godot|docs/.*|staging/.*|tools/sweep\.json)$|\.(import|uid)$')
def change(w):
    base=git(w,'merge-base','HEAD','origin/main').strip()
    names=set(git(w,'diff','--name-only','--no-renames',base).splitlines())|set(git(w,'ls-files','-o','--exclude-standard').splitlines())
    d={}
    for n in sorted(names):
        if SKIP.search(n): continue
        p=os.path.join(w,n)
        d[n]=hashlib.sha1(open(p,'rb').read()).hexdigest() if os.path.isfile(p) else 'gone'
    return {'base':base[:9],'files':d}
def read(p):
    try: return open(p,encoding='utf-8',errors='replace').read()
    except OSError: return ''
VER=re.compile(r'^([A-Z][A-Za-z0-9_\- ]*?): (PASS|FAIL)\b(.*)$',re.M)
def verdict(texts):
    """The last verdict line of the first output; a FAIL verdict of the same name, or any in the guest's, wins."""
    v=VER.findall(texts[0])
    v=[x for x in v if x[0].split()[0].isupper() and not x[0].endswith((' ok',' FAIL'))]
    if not v: return None
    tag,word,rest=v[-1]
    allv=[x for t in texts for x in VER.findall(t)]
    bad=[x for x in allv if x[1]=='FAIL' and x[0].split()[0]==tag.split()[0]]
    if bad: tag,word,rest=bad[-1]
    return tag,word,(rest or '').strip()[:240]
def end(w,name,exits,outs):
    t=[read(o) for o in outs]; v=verdict(t)
    f=os.path.join(L,name+'.start')
    st=json.load(open(f)) if os.path.exists(f) else None
    now=change(w)
    r={'name':name,'at':time.strftime('%Y-%m-%d %H:%M'),'exits':exits,'verdict':v,'script_errors':sum(len(re.findall(r'SCRIPT ERROR|Parse Error',x)) for x in t),
       'change':now,'steady':bool(st) and st['files']==now['files']}
    json.dump(r,open(os.path.join(L,name+'.json'),'w'),indent=1)
def entry(src,dst,num=''):
    w=os.getcwd(); s=read(src); bad=[]; here=change(w)['files']
    def numbered(k,h):          # (the landing puts its number where the file said @@N@@)
        p=os.path.join(w,k)
        return bool(num) and os.path.isfile(p) and hashlib.sha1(open(p,'rb').read().replace(num.encode(),b'@@N@@')).hexdigest()==h
    def rec(n):
        p=os.path.join(L,n+'.json')
        if not os.path.exists(p): bad.append(f'{n}: no record of a run by that name'); return None
        return json.load(open(p))
    def same(n,r):
        if not r['steady']: bad.append(f'{n}: files changed while it ran')
        a=r['change']['files']; d=sorted(k for k in set(a)|set(here) if a.get(k)!=here.get(k) and not numbered(k,a.get(k)))
        if d: bad.append(f"{n}: it did not run on what lands; these differ: {', '.join(d[:6])}{' ...' if len(d)>6 else ''}")
    def put(m):
        kind,n,why=m[1],m[2].strip(),(m[3] or '').strip()
        r=rec(n)
        if r is None: return m[0]
        v=r['verdict']; ok=bool(v) and v[1]=='PASS' and not r['script_errors'] and all(e=='0' for e in r['exits'])
        said=f"{v[0]}: {v[1]}{(' '+v[2]) if v[2] else ''}" if v else f"no verdict (exit {', '.join(r['exits'])})"
        if kind=='PASS':
            if not ok: bad.append(f"{n}: not a PASS: {said}, exit {'/'.join(r['exits'])}, script errors {r['script_errors']}")
            same(n,r); return said
        if kind=='RED':
            if ok: bad.append(f'{n}: written as red, but it passed: {said}')
            if len(why)<12: bad.append(f'{n}: red without a reason')
            same(n,r); return f'{said}. Red, and landed all the same: {why}'
        if not v or v[1]!='FAIL': bad.append(f'{n}: written as a FAIL, but it ended: {said}')
        return said
    out=re.sub(r'\{\{(PASS|RED|FAIL) ([^|{}]+?)(?:\|([^{}]*))?\}\}',put,s)
    if re.search(r'\bPASS(ES|ED)?\b',re.sub(r'\{\{(PASS|RED|FAIL) [^{}]*\}\}','',s)): bad.append('the word PASS is written by hand: write {{PASS <run>}} and the script puts in what the run said')
    ver=re.search(r'\*\*Verified\.?\*\*(.*?)(?=\n\*\*|\Z)',s,re.S)
    if ver:
        names={c['name'] for c in json.load(open(os.path.join(w,'tools/sweep.json')))['checks']}
        for line in ver[1].splitlines():
            if '{{' in line: continue
            for q in re.findall(r'`([^`]+)`',line):
                if q in names: bad.append('`'+q+'` is named under Verified without its run: {{PASS <run>}}, {{RED <run> | why}} or {{FAIL <run>}} on the same line')
    if bad:
        print('ENTRY REFUSED: nothing is pushed'); [print('  -',b) for b in dict.fromkeys(bad)]; sys.exit(9)
    open(dst,'w',encoding='utf-8').write(out); print('entry: every verdict in it is its run\'s own')
def selftest():
    import tempfile
    me=os.path.abspath(__file__); wrong=0
    with tempfile.TemporaryDirectory() as t:
        w=os.path.join(t,'repo'); os.makedirs(os.path.join(w,'tools')); env=dict(os.environ,OC_VERDICTS=os.path.join(t,'rec'))
        def put(p,x): open(os.path.join(w,p),'w').write(x)
        def g(*a): subprocess.run(['git','-C',w,'-c','user.name=t','-c','user.email=t@example.invalid','-c','core.hooksPath=/dev/null',*a],check=True,capture_output=True)
        put('a.gd','one\n'); put('tools/sweep.json',json.dumps({'checks':[{'name':'flight'}]}))
        g('init','-q'); g('add','.'); g('commit','-qm','base'); g('update-ref','refs/remotes/origin/main','HEAD')
        put('a.gd','two\n')
        def run(n,exits,*outs,move=False):
            subprocess.run([sys.executable,me,'start',w,n],env=env,check=True); fs=[]
            for k,o in enumerate(outs): fs.append(os.path.join(t,f'{n}{k}.txt')); open(fs[-1],'w').write(o)
            if move: put('a.gd','moved\n')
            subprocess.run([sys.executable,me,'end',w,n,exits,*fs],env=env,check=True)
        good='ZED ok: one: PASS\nZED: PASS (3)\n'; bad='ZED part: PASS\nZED FAIL: W5 is dark\nZED: FAIL (1)\n'
        run('moved','0',good,move=True); run('other','0',good); put('a.gd','two\n')
        run('good','0',good); run('bad','0',bad); run('cut','124','ZED part: PASS\n'); run('exit','1',good); run('pair','0,0','ZED: PASS\n','ZED guest: FAIL (1)\n')
        for name,body,go in [('a true PASS','**Verified.**\n- `flight`: {{PASS good}}',1),('a red named as red','- {{RED bad | the furnaces do not glow yet}}',1),('a made fault','- {{FAIL bad}}',1),
            ('a FAIL written as a PASS (Iteration 1099)','- {{PASS bad}}',0),('PASS typed by hand','- ZED: PASS',0),('cut off after a middle PASS','- {{PASS cut}}',0),('PASS, but exit 1','- {{PASS exit}}',0),
            ('the guest failed','- {{PASS pair}}',0),('ran on other files','- {{PASS other}}',0),('files moved while it ran','- {{PASS moved}}',0),('no such run','- {{PASS none}}',0),
            ('red with no reason','- {{RED bad | x}}',0),('a sweep check named with no run','**Verified.**\n- `flight` is fine',0)]:
            open(os.path.join(t,'b.md'),'w').write(body)
            r=subprocess.run([sys.executable,me,'entry',os.path.join(t,'b.md'),os.path.join(t,'o.md'),'1200'],cwd=w,env=env,capture_output=True,text=True)
            ok=(r.returncode==0) if go else (r.returncode==9 and 'ENTRY REFUSED' in r.stdout); wrong+=not ok
            print(f"VERDICTS {'ok' if ok else 'FAIL'}: {name}: {'goes through' if r.returncode==0 else 'refused' if r.returncode==9 else 'broke: '+r.stderr[-200:]}")
    print('VERDICTS: PASS' if not wrong else f'VERDICTS: FAIL ({wrong})'); sys.exit(1 if wrong else 0)
if __name__=='__main__':
    a=sys.argv[1:]
    if a==['--selftest']: selftest()
    if len(a)<3 or a[0] not in ('start','end','entry'): print(__doc__); sys.exit(2)
    folder(os.getcwd() if a[0]=='entry' else a[1])
    if a[0]=='start': json.dump(change(a[1]),open(os.path.join(L,a[2]+'.start'),'w'))
    elif a[0]=='end': end(a[1],a[2],a[3].split(','),a[4:])
    else: entry(*a[1:])
