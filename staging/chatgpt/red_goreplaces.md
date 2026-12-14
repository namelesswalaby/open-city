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

Next — red_helland.md.
