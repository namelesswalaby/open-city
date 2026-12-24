## CHECKED — The boat cannot run over its new driver

`core/combat.gd:846–847`, `core/vehicle.gd:3155–3163, 3358–3365`

The host records the driver or passenger before the guest reports `in_car`. The new condition covers both seats, including passenger seat 0. At 5.4 m/s, it prevents 14.4 health damage at the default multiplier. An unrelated swimmer remains eligible for damage.

**Recheck:** Board a moving boat as driver and passenger at 50 and 150 ms round-trip latency. Confirm zero hits from that boat and damage to a nearby swimmer.

## NOTE — Every moving vehicle searches its seats before checking distance

`core/combat.gd:836–852`, `core/vehicle.gd:1243–1244`

For every vehicle moving at least 4 m/s, the host now searches the passenger array for each eligible player, even across town. With 100 moving vehicles and 16 eligible players, that is up to 1,600 searches per physics tick. Moving the new condition below the two existing position checks would avoid searches for distant players.

**Recheck:** Count seat searches before and after the move with the same traffic and players. Confirm identical run-over results.

## NOTE — The reported regression check arrives separately

`DEVLOG.md:83648–83655`, `core/combat.gd:830`

The entry reports 0 hits in 8 attempts at each of two latencies and a deliberately broken run failing at 4.4 m/s. This commit contains the fault switch but no `tools/boat_head.gd`. The entry acknowledges that split. The check's ability to catch the fault cannot be independently assessed here.

**Recheck:** When reviewing the test landing, confirm it observes the host granting the seat before counting a hit, and that deliberately disabling the fix produces a failure.

## NOT CHECKED

- Live host and guest behaviour, health changes and timing.
- Actual physics-tick cost under traffic.
- The later regression test and its reported runs.
- Geometry, collision shapes and walking routes. This landing changes none of them.
