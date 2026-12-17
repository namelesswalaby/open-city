from pathlib import Path
import subprocess as sp,sys,tempfile,os
d=Path('.test/dec17').resolve()
for stage in sys.argv[1:]:
    if stage not in ('day','rain','ring'):
        raise ValueError(stage)
    sp.run([sys.executable,'tools/godot_running.py','gate'],check=True)
    log=d/(stage+'.log')
    home=tempfile.mkdtemp(dir=d,prefix=stage+'.')
    scene='probe' if stage=='ring' else 'dealer'
    switches=['--seed=716','--time=12','--weather=clear','--rule=base:traffic=0','--ring-replay'] if stage=='ring' else ['--seed=402','--time=21' if stage=='rain' else '--time=12','--weather=rain' if stage=='rain' else '--weather=clear']
    cmd=['godot','--path','.','--windowed','--resolution','1920x1080','--quit-after','19500',f'res://.test/dec17/{scene}.tscn','--','--map=base:region','--solo',*switches]
    with log.open('wb') as out:
        r=sp.run(cmd,stdout=out,stderr=sp.STDOUT,env=dict(os.environ,HOME=home,CFFIXED_USER_HOME=home),timeout=360)
    lines=log.read_text(errors='replace').splitlines()
    done='PROBE DONE' if stage=='ring' else 'ELM END'
    ok=any(s.startswith(done) for s in lines) and not any(s.startswith(('ELM STOP','SCRIPT ERROR','PROBE FAIL','ERROR:')) for s in lines)
    if stage=='ring':
        ok=ok and sum(s.startswith('PROBE CONTROL') for s in lines)==4
    print(stage,r.returncode,ok,flush=True)
    for s in lines:
        if s.startswith(('ELM STOP','ELM SITE','ELM BORG','ELM WALK','ELM RESLOT','SCRIPT ERROR','PROBE FAIL','ERROR')):
            print(s[:165],flush=True)
    if not ok or r.returncode:
        raise SystemExit(1)
