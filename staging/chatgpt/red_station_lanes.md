# station_lanes | Which station intrudes into a traffic lane?

## Sweep evidence · 48416465

Expected `^STATION_LANES: PASS` (sweep pattern). First failure or timeout below. Recorded duration 37 s.

```text
STATION_LANES megacorp_tower_north (scene res://mods/base/blocks/megacorp_tower_station.tscn, at -369.0, -470.0): FAILED. IN THE ROAD: 7.00 m into a street between squares's carriageway, -0.05 m over its top, at (-361.1, -450.0) (the station's x -7.9, z -20.0); 960 faces, 40 road stretches near
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=25091 --host --station-lanes --map=base:region
```

Last earlier green sweep e6b6cc4e, first red 72016c26.

Changes to mods/base/maps/region.json in that interval — 72afff2b.

## Diagnosis

Shown. tools/station_lanes.gd:203 finds a face at (−361.1,−450.0), seven metres into the street. The regional megacorp_wendwater run index 7 puts the station at z −470 and the stair extends 20 m south. Test a northward translation along the straight segment, retaining line order between −451.43 and −489.85. Match the paired stair, portals and junction collider.

## Builder proposal

```diff
--- a/mods/base/maps/region.json
+++ b/mods/base/maps/region.json
@@
-[-369.0, -470.0, 0.75]
+[-369.0, -478.0, 0.75]
```

Coordinate hunk only. Eight metres allows one metre beyond the reported overlap. Opposite stair and hall fit unmeasured. Require station_lanes, junctionsolid and station before acceptance.

## Proved

Tested at `3c5beb24` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Positive and negative results observed.** The trial translation removes the sampled road overlap. This is evidence for a planning option. Opposite stair, train alignment, hall fit and neighboring junction support still need independent verification.

**candidate · PASS · 33.43 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --station-lanes --map=base:region
STATION_LANES megacorp_tower_north (scene res://mods/base/blocks/megacorp_tower_station.tscn, at -369.0, -478.0): ok. clear: 960 faces, 39 road stretches within 160 m; the nearest of it in a car's band comes 0.10 m from a carriageway's edge
STATION_LANES: PASS
```

**original · FAIL · 34.22 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --station-lanes --map=base:region
STATION_LANES megacorp_tower_north (scene res://mods/base/blocks/megacorp_tower_station.tscn, at -369.0, -470.0): FAILED. IN THE ROAD: 7.00 m into a street between squares's carriageway, -0.05 m over its top, at (-361.1, -450.0) (the station's x -7.9, z -20.0); 960 faces, 40 road stretches near
STATION_LANES: FAIL: megacorp_tower_north
```

Trial diff

```diff
--- a/mods/base/maps/region.json
+++ b/mods/base/maps/region.json
@@ megacorp_wendwater run index 7 @@
-[-369.0,-470.0,0.75]
+[-369.0,-478.0,0.75]
```

Next — red_tighten.md.
