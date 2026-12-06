extends RefCounted
## The arithmetic of open country's land by rule: fields, hedges and woods (DEVLOG.md,
## "Windows 28", part 3, which is the definition; tools/check_scatter.py is the kept Python
## copy, and tools/land.gd shows the two give the same numbers). Whole-number hashing and
## plain arithmetic only, so every machine and the Python tools agree to the last digit:
## no sin, no RandomNumberGenerator, no Vector2 (its numbers are 32-bit).
## Used as `const Land := preload("res://core/land.gd")`; core/city.gd reads the map with it.


## Whole numbers in, 0 .. 2^32 - 1 out. (GDScript's int is 64 bits: no product here passes
## 2^59, and & on a negative number keeps the same low 32 bits as Python's.)
static func h32(a: int, b: int, c: int) -> int:
	var x := ((a * 73856093) ^ (b * 19349663) ^ (c * 83492791)) & 0xffffffff
	x = (((x >> 16) ^ x) * 0x45d9f3b) & 0xffffffff
	x = (((x >> 16) ^ x) * 0x45d9f3b) & 0xffffffff
	return (x >> 16) ^ x


## 0 <= unit < 1.
static func unit(a: int, b: int, c: int) -> float:
	return h32(a, b, c) / 4294967296.0


## floor(a / n) for whole numbers, rounding down on negative ones too (GDScript's int /
## rounds towards zero: -1 / 2 is 0, where the design wants -1).
static func down(a: int, n: int) -> int:
	return (a - posmod(a, n)) / n


## A band: [a, b] nothing below a, all of it from b up; [a, b, c, d] the same, then all of it
## until c and nothing from d. a equal to b is a sharp edge.
static func band(v: float, b: Array) -> float:
	var e: Array = b if b.size() >= 4 else [b[0], b[1], 1e18, 1e18]
	if v < float(e[0]) or v > float(e[3]):
		return 0.0
	var up := 1.0 if float(e[1]) <= float(e[0]) else minf(1.0, (v - float(e[0])) / (float(e[1]) - float(e[0])))
	var dn := 1.0 if float(e[3]) <= float(e[2]) else minf(1.0, (float(e[3]) - v) / (float(e[3]) - float(e[2])))
	return minf(up, dn)


## A patch's value at (x, z) in metres: 0 outside, 1 well inside. S is the country's seed
## times 1000 plus the patch's own.
static func patch(p: Dictionary, s: int, x: float, z: float) -> float:
	var every := float(p.get("every", 600))
	var across: Array = p.get("across", [200, 400])
	var lobes := int(p.get("lobes", 1))
	var edge := float(p.get("edge", 30))
	var chance := float(p.get("chance", 0.5))
	var best := 0.0
	var cu := floori(x / every)
	var cv := floori(z / every)
	var c := s * 16
	for u in range(cu - 1, cu + 2):
		for v in range(cv - 1, cv + 2):
			if unit(u, v, c) >= chance:
				continue                         # no patch in this cell
			var cx := (u + 0.25 + 0.5 * unit(u, v, c + 1)) * every
			var cz := (v + 0.25 + 0.5 * unit(u, v, c + 2)) * every
			var r0 := (float(across[0]) + (float(across[1]) - float(across[0])) * unit(u, v, c + 3)) / 2.0
			if (x - cx) * (x - cx) + (z - cz) * (z - cz) >= (1.65 * r0) * (1.65 * r0):
				continue                         # past the reach of every lobe (offset <= 0.6 r0 * sqrt 2, radius <= 0.8 r0): each gives 0
			for l in lobes:
				var lx := cx
				var lz := cz
				var r := r0
				if l > 0:
					lx = cx + r0 * 0.6 * (2.0 * unit(u, v, c + 1 + 3 * l) - 1.0)
					lz = cz + r0 * 0.6 * (2.0 * unit(u, v, c + 2 + 3 * l) - 1.0)
					r = r0 * (0.5 + 0.3 * unit(u, v, c + 3 + 3 * l))
				var d := sqrt((x - lx) * (x - lx) + (z - lz) * (z - lz))
				best = maxf(best, clampf((r - d) / edge, 0.0, 1.0))
	return best


## The mean of a square's four corner heights, their sum rounded to the millimetre first
## (Windows 29: without it the answer hangs on the order of the sum, on a band's very edge).
static func mean4(a: float, b: float, c: float, d: float) -> float:
	return floorf((a + b + c + d) * 1000.0 + 0.5) / 4000.0
