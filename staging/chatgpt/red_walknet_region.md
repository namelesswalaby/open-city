# walknet_region | Where is the isolated walking component?

## Sweep evidence · 48416465

Expected `^WALKNET: PASS` (sweep pattern). First failure or timeout below. Recorded duration 22 s.

```text
WALKNET: FAIL
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24835 --host --walknet --map=base:region
```

Last earlier green sweep 4329f534, first red 48416465.

7f5d1f08 moved the start to Damhead. 247f6670 and 507d89c7 changed the forecourt. No change to the check.

## Diagnosis

Shown. tools/walk_net.gd:52–64 finds 36 points across terrace (75, −61) and promenade (75, −60), nearest external component 6549.3 m away. Three connected blocks required. Extend a real pedestrian frontage, keeping the small-component check.

## Builder proposal

```diff
--- a/tools/make_region.py
+++ b/tools/make_region.py
@@
+              # Study a continuation through (75, -59) matching both promenade path endpoints.
               {"at": [75, -60], "block": "base:damhead_promenade"},
```

Planning sketch only at lines 280–281. Terrain and site approval unknown. A comment cannot pass the check. Require walkable edges across both seams.

## Proved

Tested at `c5b7c05a` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Positive and negative results observed.** The temporary third frontage connects the group with the original threshold and exclusion list. It is a topology experiment only. The repeated promenade is a stand-in, not a development proposal.

**candidate · PASS · 22.32 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --walknet --map=base:region
WALKNET group of 3 blocks, 54 points, about (7542, -6002), square (75, -60): base:damhead_terrace, base:damhead_promenade
WALKNET biggest group 321 blocks; 0 small groups
WALKNET: PASS
BAKE HASHES: 25 model and scene files read for the stamps in 3.0 ms (most 0.3 ms, damhead_glass_courtyard_home.glb)
```

**original · FAIL · 21.78 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --walknet --map=base:region
WALKNET group of 2 blocks, 36 points, about (7542, -6050), square (75, -61): base:damhead_terrace, base:damhead_promenade SMALL (nearest other 6549.3 m, (7541, -5966) to (1841, -2741); motorway true, lanes true)
WALKNET biggest group 321 blocks; 1 small groups
WALKNET: FAIL
BAKE HASHES: 25 model and scene files read for the stamps in 2.7 ms (most 0.2 ms, damhead_boutique_inn.glb)
```

Trial diff

```diff
--- a/mods/base/maps/region.json
+++ b/mods/base/maps/region.json
@@ cells, immediately after the promenade @@
+{"at":[75,-59],"block":"base:damhead_promenade"}
```

Next — red_waytraffic.md.
