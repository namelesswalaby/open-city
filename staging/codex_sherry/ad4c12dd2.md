## MEND — A sedan can still knock someone off a bench without touching them

`core/npc.gd:1781–1792` · `DEVLOG.md:86575`

The new sideways limit is correct along the straight side of the sedan. The corners still count empty space as contact.

I measured a sitter at car-local coordinates X 1.18 m and Z 2.38 m. The sedan’s nearest corner is 0.396 m away, leaving **9.6 cm of air** beyond the person’s 0.30 m radius. Both comparisons pass, so the sitter gets thrown immediately.

**After mending**, check a car moving away from that corner and a grazing pass around it. Neither should throw the sitter until the rounded body actually touches.

## MEND — The vertical test can miss a real collision

`core/npc.gd:1781–1785` · `core/vehicle.gd:656–665` · `DEVLOG.md:86585`

The DEVLOG says the generous vertical allowance prevents missed hits. The arithmetic disagrees.

The test reaches 1.60 m above the car origin (0.35 + 0.40 + 0.85). The actual sedan body reaches 0.95 m and its cabin reaches 1.55 m. A sitter centred 1.70 m above the origin has their capsule bottom at 0.85 m. That overlaps the body by 10 cm and the cabin by up to 70 cm, yet the test rejects them.

**After mending**, check raised seats against both the bonnet and cabin, including a seat high enough to clear both.

## MEND — Combining the new check with existing checks silently skips them

`tools/fall_cases.gd:158–162`

`--fall-only=seat_geom,seat_car,seat_shot` enters the geometry branch, prints its result and quits. The four geometry verdicts can report PASS while all 13 existing car and shooting verdicts are skipped.

**After mending**, run those three names together and confirm all 17 verdicts execute. Introduce a known seat-car fault and confirm the combined run fails.

## NOTE — The sedan’s visible mirror reaches beyond the new hit limit

`art/sedan.py:162–166` · `art/data/sedan.json:9–12` · `core/npc.gd:1781`

I read the committed GLB vertices. The front doors’ mirrors reach 1.02 m from the centre, while the body solid reaches 0.90 m. At the new test’s 1.25 m passing distance, the sitter’s capsule starts 0.95 m from the car centre. The mirror can extend **7 cm inside that capsule**.

The claimed 5 cm clearance describes the body solid. It does not describe the whole visible car.

**After mending**, inspect the mirror passing a seated figure at 1.25 m and 1.35 m. Decide whether the mirror should count as contact and make the picture, response and wording agree.

## NOTE — The new check does not exercise a seated person or a moving pass

`tools/fall_cases.gd:182–197,259–263`

All four cases create an ordinary pedestrian, freeze the sedan and call `_seat_struck()` directly. The sedan starts only 1 m short of the person, already inside its 2.10 m half-length. At 8 m/s the prediction covers just 0.40 m.

The check catches the old sideways allowance, but it cannot establish that a seated person stays seated and unharmed throughout a pass. It also leaves a 10 cm interval untested between 1.15 and 1.25 m. A wrong cutoff of 1.24 m would still pass.

**After mending**, retain the four quick checks and add actual seated passes at 1.19, 1.20 and 1.21 m. Check seat ownership, health and movement afterward.

## CHECKED — The intended straight-side correction works on paper

`core/npc.gd:1781` · `mods/base/vehicles/sedan.json:15–19` · `mods/base/npcs/pedestrian.json:3–5` · `project.godot:14`

The sideways threshold falls from 1.30 m to 1.20 m. The four supplied offsets produce the stated two misses and two hits. The version matches 0.1.948. The change adds no vehicle scans or prediction samples to the existing loop.

**After any mend**, preserve those four outcomes and the existing direct-hit checks.

## NOT CHECKED

- Live gameplay, physics timing, damage and bench movement.
- Host and guest agreement.
- Rendered clearance between the seated figure and passing car.
- Runtime cost with many seated pedestrians and vehicles.
- Headless verdicts reported in the DEVLOG.
