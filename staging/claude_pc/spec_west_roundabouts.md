# The roundabouts the traffic cannot drive: diagnosis and fix specification

*Written by Claude, on the PC, 2026-12-20 22:29. Read-only diagnosis for Gemini to queue (walaby's play fault, 2026-12-20 21:23: "roundabouts on the west end are not big enough for the AI drivers to navigate"). No map, tool, core or mod file was changed. The measurements below were made headless with a throwaway script under `.test/rbdiag/` (git-ignored, not committed), one copy at a time, each under a time limit, after the running-copy check printed 0. Item numbers are left for Gemini to give.*

Revision read: `af6989903` (origin/main at 22:26). Godot 4.7.2, headless, `--map=base:region`, clear weather, 13:00, police and people off, `base:traffic` 16.

## Summary

- **There is no roundabout in the west end.** The map has five closed one-way ways that go round: the city's two-lane Circle (lane radius 62 m, at (-250, -450), inside the ring) and four single-lane roundabouts, every one of them in the east half (`country_north_east` by its squares): the east end pair at the East-West ramp tops (x 9550) and the two on the drive to the Branches (x 4051 and 7950). The `west` section ("The Yards", squares x -2200 to -1200) has none, and neither has the far west end of East-West (x about -9600, the Cutting's turn-back gap, item 557). Which ones walaby met is **not known**. The cause below is the same at all four single-lane roundabouts, so the fix does not depend on the answer. Ask him where he was, default: all four.
- **The traffic does fail there, measured.** Cars stand for up to 25 s, back up 32 times in 180 s, go round up to 5.7 times before leaving, and lose up to 102 of 300 health. The cars that go any way round come **2.4 to 5.4 m inside the middle of their lane**, which is 1.75 m each side: the closest of each run was 12.1 to 12.6 m from the centre, against a lane middle of 17.5 to 18.6 m.
- **The roundabouts are not too small by any design guide.** They are 40.0 m (131 ft) and 42.2 m (138 ft) across, inside the single-lane range in the guide the map follows (105 to 150 ft, below). It is the traffic's steering that needs a ring far bigger than any real one.
- **Binding cause (the Mac's traffic code):** a traffic car steers for a point 9 to 16 m ahead along straight lines between the ring's places, which are only 6.8 to 7.8 m apart. On a 17.5 to 18.6 m radius the car settles on a smaller circle and drives onto the island's edge. With this steering, keeping a sedan within 0.85 m of the lane needs a lane radius of 51 to 90 m: 107 to 185 m (351 to 607 ft) across, 2.3 to 4 times the guide's largest single-lane roundabout.
- **Fix:** in `mods/base/scripts/ambient.gd`, the Mac's lane. On a roundabout, a car steers for a point a short way along the ring's arc, follows the places without jumping ahead, and picks its exit as it enters (at most one lap). A new check drives traffic round each roundabout and is red on today's map. **No map change is needed.** Making the rings big enough for today's steering would break the design guide and rebuild the east end's shelves and decks (items 647 and 660).

---

## 1. The roundabouts, from the map

Read from `mods/base/maps/region.json` (written by `tools/make_region.py`). The ICD (inscribed circle diameter) is the lane's middle radius plus 2.5 m, doubled, as `tools/make_region.py:592` and `tools/check_ways.py:605-611` define it.

| Way | Centre (x, z) | Section (by squares) | Lane middle radius | ICD | Lanes | Places, apart | Arms (where they meet the ring) |
|---|---|---|---|---|---|---|---|
| `roundabout_east_end_north` | (9550.0, -436.9) | `country_north_east` | 17.52 m | 40.0 m = 131 ft | 1, one-way, speed 7, rank 2 | 16, 6.8 to 6.9 m | `col_6_2` (place 0), `col_6_2_to_east_west_1` (out, place 4), `col_6_2_bridge` (place 8); each arm radial (0 degrees off) |
| `roundabout_east_end_south` | (9550.0, -306.9) | `country_north_east` | 17.52 m | 40.0 m = 131 ft | the same | 16, 6.8 to 6.9 m | `col_6_2_bridge` (place 0), `east_west_to_col_6_2_1` (in, place 4), `col_6_2_south` (place 8); radial |
| `roundabout_lake_fields` | (4051.0, -3250.0) | `country_north_east` | 18.59 m | 42.2 m = 138 ft | the same | 16, 7.2 to 7.3 m | `row_-2_2` (3), `lake_road` (6), `row_-2_2_east` (11), `lake_road_east` (14); 20 to 24 degrees off radial |
| `roundabout_lake_town` | (7950.0, -4850.0) | `country_north_east` | 18.60 m | 42.2 m = 138 ft | the same | 15, 7.6 to 7.8 m | `col_5_1` (0), `lake_town_link` (3), `lake_road_east` (6), `col_5_1_south` (9), `row_-3_2` (12); 5 to 27 degrees off radial |
| `circle` (the city's Circle) | (-250.0, -450.0) | `centre`/`plat` | 62.0 m | 129 m | 2, one-way, speed 8 | 19 to 20 | the four axes (give way) and four avenues |

Where each comes from:
- The east end pair: `tools/make_region.py:591-593` (`ROUNDABOUT_ICD = 40.0`, `ROUNDABOUT_R = ROUNDABOUT_ICD / 2 - 2.5`, `ROUNDABOUT_STEP = 9.0`), drawn by `roundabout_run()` (`:697`) and laid at `:3316-3318` (items 647, 660).
- The two lake roundabouts: `lake_road_junctions()`, `tools/make_region.py:634-686`, with radius 18.6 hard-coded at `:661` (Windows 571, 2026-12-19). That entry's own limits say "No ambient traffic in the ring runs."
- All four use the look `roundabout` (`mods/base/ways/ways_look.json:544`), with no kerb (`"kerb": null`) and no marker posts.
- Every arm is a two-way road meeting the ring at one place, with no splitter island. The arm gives way (`line_at` = `give_way`, by rank 1 against the ring's 2).

## 2. How a traffic car drives a roundabout

The traffic is `mods/base/scripts/ambient.gd` (`_drive`, `:1058`). It has no roundabout code of its own: a ring is driven as any way is, from place to place.

- **It aims far ahead.** `:1129` `look_on := 10.0`. On a way (`:1136`) `look := maxf(look_on, speed * 0.7)`, and the aim is clamped to at least 7 m along the stretch (`:1130`, `:1144` `clampf(done + look, 7.0, span)`). Past the stretch's end, the aim goes on along the next stretch (`:1137-1142`).
- **It moves on to the next stretch 9 m before each place** (`:1164` `turn_at := 9.0`, `:1170` `if dist < turn_at`). On a ring the places are 6.8 to 7.8 m apart, closer than 9 m. So the car's stretch (`c["a"]` to `c["b"]`) always starts 1.7 to 9 m *ahead* of the car, and the point it steers for is the place after next: 9 to 16 m ahead on a ring of radius 17.5 to 18.6 m.
- **Its steering is proportional to the bearing of that point** (`:1502` `v.in_steer = clampf(angle * 1.6, -1.0, 1.0)`), times the vehicle's lock. The sedan's lock is 0.5 rad on a 2.6 m wheelbase (`mods/base/vehicles/sedan.json:12`, `:25`). Aiming at a point that far round a tight curve, the car turns early and runs on a smaller circle.
- **When it stands 5 s it backs up and dodges 3.4 m to one side** (`:60` `STUCK_AFTER`, `:1111` `aside = c["side"] * 3.4`, `:1486-1491`); the side swaps each time (`:1491`). On a ring, one of the two sides is the island.
- **It stays on the ring three times out of four at each exit.** `_pick_next` (`:1837`) gives `STAY_ON` = 3 (`:47`) to the same way, and the ring is one way. At an exit, staying on is three times likelier than leaving, so a car can go round and round.
- **Its turning circle is not the limit.** Every road vehicle's tightest turn, wheelbase / tan(lock), is 3.8 to 8.3 m (`mods/base/vehicles/*.json`: the sedan 4.8 m, the bus 6.6 m, the Borg 220 and SPI car 8.3 m), well under the ring's 17.5 m. Physical size does not bind. The steering's aim does.

**The binding constraint**, as a model of the steering above (a kinematic sedan with gain 1.6 and lock 0.5 rad, aiming at a point L metres ahead on the ring):

| Look-ahead L | Settles this far inside the lane's middle on a 17.5 m ring | Lane radius needed to keep within 0.85 m (lane half-width 1.75 m less half a car, 0.9 m) | That ring's ICD |
|---|---|---|---|
| 10 m | 1.1 m | 22 m | 49 m (161 ft) |
| 13 m | 2.7 m | 51 m | 107 m (351 ft) |
| 16 m | 5.2 m | 90 m | 185 m (607 ft) |

This is a model, not a measurement. The measured cars (section 3) sat 2.4 to 5.4 m inside, which fits L of about 13 to 16 m.

## 3. Measured: traffic at three roundabouts, 180 s each

A throwaway script put the player 40 m over the ring's centre (so nobody on foot was in the way) and watched every traffic car that came within 25 m of the lane. It recorded each car's radius from the centre while on the ring, its longest stand within 25 m of the lane, back-ups, degrees turned round the centre, and health. At the stands it also recorded what the car's own look-ahead ray (`ambient.gd` `_ahead`, `:2244`) hit.

| | `roundabout_lake_fields` (run 1 / run 2) | `roundabout_east_end_south` | `circle` (two lanes, 62 m) |
|---|---|---|---|
| Cars that entered the ring | 18 / 23 | 27 | 80 |
| Left by an exit within the run | 13 / 14 | 22 | 41 (24 more were taken off by the population's own keeping, `retired`) |
| Closest to the centre (lane middle 18.5 / 17.5 m) | 12.6 m / 12.6 m, and cars driven across the island (2.6 m in run 1; 1.3 and 1.9 m in run 2) | 12.1 m | 50.0 m; 55.9 m for several (inner lane's middle 60.1 m) |
| Longest stand | 25.0 s / 25.0 s | 24.8 s (at the `col_6_2_south` give-way line; one kestrel was held there from 94 s to 174 s across several stands) | 25.0 s |
| Cars that stood more than 8 s | 9 / 8 | 10 | 4 |
| Back-ups (`went_round`) | 34 / 32 | 1 | 10 |
| Most degrees turned before leaving or the run's end | 1112 (3.1 laps) | 2060 (5.7 laps) | 590 |
| Health lost on the ring | up to 102 of 300 (a runabout 300 > 198) | up to 17 of 300 | up to 88 of 300 |

What the probes showed at the stands:
- **Lake Fields.** Cars stand at a radius of 13.9 to 16.3 m, nose along the ring. The first stand of the run was a kestrel at r 15.5 m at t 13 s, full throttle and no traffic ahead: it was against the ring's own road body (its ray then hit `Street (StaticBody3D)` of the cell, with a face steeper than 0.7). Every car behind it then braked for the car ahead ("ahead: kestrel/pickup/borg_220"), stood 5 s, backed up, and dodged 3.4 m to one side, every other time toward the island.
- **East end.** Cars went round, but 2.4 to 5.4 m inside the lane. Entering cars waited up to 24.8 s at a time at their give-way lines while the ring stayed busy with cars still going round. One kestrel went round 5.7 times.

**The Circle** is not a single-lane roundabout and was measured only to compare. It is busier: four axes give way, four avenues do not, it has parking bays on both sides, and the model predicts only 1.2 m inside there at 16 m of look-ahead. Its traffic also came well inside its lanes and lost health. That is **not diagnosed** here and needs its own look; it is the only roundabout west of x 0.

Logs are in the scratchpad, not committed. The lines quoted above are copied from them.

## 4. The design guidance beside it

The map follows the US guidance named in its own code: NCHRP Report 672, *Roundabouts: An Informational Guide*, 2nd edition (`tools/make_region.py:586`, `tools/check_ways.py:563`), with MUTCD for signs and markings.

- **South Carolina DOT, Roadway Design Manual, section 9.1.1 "Roundabout Design Criteria"**, Figure 9.7-B. It cites "NCHRP Report 672, Roundabouts: An Informational Guide – Second Edition" as its source. Read from the PDF at `scdot.org/business/pdf/I85/RoadwayDesign/Roundabout_Criteria.pdf`, 2026-12-20:
  - Single-lane roundabout: "Typical inscribed circle diameter 105 to 150 ft"; desirable maximum entry design speed "20 to 25 mph"; central island "Raised (may have traversable apron)".
  - Multilane: 150 to 300 ft.
  - Item 2 of its text: the ICD "typically needs to be at least 105 feet to accommodate a WB-62 design vehicle", and "130 feet to 150 feet" for a WB-67. "Truck aprons are typically needed to keep the inscribed circle diameter reasonable".
- **Against the map:** the east end's 131 ft and the lake roundabouts' 138 ft are inside 105 to 150 ft, and both pass the existing rule (`tools/check_ways.py:613`, 105 to 150 ft). What today's traffic needs, 351 to 607 ft (section 2), is above the single-lane range and the multilane one.
- **Other figures, not read at source:**
  - A search summary attributes 90 to 180 ft for single-lane to NCHRP Research Report 1043 (2023, which replaces 672), and to Colorado DOT's table citing 672's Exhibit 1-9.
  - TxDOT's manual page (read) gives "110-feet to 200-feet" for single-lane, citing NCHRP 672 Exhibit 1-12 and NCHRP 1043 Exhibit 2.15.
  - The FHWA guide's Exhibit 6-19 (FHWA-RD-00-067) could not be read: fhwa.dot.gov timed out twice. The NCHRP 1043 PDF was too large to fetch.
  - Every range found puts 40 to 42 m (131 to 138 ft) inside the single-lane band, and none comes near what today's steering needs.
- **MUTCD** governs a roundabout's signs and markings (Part 2, and Part 3's roundabout markings), not its diameter. It was not read for this item: nothing in the fix changes paint or signs.

## 5. Existing checks: none drives traffic round a roundabout

- `tools/check_ways.py:562-614`: the geometry only (ICD 105 to 150 ft, places 4 to 12 m apart, no bend over 30 degrees). It passes all four rings and cannot see the steering.
- `tools/check_section.py` R2 (`:16-18`, item 347): judges whether sharp or five-armed junctions *are* on a roundabout. It does not drive one.
- `tools/east_end.gd` (sweep `eastend`, `tools/sweep.json:106`): drives the east end pair with **self-drive** (core/self_drive.gd), a different driver from the traffic. It runs with `--rule=base:traffic=0`, so no traffic car is on the ring. It is `EASTEND: PASS` while the traffic fails.
- `tools/branches_park.gd` and `branchestrail` (`tools/sweep.json:118`): a sedan on self-drive through the lake roundabouts. No traffic (Windows 571: "No ambient traffic in the ring runs").
- `tools/junction_traffic.gd` (`--junctions`): traffic through the city's junctions, but its picks are the six-arm corners, avenue ends and slips (`:104-118`), never a ring place. It is not in the sweep.
- `traffic` (`tools/sweep.json:22`, `--host --traffic`): the default map, which has no roundabout.

---

## 6. Fix specification

### Item: the traffic drives a single-lane roundabout in its lane and leaves by its exit

- **Lane:** the Mac's: `mods/base/scripts/ambient.gd` (traffic), and a new check `tools/roundabout_traffic.gd` with its `.tscn` and a sweep entry. Per CLAUDE.md "Two machines", the systems that read the map (traffic) are the Mac's. It is said here, not done, until Gemini or walaby says where it is built. It is a play fault, so it does not wait behind features, only for the repair phase (NOW.md).
- **The map (the PC's lane): no change.** The four rings meet the guide. Do not enlarge them: today's steering would need a lane radius of 51 to 90 m, and the east end's shelves and decks (items 647, 660) are fitted to 40 m.
- **Place:** one system, traffic on ways named `roundabout_*`. Built and judged first at one ring, `roundabout_lake_fields` (section `country_north_east`), then each of the other three, one run each.
- **Model:** opus medium (traffic steering with a measured before and after).
- **Readers:** primary Codex, backup Gemini (neither builds it).

**What changes in `ambient.gd`** (only on a stretch whose way `is_roundabout`: named `roundabout_`, closed, one-way, the same test as `tools/check_ways.py:568`):

1. **Aim on the arc, a short way ahead.** The target is the point on the lane's middle a fixed arc length ahead of the car's own nearest point on the ring. The arc runs through the places, not a chord and not past the place after next. Suggested 5 to 6 m. The model gives under 0.4 m inside at 8 m or less; the number is fixed by the check, not here.
2. **Progress by the car's own place.** Move on to the next stretch when the car has passed the place (its projection on the stretch passes the end), not `turn_at` 9 m before it. Leave the 9 m (`:1164`) for junction mouths, where it serves the turning in and out.
3. **Choose the exit on entering.** A car coming onto the ring picks its exit once, by the same weights as any turning with no `STAY_ON` for staying on the ring. It leaves there: at most one lap, as a driver does.
4. **No dodge onto the island.** A car on a ring that stands `STUCK_AFTER` may back up but dodges outward only (`aside` positive away from the centre, or 0).

Nothing changes off roundabouts. The `junctions` tool and the `traffic` sweep check must stay as green as they are.

**The check (new), `tools/roundabout_traffic.gd`.** It runs on `--map=base:region`, one ring a run (`--rbt=<way name>`), with the player held over the ring's centre and traffic 16, for 180 s. Its verdicts, each a line, then `RBTRAFFIC: PASS` or `FAIL`:
- **RT1, in the lane:** every traffic car on a ring stretch keeps its middle within 1.0 m of the lane's middle radius, measured after its first 5 m on the ring. Today: 2.4 to 5.4 m off. **FAIL.**
- **RT2, no standing:** no car stands more than 8 s within 25 m of the lane, unless it is held at its give-way line with ring traffic within GAP. No car is held at a line more than `GIVE_WAY_LIMIT` (25 s). Today: 8 to 10 cars a run stood over 8 s, up to 25 s. **FAIL.**
- **RT3, the chosen exit on its first encounter** (revised after Codex's review, 2026-12-20 22:59; the old wording, 360 degrees plus the exit angle, let a car miss its exit: on the north ring node 0 to ramp 4 is four edges, and twenty edges in 30 s is 450 degrees, still inside it): every car takes the exit it chose on entry the first time it reaches it, and leaves within 60 s of entering (the bound kept from d24d81d01, so a slow car that takes the right exit still fails; a car held 61 s is a control that must fail). A deliberate extra lap is a separate control that must fail RT3. Today: up to 2060 degrees round. **FAIL.**
- **RT4, no harm:** no traffic car loses health on the ring. Today: up to 102. **FAIL.**
- **RT5, every through movement covered** (revised the same way: ten cars making the same trip would pass the old test): each through movement by map node is seen at least once, north 0→4, 0→8, 8→0, 8→4 and south 0→8, 4→0, 4→8, 8→0 (the ramp at node 4 is outbound only on the north ring and inbound only on the south), and at least 10 cars enter, so a quiet run cannot pass.
- **Break:** `--rbt-break=aim` restores today's aim (`look_on` 10, `turn_at` 9 on rings). RT1 must turn red (the aim fault is RT1's control; the extra lap is RT3's, and the 61 s hold RT3's time bound). That this check can fail is already shown above: today's code is the broken case.
- **Sweep:** four entries, one per ring, `secs` 300, `weight` 2, lane Mac. Not core.

Which rings: walaby says the east end's pair (2026-12-20 22:59), so the first run is East End South, then North; the lake rings after.

**Done when:** RT1 to RT5 pass at all four rings on one recorded revision. The aim break turns RT1 red; the extra-lap and 61 s controls turn RT3 red. `junctions` (one six-arm pick) and `traffic` are unchanged against the same revision. One windowed look at Lake Fields at 1080p on the PC, by a reader who did not build it, against these criteria written now:
1. cars round the ring stay between its edge lines;
2. no car stands on the ring with no car ahead of it;
3. entering cars wait at the line only while ring traffic is near.

## 7. Not checked

- **Where walaby was.** He said "the west end". There is no roundabout there (section 1). He was not asked. The default above is all four single-lane rings.
- **The other two rings:** `roundabout_east_end_north` and `roundabout_lake_town` were not measured. They share the cause (places 6.8 to 7.8 m apart, lane radius 17.5 and 18.6 m), and they are owed in the fix's check.
- **What the stopped car at Lake Fields was against:** only the hit's body (`Street`, the cell's static road body) and the face's steepness are known, not the exact piece (the road's inner edge over the island's ground). Not looked at in a picture.
- **Weather and night:** rain (`wet_speed`, `wet_gap`) and night were not run. Buses and the long vehicles were not seen on the rings (none was spawned there in these runs).
- **Self-drive** (the player's N) on these rings cuts inside too, by its own look-ahead (`core/self_drive.gd:567`, 6 to 19 m). `EASTEND` passes, but its lane keeping on the ring was not measured.
- **The model in section 2** is kinematic (no tyre slip, no body roll). The measured offsets agree with it but do not prove its numbers.
- **Design figures:** only SCDOT's table (citing NCHRP 672) was read at source. FHWA's Exhibit 6-19 and NCHRP 1043 were not (section 4).
- **Frame cost:** not measured. The fix adds a few sums per car on a ring.
- **Budget:** about 17 minutes of one headless Godot copy for the four runs; this session's own tokens have no meter here, so they are **unknown**.
