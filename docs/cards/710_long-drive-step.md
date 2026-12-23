# 710: the city loads smoothly on a long motorway drive (red, core)

**Who:** not yet given. **Model:** Sonnet, medium effort; Opus if it fails twice. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now. The manager's notes put it after the guest runs Mark owes.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `tools/longdrive.gd` to measure; then the one part of the city's step that is slow.
**Must not touch:** the 12 ms bar and the 3 frames it allows, the traffic's rules, the view distance.

**What is true today** (each fact with where it was read)
- `longdrive` line D1, "the city's step", had 155 frames over 12 ms on the Windows PC, where 3 are allowed. The worst was 25.5 ms, with nothing else running (DEVLOG, Windows 586; `docs/archive/now_2026-12-23.md`, item 710).
- Much of what the step does has changed since: Iterations 868, 897, 921, 927 and 932 each took work off it (DEVLOG). Whether D1 is still red: NOT KNOWN. Step 1 finds out.
- The check is in the core set (`tools/sweep.json`).

**Do**
1. Run it on a Mac, alone, twice, on today's main. Keep the `STALL` lines and the worst frames' split.
2. Have the same commit run on the Windows PC, alone, twice.
3. Read `docs/lessons/what_we_missed.md` and `streaming.md`. If a row covers the slow part, do what it says.
4. Mend the part the split names. If only the slower machine is over, find what it is slow at and say so with the numbers.

**Done when**
- D1 passes on both machines, or the DEVLOG names the part, the machine and the time in plain numbers.
- **Check:** `-- --host --longdrive --map=base:region --secs=60 --longdrive-from=-5200` prints `LONGDRIVE: PASS`.
- **Shown to fail:** `--longdrive-fault` prints `LONGDRIVE: FAIL`.
- **Guest:** not part of this check. Say so.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.

**If a choice comes up:** the bar stays. If both machines pass today with nothing changed, close the card with the four runs' numbers (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** 667, without asking.
