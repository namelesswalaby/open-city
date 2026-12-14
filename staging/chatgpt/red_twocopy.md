# twocopy | Who owns the remaining officer?

## Sweep evidence · 48416465

Expected `^RESULT: PASS` (sweep pattern). First failure or timeout below. Recorded duration 106 s.

```text
CHECK FAIL: ambient life removed when switched off (still about: ["officer at (-19.0, 5.0, 132.0)"]; 0 of the police's own on foot not counted)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
pwsh -NoProfile -File tools/test.ps1 -Godot godot -Port 24805
```

No prior pass in the retained full sweeps. Earliest observed red d7b3c7bc. The introduction is unbounded.

No bounded change interval for core/main.gd.

## Diagnosis

Shown. core/main.gd:4298–4306 exempts only strays and unit crew. The first failure lists an officer while the registered population is zero. Determine whether a detached NPC survived cleanup before adding any exemption. The same log contains independent aircraft and car audio failures.

## Builder proposal

```diff
--- a/core/main.gd
+++ b/core/main.gd
@@
+    for npc in still_about:
+        print("AMBIENT remaining ", npc.name, " owner ", npc.get_parent().name, " queued ", npc.is_queued_for_deletion(), " groups ", npc.get_groups())
```

Diagnostic insertion before line 4306. Ownership, teardown order and remaining subchecks unresolved. No name-only exemption.

## Proved

Tested at `9c3e781f` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Refuted as a sufficient fix.** The candidate failed. The ownership print changes no cleanup behavior. A body outside the crew and stray lists needs a lifecycle trace. This test also has independent subchecks.

**candidate · FAIL · 109.99 s**

```text
$ pwsh -NoProfile -File tools/test.ps1 -Godot godot -Port 26861
CHECK FAIL: ambient life removed when switched off (still about: ["officer at (-19.0, 5.0, 131.0)"]; 0 of the police's own on foot not counted)
CHECK FAIL: aircraft are vehicles whose file has "flight": the light aircraft is built with 3 wheels on the ground, 5 moving parts (propeller, elevator, rudder, two ailerons), 1 blades that become a blur, no damping but its own (0.00), a camera 13 m behind and no radio; its engine is a sound set of its own with no gears (revs [2427, 2700, 750] at full throttle standing, at speed, and shut; the car set is still first: base:armored_truck); there are keys for the stick; 3 stand at each hangar block; the instruments ar
CHECK FAIL: car sounds are files in a mod: 12 set, engine, tyre and horn loops and 3 crashes read in 13 ms; over a run up to speed and back the gearbox changes up 3 times, the revs falling each time (3515 to 2164, 3585 to 2489, 3605 to 2736), stay between idle and the red line, and come back to first at idle; knocks of 3.6, 9 and 20 m/s pick crash sounds [0, 1, 2]
CHECK FAIL: a driven car is heard: its engine is playing at 3828 rpm (idle 850) in gear 1, pitch 1.28, after two seconds with its foot down; its horn sounds for the moment the game asks and stops; a knock plays the light crash once ({ "car": "sedan2", "strength": 4.0, "sound": 0, "of": 3 }, 1 heard of 2 sent together); a parked car is silent; and the host hears a guest's horn, which stops when the guest gets out (2 cars heard at once)
CHECK FAIL: every gun is a model from its mod, low poly (the biggest 184 triangles), held in the figure's hand with a pose from data; a player says where its muzzle is
CHECK FAIL: a crash strips the nose in order (bumper, then lamps) and leaves the rest alone
RESULT: FAIL
```

**original · FAIL · 113.65 s**

```text
$ pwsh -NoProfile -File tools/test.ps1 -Godot godot -Port 26861
CHECK FAIL: ambient life removed when switched off (still about: ["officer at (-19.0, 5.0, 132.0)"]; 0 of the police's own on foot not counted)
CHECK FAIL: aircraft are vehicles whose file has "flight": the light aircraft is built with 3 wheels on the ground, 5 moving parts (propeller, elevator, rudder, two ailerons), 1 blades that become a blur, no damping but its own (0.00), a camera 13 m behind and no radio; its engine is a sound set of its own with no gears (revs [2427, 2700, 750] at full throttle standing, at speed, and shut; the car set is still first: base:armored_truck); there are keys for the stick; 3 stand at each hangar block; the instruments ar
CHECK FAIL: car sounds are files in a mod: 12 set, engine, tyre and horn loops and 3 crashes read in 12 ms; over a run up to speed and back the gearbox changes up 3 times, the revs falling each time (3515 to 2164, 3585 to 2489, 3605 to 2736), stay between idle and the red line, and come back to first at idle; knocks of 3.6, 9 and 20 m/s pick crash sounds [0, 1, 2]
CHECK FAIL: a driven car is heard: its engine is playing at 3828 rpm (idle 850) in gear 1, pitch 1.28, after two seconds with its foot down; its horn sounds for the moment the game asks and stops; a knock plays the light crash once ({ "car": "sedan2", "strength": 4.0, "sound": 0, "of": 3 }, 1 heard of 2 sent together); a parked car is silent; and the host hears a guest's horn, which stops when the guest gets out (2 cars heard at once)
CHECK FAIL: every gun is a model from its mod, low poly (the biggest 184 triangles), held in the figure's hand with a pose from data; a player says where its muzzle is
CHECK FAIL: a crash strips the nose in order (bumper, then lamps) and leaves the rest alone
RESULT: FAIL
```

Trial diff

```diff
--- a/core/main.gd
+++ b/core/main.gd
@@ -4320,2 +4320,4 @@
     var still_about: Array = get_tree().get_nodes_in_group("npcs").filter(func(n): return not n.freeze and n != combat_test.get("limp_body") and n != combat_test.get("blown") and n != combat_test.get("witness") and not combat_test.get("put_out_all", []).has(n) and not officers.has(n))
+    for npc in still_about:
+        print("AMBIENT remaining ", npc.name, " parent ", npc.get_parent().name, " queued ", npc.is_queued_for_deletion(), " groups ", npc.get_groups())
     _check("ambient life removed when switched off (still about: %s; %d of the police's own on foot not counted)" % [still_about.map(func(n): return "%s at %s" % [n.name, n.global_position.round()]), officers.size()], still_about.is_empty())     # (the test's own limp body aside, and the driver put out of a car: someone on foot whom the rule does not count)
```

Next — red_ways_region.md.
