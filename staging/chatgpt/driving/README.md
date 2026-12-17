# Two runs in the Kestrel

These local time trials use the region’s existing roads. Traffic stays in play. The turquoise car sets a fixed pace and has no collision. Best times last for the session. There are no entry fees, prizes or online records.

| Start | Where to stop facing west | Course |
| --- | --- | --- |
| Plat Run | X 219, Z −850, just west of the junction at X 250 | One street lap, 1,600 m, 33 gates. First turn is left at X −250. |
| Old Pit | X 6014, Z 4630, on the straight, 14 m east of the flags | Two dirt laps, about 1,054 m total, 48 gates. |

Approach the flags as the driver, with self-drive off. Stop on the east side, one to 27 metres short of the line. Hold the horn (H by default) for half a second. Wait for GO, then cross the line within ten seconds. The timer starts at the line. Follow the gates in order. A negative split means you’re ahead. Turn back to the start to try again.

For the slide, carry speed into a bend in the sedan or Kestrel. Turn, tap Space and release the steering key while holding the throttle. Hold the turn longer to let the back step out further. The assist fades out as you lift. Other cars retain their own setup. The optional tuning field is `handbrake.drift.assist` (0–1, absent means off).

Press V from chase view for the seat, again for cinema, and again to return. The car views add a low quarter, a roadside long lens, a moving overhead and a pursuit shot that follows the path through a slide. The camera checks each cut for clearance. The time and route cues stay on during the shot.

N starts self-drive on an open road. On a straight multi-lane stretch, a stopped vehicle can prompt a lane change after a wait. Both the pass and the return need room. A blocked adjacent lane, close turn or single lane can mean waiting. Keep steering available to take over. The races need a human driver.

| [Low quarter](../../../pictures/studio574/tail.png) | [Roadside lens](../../../pictures/studio574/apex.png) |
|---|---|
| ![Kestrel’s rear quarter on dirt](../../../pictures/studio574/tail.png) | ![Car approaching the lens](../../../pictures/studio574/apex.png) |
| ![From overhead](../../../pictures/studio574/boom.png) | ![Pursuit view](../../../pictures/studio574/pursuit.png) |

[Starting grid](../../../pictures/studio574/grid.png) · [Finish](../../../pictures/studio574/result.png)

## December 17 tests

[North Arrivals through all 33 gates](first_trip.md) · [Guest join, sound and parked-car hitches](join.md) · [A Borg through the Elm Street showroom](../elm_review/README.md)

## Check the changes

Use the [test catalogue](../../../docs/testing_catalog.md) for the physical comparisons. On an ordinary drive check whether a new player can spot the start without the coordinates, whether tapping the handbrake leaves enough momentum for the next bend and whether a camera cut loses the road. Record the place, car, weather and control used.


### Local driving evidence

The runway comparison uses the same Kestrel and sedan, a speed near 16.8 m/s and a 0.30 s handbrake pull. At 72% throttle the steering key is released shortly after the handbrake. These are scripted inputs on the test surface.

| Vehicle | Peak slip before → after | Speed one second into the test before → after |
|---|---|---|
| Sedan | 179.3° → 22.8° | 5.64 → 11.84 m/s |
| Kestrel | 179.4° → 24.2° | 4.22 → 11.40 m/s |

The race checks use the actual Kestrel’s wheels, automated steering and empty roads. Plat finished in 1:45.15 behind the ghost. Old Pit finished in 1:03.10 ahead of it. Both held 300 health. Injecting an eight-metre position jump failed the run and preserved the best.

The Collar check freezes a sedan in each of three lanes. At ten seconds the left lane opens. The two test drivers must wait, pass the centre sedan, return to their lane and still have full health. The test does not cover a guest driver or predict frame rates.

### Fifteen minutes from North Arrivals

In a disposable solo save with the ordinary 16 traffic and 60 pedestrian settings, the fresh player walked from release to the assigned Kestrel. Automated inputs drove the private exit and turned onto the public road. From (898, −9652) the test set a map pin at (205, −850) and pressed N. Self-drive reached (206.1, −853.5) at about 12:46, after 11.30 km total, with all 300 health. The remaining time was parked. No vehicle was teleported and the test never supplied steering after N.

The longest interval below 0.45 m/s during cruise was 40.5 seconds on the one-way, one-lane entrance ramp at (629, −7768). The car moved again. This trip never entered PASS. Only the separate controlled test exercises that maneuver. Check the merge in live play if this wait recurs.

This was a headless simulation at 60 physics ticks per second. The drive log’s static memory climbed from 903 to 1,993 MB from the country road into Plat. A single trip cannot distinguish loaded city assets from retained memory. The city also warned that Mega Mart exceeded its limit of 40 paint slabs. Compare a second circuit in a rendered game to investigate hitches. No frame-rate verdict from this test.

The rendered Old Pit check exited successfully but Godot reported one remaining RefCounted instance at shutdown. The short ordinary launch did not reproduce that warning. Both verbose logs mentioned the BAYER shader name on exit. The cause of the remaining instance is unconfirmed.
