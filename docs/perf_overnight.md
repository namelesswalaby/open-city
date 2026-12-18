# Overnight speed work (branch `perf/overnight`, 2026-12-17)

*Written by Claude, on the PC, overnight 2026-12-17 to 18. Every change is its own commit on `perf/overnight`; nothing is on `main`.*

walaby, 2026-12-17, evening: "my buddy who has a degree in some kind of code related field ... said that we can make
this game at least 10x faster without cutting a single feature. want to give it a shot overnight in a separate branch?"

## The result

**About 20 to 30% more frames a second in the busy places, not 10x.** 1920 x 1080 window on this PC (RTX 3060), vsync
off, the debug program players run, `tools/release_bench.gd --bench-all`; `main` (as `aed7fc1e`) and this branch, each
measured twice back to back the same way, the second run of each with the city's kept files already checked:

| place | main, run 1 / 2 | branch, run 1 / 2 | mean, main -> branch |
|---|---|---|---|
| start (the spawn, first 30 s) | 48.6 / 52.0 fps | 54.1 / 74.6 fps | 50.3 -> 64.4 (+28%) |
| station (Yards platform, a train in) | 33.5 / 40.5 | 44.3 / 52.0 | 37.0 -> 48.2 (+30%) |
| pickup at 6 km/h | 40.7 / 52.6 | 56.5 / 54.7 | 46.7 -> 55.6 (+19%) |
| hover at 95 m | 183.5 / 187.2 | 228.4 / 211.0 | 185.4 -> 219.7 (+19%) |
| Oxgate's crossroads | 298.2 / 290.9 | 367.5 / 364.2 | 294.6 -> 365.9 (+24%) |

Runs differ by up to a third at the start (what the loader and the kept city are doing in those 30 s), so read the
means. **A correction**: during the night the gains were first put at +31% to +62%, against a first measurement of
`main` (the table under "Where the time went") that was a cold first run, paying for the kept city's checks of a new
version and an unwarmed disk. The table above is the fair one.

## Why not 10x

Not 10x. The frame in the busy places is mostly the game's own scripts (GDScript), run twice in a slow frame (once
for each 60 Hz physics step). The physics engine itself is 0.4 ms of a 9 ms step, and the graphics card's 6 to 9 ms
a frame caps those places near 110 to 160 fps even if every script cost nothing. What could be done without cutting
anything was done one change at a time, each its own commit; all but one (the traffic's beat, 7 below) leave what the
game does exactly as it was.

## How it was measured

- **The frame, as a player sees it**: `tools/release_bench.gd --bench-all` (new switch): the cost tour's five places
  (the start, the Yards platform with a train in, a pickup at 6 km/h, a helicopter hovering at 95 m, Oxgate's
  crossroads), 30 s each, in a 1920 x 1080 window on this PC (RTX 3060), vsync off, the debug build players run.
- **What each script costs**: `tools/prof_listen.py` (new) is Godot's own script profiler without the editor: the game
  is started with `--remote-debug tcp://127.0.0.1:PORT` and this stands in for the debugger, adding up every
  function's own time and its time with what it calls. Read it for ranking: it slows the game while it listens.
- **The physics step split**: `--stepsplit` (`tools/step_split.gd`, new): scripts 9.06 ms of a step at downtown,
  everything after them (Jolt's step, navigation, messages) 0.48 ms.
- `tools/step_cost.gd` (item 464's check) gives each script's share of a step; it can now stand at `spawn` too.

## Where the time went (a cold first run of `main`, the night's first measure)

| place | fps | frame ms | render CPU ms | GPU ms |
|---|---|---|---|---|
| start | 32.9 | 29.6 | 2.95 | 8.14 |
| station | 32.5 | 30.8 | 4.26 | 8.38 |
| pickup | 30.8 | 32.5 | 3.72 | 8.36 |
| hover | 143.5 | 7.0 | 1.47 | 3.27 |
| crossroads | 253.3 | 4.0 | 0.52 | 1.58 |

Downtown's step of scripts (headless): traffic 2.4 ms, the city's loader 2.0, trains 1.4, cars 1.4 (36 of them), people
0.7, the player 0.3, 200 loose bodies 0.2.

## What changed (one commit each, in order)

1. **The metro's `under_at()` looks only at the stretches near the point** (`core/lines.gd`). Every car asks "is this
   point in water" each step, which asks whether the point is in a metro tunnel; that went through all 452 tunnel
   stretches and every station hall, some 35 us a call, about 1 ms of a 9 ms step. A 64 m grid now lists which
   stretches and halls reach each square, in their own order, so the first match is the same.
   Check: `--underindex` (`tools/under_index.gd`), 6,024 points against the whole list, PASS; its break FAILs.
2. **People out of view are not posed that frame** (`core/figure.gd`). Every person near enough to be fully drawn
   had their limbs, foot rays, phone and talk worked out every frame, seen or not. A person walking, standing or
   sat down plainly, more than 4 m outside every side of the camera's view, now waits; the time is kept and given
   to the next pose (the stride carries on where it would have been), and nobody goes more than a second unposed.
   Anyone limp, hurt, in pieces, acting, sitting down or getting up, holding something or flinching is posed every
   frame as before. `--figure-cull-off` turns it off. Check: `res://tools/figure_cull.tscn` (in a window), PASS;
   with `--figure-cull-off` FAIL. The rendered rig check (`tools/human_rig.tscn`) PASS.
3. **The water check and the seat settings worked out once** (`core/buoyancy.gd`, `core/kinds.gd`, `core/seats.gd`).
   The ground height under a hull point was worked out twice; the seat tables were made afresh at each of some 65
   calls a frame. Checks: sitpeople PASS (its break FAILs), sit PASS.
4. **The platform announcements read each train's lateness once a frame** (`core/metro_voice.gd`), not once per
   platform. Check: metro_voice PASS.
5. **The middle level makes a tile's file path only when it reads the file** (`core/middle.gd`): about 100 strings a
   frame downtown for tiles already known to have no file.
6. **The trains' "where is train n now" kept by line and number** (`core/trains.gd`), not under a key made as text,
   about 280 times a step. Check: trains (core) PASS.
7. **Traffic far from every player decides on a beat** (`mods/base/scripts/ambient.gd`, `mods/base/traffic/reach.json`).
   **This one changes behaviour slightly; it is yours to keep or drop** (`think_every: 1` in reach.json, or
   `--think-all`, undoes it). `docs/lessons/what_we_missed.md` row 5, "cheap when far". A car more than 60 m from
   every player decides every second physics step, its controls held between (its body still moves every step); the
   skipped time is handed to its next decision. It decides every step while backing up, going round a wreck, fleeing
   or in a temper, and, while moving, near the junction ahead, coming to a line or light, or waiting. Standing on
   its brakes it may decide on the beat (it moves off at most 1/60 s later). Checks: traffic, carsnear, longdrive
   (core), roadlife: all PASS.

Tried and taken back: caching each junction's part of the saved-square stamps (`core/baked.gd`). Compared against the
old code on 625 squares it gave 84 different stamps; the cause was not found, so it was reverted. Two runs in opposite
orders showed the stamps themselves are steady (no bug there).

## Multiplayer: how many players before it breaks (walaby: "see how many players you can get on it before it crashes")

`tools/players_crowd.gd` (`--playercrowd`, new): a guest that walks about by itself and turns a new way every few
seconds, and a host that prints its frame every 5 s. A headless host on region.json, guests joining every 40 s, all
**on this one PC** (Sherry and Mark could not be reached from this session: no SSH connection is saved), so the
guests and the host share its 20 threads. The numbers are a worst case for the host.

- **It filled and did not crash.** The cap is 16 guests plus the host (`MAX_PLAYERS` in `core/net.gd` counts guests):
  17 players were in at once.
- **The host's cost grows with every player who goes somewhere else**, because each brings their own streets, traffic
  and people to simulate. The host's frame (headless, nothing drawn): 7 ms with 1 to 5 players, 19 ms at 8, 55 ms at
  10, about 150 ms at 15 to 17. Past four physics steps' worth a frame, the world runs slower than the clock (item 483's
  rule), which it did from about 11 players. A host drawing a window as well would be slower still.
- **Guests were dropped with no reason given.** At the busiest, 3 of 16 guests were cut off by the link's own timeout
  (10 of 16 in a first run where the guests were not held to 20 fps and starved the host of CPU). There is no timeout of
  the game's own; ENet's fired. A guest with a window is sent to the title with "The host left the game.", which is not
  what happened.
- **A full game says "Could not connect."** (tried by setting the cap to 2 for one run, not committed): the 17th player
  is refused at the link and gets the same words as a wrong address.

What this suggests (not done: each is a design choice):
- Tell a guest why: "The game is full (16 players)" and "The host is overloaded: you were dropped" are both knowable.
- If 8 or more players spread over the map is a goal, the host needs the busiest per-player work shared out or
  thinned with distance between players (one set of traffic for players near each other already happens; players
  far apart are each a whole city's worth).
- A test with guests on Sherry and Mark, or a friend's machines, would give the host's real numbers.

## What was not done, and why

- **10x.** Even with every script free, the graphics card's 6 to 9 ms a frame caps the busy places near 110 to 160 fps
  on this PC, about 3 to 5 times where they started.
- **A release build** (Godot's export template instead of the editor program players run now): measured headless at
  downtown, the step of scripts 6.91 ms against 8.23 in the debug program, about 16% less, with some models missing
  (the export leaves `mods/` out, and a model in `mods/` needs its import). How players get the game is a change of
  what the zip holds, which is walaby's to decide.
- **Anything that changes what the game does** beyond the traffic beat (7 above): fewer physics steps a second,
  cheaper ground heights from a grid instead of the exact sum, people far off thinking on a beat as the cars now do.
  Each would save more, and each changes behaviour somewhere.
- **The trains' red check `train_apart`** fails on `main` too (9.1 to 9.6 m between two Ditch Line trains behind the
  one the check holds at the Yards; it wants 68 m). Not this branch's; reported, not mended.

## Checks run on the branch

Load check: 311 fixed, 77 roaming, exit 0, after every change. The core set (`tools/sweep.json`, `"core": true`): 35 of
36 PASS. `worldkeeps` FAILs (its guest never gets in: it waits at "MAP base:region" until killed), and FAILs the same
with `core/` and `mods/` as on `main`, on this PC: not this branch's. (Three of the core checks are `python3` commands;
this PC has no `python3`, so `tools/check.py` cannot start them: run with `python` they gave mod PASS, broken_mods
PASS, worldkeeps as said.) Also run for what was changed: trains, train_apart (red on main as well), metro_voice, sit,
sitpeople (and its break), traffic, carsnear, roadlife, the rendered rig check and the new figure_cull and under_index
checks (and their breaks).

Not verified: a guest's view of any of it in a window; walaby's machine; the Mac (Metal) at all; a long play session.

## To merge

Each commit stands alone and can be taken or left; the traffic beat (7) is the only one that changes behaviour. A DEVLOG
entry is owed at the merge (its Windows number taken then, so it does not clash with the night's other entries).
