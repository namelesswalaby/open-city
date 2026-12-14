# goreplaces | Which guest snapshot differs?

## Sweep evidence · 48416465

Expected `^GOREPLACES: PASS` (sweep pattern). First failure or timeout below. Recorded duration 66 s.

```text
GOREPLACES FAIL guest: sees each body as the host has it, parts off and loose (3 of 4)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
python3 tools/sweep.py run 4841646 --only=goreplaces --no-rerun
```

Last earlier green sweep c6508b46, first red 2a89394b.

Changes to tools/goreplaces.gd in that interval — none.

NPC changes in range include fa809248, 083141b8, 2cf51e26, 378089fe and 21e0ce50.

## Diagnosis

Shown. Standing, running and stairs match at zero distance. Water reports limp false, ragdoll shown false and 2.56 m offset despite matching part lists. tools/goreplaces.gd:265–278 counts a single answer. Compare snapshot age before changing the synchronizer.

## Builder proposal

```diff
--- a/tools/goreplaces.gd
+++ b/tools/goreplaces.gd
@@
+    var asked_at := Time.get_ticks_msec()
     _look.rpc_id(multiplayer.get_peers()[0], list)
@@
+    print("GOREPLACES report age ms ", Time.get_ticks_msec() - asked_at)
     _guest_asked += list.size()
```

Diagnostic only. Snapshot order versus water-specific divergence unresolved.

## Proved

Tested at `78ab2176` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Refuted as a sufficient fix.** The candidate failed. Timing the reply does not synchronize the two observations. The guest looks up by name then falls back to proximity. Compare stable IDs and capture simulation ticks at both ends before changing the tolerance.

**candidate · FAIL · 63.92 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --goreplaces ; guest after 3 s: godot --headless --path "$PWD" -- --port=26861 --join=127.0.0.1 --goreplaces
GOREPLACES report age ms 253
GOREPLACES report age ms 254
GOREPLACES report age ms 258
GOREPLACES report age ms 249
GOREPLACES guest saw water: lost [] (host []), shown [], parts hidden true, limp false, ragdoll shown false, 2.35 m from the host's place
GOREPLACES FAIL guest: sees each body as the host has it, parts off and loose (3 of 4)
GOREPLACES: FAIL (1)
```

**negative control · FAIL · 64.72 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --goreplaces --goreplaces-break ; guest after 3 s: godot --headless --path "$PWD" -- --port=26861 --join=127.0.0.1 --goreplaces
GOREPLACES FAIL standing: a shotgun from 2 m takes a part ([])
GOREPLACES FAIL running: a shotgun from 2 m takes a part ([])
GOREPLACES FAIL running: the body goes on 27.6 m past the hit (under 8)
GOREPLACES FAIL guest: sees each body as the host has it, parts off and loose (3 of 4)
GOREPLACES: FAIL (4)
```

Trial diff

```diff
--- a/tools/goreplaces.gd
+++ b/tools/goreplaces.gd
@@ -265,2 +265,3 @@
     _guest_report = null
+    var asked_at := Time.get_ticks_msec()
     _look.rpc_id(multiplayer.get_peers()[0], list)
@@ -270,2 +271,3 @@
         t += 0.25
+    print("GOREPLACES report age ms ", Time.get_ticks_msec() - asked_at)
     _guest_asked += list.size()
```

Next — red_helland.md.
