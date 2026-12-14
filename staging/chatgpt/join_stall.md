# Join stall | What remains in the first active frame?

Expected smooth entry. No threshold failure line or passing range was recorded. Historical local timetable candidate on the b35da01f package baseline, instrumented outside the repository. Replaying the two traces took 0.055 s from the review workspace.

```sh
python3 -B Mac-test/Multiplayer/account.py
first 567634 {'bake_ahead': 143161, 'place_sound': 16530, 'trains': 90766, 'people': 235871, 'city': 8998, 'entity_setup': 44183, 'other': 28125}
second 545323 {'bake_ahead': 140566, 'place_sound': 13405, 'trains': 88345, 'people': 228025, 'city': 6611, 'entity_setup': 42295, 'other': 26076}
```

Numbers are microseconds. The raw first trace contains `CENSUS 4900 2942 2447 230408`. The local traces are outside the clone. Current source inspected at 4f398c0a. Only b4ece29e changed either target since b35da01f, chunking model hashes during stamping.

## Residents · shown

At mods/base/scripts/people.gd:94–124, map learning and enumeration together take about 5.4 ms in run one. Describing 4,900 people and indexing distinct home, work and evening cells costs 230.4 and 222.5 ms. Line 280 calls this before the authority check. Keep immediate map learning for names and cards. Split the guest index across physics ticks, with a synchronous completion path for consumers who need full membership. The host still completes in order before replacements at 360.

```diff
--- a/mods/base/scripts/people.gd
+++ b/mods/base/scripts/people.gd
@@
-func _census() -> bool:
+var pending_people: Array = []
+var next_person := 0
+
+func _index_people(limit: int) -> void:
+    var stop := mini(next_person + limit, pending_people.size())
+    while next_person < stop:
+        _haunt(pending_people[next_person])
+        next_person += 1
+    if next_person == pending_people.size():
+        pending_people = []
+        next_person = 0
+
+func _census() -> bool:
@@
-    for who in all:
-        _haunt(who)
+    pending_people = all
+    next_person = 0
+    if multiplayer.is_server():
+        _index_people(all.size())
@@
 func who_for(cell: Vector2i) -> int:
     if not _census():
         return 0
+    _index_people(pending_people.size())
@@
 func party_for(leader: int, cell: Vector2i, want_more: int) -> Array:
     if leader <= 0 or want_more <= 0 or not _census():
         return []
+    _index_people(pending_people.size())
@@
     _census()
     if not multiplayer.is_server():
+        _index_people(32)
         return
```

32 entries is a trial cap. Multiple physics ticks can share a frame. Measure cumulative indexing separately from census_ms after splitting. A guest membership request during warmup could still stall.

## Map · callback shown, internal split likely

The trace says play began at lists. core/bake_ahead.gd:238–240 runs two indivisible steps. Lines 114–140 gather cells, test road strips, sort around spawn, select junctions, then the next step checks one dear square. The 148.4 ms world phase occurred before this gap. No individual list or first-square timer exists. Move road scans into batches and stop advancing when lists finish. Keep idle() supplied with a complete every array, since line 282 rejects an empty one.

```diff
--- a/core/bake_ahead.gd
+++ b/core/bake_ahead.gd
@@
-                _make_lists()
+                if not _make_lists():
+                    return true
                 stage = "dear"
@@
-func _make_lists() -> void:
-    var seen: Dictionary = {}
-    for k: Vector2i in city.cells.keys():
-        seen[k] = true
+var scan_keys: Array = []
+var scan_at := 0
+var seen: Dictionary = {}
+
+func _make_lists() -> bool:
     var w = city.ways
+    if scan_at == 0:
+        seen = {}
+        for k: Vector2i in city.cells.keys():
+            seen[k] = true
+        scan_keys = w.in_cell.keys() if w != null else []
     if w != null:
-        for k: Vector2i in w.in_cell.keys():
+        var stop := mini(scan_at + 128, scan_keys.size())
+        while scan_at < stop:
+            var k: Vector2i = scan_keys[scan_at]
+            scan_at += 1
             if city.cell_at(k) != null and not w.strips(k).is_empty():
                 seen[k] = true
+        if scan_at < scan_keys.size():
+            return false
+    scan_keys = []
+    scan_at = 0
@@
     _ring_last = maxi(hi.x - lo.x, hi.y - lo.y) + 2
+    return true
@@
-            if stage == "world" or stage == "lists":
-                title_step(0)                 # (the world's part and the lists in the start's own loading, not in a frame of play)
-                title_step(0)
+        if stage == "world" or stage == "lists":
+            title_step(0)
```

The final sort and world step remain atomic. Time them independently. Compare ordered every, dear, haunt memberships, card names and worst frame on identical fast joins. Proposed hunks uncompiled. Current timing, early guest membership calls and cache parity not measured.

Next — join_version.md.
