# Where I am: Oxgate's smaller arm of water (written 2026-12-24, 05:55; a note on a branch, never to land)

**Done.** S1 and S2 (cards R04, R05) are on main: Iteration 1170, 3b8221211. The runs owed after it: no red of ours. The big river's R03 is on main (5f5743e22).

**Ready, not landed.** S3 to S8 (cards R06 to R11), six commits on branch `sherry/h-chain4`, on R03's main. They go in ONE push under one lock, after the far view of the water and after 38f9a9f7a (the gorge's checks) are on main. The coordinator gives the word and the lock.

**Next, in this order.**
1. Set the six on the new main. `mods/base/maps/region.json` is always made again (`python3 tools/make_region.py`), never merged. In `tools/make_oxgate_bigriver.py` and `tools/oxgate_bigriver.gd` keep both sides' rules, with JOIN gone.
2. Import, check that nothing drawn is from an older file, the load check on each of the six.
3. The joined runs on the last commit: the whole arm, a car over each of the six bridges, the whole big river in the game, the far view (`--farwater`), the map checks, each made fault.
4. The entries are made from those runs' own records. A dry run of the landing, then the landing.
5. Straight after on main: the lake's whole check, the guest's boat and car, the rest of the made faults, the pictures "after".

**Owed.** A guest's own wet and lift checks. "Arm checks" (branch `sherry/h-armchecks2`): a check that a bank is where the plan has it, two figures of an older entry put right (2.1 m and 2.62 m), and the depth check's stop 15 m short of the end. The column in the big river at x -8652 (branch `sherry/h-column2`), with its own pictures. The plans of ground on another thread: the change to `core/square.gd` is shown to the coordinator first. Codex's review of all of it.

**Known and kept (E).** The strip at z 6848 is 426.5 m wide where the card says 430. R10 keeps its 300 m bridge kit. R11's bridge stands 6 m further north than planned.
