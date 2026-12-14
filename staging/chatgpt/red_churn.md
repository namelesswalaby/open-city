# churn | Do departed guests still leave keys behind?

## Sweep evidence · c7717c3c

At 48416465 the recorded verdict was FAIL. Expected `^CHURN: PASS`. First run 352 s.

```text
CHECK FAIL: churn, K nothing keyed by a gone guest's id: Combat.hands_auto[1329736077], Combat.hands_auto[1750839547], Combat.hands_auto[1217112272]
```

The archive command below exceeds the five-minute budget. Use the reduced commands under Proved with a 299 s deadline. The times above are archived sweep times.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --churn --map=base:region --churn-joins=12 --churn-secs=300
```

## Diagnosis

K failed in both sweeps. The first failing key at c7717c3c is in the guest dictionary. Commit 4f2f02c2 added both missing erasures at core/combat.gd:263–264 after this sweep. The patch below already landed. The test scans keys at tools/churn.gd:768.

## Builder proposal

```diff
--- a/core/combat.gd
+++ b/core/combat.gd
@@
+        hands_auto.erase(info.id)
+        hands_chosen.erase(info.id)
```

## Proved

Tested at `d47506f2` in isolation with 299 s per run. Restored trial files.

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --churn --map=base:region --churn-joins=3 --churn-secs=60
reduced run 96.47 s
CHURN: FAIL (2) (3 guests in 78 s)
$ godot --headless --path "$PWD" -- --port=26861 --host --churn --map=base:region --churn-joins=3 --churn-secs=60 --churn-break=keep
retained key 129.42 s
CHURN: FAIL (6) (3 guests in 110 s)
```

```text
CHECK ok: churn, K nothing keyed by a gone guest's id: none
CHECK FAIL: churn, K nothing keyed by a gone guest's id: Combat._fall_of[2032274947], Combat._fall_of[657051830], Combat._fall_of[140860243], Combat._hands_shared[2032274947], Combat._hands_shared[657051830], Combat._hands_shared[140860243]
```

K passed on three departures and caught the keep mutation. This mutation leaves multiple kinds of state behind, so it cannot isolate the two erasures. Neither run was green overall. The small run gave insufficient samples for M (NaN), and S measured a 359 ms frame against a 250 ms limit. The control also retained all three bodies and logged an unknown peer. Full twelve-guest coverage remains unmeasured here.

Next item is `aboardleave`.
