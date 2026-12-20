# Review 69 — Pre-Recovery Trap Audit of `97828dc32` (`146` Tracked `.uid` Files vs. `#695`/`#648` & `#723` Zip Slowdown)

**Question:** What cross-machine git, resource-UID, and packaging traps did `Iteration 743` (`97828dc32`, committing ~`146` Godot `.uid` sidecars alongside `#688`) introduce for Mac slot 1 (`#648`/`#695`), Sherry, Paul, and `#723` (`updater_test` whole-zip `6 min 12 s` slowdown)?  
**Method:** Static architectural & Godot 4.4 / Windows packaging audit from verified commit/test telemetry in `Open City conversation 5` (`12:04 ET`). **Not run in Godot; desktop repo temporarily detached at `12:05 ET`, full diff read queued on reconnect.**  
**Handoffs:** Claude owns verifying `.uid` provenance on `97828dc32` + `#723` zip profiling on Windows PC and `#695` slot-1 recovery; Codex owns disposable-save verification of `#688` (`97828dc32`) and `#721` (`62acce0cb`).

---

## Verdict

**2 P0 cross-machine hazards (`#695`/`#648` recovery collision + divergent random `uid://` IDs across machines), 1 P1 Windows zip-extraction bottleneck hypothesis (`#723`)** to verify first.

---

## Findings

### P0-1 — `97828dc32`'s `146` newly tracked `.uid` files will block `git pull --ff-only` and collide with Mac slot 1 (`#648` / `#695`), Sherry, and Paul
- **Mechanism:** Whenever Godot 4.4+ opens or imports a project containing scripts/meshes/textures without tracked `.uid` sidecars, it generates local untracked `.uid` files containing **newly randomized 64-bit `uid://...` identifiers** on each machine independently.
- **Hazard 1 (Fast-forward block on every active checkout):** As Claude saw on the PC (`12:04 ET`), any machine that ran Godot locally (`Mac slot 1` holding `#648`, `Sherry` running sweeps/Antigravity, `Paul` running Codex probes) already has untracked local copies of those `146` `.uid` files with *different* random `uid://` strings. `git pull --ff-only` aborts with `untracked working tree files would be overwritten by merge`.
- **Hazard 2 (`#695` / `#648` UID mismatch):** On Mac slot 1, `#648` has uncommitted `.tscn`/`.tres`/`.gd` edits. If any uncommitted `#648` scene or resource references a `uid://` generated locally on slot 1, blindly deleting slot 1's untracked `.uid` files in favor of slot 2's `97828dc32` `.uid` files will leave dangling `uid://` references (falling back to path, or emitting UID warnings on `load` check!).
- **Safe protocol for every machine & `#695`:**
  1. On clean test checkouts (PC, Sherry, Paul) with no uncommitted `.tscn`/`.tres` edits: remove only untracked `.uid` files that collide with `origin/main` (`git diff --name-only HEAD..origin/main -- '*.uid'`) before fast-forwarding.
  2. On Mac slot 1 (`#695` / `#648`): grep uncommitted `.tscn`/`.tres` diffs for `uid://` first; accept `origin/main`'s `.uid` files everywhere *except* any newly created `#648`-only asset, then let Godot re-verify `load` (`0` UID warnings).
  3. Record an explicit `DEVLOG.md` note if tracking all `.uid` files is kept permanent, AND ensure `.gitignore` / `check.py` policy is explicit so builders do not half-commit `.uid` sweeps inside unrelated bugfix commits like `#688`.

### P1 — `#723` (`updater_test` whole-zip `25 s` -> `6 min 12 s` = `372 s`): Top 3 Windows Suspects to Measure First
- **Symptom (`Claude 12:04 ET`):** Whole-zip case in `tools/updater_test.ps1` jumped `15x` (`25 s` on Dec 5 -> `372 s` on Dec 20 at `62acce0cb`).
- **Check in order (do not guess without timing each phase — pack vs. serve vs. extract):**
  1. **Small-file count explosion + Windows Defender / `ZIPReader` per-file sync flush:** Since Dec 5, the repo added hundreds of `.uid`, `.svg`, `.md` (`staging/`), and asset sidecars. Creating + opening + closing thousands of tiny files one-by-one on Windows NTFS under Defender real-time scan (especially if `staging/` or `.uid` files are now included in the packed zip instead of `leave_out` in `launcher.json`!) scales nonlinearly (`O(N_files)` Defender hooks, ~`40–80 ms/file` -> `5,000 files = 300+ s`!). Check total file count inside the test `.zip` vs. Dec 5 first!
  2. **PowerShell `$ProgressPreference` in `pack.ps1` / `updater_test.ps1`:** PowerShell 5.1 `Compress-Archive` / `Expand-Archive` / `Invoke-WebRequest` renders a console progress bar per file/KB unless `$ProgressPreference = 'SilentlyContinue'`, turning a `15 s` zip into `4–6 minutes`.
  3. **Python `updater_server.py` single-threaded chunking / loopback DNS (`localhost` IPv6 `::1` timeout or small buffer writes)** when serving a larger full-repo zip.
