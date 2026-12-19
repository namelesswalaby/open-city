# `files`

*Measured on Apple Silicon Mac, headless Godot 4.7.2, at commit `63eedc48d`.*

## The question

Why is `files` red in the Windows sweep (`STATUS.md`, 2 days red) while passing on macOS?

## Still red?

**Green on macOS at `63eedc48d`** (`3m59s` on Apple Silicon Mac, headless Godot 4.7.2):
```text
FILES seed: up in 12.8 s, 54 kept squares (37 s)
... (all 26 of 26 fault cases pass)
FILES: 0 of 26 cases failed
FILES: PASS
```
*(The sweep runs on Windows, where `tools/files.py` is hardcoded to macOS paths — see cause below.)*

## Expected and actual

- **Expected**: `FILES: PASS` (0 of 26 cases failed) on both macOS and Windows.
- **Actual** (macOS at `63eedc48d`): `FILES: PASS` (`0 of 26 cases failed`).
- **Actual** (Windows sweep, `STATUS.md`): red 2 days (not measured directly on Windows; see `staging/claude_ag/claims.md:83` noting `files` fails on the PC).

## Where it broke

Pre-existing platform limitation in `tools/files.py:44, 131` (written for macOS); started failing in sweeps once sweeps moved to Windows.

## The smallest way to see it

```sh
python3 tools/files.py --godot=/opt/homebrew/bin/godot --jobs=3
```
Takes ~239 s on Apple Silicon Mac (passes 26/26). On Windows, fails during the seed step because `UD` points at `Library/Application Support/...` instead of `AppData/Roaming/...`.

## The cause (**shown**)

In `tools/files.py:44` and `131`:
```python
UD = os.path.join("Library", "Application Support", "Godot", "app_userdata", "Open City")   # (macOS; under the scratch HOME)
...
env = dict(os.environ, HOME=home, OC_USER_FILES="1")
```
On Windows (`sys.platform == "win32"`):
1. Godot resolves `user://` from **`APPDATA`** (`%APPDATA%\Godot\app_userdata\Open City`), not `$HOME/Library/Application Support/Godot/app_userdata/Open City`.
2. Because `run_game()` only overrides `HOME` and leaves `APPDATA` untouched, Windows Godot reads/writes the machine's real `APPDATA` folder instead of the scratch folder, so `targets(ud, ...)` and `baked_dir(ud)` under `seed_home/Library/Application Support/...` find no files and the seed check fails immediately (line `277`).
3. Also note `tools/files.py:126` only looks for `godot` or `/Applications/Godot.app/...` if `--godot=` is omitted, though `tools/sweep.json:234` passes `--godot={godot}`.

## A fix (diff, not applied)

Make `UD` and `run_game()`'s scratch user-data environment variables cross-platform (`APPDATA`/`USERPROFILE` on Windows, `XDG_DATA_HOME` on Linux, `HOME` on macOS).

```diff
--- a/tools/files.py
+++ b/tools/files.py
@@ -41,7 +41,12 @@ import time
 from concurrent.futures import ThreadPoolExecutor
 
 ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
-UD = os.path.join("Library", "Application Support", "Godot", "app_userdata", "Open City")   # (macOS; under the scratch HOME)
+if sys.platform == "win32":
+    UD = os.path.join("AppData", "Roaming", "Godot", "app_userdata", "Open City")
+elif sys.platform == "darwin":
+    UD = os.path.join("Library", "Application Support", "Godot", "app_userdata", "Open City")
+else:
+    UD = os.path.join(".local", "share", "godot", "app_userdata", "Open City")
 UP_SECS = 120
 STAY_SECS = 8
 SEED_FRAMES = 3000         # the seed run's length (--quit-after): long enough to come up and keep some squares
@@ -129,6 +134,11 @@ def godot(given: str) -> str:
 def run_game(exe: str, home: str, log_path: str, fault: str = "", frames: int = 0) -> dict:
     """The real game, solo and headless, under `home`; stopped STAY_SECS after it is up (or at UP_SECS)."""
     env = dict(os.environ, HOME=home, OC_USER_FILES="1")
+    if sys.platform == "win32":
+        env["USERPROFILE"] = home
+        env["APPDATA"] = os.path.join(home, "AppData", "Roaming")
+    elif sys.platform != "darwin":
+        env["XDG_DATA_HOME"] = os.path.join(home, ".local", "share")
     env.pop("OC_FILES_FAULT", None)
     if fault:
         env["OC_FILES_FAULT"] = fault
```

## What you did not check

- Not measured on Windows (only Apple Silicon Mac); on Windows, also verify `p.terminate()` / `file` rename locks (`world.bad.*.json`) when Godot exits on Windows after applying the diff.
