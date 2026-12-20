# What does the committed version check do with no entry or a merge? Item 700 follow-up

**Five game changes still show 0.1.726.** At 79fa158a7, every commit touching core, mods or project.godot since d02b4c940 passed the current preview comparison. The five game changes and one mod README change below all reused the number. None added a version line in the new entry. Compare the entire range before packing. Do not infer the correct next version from the last commit alone.

| Commit | Change | Parent and child label | Offline result |
| --- | --- | --- | --- |
| d59682701 | Wake rule and listener | 0.1.726 | Missing version |
| d57d3b952 | Forecourt and ramp crossing data | 0.1.726 | Missing version |
| e9187a70a | Police helicopter figure and dispatch | 0.1.726 | Missing version |
| 45123052b | Rules and units | 0.1.726 | Missing version |
| ae1b990c9 | Three shop models | 0.1.726 | Missing version |
| 80996237f | README inside a mod | 0.1.726 | Missing version if counted as a game change |

## Three findings from Gemini’s Round 32

- **No entry.** The [original four-commit fixture](committed_version_700.md) asserted one new heading for each named sample. Applying that assumption to queue or status commits breaks the fixture. Compare heading keys by lane and number, allow zero new headings for unchanged non-game versions, and reject a missing entry for a game change. A changed label on an old entry, duplicate headings or multiple new headings need review. The original fixture was never installed as a gate.
- **Mod documentation.** The scan in `core/mod_loader.gd:240–257` includes Markdown and skips uid and import sidecars. At 80996237f the only changed path under mods was a README inside a directory with mod.json. If that mod and file are present, the content contributes to the fingerprint checked at join. The comparison reports different mods at lines 268–287. A rejected connection was not tested. CONTRIBUTING.md lines 459–466 leave a report's version unchanged. Flag the compatibility change separately until the builder settles how to classify shipped in-mod documentation. The last row intentionally exercises the stricter classification.
- **Merge.** 8ad4ab46a has two parents. It predates the migration. Use it only to test detection of a merge. The probe returns a review result before reading either parent's label. A builder must check parent histories and conflict-resolution edits separately. No automatic merge approval is proposed.

## Reproduce

Windows offline, 16.8 s for `python -B .test/history700.py` with the script below. List the path changes with `git log --format="%h" --name-only d02b4c940..79fa158a7 -- core mods project.godot`. I classified those paths manually. The new script replaces the single-heading assumption in the earlier diagnostic. It imports the existing parser and leaves the preview untouched. The only automatic advance in these fixtures is one build in the same stage. A stage advance needs separate authorization. This is independent of the runtime engine. No Mac, export, packaged mod file list or multiplayer run was checked.

```text
600037fb1 entries 0 0.1.726 0.1.726 preview pass committed pass
f1c1921a7 entries 0 0.1.726 0.1.726 preview pass committed pass
3126a1659 entries 1 0.1.726 0.1.726 preview pass committed pass
8ad4ab46a 2 review ancestry
80996237f entries 1 0.1.726 0.1.726 preview pass committed missing version
d59682701 entries 1 0.1.726 0.1.726 preview pass committed missing version
d57d3b952 entries 1 0.1.726 0.1.726 preview pass committed missing version
e9187a70a entries 1 0.1.726 0.1.726 preview pass committed missing version
45123052b entries 1 0.1.726 0.1.726 preview pass committed missing version
ae1b990c9 entries 1 0.1.726 0.1.726 preview pass committed missing version
16 fixtures passed, seconds 16.8
```

```python
import re, sys, subprocess, time
from pathlib import Path
sys.path.insert(0,"tools")
import version_check as v
t0=time.monotonic()
def git(*args):
    return subprocess.check_output(["git",*args]).decode("utf8")
def version(rev):
    return re.search(r'^config/version="([^"]*)"',git("show",rev+":project.godot"),re.M)[1]
def headings(doc):
    entry={}
    key=None
    for line in doc.splitlines():
        if line.startswith("## walaby's direction"): break
        m=v.HEAD.match(line)
        if m:
            key=m.groups()
            if key in entry: entry[key]=None
            else: entry[key]=[]
        elif line.startswith("## "): key=None
        elif key and entry[key] is not None and line.startswith("**Version.**"):
            entry[key].append(line)
    return entry
def judge(parents,prev,cur,old,new,game):
    if parents!=1: return "review ancestry"
    a,b=headings(old),headings(new)
    added=[k for k in b if k not in a]
    if any(a.get(k)!=b.get(k) for k in a) or any(b[k] is None for k in added) or len(added)>1:
        return "review entries"
    lines=b[added[0]] if added else []
    if not v.parse(prev) or not v.parse(cur): return "malformed"
    if game and not lines: return "missing version"
    if lines:
        m=v.LINE.match(lines[0])
        if len(lines)!=1 or not m or m[1]!=cur: return "bad version line"
    s,n=v.parse(prev)
    if game and v.parse(cur)!=(s,n+1): return "review advance"
    if not game and cur!=prev: return "unexpected bump"
    return "pass"
def check(rev,game,expect):
    parents=git("show","-s","--format=%P",rev).split()
    if len(parents)!=1:
        result=judge(len(parents),None,None,"","",game)
        print(rev,len(parents),result)
    else:
        prev=parents[0]
        paths=git("diff","--no-renames","--name-only",prev,rev).splitlines()
        old=git("show",prev+":DEVLOG.md")
        new=git("show",rev+":DEVLOG.md") if "DEVLOG.md" in paths else old
        diff=set(headings(new))-set(headings(old))
        a,b=version(prev),version(rev)
        result=judge(1,a,b,old,new,game)
        print(rev,"entries",len(diff),a,b,"preview",v.problem(b,new) or "pass","committed",result)
    assert result==expect,(rev,result)
check("600037fb1",False,"pass")
check("f1c1921a7",False,"pass")
check("3126a1659",False,"pass")
check("8ad4ab46a",False,"review ancestry")
check("80996237f",True,"missing version")
for rev in ["d59682701","d57d3b952","e9187a70a","45123052b","ae1b990c9"]:
    check(rev,True,"missing version")
for lane in ["Windows","Iteration"]:
    base="## "+lane+" 100 (day)\n**Version.** 0.1.726\n"
    item="## "+lane+" 101 (day)\n**Version.** 0.1.727\n"
    for new,game,cur,exp in [(base,False,"0.1.726","pass"),(base,True,"0.1.726","missing version"),(base+item,True,"0.1.727","pass"),(base+item+item,True,"0.1.727","review entries"),(base+item+item.replace("101","102"),True,"0.1.727","review entries"),(base+item.replace("101","100"),True,"0.1.727","review entries"),(base+item.replace("0.1.727","0.1.729"),True,"0.1.729","review advance"),(base+item,False,"0.1.727","unexpected bump")]:
        assert judge(1,"0.1.726",cur,base,new,game)==exp
print("16 fixtures passed, seconds",round(time.monotonic()-t0,2))
```
