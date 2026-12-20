# East end • how much space does one pair need? (660)

**Keep the crossroad compact and allow the speed-change lanes to extend along East–West.** The two distances answer different questions. This is evidence for the east-end drawing only. No map change or approval of a new layout.

## Baseline at 469782857

The map last changed in 8da364147. The geometry check landed in 51d0df948. No earlier passing measurement of this pair was established.

Run `python -B tools/check_ramps.py --selftest` first. It printed `RAMPS SELFTEST: PASS` with a compliant example and a deliberately bad one. Then run `python -B tools/check_ramps.py`. The first failing line for the pair was

```text
  FAIL col_6_2_to_east_west_1 on east_west: an entrance; from the middle line 0.0 m (the outer edge is 12.5) [T1 FAIL]; angle 29.5 deg (2.5 at most) [T2 FAIL]; beside the motorway 0 m (183 at least) [T3 FAIL]
```

| Map way | Plan length | Mouth offset | Acute angle | Parallel run |
| --- | ---: | ---: | ---: | ---: |
| `col_6_2_to_east_west_1` (on) | 457.58 m | 0.0 m | 29.5° | 0 m |
| `east_west_to_col_6_2_1` (off) | 427.67 m | 0.0 m | 29.9° | 0 m |

Both meet the same point (9174.1, −348.4). The measured angles are from the generated polylines in `mods/base/maps/region.json`. The intended nose angle alone cannot prove the built result. In `tools/make_region.py`, inspect `EAST_END_MOUTH`, the east-end branch and `interchange()` before changing either curve. The checker measures proximity and angle in plan. Its 183 m entrance threshold covers only a merge taper. Passing it alone cannot establish acceleration space.

## A real crossroad for comparison

[The designers' account of Keystone Parkway, Carmel, Indiana](https://www.aspirebridge.com/magazine/2010Fall/ASP10-1704_Web.pdf#page=26) (Day and Emerson, ASPIRE, Fall 2010, pp. 24–25, 106th and 126th Streets) reports **under 290 ft** (88.392 m upper bound) between teardrop centers. The game has 480 m between circle centers, more than 5.4 times that bound. This is a published spacing for a compact design. Individual Indiana ramp lengths have not been field-measured. Do not turn 88.392 m into a target or use it for the motorway lanes.

Reproduce the plan measurements from the project root with Python 3.

```python
import json, math
from pathlib import Path

ways = json.loads(Path("mods/base/maps/region.json").read_text(encoding="utf-8"))["ways"]
runs = {w["name"]: [p[:2] for p in w["run"]] for w in ways}
for name in ("col_6_2_to_east_west_1", "east_west_to_col_6_2_1"):
    points = runs[name]
    print(name, round(sum(math.dist(a, b) for a, b in zip(points, points[1:])), 2))
centers = []
for side in ("north", "south"):
    points = runs["roundabout_east_end_" + side]
    centers.append([(max(axis) + min(axis)) / 2 for axis in zip(*points)])
print(centers, math.dist(*centers))
```

## Speed and grade check for the drawing

The current map sets 31 m/s on the motorway and 16 m/s on each ramp. A **70 mph mainline and 35 mph controlling curve on level ground** is a passenger-car comparison, not a measured design speed. Select the final row and column from the actual design and record the average grade over the relevant run.

- **On.** [Indiana Design Manual, Chapter 48, Figure 48-4H](https://www.in.gov/dot/div/contracts/design/Part%203/Chapter%2048%20-%20Interchanges.pdf#page=85) gives 1,230 ft. Under §48-4.02(02)–(03) measure from the last controlling curve to the start of the merge taper. The separate 600 ft minimum taper brings this example to 1,830 ft (557.8 m). Even the entire current entrance is about 100 m shorter. Do not count the whole ramp as acceleration distance. The manual limits how much approach curve can count.
- **Off.** [Figure 48-4K](https://www.in.gov/dot/div/contracts/design/Part%203/Chapter%2048%20-%20Interchanges.pdf#page=88) gives 490 ft. For a parallel exit §48-4.01(02)–(04) uses the larger of the grade-adjusted value and 800 ft, beside a 300 ft taper. On the level that gives 1,100 ft (335.3 m). Check the outer lane, nose, rail opening and paved connection separately.
- **Grade.** [Figure 48-4I](https://www.in.gov/dot/div/contracts/design/Part%203/Chapter%2048%20-%20Interchanges.pdf#page=86) gives distinct corrections for acceleration and deceleration. Figure 48-5A gives ramp design-speed ranges. Record the first exit and last entrance curve independently. Check the profile at both landings, the gore and the bridge clearance. Trace the longest expected vehicle including its rear wheels.

## Attachment conflict reproduced

Gemini flagged a conflict between the two measures. I tested the north entrance in memory, keeping the motorway fixed. At the existing tip, find the nearest tangent (tx, tz) with `check_ramps.nearest_on`. Move only the tip by 12.5 × (tz, −tx), rerun `check_ramps.judge` for the pair of ways and compare the minimum horizontal distance to a motorway vertex with each join threshold.

| Tip | T1 | Within 1 m of a motorway vertex | Within 0.5 m for slip marking |
| --- | --- | --- | --- |
| As generated | fail | yes | yes |
| Offset 12.5 m | pass | no | no |

The displaced endpoint still fails T2 (15.8°) and T3 (0 m). This is a diagnostic perturbation only. The distance predicates come from `tools/check_ways.py:493,530–537` and `tools/make_region.py:3099`. The full routing suite was not run on the perturbation. For this motorway the same endpoint cannot satisfy a maximum 1 m join distance and a minimum 12 m centerline offset.

**Proposed first step.** Preserve the routing connection to the motorway station and distinguish it from the physical lane edge. For the east pair only, give the join an explicit motorway, station, direction and side, with the physical mouth on that side. Require both connectivity and the measured outer offset. Test a missing connection, a wrong-way join and a centered mouth independently. Check the generated rail opening against the physical mouth and drive through it. Do not raise the global join tolerance. Coordinate the routing change with the systems builder before changing map output.

**Bridge constraint.** The current elevated vertices span z = −554.4 to −191.9. The roundabout exclusion in `tools/make_region.py:3063–3066` leaves 37.5 m either side of those vertices. Keeping that profile and both rings beyond the elevated section requires at least 437.5 m between centers. A compact alternative needs a new crossroad profile and a check of the outer approaches. The 16.4 m deck ordinate alone does not give the rise from the motorway. Measure the elevation difference, reserve flatter sections at each end and recompute the speed-change distance on the resulting grade. Neither the full acceleration distance nor the full taper is automatically available for a climb.

## Acceptance for one pair

1. Require both named ways to be judged and pass T1–T3. Compare all other ramp results with the baseline of 60 judged, 60 failing. Preserve every unrelated way. A missing or skipped ramp is not a fix.
2. In the isolated region test, use `tools/ramp_ends.tscn` with `--ramp-ends-only=col_6_2_to_east_west_1,east_west_to_col_6_2_1` and `--ramp-ends-profile=NAME` for each. Inspect bare, buried and dark sections. Keep the ground and flat controls on the full check and report exactly where they fail.
3. Drive E1 east to south, E2 north to west, and E3 south across the bridge to west. In `tools/east_end.gd` the sedan must reach the pin intact, with no stop over eight seconds. Closing the exit must fail E1. Repeat with traffic at a busy hour and record queues and recovery separately.
4. Show the driver’s view and the overhead plan to walaby. Keep the two-machine trip open until both players drive the same pinned build. Geometry, grade, traffic, guest play and visual approval of a replacement are all outstanding.
