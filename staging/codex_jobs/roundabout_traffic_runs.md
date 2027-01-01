# Roundabout traffic

Each run used 180 game seconds (10800 steps) with the same command and a separate trace file.

    godot --headless --audio-driver Dummy --fixed-fps 60 --path . --log-file LOG tools/roundabout_traffic.tscn -- --solo --map=base:region --no-capture --weather=clear --rbt=RING --rbt-trace=TRACE --bake=off

## Geometry

Each ring has 16 places at 22.5° intervals, nominal radius 17.5 m. The actual Road Stop radii span 17.485–17.512 m and the East End radii span 17.500–17.536 m. Angles are measured outward from +x towards +z. Distances follow the plan from the ring place. The first junction is the next shared place, or the named motorway join for a ramp. Both bridges are 95 m. The two-way arms share one place for both directions. The one-way ramps use separate places.

| Ring | Place | Arm | Direction | Angle ° | First place m | First junction m | Full length m |
|---|---:|---|---|---:|---:|---:|---:|
| east_end_north | 0 | col_6_2 | both | -90.0 | 51.0 | 995.6 | 995.6 |
| east_end_north | 4 | col_6_2_to_east_west_1 | out | 180.0 | 30.0 | 992.02 | 992.02 |
| east_end_north | 8 | col_6_2_bridge | both | 90.0 | 20.5 | 95.0 | 95.0 |
| east_end_south | 0 | col_6_2_bridge | both | -90.0 | 20.5 | 95.0 | 95.0 |
| east_end_south | 4 | east_west_to_col_6_2_1 | in | 180.0 | 30.0 | 768.6 | 768.6 |
| east_end_south | 8 | col_6_2_south | both | 90.0 | 52.5 | 1839.4 | 9639.4 |
| road_stop_west | 0 | road_stop_off_south | in | -90.0 | 30.0 | 768.96 | 768.96 |
| road_stop_west | 4 | row_3_1 | both | 180.0 | 36.87 | 294.85 | 10008.8 |
| road_stop_west | 8 | road_stop_on_south | out | 90.0 | 30.0 | 1011.42 | 1011.42 |
| road_stop_west | 12 | row_3_1_bridge | both | 0.0 | 20.5 | 95.0 | 95.0 |
| road_stop_east | 0 | road_stop_on_north | out | -90.0 | 30.0 | 1006.64 | 1006.64 |
| road_stop_east | 4 | row_3_1_bridge | both | 180.0 | 20.5 | 95.0 | 95.0 |
| road_stop_east | 8 | road_stop_off_north | in | 90.0 | 30.0 | 768.7 | 768.7 |
| road_stop_east | 12 | row_3_1_east | both | 0.0 | 36.88 | 355.15 | 9140.15 |

The east ring shares entrances and exits at 4 and 12. East End south shares them at 0 and 8. East End north shares them at 0 and 8. Each has a 30 m straight ramp mouth. Road Stop has an extra arm, with a separate outgoing ramp at 0. That allows seven movements against four at East End south. The extra stream can affect headways. The east bridge entry at 4 and the following ring arc have the same geometry as the East End south bridge entry at 0 after rotation, within rounding.

## Original east failure

RT1 at 113 s was an inward excursion after the bridge entry. Car 110 was already 1.03 m inward at 112.8 s on 4>5. The log showed steer −0.65, speed 3.7 m/s, no leader, back or dodge. It reached 16.2 m radius on 5>6 while accelerating, then returned outward. The centre followed a tighter path than the 17.5 m lane. The 1.25 m error exceeds the 1 m limit. The incoming arm is radial, so the car has to turn onto the ring. The trace establishes the path, but cannot isolate a particular steering parameter.

RT2 was a queue on the east approach to place 12. Car 12 stood from 8.9 to 28.4 s at x 434.39 behind car 7 at x 424.90. The van at the give-way line was held for 19.4 s. The Borg behind it was waiting with an empty line field. Only the first car qualified for the 25 s allowance. The following car exceeded its 8 s limit. Both moved on. The queue was on the outer arm, away from the bridge. Item 774 in tools/sweep.json records this class of queue and inward tracking errors. The South note describes prolonged holds at the line, which must be distinguished from a follower’s stand.

## Final map

| Ring | Run | RT1 m | RT2 stand s | Held s | Cars on | Failed checks | Verdict |
|---|---:|---:|---:|---:|---:|---|---|
| east | 1 | 0.94 | 7.1 | 13.3 | 37 | — | PASS |
| south | 1 | 0.71 | 9.0 | 27.4 | 41 | RT2 | FAIL |
| west | 1 | 1.07 | 7.7 | 25.0 | 39 | RT1 | FAIL |
| east | 2 | 0.78 | 14.5 | 24.5 | 37 | RT2 | FAIL |
| south | 2 | 1.01 | 6.5 | 12.3 | 39 | RT1 | FAIL |
| west | 2 | 0.98 | 16.6 | 23.0 | 41 | RT2 | FAIL |
| east | 3 | 1.12 | 9.0 | 15.9 | 29 | RT1, RT2 | FAIL |
| south | 3 | 0.71 | 9.8 | 9.5 | 32 | RT2 | FAIL |
| west | 3 | 1.18 | 24.9 | 25.0 | 38 | RT1, RT2 | FAIL |

## East End tracking comparison

The South bridge entry is at 0. Its 1>2 stretch is the same part of the turn as east 5>6, one place after the bridge mouth. The van ran inside the lane without a leader, back or dodge, just like the east Borg. The three-arm ring reproduced both criteria across two runs. The measured bridge geometry and the repeated errors point to traffic behaviour. The extra arm can alter arrival timing, but the failures do not require it.

    RBTRAFFIC why 100.8 s: a base:van RT1 1.00 m off the lane, out 0.0 s at r 16.5, -121 deg, heading -34 deg, 4.9 m/s, stretch (1993, 1048576)>(1994, 1048576) (1>2) next (1995, 1048576), line '', back 0.0, dodge 0.0, still 0.0, round false, waiting false; steer -0.13 throttle 0.28 brake 0.00; near: ["BEHIND nothing", "CHAIN front: nothing ahead"]

    RBTRAFFIC RT1 FAIL: in the lane: worst 1.01 m off its middle (a base:van at 101 s, radius 16.5, stretch 1>2, back 0.0, dodge 0.0, still 0.0) over 14876 samples (1.0 m allowed) -- a base:van 1.00 m off at 101 s (radius 16.5); a base:van 1.00 m off at 101 s (radius 16.5); a base:van 1.00 m off at 101 s (radius 16.5); a base:van 1.01 m off at 101 s (radius 16.5); a base:van 1.01 m off at 101 s (radius 16.5) (and 7 more)


## East End comparison

East End south run 1 has the same unexcused follower failure on the one-way approach at place 4. The van stopped behind the held Borg. Its stand lasted 9.0 s. A separate sedan exceeded the 25 s line allowance. The matching follower failure on a three-arm ring rules out the fourth arm or a shared exit as a necessary condition for RT2. No ring or arm changes were made.

    RBTRAFFIC why 25.0 s: a base:van stood at r 41.4, 180 deg, heading 180 deg, 0.0 m/s, stretch (1960, 1048576)>(1961, 1048576) (-1>4) next (1996, 1048576), line '', back 0.0, dodge 0.0, still 0.0, round false, waiting true; steer -0.01 throttle 0.00 brake 1.00; near: ["base:borg_220 r 32.8 at -180 deg, 0.1 m/s, 8.6 m off, stretch -1>4", "base:sedan r 51.2 at 180 deg, 0.1 m/s, 9.8 m off, stretch -1>4", "BEHIND base:borg_220 (VehicleBody3D) r 32.8 at -180 deg, 8.6 m off, 0.1 m/s, room 3.2 waiting", "CHAIN base:borg_220 at (9517.0, 17.0, -307.0) 0.1 m/s stretch (1960, 1048576)>(1961, 1048576) line \'held\' held 9 waiting room inf | front: nothing ahead"]

    RBTRAFFIC RT2 FAIL: no standing: longest stand 9.0 s (8 allowed), longest held at the line 27.4 s (25 allowed), of that standing counted as waiting by ambient 8.6 s (a diagnostic, not excused) -- a base:van stood 8 s at radius 41.4 at 25 s (off it, 8 s of it waiting by ambient; line '', not excused: not held); a base:sedan held at its line 25 s at 67 s; a base:sedan held at its line 25 s at 67 s; a base:sedan held at its line 25 s at 67 s; a base:sedan held at its line 25 s at 67 s (and 36 more)

Original Road Stop east

    RBTRAFFIC RT1 FAIL: in the lane: worst 1.25 m off its middle (a base:borg_220 at 113 s, radius 16.2, stretch 5>6, back 0.0, dodge 0.0, still 0.0) over 16219 samples (1.0 m allowed) -- a base:borg_220 1.03 m off at 113 s (radius 16.5); a base:borg_220 1.04 m off at 113 s (radius 16.5); a base:borg_220 1.05 m off at 113 s (radius 16.4); a base:borg_220 1.06 m off at 113 s (radius 16.4); a base:borg_220 1.07 m off at 113 s (radius 16.4) (and 35 more)

    RBTRAFFIC RT2 FAIL: no standing: longest stand 19.5 s (8 allowed), longest held at the line 22.4 s (25 allowed), of that standing counted as waiting by ambient 18.6 s (a diagnostic, not excused) -- a base:borg_220 stood 8 s at radius 42.2 at 17 s (off it, 8 s of it waiting by ambient; line '', not excused: not held); a example_car:kestrel stood 8 s at radius 42.0 at 128 s (off it, 8 s of it waiting by ambient; line '', not excused: not held); a example:runabout stood 8 s at radius 42.4 at 151 s (off it, 8 s of it waiting by ambient; line '', not excused: not held); a base:borg_220 stood 8 s at radius 40.2 at 176 s (off it, 8 s of it waiting by ambient; line '', not excused: not held)

    RBTRAFFIC why 16.9 s: a base:borg_220 stood at r 42.2, -2 deg, heading -0 deg, 0.0 m/s, stretch (1041, 1048576)>(1040, 1048576) (-1>12) next (2099, 1048576), line '', back 0.0, dodge 0.0, still 0.0, round false, waiting true; steer 0.00 throttle 0.00 brake 1.00; near: ["base:van r 32.7 at -3 deg, 0.0 m/s, 9.5 m off, stretch -1>12", "BEHIND base:van (VehicleBody3D) r 32.7 at -3 deg, 9.5 m off, 0.0 m/s, room 4.1 waiting", "CHAIN base:van at (425.0, 19.0, 4748.0) 0.0 m/s stretch (1041, 1048576)>(1040, 1048576) line \'held\' held 9 waiting room inf | front: nothing ahead"]


### east1

    RBTRAFFIC RT1 ok: in the lane: worst 0.94 m off its middle (a base:sedan at 108 s, radius 16.6, stretch 5>6, back 0.0, dodge 0.0, still 0.0) over 13436 samples (1.0 m allowed)
    RBTRAFFIC RT2 ok: no standing: longest stand 7.1 s (8 allowed), longest held at the line 13.3 s (25 allowed), of that standing counted as waiting by ambient 6.3 s (a diagnostic, not excused)
    RBTRAFFIC RT3 ok: the chosen exit: 35 of 37 cars on left by it, at most 250 degrees round
    RBTRAFFIC RT4 ok: no harm on the ring
    RBTRAFFIC RT5 ok: movements seen ["12>0", "4>12", "12>4", "4>0", "8>12", "8>0", "8>4"]; 37 cars came on (0 taken out of the traffic while on); arrivals by place { 12: 17, 4: 15, 8: 5 }, exits given { "12>0": 9, "4>12": 8, "12>4": 8, "4>0": 7, "8>12": 2, "8>0": 2, "8>4": 1 }, exits completed { "12>0": 8, "4>12": 7, "12>4": 8, "4>0": 7, "8>12": 2, "8>0": 2, "8>4": 1 }
    RBTRAFFIC: PASS

### south1

    RBTRAFFIC RT1 ok: in the lane: worst 0.71 m off its middle (a base:borg_220 at 18 s, radius 16.8, stretch 5>6, back 0.0, dodge 0.0, still 0.0) over 15973 samples (1.0 m allowed)
    RBTRAFFIC RT2 FAIL: no standing: longest stand 9.0 s (8 allowed), longest held at the line 27.4 s (25 allowed), of that standing counted as waiting by ambient 8.6 s (a diagnostic, not excused) -- a base:van stood 8 s at radius 41.4 at 25 s (off it, 8 s of it waiting by ambient; line '', not excused: not held); a base:sedan held at its line 25 s at 67 s; a base:sedan held at its line 25 s at 67 s; a base:sedan held at its line 25 s at 67 s; a base:sedan held at its line 25 s at 67 s (and 36 more)
    RBTRAFFIC RT3 ok: the chosen exit: 39 of 41 cars on left by it, at most 254 degrees round
    RBTRAFFIC RT4 ok: no harm on the ring
    RBTRAFFIC RT5 ok: movements seen ["0>8", "4>8", "4>0", "8>0"]; 41 cars came on (0 taken out of the traffic while on); arrivals by place { 0: 16, 4: 20, 8: 5 }, exits given { "0>8": 16, "4>8": 10, "4>0": 10, "8>0": 5 }, exits completed { "0>8": 15, "4>8": 10, "4>0": 9, "8>0": 5 }
    RBTRAFFIC: FAIL

### west1

    RBTRAFFIC RT1 FAIL: in the lane: worst 1.07 m off its middle (a base:van at 4 s, radius 16.4, stretch 13>14, back 0.0, dodge 0.0, still 0.0) over 19470 samples (1.0 m allowed) -- a base:van 1.00 m off at 3 s (radius 16.5); a base:van 1.01 m off at 3 s (radius 16.5); a base:van 1.02 m off at 3 s (radius 16.5); a base:van 1.02 m off at 3 s (radius 16.5); a base:van 1.03 m off at 3 s (radius 16.5) (and 35 more)
    RBTRAFFIC RT2 ok: no standing: longest stand 7.7 s (8 allowed), longest held at the line 25.0 s (25 allowed), of that standing counted as waiting by ambient 9.5 s (a diagnostic, not excused)
    RBTRAFFIC RT3 ok: the chosen exit: 37 of 39 cars on left by it, at most 254 degrees round
    RBTRAFFIC RT4 ok: no harm on the ring
    RBTRAFFIC RT5 ok: movements seen ["4>8", "12>4", "0>4", "12>8", "0>8", "4>12", "0>12"]; 39 cars came on (0 taken out of the traffic while on); arrivals by place { 4: 7, 12: 17, 0: 15 }, exits given { "4>8": 4, "12>4": 9, "12>8": 8, "0>4": 5, "0>8": 5, "4>12": 3, "0>12": 5 }, exits completed { "4>8": 4, "12>4": 8, "0>4": 5, "12>8": 8, "0>8": 5, "4>12": 3, "0>12": 4 }
    RBTRAFFIC: FAIL

### east2

    RBTRAFFIC RT1 ok: in the lane: worst 0.78 m off its middle (a base:van at 97 s, radius 16.7, stretch 5>6, back 0.0, dodge 0.0, still 0.0) over 15108 samples (1.0 m allowed)
    RBTRAFFIC RT2 FAIL: no standing: longest stand 14.5 s (8 allowed), longest held at the line 24.5 s (25 allowed), of that standing counted as waiting by ambient 13.7 s (a diagnostic, not excused) -- a base:sedan stood 8 s at radius 42.0 at 145 s (off it, 8 s of it waiting by ambient; line '', not excused: not held)
    RBTRAFFIC RT3 ok: the chosen exit: 35 of 37 cars on left by it, at most 252 degrees round
    RBTRAFFIC RT4 ok: no harm on the ring
    RBTRAFFIC RT5 ok: movements seen ["12>0", "4>12", "12>4", "4>0", "8>12", "8>0", "8>4"]; 37 cars came on (0 taken out of the traffic while on); arrivals by place { 12: 15, 4: 18, 8: 4 }, exits given { "12>0": 8, "4>12": 9, "12>4": 7, "4>0": 9, "8>12": 2, "8>0": 1, "8>4": 1 }, exits completed { "12>0": 8, "4>12": 8, "12>4": 7, "4>0": 8, "8>12": 2, "8>0": 1, "8>4": 1 }
    RBTRAFFIC: FAIL

### south2

    RBTRAFFIC RT1 FAIL: in the lane: worst 1.01 m off its middle (a base:van at 101 s, radius 16.5, stretch 1>2, back 0.0, dodge 0.0, still 0.0) over 14876 samples (1.0 m allowed) -- a base:van 1.00 m off at 101 s (radius 16.5); a base:van 1.00 m off at 101 s (radius 16.5); a base:van 1.00 m off at 101 s (radius 16.5); a base:van 1.01 m off at 101 s (radius 16.5); a base:van 1.01 m off at 101 s (radius 16.5) (and 7 more)
    RBTRAFFIC RT2 ok: no standing: longest stand 6.5 s (8 allowed), longest held at the line 12.3 s (25 allowed), of that standing counted as waiting by ambient 6.1 s (a diagnostic, not excused)
    RBTRAFFIC RT3 ok: the chosen exit: 38 of 39 cars on left by it, at most 254 degrees round
    RBTRAFFIC RT4 ok: no harm on the ring
    RBTRAFFIC RT5 ok: movements seen ["4>8", "0>8", "4>0", "8>0"]; 39 cars came on (0 taken out of the traffic while on); arrivals by place { 4: 26, 0: 8, 8: 5 }, exits given { "4>8": 13, "4>0": 13, "0>8": 8, "8>0": 5 }, exits completed { "4>8": 13, "0>8": 8, "4>0": 12, "8>0": 5 }
    RBTRAFFIC: FAIL

### west2

    RBTRAFFIC RT1 ok: in the lane: worst 0.98 m off its middle (a base:pickup at 55 s, radius 16.5, stretch 13>14, back 0.0, dodge 0.0, still 0.0) over 16860 samples (1.0 m allowed)
    RBTRAFFIC RT2 FAIL: no standing: longest stand 16.6 s (8 allowed), longest held at the line 23.0 s (25 allowed), of that standing counted as waiting by ambient 15.6 s (a diagnostic, not excused) -- a base:pickup stood 8 s at radius 41.2 at 16 s (off it, 8 s of it waiting by ambient; line '', not excused: not held); a base:pickup stood 8 s at radius 41.8 at 88 s (off it, 8 s of it waiting by ambient; line '', not excused: not held)
    RBTRAFFIC RT3 ok: the chosen exit: 40 of 41 cars on left by it, at most 254 degrees round
    RBTRAFFIC RT4 ok: no harm on the ring
    RBTRAFFIC RT5 ok: movements seen ["4>8", "0>4", "12>4", "12>8", "0>8", "4>12", "0>12"]; 41 cars came on (0 taken out of the traffic while on); arrivals by place { 4: 9, 0: 20, 12: 12 }, exits given { "4>8": 5, "0>4": 7, "12>4": 6, "12>8": 6, "0>8": 7, "4>12": 4, "0>12": 6 }, exits completed { "4>8": 5, "0>4": 7, "12>4": 6, "12>8": 6, "0>8": 6, "4>12": 4, "0>12": 6 }
    RBTRAFFIC: FAIL

### east3

    RBTRAFFIC RT1 FAIL: in the lane: worst 1.12 m off its middle (a base:pickup at 163 s, radius 16.4, stretch 5>6, back 0.0, dodge 0.0, still 0.0) over 11354 samples (1.0 m allowed) -- a base:pickup 1.01 m off at 163 s (radius 16.5); a base:pickup 1.02 m off at 163 s (radius 16.5); a base:pickup 1.03 m off at 163 s (radius 16.5); a base:pickup 1.04 m off at 163 s (radius 16.5); a base:pickup 1.05 m off at 163 s (radius 16.4) (and 31 more)
    RBTRAFFIC RT2 FAIL: no standing: longest stand 9.0 s (8 allowed), longest held at the line 15.9 s (25 allowed), of that standing counted as waiting by ambient 8.2 s (a diagnostic, not excused) -- a base:pickup stood 8 s at radius 42.3 at 43 s (off it, 8 s of it waiting by ambient; line '', not excused: not held)
    RBTRAFFIC RT3 ok: the chosen exit: 29 of 29 cars on left by it, at most 252 degrees round
    RBTRAFFIC RT4 ok: no harm on the ring
    RBTRAFFIC RT5 ok: movements seen ["12>0", "4>12", "8>12", "12>4", "4>0", "8>0", "8>4"]; 29 cars came on (0 taken out of the traffic while on); arrivals by place { 4: 9, 12: 16, 8: 4 }, exits given { "4>12": 5, "12>0": 8, "8>12": 2, "4>0": 4, "12>4": 8, "8>0": 1, "8>4": 1 }, exits completed { "12>0": 8, "4>12": 5, "8>12": 2, "12>4": 8, "4>0": 4, "8>0": 1, "8>4": 1 }
    RBTRAFFIC: FAIL

### south3

    RBTRAFFIC RT1 ok: in the lane: worst 0.71 m off its middle (a base:borg_220 at 99 s, radius 16.8, stretch 5>6, back 0.0, dodge 0.0, still 0.0) over 12264 samples (1.0 m allowed)
    RBTRAFFIC RT2 FAIL: no standing: longest stand 9.8 s (8 allowed), longest held at the line 9.5 s (25 allowed), of that standing counted as waiting by ambient 9.0 s (a diagnostic, not excused) -- a base:van stood 8 s at radius 42.0 at 93 s (off it, 8 s of it waiting by ambient; line '', not excused: not held); a base:borg_220 stood 8 s at radius 42.2 at 130 s (off it, 8 s of it waiting by ambient; line '', not excused: not held); a example:runabout stood 8 s at radius 40.7 at 151 s (off it, 8 s of it waiting by ambient; line '', not excused: not held)
    RBTRAFFIC RT3 ok: the chosen exit: 30 of 32 cars on left by it, at most 254 degrees round
    RBTRAFFIC RT4 ok: no harm on the ring
    RBTRAFFIC RT5 ok: movements seen ["4>8", "0>8", "4>0", "8>0"]; 32 cars came on (0 taken out of the traffic while on); arrivals by place { 4: 22, 0: 7, 8: 3 }, exits given { "4>8": 11, "0>8": 7, "4>0": 11, "8>0": 3 }, exits completed { "4>8": 11, "0>8": 6, "4>0": 10, "8>0": 3 }
    RBTRAFFIC: FAIL

### west3

    RBTRAFFIC RT1 FAIL: in the lane: worst 1.18 m off its middle (a base:borg_220 at 57 s, radius 16.3, stretch 13>14, back 0.0, dodge 0.0, still 0.0) over 17449 samples (1.0 m allowed) -- a base:borg_220 1.00 m off at 57 s (radius 16.5); a base:borg_220 1.02 m off at 57 s (radius 16.5); a base:borg_220 1.03 m off at 57 s (radius 16.5); a base:borg_220 1.04 m off at 57 s (radius 16.5); a base:borg_220 1.06 m off at 57 s (radius 16.4) (and 35 more)
    RBTRAFFIC RT2 FAIL: no standing: longest stand 24.9 s (8 allowed), longest held at the line 25.0 s (25 allowed), of that standing counted as waiting by ambient 24.3 s (a diagnostic, not excused) -- a base:van stood 8 s at radius 41.2 at 48 s (off it, 8 s of it waiting by ambient; line '', not excused: not held); a base:pickup stood 8 s at radius 41.8 at 50 s (off it, 8 s of it waiting by ambient; line '', not excused: not held); a example_car:kestrel stood 8 s at radius 42.1 at 76 s (off it, 8 s of it waiting by ambient; line '', not excused: not held); a base:sedan stood 8 s at radius 39.8 at 133 s (off it, 8 s of it waiting by ambient; line '', not excused: not held); a base:borg_220 stood 8 s at radius 42.1 at 151 s (off it, 8 s of it waiting by ambient; line '', not excused: not held)
    RBTRAFFIC RT3 ok: the chosen exit: 36 of 38 cars on left by it, at most 254 degrees round
    RBTRAFFIC RT4 ok: no harm on the ring
    RBTRAFFIC RT5 ok: movements seen ["4>8", "12>4", "4>12", "12>8", "0>4", "0>8", "0>12"]; 38 cars came on (0 taken out of the traffic while on); arrivals by place { 4: 8, 12: 16, 0: 14 }, exits given { "4>8": 4, "12>4": 8, "4>12": 4, "12>8": 8, "0>4": 5, "0>8": 5, "0>12": 4 }, exits completed { "4>8": 4, "12>4": 8, "4>12": 4, "12>8": 7, "0>4": 5, "0>8": 4, "0>12": 4 }
    RBTRAFFIC: FAIL
