# Can a committed game change silently reuse a build number? Item 700

**Yes.** At 3e0cc1a75, the Windows checkout passed the current check for d59682701. That commit added a configurable base rule and changed its runtime listener. Iteration 729 has no Version line. Both its parent and its own project file display 0.1.726. A committed check should flag this while still passing Windows 577, which changed only the sound check and log.

```text
519c25b42 0.1.726 current=PASS strict=PASS
3126a1659 0.1.726 current=PASS strict=PASS
d59682701 0.1.726 current=PASS strict=missing or mismatched entry
7e33f533b 0.1.726 current=PASS strict=PASS
```

## Evidence and scope

The first two commits change tests and the fourth documents a bench recording. The third is the first runtime change I found in core or the mods since the migration at d02b4c940, excluding a README. These are individual parent-to-child checks. A later documentation commit passing its own check cannot clear the earlier failure. Review every intervening build from the last validated baseline before packing.

In `tools/version_check.py`, `newest()` skips unlabeled entries. The sole label among these entries is the migration. `problem()` intentionally accepts that label, the next build, or the next stage at zero. It also accepts a matched pair of skipped numbers because it sees no parent. `tools/ui.gd:355` permits the same in-progress advances. I checked the UI source only. The existing self-test passed and its --break control failed as intended.

## Smallest separate comparison

Keep the existing loose preview and export path. Add a committed comparison taking the parent label, the candidate project label, the **new entry alone**, an independently determined game-change flag and explicit evidence for any approved stage change. Do not infer permission from the candidate number. The following addition was run in the offline fixture using the imported parser. Here it is shown in module scope.

```diff
--- a/tools/version_check.py
+++ b/tools/version_check.py
@@ -71,1 +71,19 @@
+def committed(previous, displayed, entry, game, stage_approved=False):
+    old, cur = parse(previous), parse(displayed)
+    if old is None or cur is None:
+        return "malformed label"
+    lines = [line for line in entry.splitlines() if line.startswith("**Version.**")]
+    if len(lines) > 1:
+        return "duplicate version lines"
+    if (game or lines) and (not lines or newest(entry) != displayed):
+        return "missing or mismatched entry"
+    if not game:
+        return "" if old == cur else "changed without game change"
+    if cur == (old[0], old[1] + 1):
+        return ""
+    if stage_approved and cur == (old[0] + 1, 0):
+        return ""
+    return "wrong build or unapproved stage change"
+
+
 def selftest():
```

Classify the actual diff, including deletions. Treat a mixed tests and gameplay change as gameplay. A README under mods is documentation. Flag ambiguous paths for review. Keep the two heading sequences independent. Do not apply the migration exception again. No version was assigned here.

## Offline fixture

`python -B .test/diag700.py` from the root with the block below saved at that path. Windows, 8.56 seconds. Runs against local history and in-memory text. Both heading styles were exercised on Windows. No Mac execution, automated diff classifier, multi-entry commit parser, UI run or release integration was tested. The labels and classifications of these four commits were checked manually. The previous approved stage and authorizations must come from a trusted source.

```text
Iteration 14 strict expectations met; current accepted 8 invalid: stale, missing, ahead, skip, stage missing, stage unapproved, test bump, double
Windows 14 strict expectations met; current accepted 8 invalid: stale, missing, ahead, skip, stage missing, stage unapproved, test bump, double
```

```python
import sys, re, subprocess, time
sys.path.insert(0, "tools")
import version_check as v
start = time.monotonic()

def committed(previous, displayed, entry, game, stage_approved=False):
    old, cur = v.parse(previous), v.parse(displayed)
    if old is None or cur is None:
        return "malformed label"
    lines = [line for line in entry.splitlines() if line.startswith("**Version.**")]
    if len(lines) > 1:
        return "duplicate version lines"
    if (game or lines) and (not lines or v.newest(entry) != displayed):
        return "missing or mismatched entry"
    if not game:
        return "" if old == cur else "changed without game change"
    if cur == (old[0], old[1] + 1):
        return ""
    if stage_approved and cur == (old[0] + 1, 0):
        return ""
    return "wrong build or unapproved stage change"

def git(*args):
    return subprocess.check_output(["git", *args]).decode("utf-8")
def state(rev):
    txt = git("show",rev+":DEVLOG.md")
    display = re.search(r'^config/version="([^"]*)"',git("show",rev+":project.godot"),re.M)[1]
    return txt,display
def fixture(prior,display,entry,game,approved,expected):
    result = committed(prior,display,entry,game,approved)
    assert bool(result) != expected, (prior,display,entry,result)
    return result or "PASS"

for rev,game in [("519c25b42",False),("3126a1659",False),("d59682701",True),("7e33f533b",False)]:
    old,prev = state(rev+"^")
    new,display = state(rev)
    starts = [m for m in re.finditer(r"^## (Iteration|Windows) \d+ \(.*$",new,re.M) if m[0] not in old]
    assert len(starts) == 1
    entry = new[starts[0].start():].split("\n## ",1)[0]
    print(rev,display, "current="+(v.problem(display,new) or "PASS"),"strict="+fixture(prev,display,entry,game,False,not game))

cases = [
    ("test",False,"0.1.726","",False,True),
    ("stale",True,"0.1.726","0.1.726",False,False),
    ("missing",True,"0.1.726","",False,False),
    ("ahead",True,"0.1.727","",False,False),
    ("mismatch",True,"0.1.727","0.1.728",False,False),
    ("skip",True,"0.1.729","0.1.729",False,False),
    ("stage missing",True,"0.2.0","",True,False),
    ("stage unapproved",True,"0.2.0","0.2.0",False,False),
    ("stage approved",True,"0.2.0","0.2.0",True,True),
    ("advance",True,"0.1.727","0.1.727",False,True),
    ("test bump",False,"0.1.727","0.1.727",False,False),
    ("malformed",True,"0.1.0727","0.1.0727",False,False),
    ("double",True,"0.1.727","0.1.727\n**Version.** 0.1.727",False,False),
    ("thousand",True,"0.1.1000","0.1.1000",False,True)]
for lane in ["Iteration","Windows"]:
    misses=[]
    for name,game,display,record,approved,expected in cases:
        prev = "0.1.999" if name == "thousand" else "0.1.726"
        hist = "## Iteration 727 (date)\n**Version.** "+prev+"\n"
        entry = "## "+lane+" 999 (date)\n"+("**Version.** "+record if record else "")
        fixture(prev,display,entry,game,approved,expected)
        if not expected and not v.problem(display,hist+entry):
            misses.append(name)
    print(lane,len(cases),"strict expectations met; current accepted",len(misses),"invalid:",", ".join(misses))
print("seconds",round(time.monotonic()-start,2))
```

Next check is whether leaving to the title changes a kept world in item 688.
