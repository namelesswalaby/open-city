# A one-second gap on joining and two hitches on the road

17 December 2026 · 0.716 · macOS · core at 3ee5dc4a

**The guest join paused for 1,012 ms.** Once underway the guest averaged 56.48 fps over four minutes, with two frames longer than 60 ms. Neither sustained 13 fps nor a silent mixer recurred here. Keep the real two-machine report open. This test used loopback, a headless host and a rendered guest on one Mac. It did not exercise Windows, a remote connection or the player's speakers.

## What ran

Godot 4.7.2 debug, Forward+ Metal, Apple M1 Max, 1920 × 1080 window, 60 Hz, CoreAudio. One solo run, then one host and guest pair. Each process got a separate disposable home. The pinned region, clear noon and seed 716 start the test near (−200, −560). The [first-join trip](first_trip.md) uses the ordinary solo path instead.

The game's guest counter starts at connection. It saw 155 frames over 5.05 s, 30.7 fps, longest gap 1,012 ms. Master peaked at −31.1 dB, no mute, real audio driver. The instrument below starts **later**, when a local player exists. That distinction matters when reproducing the missing second.

The script asks for a Kestrel at 5.5 s, enters at 7 s, tunes the station with the most tracks at 9 s (Claude Radio, 70 tracks), sounds the horn at 15 s and engages N to (1900, 0) at 60 s. Each cell lists **fps / p99 ms / worst ms / frames over 60 ms**. These are elapsed frame intervals, including startup, with no slow-second aggregation.

| Time after player exists | Solo | Guest |
|---|---|---|
| 0–5.5 s | 20.82 / 393.18 / 1058.5 / 10 | 37.75 / 76.25 / 123.5 / 9 |
| 5.5–20 s | 22.54 / 109.57 / 152.8 / 41 | 48.69 / 39.13 / 126.0 / 3 |
| 20–60 s | 28.70 / 74.80 / 113.7 / 64 | 59.19 / 32.77 / 40.4 / 0 |
| 60–300 s | 44.23 / 43.50 / 67.1 / 11 | 56.48 / 32.70 / 113.3 / 2 |

The game's own startup summary omits the first five seconds. It counted 42 freezes and 10 slow seconds solo, seven freezes and zero slow seconds as guest. Guest had up to 152 squares waiting, with squares building during all seven freezes. Those events overlap in time. Their cause remains open.

The two guest driving stalls were 102.8 ms near (325, −726) and 113.3 ms near (406, −600). Render CPU plus setup sampled at 76.5 and 86.1 ms respectively. Metal returned zero for GPU timing throughout, so the GPU contribution is unknown.

Last self-drive samples showed 409 m solo and 1,492 m as guest. Both retained 300 health, both waited near (−180, −546) and neither reached the target. The longest recorded stationary counters were 42.38 s near (25, −717) solo and 35.28 s near (−180, −546) as guest, both in FOLLOW. The counter resets after a sampled move greater than 0.5 m. Neither log sampled PASS. The traffic, route progress and cache conditions differed. A single pair cannot establish the cost of networking.

## Sound

Radio reported the chosen station playing 252 ms after tuning solo and 213 ms as guest. During the drive, Master peaked at −5.4 and −5.8 dB respectively. Neither muted. The guest Cars and Radio buses both peaked at −8.0 dB. From the seat phase onward neither run had a sampled Master interval below −60 dB.

The first solo probe cached bus numbers before [the tunnel bus](../../../core/metro_sound.gd) shifted them. Discard its Cars and Radio readings. The saved probe resolves names on every frame. The follow-up solo run below checks those buses again. An active mixer cannot establish what the user heard.

## The Collar · controlled seat changes

Walaby’s nine-minute 0.716 report had four 92.2–121.7 ms hitches in 13 s, alternating between a nearly stationary Kestrel and Borg 220 at (1992.1, 35.85) and (1994.8, 37.25). The report gives positions and vehicle IDs. Whether the player was changing vehicles is an inference.

**Ten scripted changes on the empty road produced zero frames over 60 ms.** No vehicle lost health. The two positions came from the report. The heights and heading (−0.48 radians) are estimates. Both bodies were frozen, cars in traffic were disabled, and the player alternated between the ordinary exit path and direct seat selection 0.85 s later, once every four seconds. No walking or interaction prompt was required. Exclude relocation to the test site, which cost 4.65 s in one frame.

| Consecutive 20 s blocks | Frames | p99 ms | Worst ms | End health |
|---|---:|---:|---:|---:|
| Parked Kestrel | 1,197 | 21.77 | 57.6 | 300 |
| Five changes ending in Borg | 1,201 | 21.30 | 26.0 | 440 |
| Parked Borg | 1,200 | 32.17 | 49.0 | 440 |
| Five changes ending in Kestrel | 1,197 | 22.60 | 44.7 | 300 |

The 60 s lead-in also repeated the solo audio check with dynamic bus lookup. In the seat phase, Cars peaked at −10.5 dB and Radio at −7.8 dB. The station reported playing in 159 ms. Master was never muted.

Two earlier trials with traffic were unusable. The first released the driver's seat without clearing the player's vehicle and the Kestrel moved about 13 m. The second used the player's exit path and pinned the cars, but the Kestrel was destroyed and the player died before the first change. That test then accessed a freed car. The saved probe checks the player and car before proceeding. The empty-road result only isolates seat changes. The live incident remains unexplained.

## What to test next

- Keep the pinned Windows check in [501 and 502](../../../NOW.md) open. On the same guest machine record five minutes solo and five minutes joined to a second machine. Save both lag reports, the actual audio output selected and whether horn and radio are audible. Keep both machines on the same build.
- For the first second, time connection, world setup, player creation and the first presented frame separately. Correlate with [the earlier join study](../join_stall.md) and the existing loading work in 537. Do not infer an indexing or audio fix from these samples.
- At the Collar record actual contacts, nearby traffic, camera changes and seat events in a live run. Keep relocation costs out of the comparison. The [entrance ramp](first_trip.md) is a second location where contact identity matters.

## Reproduce on macOS

Use an empty scratch directory under the game root. The [pair runner](match.py) uses a random high port with the ordinary game host. Join locally. The [second runner](later.py) uses the [same probe](probe.gd) for the controlled Collar trial. The scripts check for a free game window and give each process its own disposable profile. Each run writes logs under the scratch directory. Stop on a failed gate.

```sh
set -e
mkdir -p .test/dec17
cp staging/chatgpt/driving/probe.gd staging/chatgpt/driving/probe.tscn .test/dec17/
python3 staging/chatgpt/driving/match.py
python3 staging/chatgpt/driving/later.py ring
```

Check for the guest join line, both cruise markers, all four phases per client, ten exit and entry pairs, four completed controls and full vehicle health. Compare frame distributions over repeated runs. The host's headless timing and dummy output are excluded.
