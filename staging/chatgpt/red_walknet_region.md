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

Next — red_waytraffic.md.
