# Land | Why do three open squares disagree?

At 4841646 the sweep took 25 s. It expected `LANDCOMPARE: PASS` and `LAND: PASS`. The first divergence and failure were

```
  LANDCOMPARE: 40670 squares in Python, 40670 in the game; 3 differ (first (63, -54): Python ('earthwork', None, ''), the game ('earthwork', None, None)); 0 only in the game; hedged lines: Python 21397, the game 21397
  LANDCOMPARE: FAIL
```

Reproduce from a prepared clone with a 300 s limit.

```sh
godot --headless --path "$PWD" -- --port=25970 --host --land --map=base:region
```

## Range and cause · shown

Last green sweep 5b25b277, first red 9451fb32. Region and land paths in between include 6eae0a93 (crest and outlet), 0e178efb (buildings), 521cdb8f (rowing bank) and 191b3ace (marker posts). Comparing region.json at 5b25b277 and 6eae0a93 isolates the first bare polygon lacking color to 6eae0a93. At 23e32a39 the later rowing bank contains no square center. The outlet accounts for all three. Reproduce the center scan (0.062 s).

```sh
python3 -B - <<'PY'
p="tools/check_scatter.py"
g={"__file__":p}
exec(open(p).read().split("lands = {}")[0],g)
print([(i,j) for poly,c in g["BARE"] if not c for i in range(-100,101) for j in range(-100,101) if g["inside"]((i*g["CELL"],j*g["CELL"]),poly)])
PY
# [(63, -54), (64, -54), (65, -54)]
```

`tools/land.gd:203` encodes empty color as a dash. `tools/land_compare.py:38` decodes that as None. The Python oracle at line 167 alone preserves the empty string. Normalize absent color there and keep comparing every explicit color, plot, name and hedge count.

```diff
--- a/tools/check_scatter.py
+++ b/tools/check_scatter.py
@@ -167 +167 @@
-            return ("earthwork", None, colour)
+            return ("earthwork", None, colour or None)
```

The sweep supplied the game output. Post-fix and negative-control runs were not measured.

Next — red_guestsees.md.
