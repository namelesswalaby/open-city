# Can the existing side impact fixture compare the Borg 220 and Kestrel fairly? Item 682

**The speed cutoff lies beyond the nominal point of impact when the Borg strikes the Kestrel.** Fix the speed cutoff in the isolated comparison before interpreting a lean as a handling fault. No in-game impact or vehicle load measured here.

## What differs when the two vehicles switch roles

At 26d1ef945, tools/roll.gd:359–393 starts the striker 7 m away. It writes the velocity first, then checks whether the centre gap is less than 3.75 m. The constant entered in f54c8aaca for the pickup and van. A last passing Kestrel comparison is unknown. Iteration 726 used a sedan.

For a square strike, the nominal gap at body contact is half the striker length plus half the target width. The lengths and widths come from mods/base/vehicles/borg_220.json and mods/example_car/vehicles/kestrel.json. Body dimensions feed the collision shape at core/vehicle.gd:629,657. The expected margin at the last velocity write is positive in both directions.

| Striker → target | Striker length | Target width | Nominal gap | 3.75 m minus gap |
|---|---:|---:|---:|---:|
| base:borg_220 → example_car:kestrel | 5.90 m | 1.80 m | 3.85 m | −0.10 m |
| example_car:kestrel → base:borg_220 | 4.20 m | 1.98 m | 3.09 m | +0.66 m |

This is a geometry check. Contact may occur elsewhere due to pitch, the chamfer, suspension, a corner offset or the Borg’s extra collision boxes. Its load bed reaches 1.00 m from centre sideways, compared with the main body’s 0.99 m. A bumper or wheel contact is not proved by the target moving 0.2 m, the current proxy for touched.

## Reproduction

From the root, run `python -B -` with the following standard input. Windows took 0.21 s. This simulates free travel at the fixture’s 22 m/s. It deliberately excludes the physics solver. At the illustrative 60 Hz the first wrong-side result and its corrected counterpart were

```text
60 old 3.7 last write margin -0.15
60 new 4.067 last write margin 0.217
```

```python
import json
from pathlib import Path
def read(p):
    return json.loads(Path(p).read_text(encoding="utf8"))
b=read("mods/base/vehicles/borg_220.json")
k=read("mods/example_car/vehicles/kestrel.json")
for s,v in [(b,k),(k,b)]:
    distance=(s["body"][2]+v["body"][0])/2
    print(s["name"], "to", v["name"], round(distance,2), round(3.75-distance,2))
    for hz in [30,60,120]:
        for use_body in [False,True]:
            step=22/hz
            gap=7.0
            limit=(distance+step+0.2 if use_body else 3.75)
            while gap>=limit:
                gap-=step
            print(hz,"new" if use_body else "old", round(gap,3),"last write margin",round(gap-distance,3))
            if use_body: assert gap-distance>=0.2-1e-6
```

## Proposed fixture change for the builder

The extra step covers the advance between observing the gap and the next velocity write. In the arithmetic model both directions retain at least 0.20 m margin at 30, 60 and 120 Hz. Try this in the new isolated comparison first. The patch below illustrates the edit against the shared helper. It has not been applied or run in Godot.

```diff
--- a/tools/roll.gd
+++ b/tools/roll.gd
@@ -378 +378,2 @@
-			hit = pickup.global_position.z - van.global_position.z < 0.95 + 2.6 + 0.2
+			var gap_limit: float = 0.5 * (pickup.body_size.z + van.body_size.x) + 0.2
+			hit = pickup.global_position.z - van.global_position.z < gap_limit + speed * get_physics_process_delta_time()
```

Verify actual relative speed immediately before impact in both directions. Log contact with the intended body, minimum and final up vectors for both cars and both last_trip values. The current helper tracks final up for only the victim. core/vehicle.gd:1719–1735 sets last_trip when a scripted impulse fires. Physics can still lean or overturn a vehicle without that impulse. Record the barrier and both corner cases separately. Keep the original handling data and abort the comparison if either requested ID fails to spawn.
