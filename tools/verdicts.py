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
  python3 tools/verdicts.py --selftest      made entries, right ones and wrong ones: VERDICTS: PASS or FAIL

"The files that land": the change's own files, byte for byte, without the DEVLOG, NOW.md, project.godot, docs/, staging/ and
tools/sweep.json. Main may move underneath; if a rebase changes one of the change's files, that run is owed again.

A piece of the map (Emmett, 2026-12-23 night). Every piece writes the files in SHARED again, so they are not compared whole: what counts
is what the piece changes in them, its difference from the main it sits on. The same difference on a newer main keeps the run, and the
entry says on which main it ran. For such a piece everything is owed again when something that shapes the ground, the water or a cut
moved underneath: a file in SHAPERS, or one of SHAPING_KEYS in region.json. At least one check must have run on the main it lands on,
and region.json must be, byte for byte, what tools/make_region.py writes in the tree that lands (about 20 s), so an edit by hand is refused.
painted.json's maker cannot write elsewhere, so a hand's edit there is not seen here; its own check is `tools/make_painted_json.py`.

The records are kept in the clone's .git/verdicts (OC_VERDICTS: another folder), never in the repository."""
import sys,subprocess,re,json,os,time,hashlib,collections,difflib
L=''
def git(w,*a): return subprocess.run(['git','-C',w,*a],capture_output=True,text=True,check=True).stdout
def folder(w):
    global L
    L=os.environ.get('OC_VERDICTS') or os.path.join(os.path.realpath(os.path.join(w,git(w,'rev-parse','--git-common-dir').strip())),'verdicts')
    os.makedirs(L,exist_ok=True)
# --- what a piece of the map is held to (one place, to be read and argued with) ---
REGION='mods/base/maps/region.json'
SHARED={REGION:'json','mods/base/painted.json':'json','tools/make_region.py':'lines'}      # every map piece writes its own part of these
SHAPERS=('core/city.gd',          # the ground's height and the water over a place
         'core/earthworks.gd',    # pits, banks, cuts
         'core/ways.gd',          # roads' cuts, banks and decks
         'core/held_water.gd',    # water above the map's own
         'core/baked.gd')         # the stored city: the ground as it was built
SHAPING_KEYS=('cell_size','extent','water_level','seabed','country','region_rules','earthworks','waters','rivers','canals','ways','lines','heights')
# ---
SKIP=re.compile(r'^(DEVLOG\.md|NOW\.md|project\.godot|docs/.*|staging/.*|tools/sweep\.json)$|\.(import|uid)$')
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'))
def differ(a,b,path=''):
    """What b has that a has not, and the other way: the same list for the same edit, whatever else stands in the file."""
    if a==b: return []
    if isinstance(a,dict) and isinstance(b,dict):
        out=[]
        for k in sorted(set(a)|set(b)):
            if k not in a: out.append(f'{path}/{k} new {canon(b[k])}')
            elif k not in b: out.append(f'{path}/{k} gone {canon(a[k])}')
            else: out+=differ(a[k],b[k],f'{path}/{k}')
        return out
    if isinstance(a,str) and isinstance(b,str) and len(a)==len(b)>8: return [f'{path}:{n} {x}>{y}' for n,(x,y) in enumerate(zip(a,b)) if x!=y]     # (a grid's row)
    if isinstance(a,list) and isinstance(b,list):
        if len(a)==len(b) and not any(isinstance(x,dict) for x in a+b):
            return [q for n,(x,y) in enumerate(zip(a,b)) for q in differ(x,y,f'{path}[{n}]')]
        ca,cb=[canon(x) for x in a],[canon(x) for x in b]; na,nb=collections.Counter(ca),collections.Counter(cb); less,more=na-nb,nb-na
        def rest(l,take):
            t=collections.Counter(take); o=[]
            for x in l:
                if t[x]: t[x]-=1
                else: o.append(x)
            return o
        out=[f'{path} - {x}' for x in ca if x in less]+[f'{path} + {x}' for x in cb if x in more]
        if rest(ca,less)!=rest(cb,more): out.append(f'{path} the rest in another order: {hashlib.sha1(canon(b).encode()).hexdigest()}')
        return out
    return [f'{path} {canon(a)} > {canon(b)}']
def own_part(w,base,n):
    """A shared file: what this change does to it."""
    try: old=git(w,'show',f'{base}:{n}')
    except subprocess.CalledProcessError: old=''
    p=os.path.join(w,n); new=open(p,encoding='utf-8').read() if os.path.isfile(p) else ''
    if SHARED[n]=='json':
        try: d=differ(json.loads(old or 'null'),json.loads(new or 'null'))
        except ValueError: d=['not JSON: '+new]
    else: d=[l for l in difflib.unified_diff(old.splitlines(),new.splitlines(),lineterm='',n=0) if not l.startswith(('---','+++','@@'))]
    return hashlib.sha1('\n'.join(d).encode()).hexdigest()
def moved(w,a,b):
    """What shapes ground, water or a cut and is not the same on the two mains."""
    if git(w,'rev-parse',a)==git(w,'rev-parse',b): return []
    out=[f for f in git(w,'diff','--name-only','--no-renames',a,b).splitlines() if f in SHAPERS]
    def keys(c):
        try: return json.loads(git(w,'show',f'{c}:{REGION}'))
        except (subprocess.CalledProcessError,ValueError): return {}
    x,y=keys(a),keys(b)
    return out+[f'region.json "{k}"' for k in SHAPING_KEYS if x.get(k)!=y.get(k)]
def remade(w):
    """Is region.json what its maker writes in this tree? Written to another folder; the tree is not touched."""
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        code="import sys; sys.path.insert(0,'tools'); sys.argv=['make_region.py']; import make_region as m; m.OUT=%r; m.PICTURE=%r; m.write()"%(t+'/region.json',t+'/ways.svg')
        r=subprocess.run([sys.executable,'-B','-c',code],cwd=w,capture_output=True,text=True)
        try: same=open(t+'/region.json','rb').read()==open(os.path.join(w,REGION),'rb').read()
        except OSError: same=False
        return same and not r.returncode
def change(w):
    base=git(w,'merge-base','HEAD','origin/main').strip()
    names=set(git(w,'diff','--name-only','--no-renames',base).splitlines())|set(git(w,'ls-files','-o','--exclude-standard').splitlines())
    d={}
    for n in sorted(names):
        if SKIP.search(n): continue
        p=os.path.join(w,n)
        d[n]=hashlib.sha1(open(p,'rb').read()).hexdigest() if os.path.isfile(p) else 'gone'
    return {'base':base,'files':d,'parts':{n:own_part(w,base,n) for n in d if n in SHARED}}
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
       'change':now,'steady':bool(st) and st['files']==now['files'] and st['base']==now['base']}
    json.dump(r,open(os.path.join(L,name+'.json'),'w'),indent=1)
def entry(src,dst,num=''):
    w=os.getcwd(); s=read(src); bad=[]; whole=change(w); here=whole['files']; onto=whole['base']; ran_here=[]; kept=[]
    def numbered(k,h):          # (the landing puts its number where the file said @@N@@)
        p=os.path.join(w,k)
        return bool(num) and os.path.isfile(p) and hashlib.sha1(open(p,'rb').read().replace(num.encode(),b'@@N@@')).hexdigest()==h
    def rec(n):
        p=os.path.join(L,n+'.json')
        if not os.path.exists(p): bad.append(f'{n}: no record of a run by that name'); return None
        return json.load(open(p))
    def same(n,r):
        if not r['steady']: bad.append(f'{n}: files changed while it ran')
        a=r['change']['files']; parts=r['change'].get('parts',{}); was=r['change']['base']
        def alike(k):
            if a.get(k)==here.get(k) or numbered(k,a.get(k)): return True
            return k in parts and k in whole['parts'] and parts[k]==whole['parts'][k]
        d=sorted(k for k in set(a)|set(here) if not alike(k))
        if d: bad.append(f"{n}: it did not run on what lands; these differ: {', '.join(d[:6])}{' ...' if len(d)>6 else ''}")
        if was[:9]==onto[:9]: ran_here.append(n); return ''
        if REGION in here:
            m=moved(w,was,onto)
            if m: bad.append(f"{n}: owed again: the ground, the water or a cut moved underneath since {was[:9]}: {', '.join(m[:6])}")
        kept.append(n); return f' (run on main {was[:9]})'
    def put(m):
        kind,n,why=m[1],m[2].strip(),(m[3] or '').strip()
        r=rec(n)
        if r is None: return m[0]
        v=r['verdict']; ok=bool(v) and v[1]=='PASS' and not r['script_errors'] and all(e=='0' for e in r['exits'])
        said=f"{v[0]}: {v[1]}{(' '+v[2]) if v[2] else ''}" if v else f"no verdict (exit {', '.join(r['exits'])})"
        if kind=='PASS':
            if not ok: bad.append(f"{n}: not a PASS: {said}, exit {'/'.join(r['exits'])}, script errors {r['script_errors']}")
            return said+same(n,r)
        if kind=='RED':
            if ok: bad.append(f'{n}: written as red, but it passed: {said}')
            if len(why)<12: bad.append(f'{n}: red without a reason')
            return f'{said}{same(n,r)}. Red, and landed all the same: {why}'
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
    if REGION in here:
        if kept and not ran_here: bad.append('a piece of the map, and none of its checks ran on the main it lands on: run the short ones there')
        if not remade(w): bad.append('region.json is not what tools/make_region.py writes in this tree: a hand has been in it, or the maker was not run')
    if bad:
        print('ENTRY REFUSED: nothing is pushed'); [print('  -',b) for b in dict.fromkeys(bad)]; sys.exit(9)
    open(dst,'w',encoding='utf-8').write(out); print('entry: every verdict in it is its run\'s own'+(f"; run on this main: {', '.join(ran_here)}; kept from an earlier one: {', '.join(kept)}" if kept else ''))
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
        def case(name,go,ran='edit',under=(),after=None,by_hand=False,short=True,whole=None):
            nonlocal wrong
            m=os.path.join(t,'map'+str(case.n)); case.n+=1; os.makedirs(os.path.join(m,'tools')); os.makedirs(os.path.join(m,'core')); os.makedirs(os.path.join(m,'mods/base/maps'))
            e2=dict(os.environ,OC_VERDICTS=os.path.join(t,'rec%d'%case.n))
            def q(*a): return subprocess.run(['git','-C',m,'-c','user.name=t','-c','user.email=t@example.invalid','-c','core.hooksPath=/dev/null',*a],check=True,capture_output=True,text=True).stdout
            st={'cells':[[1,1],[2,1]],'row':'gggggggggggg','pit':5,'main':'x'}
            def tree(cells,row,pit,hand=False,gd='one'):
                open(os.path.join(m,'tools/make_region.py'),'w').write('import json\nOUT="mods/base/maps/region.json"\nPICTURE=""\nCELLS=[\n'+''.join(f'    {c},\n' for c in cells)+']\nROW=list("gggggggggggg")\n'+''.join(f'ROW[{n}]="{x}"\n' for n,x in enumerate(row) if x!='g')+f'PIT={pit}\ndef write():\n    open(OUT,"w").write(json.dumps({{"earthworks":[{{"deep":PIT}}],"cells":[{{"at":c}} for c in CELLS],"districts":{{"rows":["".join(ROW),"wwwwwwwwwwww"]}}}}))\nif __name__=="__main__": write()\n')
                subprocess.run([sys.executable,'-B','tools/make_region.py'],cwd=m,check=True)
                if hand:
                    f=os.path.join(m,REGION); x=json.load(open(f)); x['cells'].append({'at':[9,9]}); open(f,'w').write(json.dumps(x))
                open(os.path.join(m,'core/city.gd'),'w').write(gd+'\n')
            open(os.path.join(m,'tools/sweep.json'),'w').write('{"checks":[]}')
            base=[[1,1],[2,1]]; tree(base,'gggggggggggg',5); q('init','-q'); q('add','.'); q('commit','-qm','base'); q('update-ref','refs/remotes/origin/main','HEAD')
            tree(base[:1]+[[5,5]]+base[1:],'ggggSggggggg',5,hand=by_hand)
            def ran_(n):
                o=os.path.join(t,n+'.txt'); open(o,'w').write(good)
                subprocess.run([sys.executable,me,'start',m,n],env=e2,check=True); subprocess.run([sys.executable,me,'end',m,n,'0',o],env=e2,check=True)
            ran_('long')
            if under:
                q('checkout','-q','.'); c,rw,pt,gd=list(base),'gggggggggggg',5,'one'
                if 'square' in under: c.append([7,7]); rw='ggggggggggNg'
                if 'pit' in under: pt=8
                if 'city.gd' in under: gd='two'
                tree(c,rw,pt,gd=gd); q('add','.'); q('commit','-qm','another piece'); q('update-ref','refs/remotes/origin/main','HEAD')
                c.insert(1,after or [5,5]); tree(c,rw[:4]+'S'+rw[5:],pt,hand=by_hand,gd=gd)
            if short: ran_('short')
            open(os.path.join(t,'b.md'),'w').write('- {{PASS long}}'+(', {{PASS short}}' if short else ''))
            r=subprocess.run([sys.executable,me,'entry',os.path.join(t,'b.md'),os.path.join(t,'o.md')],cwd=m,env=e2,capture_output=True,text=True)
            want={True:'',False:whole}[bool(go)]
            ok=(r.returncode==0) if go else (r.returncode==9 and want in r.stdout and r.stdout.count('  - ')==1); wrong+=not ok
            print(f"VERDICTS {'ok' if ok else 'FAIL'}: map: {name}: {'goes through' if r.returncode==0 else 'refused' if r.returncode==9 else 'broke: '+r.stderr[-300:]}"+('' if ok else ' | '+r.stdout[-400:]))
        case.n=0
        case('the main has not moved',1)
        case('another square in, the same difference: the long run is kept',1,under=('square',))
        case('another square in, and this piece is not the same any more',0,under=('square',),after=[5,6],whole='these differ: mods/base/maps/region.json, tools/make_region.py')
        case('a pit was dug underneath',0,under=('square','pit'),whole='region.json "earthworks"')
        case('core/city.gd moved underneath',0,under=('city.gd',),whole='moved underneath')
        case('region.json edited by hand',0,by_hand=True,whole='is not what tools/make_region.py writes')
        case('main moved and nothing ran on it',0,under=('square',),short=False,whole='none of its checks ran')
    print('VERDICTS: PASS' if not wrong else f'VERDICTS: FAIL ({wrong})'); sys.exit(1 if wrong else 0)
if __name__=='__main__':
    a=sys.argv[1:]
    if a==['--selftest']: selftest()
    if len(a)<3 or a[0] not in ('start','end','entry'): print(__doc__); sys.exit(2)
    folder(os.getcwd() if a[0]=='entry' else a[1])
    if a[0]=='start': json.dump(change(a[1]),open(os.path.join(L,a[2]+'.start'),'w'))
    elif a[0]=='end': end(a[1],a[2],a[3].split(','),a[4:])
    else: entry(*a[1:])
