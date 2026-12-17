"""Run from the root with the probe script beside its scene in .test/dec17."""
from pathlib import Path
import subprocess as sp,sys,tempfile,time,os,secrets
d=Path('.test/dec17').resolve()
port=str(27000+secrets.randbelow(1200))
def run(role):
    sp.run([sys.executable,'tools/godot_running.py','gate'],check=True)
    logfile=d/(role+'.log')
    home=tempfile.mkdtemp(dir=d,prefix=role+'.')
    switches=['--headless'] if role=='host' else ['--windowed','--resolution','1920x1080']
    cmd=['godot','--path','.',*switches,'--quit-after','60000','res://.test/dec17/probe.tscn','--','--port='+port,'--map=base:region','--time=12','--weather=clear','--seed=716','--join=127.0.0.1' if role=='guest' else '--'+role]
    with logfile.open('wb') as out:
        return sp.Popen(cmd,stdout=out,stderr=sp.STDOUT,env=dict(os.environ,HOME=home,CFFIXED_USER_HOME=home)),logfile
def wait(p,log,until,timeout):
    start=time.monotonic()
    while time.monotonic()-start<timeout:
        r=log.read_text(errors='replace')
        if 'SCRIPT ERROR' in r or 'PROBE FAIL' in r:
            raise RuntimeError(log.name+' '+r[-400:])
        if until in r:
            return
        if p.poll()!=None:
            raise RuntimeError(log.name+' quit without '+until)
        time.sleep(1)
    raise TimeoutError(log.name+' '+until)
started=[]
try:
    roles = sys.argv[1:] or ['solo','host','guest']
    if roles not in (['solo'], ['host','guest'], ['solo','host','guest']):
        raise SystemExit('Use no arguments, solo, or host guest')
    for role in roles:
        p,log=run(role)
        started.append(p)
        wait(p,log,'PROBE READY',180)
        print('Ready',role,flush=True)
        if role!='host':
            wait(p,log,'PROBE DONE',375)
            if p.wait(timeout=40)!=0:
                raise RuntimeError(role+' shutdown')
            print('Done',role,flush=True)
    for p in started:
        print('Exit',p.wait(timeout=30),flush=True)
finally:
    for p in started:
        if p.poll() is None:
            p.terminate()
            p.wait(timeout=20)
