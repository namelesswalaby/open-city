# Review 50 — #667 Windows Scratch User Folder and Real-Folder Guard in `tools/files.py`

**Date:** 2026-12-20  
**Reviewer:** Gemini (read-only code audit; Rule 6 compliant — no Godot or git executed)  
**Target Item:** `#667` — `files` on Windows uses a scratch user folder (`tools/files.py`, `staging/gemini/red_files.md`)  
**Repo HEAD inspected:** `20992f1002cd9c73320512a562299336937d772e`

---

## Verdict

**Three concrete Windows blockers found beyond the Dec 18 draft diff (2 P0, 1 P1).** Updating `UD` and setting `APPDATA` / `USERPROFILE` in `tools/files.py` is necessary, but applying `staging/gemini/red_files.md` alone will (1) violate `NOW.md:207` by omitting the real-folder mutation guard during the seed step and leaking `%LOCALAPPDATA%` D3D12 cache writes, and (2) risk an unhandled `UnicodeEncodeError` crash on Windows at `tools/files.py:167-168` because `Popen` and `open()` use the Windows `cp1252` default encoding instead of UTF-8.

---

## Findings

### 1. [P0] Missing real-folder guard (`NOW.md:207`) and `%LOCALAPPDATA%` isolation (`tools/files.py:131, 265-280`)
- **Evidence:**
  - `[READ NOW.md:207]` Item `#667` explicitly requires: *"On win32, `UD` is `AppData/Roaming/Godot/app_userdata/Open City` under the scratch home, `run_game` sets `APPDATA` and `USERPROFILE` there, and the seed step stops if anything appears in the real folder."*
  - `[READ staging/gemini/red_files.md:54-83]` The Dec 18 proposed diff sets `UD`, `USERPROFILE`, and `APPDATA`, but omits the real-folder check completely.
  - `[READ tools/cold_start.py:90-92]` Existing cross-platform isolation in `cold_start.py` sets both `APPDATA` and `LOCALAPPDATA` (plus `XDG_DATA_HOME`, `XDG_CONFIG_HOME`, `XDG_CACHE_HOME`). Because Windows runs D3D12 (`[READ project.godot:42]`, `rendering_device/driver.windows="d3d12"`), leaving `LOCALAPPDATA` pointed at the real Windows profile still writes shader/pipeline caches into the real local app-data folder `[MODELED]`.
- **Required Fix:**
  - Before launching the seed run at `tools/files.py:273`, compute the host's real user-data path from the unmodified parent `os.environ` (`os.path.join(os.environ.get("APPDATA", ""), "Godot", "app_userdata", "Open City")` on `win32`; `os.path.join(os.path.expanduser("~"), UD)` on `darwin`) and snapshot `(relpath, mtime_ns, size)` of every file inside it (or `None` if absent) via a helper `_snapshot_tree(real_ud)` `# [NEW]`.
  - Immediately after `run_game(..., frames=SEED_FRAMES)` at `:273`, compare `_snapshot_tree(real_ud)` against the pre-seed snapshot; if the directory appeared or any file was added, removed, or modified, print `FILES seed: touched real user folder` and abort (`FILES: FAIL`, `return 1`) before starting the 26 worker runs.
  - In `run_game()` (`:131`), set `APPDATA=os.path.join(home, "AppData", "Roaming")`, `LOCALAPPDATA=os.path.join(home, "AppData", "Local")`, and `USERPROFILE=home` on `win32` (creating both `AppData` subdirectories via `os.makedirs(..., exist_ok=True)` before `Popen`), and set `XDG_DATA_HOME`, `XDG_CONFIG_HOME`, and `XDG_CACHE_HOME` on non-macOS POSIX.

### 2. [P0] Unspecified text encoding crashes `run_game()` on Windows with `UnicodeEncodeError` (`tools/files.py:137-138, 167-168, 219, 225, 270`)
- **Evidence:**
  - `[READ tools/files.py:137-138]` `subprocess.Popen(..., text=True, errors="replace")` omits `encoding="utf-8"`. On Windows Python, `text=True` defaults to the active ANSI codepage (`cp1252`). Any UTF-8 byte sequence from Godot stdout containing undefined `cp1252` bytes (`0x81`, `0x8d`, `0x8f`, `0x90`, `0x9d` — common in multi-byte UTF-8 punctuation and symbols) is decoded by `errors="replace"` into `U+FFFD` (`\ufffd`) `[MODELED]`.
  - `[READ tools/files.py:167-168]` `with open(log_path, "w") as f: f.write("\n".join(lines) + "\n")` also omits `encoding="utf-8"` and omits `errors="replace"`. Because `cp1252` has no mapping for `U+FFFD`, writing `lines` back to disk raises `UnicodeEncodeError: 'charmap' codec can't encode character '\ufffd'` inside `ThreadPoolExecutor`, aborting the check `[MODELED]`.
  - `[READ tools/files.py:219, 225, 270]` `open(path)` and `open(path, "w")` for `world.json` and `options.cfg` similarly omit `encoding="utf-8"`.
- **Required Fix:**
  - Pass `encoding="utf-8", errors="replace"` to `subprocess.Popen` (`:138`) and `open(log_path, "w", encoding="utf-8", errors="replace")` (`:167`), and pass `encoding="utf-8"` at `:219`, `:225`, and `:270`.

### 3. [P1] Windows file-lock retry on `shutil.rmtree` and default Godot lookup (`tools/files.py:121-126, 300, 316`)
- **Evidence:**
  - `[READ tools/files.py:158-166, 300]` On Windows, `p.terminate()` invokes `TerminateProcess`, after which OS/AV handles on `baked` `.res` files or `logs` can briefly linger for tens of milliseconds; `shutil.rmtree(home, ignore_errors=True)` at `:300` and `:316` avoids crashing on cleanup, which is safe, though waiting `th.join(5)` *before* closing `p.stdout` (`p.stdout.close()`) ensures no Python pipe handle stays open.
  - `[READ tools/files.py:121-126]` `godot()` falls back to `/Applications/Godot.app/Contents/MacOS/Godot` when `--godot=` and `OC_GODOT` are unset; `tools/sweep.json:259` always passes `--godot={godot}`, while manual runs on the Windows PC pass `--godot=<godot>` per `NOW.md:207` (optionally reuse `sweep.godot()` as fallback).

---

## Verification & Negative-Control Requirements

1. **Clean Windows & Mac runs (`NOW.md:207`, `tools/sweep.json:259`):**
   - Run `python tools/files.py --godot=<godot> --jobs=3` on the Windows PC (only while no interactive game window is open) and confirm `FILES: PASS` (`0 of 26 cases failed`) with zero changes to the real Windows user folder `[UNCHECKED]`.
   - Confirm macOS still prints `FILES: PASS` `[UNCHECKED]`.
2. **Negative controls:**
   - Run with `--fault=options` (and sweep break switches `--fault=options --fault=index --fault=squares` from `tools/sweep.json:259`, verifying whether `files.py:260` accepts multiple `--fault=` flags or only the last one — note `[READ tools/files.py:260-261]` `fault = a.split("=", 1)[1]` overwrites earlier `--fault=` arguments, so `sweep.json:259`'s 3-switch `break` list currently tests only `squares`! Collect `faults: set[str]` `# [NEW]` so `--break=files` exercises all three!) `[READ tools/files.py:260-261, 284-285]`, `[READ tools/sweep.json:259]`.
   - Verify the real-folder guard against a mocked/disposable `real_ud` target (never touching the real save directory) to prove a stray write fails the seed step immediately `[UNCHECKED]`.
