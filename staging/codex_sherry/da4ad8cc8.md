# Review of `da4ad8cc8`

### MEND — A struck sitter is released inside a bench that stays solid

`core/npc.gd:1787–1790, 1828–1835` · `core/seats.gd:42, 449–459, 531–539`

The bench model measures 1.70 × 0.88 × 0.59 m. The seated person's middle is 0.45 − 0.82 + 0.85 = 0.48 m above ground. The new 0.35 m lift puts their middle at 0.83 m, still inside the bench, and their feet 0.02 m underground. Their collision exception is removed immediately.

When the last sitter leaves, the bench stays frozen for 0.5 s. At 8 m/s the car can reach it within 0.063 s of detection. With no seat occupied, `car_touched()` declines to release it.

**After a mend:** Drive through an occupied loose bench at 8 m/s. Check the first frame of separation, the bench's movement and the car's remaining speed.

### MEND — Guests can miss the get-up animation

`core/net_body.gd:93–95, 194–196` · `core/human_rig.gd:461–468` · `core/limp.gd:156–166, 195–203`

The guest's two rotation locks stay off permanently. The drawn figure remains limp for 0.35 s after its solver stops. During that interval the rig refuses to start its 0.64 s get-up unless both locks are on, then clears `was_down`.

From a flat position, the guest's rotation smoothing at 60 Hz brings the lean to 59.3°, 39.1° and 25.8° in three steps. That crosses the rig's upright threshold in 0.05 s, well before the limp blend ends.

**After a mend:** Compare the drawn host and guest through recovery. Both should tuck their feet and rise over roughly 0.64 s. Check the existing 0.12 m trunk-jump limit on both.

### MEND — A second sitter can prevent car damage and leave a stale hit

`core/npc.gd:187–193, 1168–1184, 1786, 2663–2672`

A 5 m/s hit qualifies for damage, but the crowd branch intercepts speeds below 6 m/s whenever another unhurt person is within 1.2 m. The 1.70 m bench has three seats about 0.567 m apart. Even after the 0.35 m lift, the next sitter is only 0.666 m away.

That branch skips `_run_down()`. It also leaves `_struck_by` set, allowing a later unrelated fall to count the same moving vehicle regardless of distance.

**After a mend:** Strike two adjacent sitters at 5 m/s. Check each person's damage against the 12-point rule amount, then knock them down again after the car has gone.

### MEND — A passing car can hit somebody it misses

`core/npc.gd:1773–1791` · `mods/base/vehicles/sedan.json:15–24` · `core/vehicle.gd:654–665`

The sedan's half-width is 0.90 m and the pedestrian radius is 0.30 m. The new detector accepts sideways separation up to 1.30 m. A straight pass at 1.25 m leaves 0.05 m of clear air between the solids but still qualifies as a hit. No approach or contact check follows.

The detector also centres the car box vertically on its origin, although the sedan's actual body runs from 0.25 to 0.95 m above that origin.

**After a mend:** Pass parallel at 1.25 m, then at 1.15 m. Check that only the intersecting pass throws and hurts the sitter. Repeat beside a raised pavement.

### MEND — The thirteenth attempt stands people inside solid objects

`core/npc.gd:1107–1115, 3885–3893` · `DEVLOG.md:84115`

After 12 failed attempts spaced 0.5 s apart, `_standing_spot()` returns the original position without checking clearance. A person beneath a broad shelf with 0.90 m headroom can therefore be stood up into it at their full 1.70 m height, an overlap of 0.80 m.

The new shelf case is only 0.50 m deep, leaving an escape within the search radius. It never requires this fallback to be safe.

**After a mend:** Keep somebody beneath a 3 × 3 m shelf for at least 10 s. Check that they remain clear of it throughout, then remove the shelf and check recovery.

### MEND — Ground is optional for the first standing spot

`core/npc.gd:3874–3878, 3891–3899, 3923–3926`

When the 1.6 m downward ray misses, `_standing_y()` invents a height 0.40 m above the body's middle. All four vertical candidates can pass without `_ground_at()`.

Even the sideways search tests the ground at the unlifted position, then can return a position 0.20 m higher. With the permitted 0.30 m drop, that allows feet 0.50 m above the surface.

**After a mend:** Test a body bridging a gap with its middle unsupported and a recovery beside a descending step. Measure the feet against the ground at the actual returned position, within the test's 0.10 m limit.

### MEND — A loose object can hide a wall during recovery

`core/npc.gd:3930–3933` · `core/seats.gd:387–404`

`_clear_way()` casts one ray and accepts any first hit that is not a static body. A loose object in front of a thin wall therefore hides the wall. The search can move the person up to 0.75 m sideways through it.

The existing seat recovery code already handles this particular fault by continuing past loose objects for up to eight hits.

**After a mend:** Put a loose crate between the fallen person and a thin partition, with the only apparently free spot across the partition. Check that recovery stays on the original side.

### MEND — The stairs check passes without descending a single step

`tools/fall_cases.gd:307–320, 541–543, 651–672`

The two flights descend 1.80 m and 5.40 m. Their measured descent is only printed. The verdict accepts reaching 45° once within 2 s and getting up within 12 s, even if the person falls sideways on the upper landing and descends 0 m.

The wall and corner cases also accept a momentary 45° lean without requiring the person to remain down.

**After a mend:** Deliberately reverse the stair shove and hold a wall case at 46°. Both should fail. Record vertical travel and sustained resting angle.

### MEND — The limb check measures centres and misses the bench

`tools/fall_cases.gd:218, 335–338, 570–575` · `core/limp.gd:99–104`

The solid check casts one ray to each limb's collision-box centre. A 0.30 m limb can have its centre 0.05 m above a floor while its lower end extends 0.10 m through it. That produces no failure, however long it lasts.

The check also accepts only bodies registered in `solids`. The loose bench is registered in `things` instead, so a limb through that bench cannot fail this verdict.

**After a mend:** Hold a shin 0.10 m through a step and then through the bench for more than 0.20 s. Require both cases to fail.

### NOTE — The cost report leaves out the new repeated searches

`core/npc.gd:1743, 1774–1784, 3891–3913` · `tools/fall_cost.gd:56–74, 93–111` · `DEVLOG.md:84136`

Each seated person scans every vehicle every third physics step. At 60 Hz, 30 sitters and 100 vehicles give 60,000 vehicle examinations per second. A fully blocked recovery can also create 52 capsule queries per attempt, or 624 over 12 attempts per person.

The cost scene switches traffic off and shoves standing people on the street. Its reported timings do not establish the cost of either workload.

**After a mend:** Time 30 occupied seats with traffic, then 30 blocked recoveries together. Report the median, 99th percentile and worst frame against the parent commit.

## NOT CHECKED

- Live physics, rendered poses, collision responses and actual frame times.
- Two running machines, delayed packets, packet loss or late joining.
- The recorded 398 verdicts and historical comparison runs.
- Doors, building geometry and unrelated map content. This landing changes no such assets.

All measurements above came from the committed files and read-only calculations. No game or editor was started, no network was used and no repository files were changed.
