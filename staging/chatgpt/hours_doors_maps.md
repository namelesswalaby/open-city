# Do both sides of hours_doors select the same map?

**No.** Gemini flagged the mismatch in review 37. On Windows at 68b9fc377 I generated 192 host and guest command pairs with the real sweep loader and command builder. Only hours_doors differed, in both the regular and deliberate fault versions. Adding the guest's region argument in memory brought the mismatch count to zero. Forcing the guest to city brought both mismatches back.

## Why this matters

The check needs the pub in Stanehollow. The host selects base:region. The guest gets --hours=doors and a port but no map. Those arguments make plays_only() false, so the guest takes TEST_MAP_ID (base:city) in core/main.gd:64–65,130–137. tools/sweep.py:123 builds the two argument lists separately. The original 2ae418b16 already had the asymmetry. A last passing same-map revision is unknown.

A passing position comparison alone cannot certify matching maps. The guest records NPC positions and the host compares them by name within 2.5 m (tools/hours.gd:2235–2252,2468–2490). Neither check verifies the map ID. The manual command at line 2120 has the same omission.

## Proposed edit

```diff
--- a/tools/sweep.json
+++ b/tools/sweep.json
@@ -125 +125 @@
-    {"name": "hours_doors", "args": ["--host", "--hours=doors", "--map=base:region"], "guest": ["--hours=doors"], "pass": "^HOURS: PASS", "fail": "ERROR|Parse Error", "exit0": true, "secs": 300, "weight": 2, "break": ["--hours-door-random"]},
+    {"name": "hours_doors", "args": ["--host", "--hours=doors", "--map=base:region"], "guest": ["--hours=doors", "--map=base:region"], "pass": "^HOURS: PASS", "fail": "ERROR|Parse Error", "exit0": true, "secs": 300, "weight": 2, "break": ["--hours-door-random"]},
--- a/tools/hours.gd
+++ b/tools/hours.gd
@@ -2120 +2120 @@
-##     guest: -- --join=127.0.0.1 --hours=doors --port=N
+##     guest: -- --join=127.0.0.1 --hours=doors --map=base:region --port=N
```

## Reproduction

Run the following from the repository root with `python -B -` on standard input. The first line should be `192 []`. Actual output in 0.19 s follows in order of current, corrected and deliberately wrong guest. The two mutations exist only in memory.

```text
192 [('hours_doors', False), ('hours_doors', True)]
192 []
192 [('hours_doors', False), ('hours_doors', True)]
```

```python
import sys
sys.path.insert(0,'tools')
from sweep import command, load_checks
cases=load_checks("tools/sweep.json")
def conflicts():
    total=0
    bad=[]
    for c in cases:
        for broken in (False, True) if any(c.get(k) for k in ("break","guest_break","break_env")) else (False,):
            host, guest=command(c, ".", 12345, "godot", broken)
            if guest:
                total+=1
                maps=lambda a:[s for s in a if s.startswith(("--map=","--town="))]
                if maps(host)!=maps(guest):
                    bad.append((c["name"],broken))
    print(total, bad)
conflicts()
g=next(c["guest"] for c in cases if c["name"]=="hours_doors")
g.append("--map=base:region")
conflicts()
g[-1]="--map=base:city"
conflicts()
```

This compares explicit map and town switches in paired sweep commands. It cannot detect map changes inside a script, synthetic maps, or extra processes launched by a check itself. No frame timings or in-game outcomes measured. The builder should run hours_doors normally and with --hours-door-random, confirm MAP base:region on each side, and retain the existing checks and timeout.
