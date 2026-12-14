# perimeter | How did the edge wake while the host was inland?

## Flaky · c7717c3c

At 48416465 the recorded verdict was PASS. The next sweep covered idle bake work (b4ece29e) and bus behaviour (c7717c3c). Expected `^PERIMETER guest: PASS`. First run 189 s, repeat 187 s. Neither run isolates a particular commit.

```text
PERIMETER FAIL: A1 at the spawn (2409 m from the edge) nothing stands and nothing runs: awake true, 8 steps awake of 120, 4 made
PERIMETER guest: PASS
PERIMETER: PASS
```

Replay from a diagnostic clone with a 299 s process-group deadline. The times above are archived sweep times.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --perimeter --map=base:region &
sleep 3
godot --headless --path "$PWD" -- --port=26861 --join=127.0.0.1 --perimeter --map=base:region
wait
```

## Diagnosis

A1 measured the local player 2,409 m from the edge, but also eight awake ticks in 120 and four builds. tools/perimeter.gd:76 compares local distance with global counters. mods/base/scripts/perimeter.gd:85–96 checks every player and applies an extra margin while awake. A transient second player position could explain it. Record the triggering position and effective distance at each wake before changing spawn or resetting counters. The triggering peer is unmeasured.

Proposed diagnostic only. Source anchor verified at b3c801d2. The diagnostic has not been run. The paired outputs are from the archived sweep logs and their again directory.

## Builder proposal

```diff
--- a/mods/base/scripts/perimeter.gd
+++ b/mods/base/scripts/perimeter.gd
@@ 89 @@
             if edge_dist(p.global_position) <= near:
+                if not awake:
+                    print("PERIMETER wake at ", p.global_position, " distance ", edge_dist(p.global_position), " threshold ", near)
```

Next item is `playinfo`.
