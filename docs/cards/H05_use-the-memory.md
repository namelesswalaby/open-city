# H05: a place you have been to comes back at once for the whole session, on a machine with memory to spare (the cheap way)

**Who:** not yet given. **Model:** Opus. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** the two landings that move kept-file reads off the main thread are on main (they change `core/city.gd`, the same file). At 1fc45669d they are not. Oxgate's pieces come first; this starts when a machine has room.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `core/city.gd` (where `keep_mb` is set at start), one new data file for the numbers (name (E): `mods/base/stream/memory.json`), `mods/base/rules/view_distance.json` (`max` only), `tools/keep_squares.gd` (a longer route), `tools/sweep.json`.
**Must not touch:** how a square is kept or put back (`_keep`, `_free_one`). The map's "stream" block. The 14 shaping scripts. The View distance rule's default. Holding a whole town in memory: the dear way, not ordered.

**What is true today** (each fact with where it was read)
- `keep_mb` is 2,048, in the `STREAM` list in a script (`core/city.gd:145`). It is not in a data file. Two things change it: a map's "stream" block (`core/city.gd:110`, `:305`) and `--stream-keep_mb=N` (`core/city.gd:309`).
- A map's "stream" block is a map setting, so it is in every kept square's stamp (`core/baked.gd:163` to `:166`). A number changed there throws away each player's kept city. Do not use it.
- `core/city.gd` is not one of the 14 shaping scripts (`core/baked.gd:60`). A change to it keeps the kept city.
- Nothing in `core/` reads how much memory the machine has (searched at 1fc45669d).
- A square's size is measured as it is built: the process's memory and the card's together (`core/city.gd:1870`). With no window the card counts 0.
- The map's stream numbers are applied first, then the command line's (`core/city.gd:305` to `:310`).
- A change of the View distance rule is sent to every guest (`core/rules.gd:38` to `:47`), and each then builds real blocks that far (`core/main.gd:6120`, `core/city.gd:1445`). So it changes what a guest holds in use as well as what it builds.
- A square's measure adds memory and card together and counts a fall as 0 (`core/city.gd:1870`, `:2314`). It is not a peak of either.
- `keepsquares` judges only the squares up at the spawn. It prints the way back's total built and read but does not fail on them (`tools/keep_squares.gd:62` to `:83`).
- 1.10 MB a square on average, median 0.90, most 2.88, the processor's side only, over 227 squares (DEVLOG, Iteration 543, the Mac, headless). 2,048 MB holds about 1,800 squares. Keeping one takes 0.05 ms, putting one back 0.12 ms (the same entry).
- The kept set was 5,530 squares (DEVLOG, Iteration 623). At 1.10 MB that is about 6,100 MB, the processor's side only.
- Video memory a kept square: NOT MEASURED.
- The Windows PC has 64 GB and a card with 12 GB. The game holds about 2,519 MB of video memory (DEVLOG, Windows 523), and 518 to 825 MB of memory plus the kept squares (from the manager's notes, the Mac's figures). The PC's own process size: NOT MEASURED.
- The View distance rule: default 800 m, least 160, most 1,200 (`mods/base/rules/view_distance.json`). Whether a guest with less memory may build less than the host's rule says: NOT KNOWN.
- `tools/keep_squares.gd` exists (`--keepsquares`, `core/main.gd:1613`; in the core set, `tools/sweep.json:522`). It drives 1,063 m out and back and counts squares put back from memory, built and read. Its break is `--stream-keep_mb=0`. Its route is too short to fill 2,048 MB.

**Do**
1. Measure first, in a window on the Windows PC: `--keepsquares` with a window, for megabytes a kept square with the card's share in it. Two runs.
2. Lengthen the route (E: `--keepsquares-route=long`): fixed, the same every run, long enough to build over 2,500 squares on the way out, then the same way back. At 1.10 MB that is 2,750 MB, over the 2,048 limit. (1,800 squares is 1,980 MB, under it: nothing would be freed and no run could fail.) On this route the tool follows every square up on the way out, not only the spawn's. Run it at today's 2,048 with View distance held at 800. It must free kept squares: if it frees none, the route is too short. Count the squares of the way out built or read again on the way back. That is the "before".
3. At start, set `keep_mb` from the machine's memory by the data file: a share of memory, never under a floor, never over a cap. Defaults (E): a quarter of the machine's memory, floor 1,024 MB, cap 12,288 MB. Set it before the map's "stream" block and the command line are read, so a map's own `keep_mb` wins over it and `--stream-keep_mb=N` wins over both.
4. Run the long route again, View distance still at 800. That is the "after". Sample the process's memory and the card's all through the run, at least once a second (E), and log the highest of each apart.
5. Raise the View distance rule's `max` only as far as step 1's megabytes and the frame time allow on the Windows PC (E). Give the number and why. Then join Mark as a guest to a host set to the new `max`, and log its memory, card and frame time. If it passes the share below, lower the `max` (E).

**Done when**
- On the Windows PC every square of the way out that the way back meets again comes back from memory: 0 of them built, 0 read. At least 9 in 10 of them are met again (E). Before and after counts are in the DEVLOG.
- Memory stays under a stated share: the game under half the machine's memory, and under 70% of the card's (E), with the highest of each seen over the whole run.
- A test copy of a map with its own `keep_mb` holds that figure, not the automatic one. Memory that cannot be read (a made fault, name (E)) gives 2,048. `--stream-keep_mb=0` gives 0.
- **Check:** `--keepsquares --keepsquares-route=long --host` prints `KEEPSQUARES: PASS`. The short one in the core set still passes unchanged.
- **Shown to fail:** `--stream-keep_mb=2048` on the long route frees squares, builds them again on the way back and prints `KEEPSQUARES: FAIL`. `--keepsquares-break=miss` (name (E)), one kept square from the middle of the route freed before the way back, prints `KEEPSQUARES: FAIL`. `--stream-keep_mb=0` still FAILs the short one.
- **Guest:** the long route run as a guest gives the same count. On Mark, the smaller machine, the floor holds and memory stays under the share.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.

**If a choice comes up:** if the machine's memory cannot be read, keep today's 2,048 (E). If step 1 shows the card fills before memory does, the cap comes from the card (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett.
