# folk | Why can recognition remain infinite?

## Flaky · 48416465

Expected `^FOLK: PASS` (sweep pattern). First run and repeat at the same commit below. Recorded duration 100 s.

```text
FOLK FAIL: known again: with the player in sight, Omar Nakata (shop assistant) nothing within inf s (one who runs by nature), and it is on their card ([]); Mina Arkwright (police clerk), who was never touched and was 164 m from the nearest wronged one, stood four metres from the player for 3 s and did neither (the wronged one had to be put back on the street 1 times for this)
FOLK: PASS
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24889 --host --folk
```

Last earlier green sweep 4329f534, first mixed result 48416465.

Changes to tools/folk.gd in that interval — none.

## Diagnosis

The failed run restored the resident once. tools/folk.gd:523–533 reacquires by resident number, then chooses a fixed radial offset without proving visibility. A replacement body can move or disappear during the window. Log both identity and placement for each attempt. Preserve the calm control and eight-second criterion.

## Builder proposal

```diff
--- a/tools/folk.gd
+++ b/tools/folk.gd
@@
+            print("FOLK recognition ", who_hit, " body ", hit_again.get_instance_id(), " attempt ", attempt, " at ", hit_again.global_position)
             began_knowing = Time.get_ticks_msec() / 1000.0
```

Hypothesis. Occlusion, body turnover and motion during the attempt unmeasured.

Next — red_popin.md.
