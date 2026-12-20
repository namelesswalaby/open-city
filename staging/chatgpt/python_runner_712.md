# Where should the Windows runner resolve python3? Item 712

**Use the running interpreter in `tools/sweep.py:program` before looking on PATH.** Both launchers call this function on the host command, at `tools/check.py:91` and `tools/sweep.py:254`. Passing a program named python3 through unchanged also lets a nonworking Windows alias win. Resolving at launch time preserves the raw argument lists expected by the existing self-tests at lines 622–626.

Windows 586 at ae1b990c9 records “Python was not found” on mod, broken_mods and worldkeeps. Those checks should reach their own verdicts. The resolver dates to 4ecc29dba. A last working Windows python3 installation or first failing revision is unknown. The delayed guest in #711 remains a separate issue.

## Candidate and targeted check

This diff was applied in memory to the imported resolver at 6ce912d96. Check applicability with `git apply --check --unidiff-zero`. It deliberately handles only the exact command python3. It also affects non-core commands with that name. Check third-party dependencies in the calling environment on both machines.

```diff
--- a/tools/sweep.py
+++ b/tools/sweep.py
@@ -110,0 +111,2 @@
+    if argv and argv[0] == "python3" and sys.executable:
+        return [sys.executable, *argv[1:]]
```

Windows, 1.22 s for `python -B .test/resolve712.py` with the script below. The two PATH outcomes are simulated. The child was real and time limited. Each of 94 scripts was expanded normally and with its deliberate faults for both outcomes. The ten other controls include explicit paths, pwsh and an empty argument list.

```text
commands 94 core ['broken_mods', 'mod', 'worldkeeps']
lookup absent old fallback candidate same interpreter True
lookup alias/python3 old alias candidate same interpreter True
forced missing exits 127 0 ['two words', '--break=horn']
passed 376 script argument comparisons and 10 unchanged controls
```

This isolates command resolution. The Mac check and the full game checks still require builder verification. A zero exit from this fixture says nothing about the games launched by the three scripts.

```python
import os,sys,inspect,subprocess,shutil
from unittest.mock import patch
sys.path.insert(0,"tools")
import sweep
pre=inspect.getsource(sweep.program)
key='    if not argv or "/" in argv[0] or shutil.which(argv[0]):'
assert pre.count(key)==1
fixed=pre.replace(key,'    if argv and argv[0] == "python3" and sys.executable:\n        return [sys.executable, *argv[1:]]\n'+key)
ns=vars(sweep).copy()
exec(fixed,ns)
new=ns["program"]
checks=sweep.load_checks("tools/sweep.json")
py=[c for c in checks if c.get("cmd",[""])[0]=="python3"]
core=sorted(c['name'] for c in py if c.get("core"))
print("commands",len(py),"core",core)
assert core==["broken_mods","mod","worldkeeps"]
for result in [None,"alias/python3"]:
    with patch.object(shutil,"which",return_value=result):
        for c in py:
            for broken in [False,True]:
                host,guest=sweep.command(c,"isolated check",24965,"godot with space",broken)
                original=host.copy()
                assert guest is None
                resolved=new(host,dirs=())
                assert host==original and resolved==[sys.executable,*original[1:]]
        for args in [[],["pwsh","-File","x.ps1"],["python","a.py"],["/abs/python3","a.py"],["other","python3"]]:
            assert new(args,dirs=())==sweep.program(args,dirs=())
        old=sweep.program(["python3","-V"],dirs=())
        print("lookup",result or "absent","old", "alias" if old[0]=="python3" else "fallback","candidate same interpreter",new(["python3","-V"])[0]==sys.executable)
with patch.object(shutil,"which",return_value=None):
    args=["python3","-c","import sys;print(sys.argv[1:])","two words","--break=horn"]
    a=subprocess.run(sweep.program(args,dirs=()),capture_output=True,text=True,timeout=8)
    b=subprocess.run(new(args,dirs=()),capture_output=True,text=True,timeout=8)
    print("forced missing exits",a.returncode,b.returncode,b.stdout.strip())
    assert a.returncode==127 and b.returncode==0 and b.stdout.strip()=="['two words', '--break=horn']"
print("passed",4*len(py),"script argument comparisons and 10 unchanged controls")
```
