# Which motorway lane does a named ramp join use? Items 707, 713 and 660

**The shared helper projects the innermost lane.** The six-lane exit and entrance in the existing ramp test each miss the intended outer-lane projection by 6.811 m. Before routing ambient traffic through the helper, change its motorway lane index to zero and add a lane check to the ramp test. The old route verdicts only show that the car reaches its pin.

## Measured on Windows

Godot 4.7.2 at d7dff636f. A headless probe called the real City, Ways, Ambient and ramp_join fixture. The fixture reported two joins and no setup faults. Both motorway ends should return 10.459 m perpendicular to their join. The two measurements follow.

```text
JOIN713 ramp_off is_join=true is_way=false lane0=10.75 inner=3.75 ambient=3.5 actual=3.648511916399 projected_outer=10.4590674936771 diff=6.81055557727814
JOIN713 ramp_on is_join=true is_way=false lane0=10.75 inner=3.75 ambient=3.5 actual=3.648511916399 projected_outer=10.4590674936771 diff=6.81055557727814
```

The first diagnostic attempted to load the city before its Net autoload existed and timed out. Deferring setup to the next idle step let the probe run in 4.24 s. The comparison below ran in 4.25 s. No game code was edited.

## Where it starts

The first affected revision is d549114fb, which introduced the helper. There is no earlier passing version of this feature. At core/ways.gd:833 the lane numbering starts at the kerb. At line 359 the caller subtracts one from the lane count and therefore selects the median lane. On a six-lane motorway with a 4 m median and 3.5 m lanes the three centres are 10.75, 7.25 and 3.75 m from the centre line. The tool's join advances 60 m while moving sideways 14.25 m. Projecting the outer centre onto the join's perpendicular gives 10.75 × 60 / hypot(60, 14.25).

```diff
--- a/core/ways.gd
+++ b/core/ways.gd
@@ -359 +359 @@
-	var at_motor := Vector2(-md.y, md.x).dot(across) * lane_offset(mw, lanes_each_way(mw) - 1)
+	var at_motor := Vector2(-md.y, md.x).dot(across) * lane_offset(mw, 0)
```

The existing code missed 48 of 80 scalar comparisons. The proposed line, compiled in memory, missed zero. Each row below covers both sides, exit and entrance, and five positions. Only the original six-lane case uses the fixture's intended motorway width. The other widths isolate indexing and keep the fixture coordinates fixed.

| Total lanes | Original mismatches | Peak error in metres | Candidate mismatches |
|---|---:|---:|---:|
| 2 | 0/20 | 0 | 0/20 |
| 4 | 16/20 | 3.405 | 0/20 |
| 6 | 16/20 | 6.811 | 0/20 |
| 8 | 16/20 | 10.216 | 0/20 |

## What remains

Self-drive uses the helper on a join, but it normally selects the middle lane on a three-lane carriageway (core/self_drive.gd:176–183). Ambient traffic still falls back to a fixed 3.5 m on these links (mods/base/scripts/ambient.gd:2030–2032). Changing this one line cannot by itself give either system a smooth approach or a safe merge. Check the driven path before and after each join, clearance to rails and approach to moving traffic. No driving with the candidate, production east-end geometry or merge behaviour measured here.

## Reproduce the comparison

In a disposable clone at the tested revision, put the following in `.test/lane713c.gd`. Use fresh user data and a 65 s timeout. Run `godot --headless --path . -s .test/lane713c.gd -- --diag713 --bake-dir=isolated-probe`. The guard expects the original bug and a clean candidate. For a permanent regression test, assert the expected projection directly on the landed code.

```gdscript
extends SceneTree

func _init() -> void:
	start.call_deferred()

func start() -> void:
	var path := "res://core/ways.gd"
	var before := FileAccess.get_file_as_string(path)
	var after := before.replace("lane_offset(mw, lanes_each_way(mw) - 1)", "lane_offset(mw, 0)")
	var patch := GDScript.new()
	patch.source_code = after
	if before == after or patch.reload() != OK:
		quit(2)
		return
	var errors := 0
	for mode in ["stock","candidate"]:
		var cls = load(path) if mode == "stock" else patch
		for side in ["right","left"]:
			for lanes in [2,4,6,8]:
				var count := 0
				var wrong := 0
				var peak := 0.0
				var city = load("res://core/city.gd").new()
				var w = cls.new()
				city.ways = w
				city.map = load("res://tools/ramp_join.gd").made_map({})
				var defs = city.map["ways"]
				defs[0]["lanes"] = lanes
				if side == "left":
					defs[0]["run"].reverse()
					for way in defs:
						for j in way.get("joins",[]):
							j["place"] = defs[0]["run"].size()-1-j["place"]
							j["side"] = "left"
				w.setup(city,defs)
				if w.joins.size()!=2 or not w.faults.is_empty():
					print("JOIN713 setup failed ",w.faults)
					quit(3)
					return
				for j in w.joins.values():
					var mw = w.list[j.onto]
					var a = j.from
					var b = j.to
					var ramp = w.list[j.way]
					var leaving: bool = b == ramp["keys"][0]
					var d: Vector2 = (w.flat(b)-w.flat(a)).normalized()
					var outer: float = 2.0 + (lanes * 0.5 - 0.5) * 3.5
					for t in [0.0,0.25,0.5,0.75,1.0]:
						var got: float = w.join_lane(a,b,t)
						var expected: float = outer * d.x * (1.0-t if leaving else t)
						peak = maxf(peak,absf(expected-got))
						count += 1
						if absf(expected-got)>0.001:
							wrong += 1
				print("JOIN713 ",mode," ",side," lanes=",lanes," wrong=",wrong,"/",count," max_m=",snappedf(peak,0.001))
				if count!=10 or wrong!=(8 if mode=="stock" and lanes>2 else 0):
					errors+=1
				city.free()
	print("JOIN713 guard errors=",errors)
	quit(errors)
```
