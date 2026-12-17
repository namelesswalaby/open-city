# One Kestrel from release to a recorded finish

17 December · 0.716 · b3f1426b · Godot 4.7.2, headless, 60 simulated physics ticks/s. Disposable user profile, plain solo start, 16 traffic and 60 pedestrians. Automated steering took the station exit and the race. The game’s own N self-drive took the public roads. One session, one assigned car, no position jumps or replacement at Plat.

| Point | Result |
|---|---|
| Release | 18 Kestrels ready. Walked through the release doors to the assigned bay. The harness selected the assigned vehicle directly at boarding distance. |
| Public road at (898, −9652) | 300 health. Pinned (219, −850) and engaged N. |
| On the entrance ramp | At (632.7, −7749.3) the car was waiting at 0.4 km/h with 300 health. The next sample was still WAIT at 24.2 km/h and 277.89 health. One second later it had 275.34. No contact identity in the log. |
| Plat | Stopped facing west at (220.2, −853.5). 11,287 m from key assignment. 12 min 55 s from release. N disengaged, the start card appeared and a 0.6 s horn hold entered the countdown. |
| Finish | 33/33, 1:44.82, session best recorded in the same car. 275.34 health. Maximum path error 1.47 m. |

## What the trip exposed

**The Kestrel took damage while waiting.** The longest continuous interval below 0.45 m/s was 36.92 s near (637, −7729) and the total was 58.7 s. The earlier run also waited on this ramp and took no damage. Single-lane passing is deliberately unavailable. A rear impact is plausible. The speed and health samples do not identify who hit whom.

**Suggested Mac driving check for 580** · Freeze the lead car on `row_-5_1_to_north_south_2` near (633, −7749) with a Kestrel between it and a following traffic car. Log both neighbours, contact IDs, speeds and the brake command before and after the stop. Release the queue after 40 s. Pass if all three stop in lane, retain full health and restart in order. Preserve the existing clear-lane pass check.

**A first-time player still has to find the start.** The automated run already knew the pin. The course code shows a nearby start inside 128 m. A discoverability check is still open. The shortest useful live test is to give a new player the keys and ask them to find a race without supplying a coordinate.

Godot static memory went from 902 to 1,992 MiB during cruise. This is a single route into a denser part of the map. Mega Mart again exceeded the 40-slab paint limit on approach. Neither observation proves a leak or explains the ramp incident.

## Reproduce

Copy [trip.gd](trip.gd) and [trip.tscn](trip.tscn) into an empty `.test/dec17` under this revision. Keep the ordinary solo switch alone so the game takes the first-join path. On macOS from the repo root, use a fresh profile.

```sh
h=$(mktemp -d "$PWD/.test/dec17/trip.XXXXXX")
python3 tools/godot_running.py gate &&
HOME="$h" CFFIXED_USER_HOME="$h" godot --headless --path . --fixed-fps 60 --quit-after 96000 res://.test/dec17/trip.tscn -- --solo
```

The original finish line was `PLAT END result FINISH    •    Best time gates 33/33 hp 275 -> 275.341403961182 dev 1.46706771850586 time 104.816666666662 car true best { "PLAT RUN": 104.816666666662 } failures 0`. The first health value was printed as an integer. Timing, traffic and contact outcomes can vary. Review the gate count, outcome, car identity and health even on exit code zero.
