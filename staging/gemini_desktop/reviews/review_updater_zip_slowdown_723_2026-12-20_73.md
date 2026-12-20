# Review 73 — `#723` Static Bottleneck Audit: `updater_test.ps1` Whole-Zip Slowdown (`25 s` -> `372 s` at `62acce0cb`)

**Question:** Why did the whole-zip case in `tools/updater_test.ps1` grow from `25 s` (Dec 5) to `372 s` (`6 min 12 s` at `62acce0cb`), and what are the cleanest, lowest-risk fixes across `core/updater.gd`, `launcher.json`, and `.gitattributes`?  
**Method:** Static cross-file audit of `tools/updater_test.ps1:115-120`, `tools/updater_server.py:65-70`, `core/updater.gd:171-239, 289-340`, and `launcher.json:1-19`, anchored to Codex's `12:11 ET` read-only tree inventory (`718` files / `89.3 MB` at `e7cee4d75` -> `5,567` files / `903.5 MB` at `62acce0cb`, including `docs/` + `pictures/` = `1,029` files / `248.1 MB`). **Not run in Godot; read from source only.**  
**Handoffs:** Claude owns adding phase-timing logs to `core/updater.gd` and running the Windows PC profile/fix; Codex owns verifying `res://docs/` / `res://pictures/` non-dependency before any `leave_out` / `export-ignore` change and re-timing `updater_test.ps1`.

---

## Verdict

**3 concrete multiplicative bottlenecks found in `core/updater.gd` + `tools/updater_server.py` + `launcher.json`** that explain a `~10–15x` jump when tracked player-copy content grew `7.7x` in file count (`718` -> `5,567`) and `10.1x` in bytes (`89.3 MB` -> `903.5 MB`).

---

## Findings

### P0-1 — Double full-copy I/O (`~1.8 GB` + `11,134` Windows NTFS file creations) in `core/updater.gd:174-180, 221, 311-316`
- **[READ `core/updater.gd:311-316` & `core/updater.gd:174-180, 221`]**:
  1. `_fetch_whole()` writes every one of the `5,567` `_ours(path)` files (`903.5 MB`) into `update/<path>` via `FileAccess.open(..., WRITE)` + `store_buffer(zip.read_file(inner))`.
  2. Immediately afterward, lines `174-178` call `_place(path, aside)` which runs **`DirAccess.copy_absolute(from, to)`** (reading and rewriting all `903.5 MB` a second time!) followed by `DirAccess.remove_absolute(_stage(path))`.
- **Windows impact:** On NTFS with Windows Defender real-time scanning, writing `5,567` files into `update/` and then *copying* all `5,567` files into `_dir` triggers `11,134` file-create/close Defender scan hooks plus `1.8 GB` of sequential disk writes — plus lines `193-198` then spawn `godot --headless --path _dir --import` (up to `300 s` cap) across `5,567` freshly touched mtimes!
- **Fix (`# [NEW]`):**
  1. Log per-phase durations in `update.log` (`fetch_zip`, `unpack`, `place`, `import`) so one Windows run immediately pins down which phase holds the `372 s`.
  2. In `_place()` (`core/updater.gd:221`), try same-volume `DirAccess.rename_absolute(from, to)` (removing `to` or renaming `to` aside first on Windows) before falling back to `copy_absolute` — turns `903.5 MB` of second-pass copies into metadata renames.
  3. In `_fetch_whole()`, skip overwriting files in `_dir` whose byte size and SHA-256 already match the zip entry (or compare bytes in RAM before writing to `update/`), avoiding both unnecessary NTFS writes and unnecessary `--import` mtime invalidation.

### P0-2 — `tools/updater_server.py:67` buffers an unfiltered full-repo `git archive` in RAM, and `launcher.json` leaves `docs/` + `pictures/` (`1,029` files / `248.1 MB`) inside player copies
- **[READ `tools/updater_server.py:65-70` & `launcher.json:3-18`]**:
  - `updater_server.py:67` runs `git archive --format=zip ...` on the entire repository (including `art/`, `preview/`, `staging/`, `pictures/`, `docs/`), holding the entire compressed archive in memory via `capture_output=True` before streaming `1 MB` chunks.
  - Meanwhile, `launcher.json:3-18` excludes `art/`, `preview/`, `launcher/`, `staging/`, `.github/`, and root markdown docs, **but does NOT exclude `pictures/` or `docs/`** (`1,029` files / `248.1 MB` per Codex's `12:11 ET` inventory).
- **High-leverage fix (for both real GitHub players AND `updater_test.ps1`):**
  1. After Codex confirms zero runtime `res://pictures/` or `res://docs/` references, add `"pictures/"` and `"docs/"` to `launcher.json` `leave_out`.
  2. Add `export-ignore` entries in `.gitattributes` for `art/`, `preview/`, `staging/`, `pictures/`, and `docs/`. Both **GitHub's `/archive/<sha>.zip` endpoint** and local **`git archive`** honor `.gitattributes` `export-ignore`, shrinking the downloaded zip for real players and `updater_test.ps1` simultaneously without changing server behavior!

### P1 — `tools/updater_test.ps1:117` timeout (`400 s`) is only `28 s` above the `372 s` runtime
- **[READ `tools/updater_test.ps1:117`]**: At `372 s`, any minor Defender/disk jitter will push the whole-zip test past the `400 s` cutoff and cause flaky `UPDATER: FAIL` runs until the I/O and archive size are reduced.
