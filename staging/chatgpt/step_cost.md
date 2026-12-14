# Downtown host cost per physics step

## Proved

Tested at `6975ae6e` with items 498–500 already present. All eight runs passed the 25 ms ST3 limit. The untouched host measured **7.0 ms** before the trials and **6.4 ms** after restoration.

Milliseconds per step, one change at a time. Each row uses the same initial baseline. Negative differences mean a faster bypass.

| Work | Forced frequent | Untouched | Bypassed | Bypassed minus untouched |
|---|---:|---:|---:|---:|
| Flyby weather and hold queries | 6.8 | 7.0 | 6.7 | -0.3 |
| Walker vehicle scan | 7.1 | 7.0 | 7.0 | 0.0 |
| Train obstacle check | 7.2 | 7.0 | 6.4 | -0.6 |

The two unchanged runs differ by 0.6 ms. Every bypass falls within that range. Trains show the largest frequent-to-bypass spread at 0.8 ms, but restoring the train check also yielded 6.4 ms. These trials do not establish a repeatable saving from removing any of the three remaining checks.

## Method

At (218, −2341), `tools/still.gd` waits for streaming, allows 10 s to settle and samples 30 s. ST3 divides accumulated engine and script physics time by physics steps. The separate Godot frame statistic measures something else. Each process had a 299 s deadline.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --still --map=base:region
```

Each frequent run forces earlier scheduling on the current source. Each bypass skips that work for measurement only. Both start from the same clean revision. None of these temporary changes is a gameplay proposal.

- 498 · `core/flybys.gd` · Force the weather refresh branch every host step. For the bypass, keep the timer and substitute zero wind and an empty hold reason for the two queries.
- 499 · `core/npc.gd` · Force the scan-first branch in `_bumped_by`. For the bypass, short-circuit the vehicle scan after the nearby-player test.
- 500 · `core/trains.gd` · Force `near` true in `_look_now`. For the bypass, short-circuit the server call to `_meet`.

## Run log

In execution order. Other headless Godot processes were counted at launch. Their workload and the simulated population were uncontrolled. One observation per variant cannot establish a repeatable saving or isolate the historical cost of a commit.

```text
Tip A | 69.85 s | 2 other headless | PASS
STILL 4307 frames, physics 7.0 ms a step (worst frame 39.4), 0.18 physics steps a frame; Godot's physics time 12.0 ms
flybys frequent | 65.73 s | 1 other headless | PASS
STILL 4322 frames, physics 6.8 ms a step (worst frame 26.4), 0.17 physics steps a frame; Godot's physics time 11.9 ms
flybys bypass | 64.52 s | 1 other headless | PASS
STILL 4341 frames, physics 6.7 ms a step (worst frame 15.7), 0.17 physics steps a frame; Godot's physics time 13.6 ms
npc frequent | 63.07 s | 1 other headless | PASS
STILL 4321 frames, physics 7.1 ms a step (worst frame 44.2), 0.17 physics steps a frame; Godot's physics time 14.3 ms
npc bypass | 64.83 s | 0 other headless | PASS
STILL 4319 frames, physics 7.0 ms a step (worst frame 45.0), 0.17 physics steps a frame; Godot's physics time 11.3 ms
trains frequent | 65.11 s | 0 other headless | PASS
STILL 4322 frames, physics 7.2 ms a step (worst frame 29.7), 0.17 physics steps a frame; Godot's physics time 15.5 ms
trains bypass | 63.7 s | 0 other headless | PASS
STILL 4323 frames, physics 6.4 ms a step (worst frame 26.1), 0.17 physics steps a frame; Godot's physics time 11.7 ms
Tip B | 63.37 s | 0 other headless | PASS
STILL 4345 frames, physics 6.4 ms a step (worst frame 13.9), 0.17 physics steps a frame; Godot's physics time 11.4 ms
```

Next item is the next eligible red from a new sweep under PACK.md.
