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

## Proved

Tested at `da70d91b` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Probe only.** Passing the instrumented run does not establish a repair. Resident identity and attempt are diagnostics. The unrelated rule control tests the wider suite only. It cannot prove the intermittent recognition failure is fixed.

**candidate · PASS · 71.09 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --folk
FOLK recognition 1010010007 body 2828370252474 attempt 0 at (-40.66127, 6.856813, -10.48904)
FOLK ok: known again: with the player in sight, Tobias Penrose (lorry driver) ran within 0.2 s (one who runs by nature), and it is on their card (["Ran from danger.", "Knew you again, and ran."]); Rhea Adeyemi (police clerk), who was never touched and was 141 m from the nearest wronged one, stood four metres from the player for 3 s and did neither (the wronged one had to be put back on the street 0 times for this)
FOLK: PASS
```

**negative control · FAIL · 73.23 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --folk --rule=base:gore=0
FOLK FAIL: four are wronged and remembered: Ruth Greaves (firefighter) is hit, Marek Keane (teacher) loses  (alive: true), Joan Larkin (shop assistant) loses  and cannot stand (alive: true), Otis Sallow (crane driver) is killed and their place stands empty (true); Zeke Barrow (police clerk), left alone 106 m off, is not remembered (true)
FOLK FAIL: back after 18 s away: Ruth Greaves (firefighter) and Marek Keane (teacher) were on their own street again 0 s after the player was (the same face: true), the second still without  and the card says so (["Hurt by you."]); the one who lost a leg stayed at home and the dead one stayed dead
FOLK: FAIL (2)
```

Trial diff

```diff
--- a/tools/folk.gd
+++ b/tools/folk.gd
@@ -530,2 +530,3 @@
             _put_me(hit_again.global_position + Vector3(3.5, 0.1, 0).rotated(Vector3.UP, attempt * 2.1))
+            print("FOLK recognition ", who_hit, " body ", hit_again.get_instance_id(), " attempt ", attempt, " at ", hit_again.global_position)
             began_knowing = Time.get_ticks_msec() / 1000.0
```

Next — red_popin.md.
