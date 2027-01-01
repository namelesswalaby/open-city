extends RefCounted
## What makes a walk a walk and not a machine's: a body is always falling a little, and always being caught (Linear NAM-14). Numbers
## only, for core/human_rig.gd: where the weight is while somebody stands, how unevenly the feet land, how a mood is carried.
## The numbers are "gait" in the figure's file (mods/base/figures/person.json; mods/base/animations/README.md says what each means).

## A number from -1 to 1 that belongs to step or stretch of time `n` of the person `own`: the same whenever it is asked for.
static func luck(own: int, n: int, what := 0) -> float:
	var h := (own * 73856093) ^ (n * 19349663) ^ (what * 83492791)
	h = (h ^ (h >> 13)) * 1274126177
	return float((h ^ (h >> 16)) & 0xffff) / 32767.5 - 1.0


## Where the weight is, `t` seconds on, from -1 (the right leg) to 1 (the left). People hold nearly still and then change, at no fixed
## beat: a shift to the other leg that stays, or a fidget that comes back. `every`: the seconds in which there is one chance in two of it.
static func weight(row: Dictionary, own: int, t: float) -> float:
	var every := float(row.get("every", 10.0))
	var n := floori(t / every)
	var now := _leg(row, own, n)
	var before := _leg(row, own, n - 1)
	var begins := (0.5 + 0.4 * luck(own, n, 1)) * (every - 3.0)
	var on := t - n * every - begins
	var out := before
	if on > 0.0:
		# They go a little too far and are caught.
		var x := on / float(row.get("takes", 1.1))
		out = lerpf(now, before, exp(-3.2 * x) * cos(3.0 * x)) if x < 2.6 else now
		if now == before and luck(own, n, 2) > 0.2:
			out += 0.4 * signf(luck(own, n, 3)) * sin(PI * clampf(on / 1.6, 0.0, 1.0)) ** 2.0
	return out + float(row.get("quiet", 0.07)) * (sin(t * 1.71 + own) + sin(t * 2.83 + own * 0.7) + 0.6 * sin(t * 4.37 + own * 1.9)) / 2.6


static func _leg(row: Dictionary, own: int, n: int) -> float:
	for back in 8:
		if luck(own, n - back, 4) > 0.0:             # (a change came then)
			return signf(luck(own, n - back, 5)) * (0.75 + 0.25 * luck(own, n - back, 6))
	return 0.6 * signf(luck(own, 0, 5))


## How far to the side of its line the step `n` lands, as a share of "uneven": mostly small, now and then one that has to be caught.
static func landing(own: int, n: int) -> float:
	return luck(own, n, 7) * (2.0 if luck(own, n, 8) > 0.88 else 0.8)
