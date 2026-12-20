# Review 44 — `#668` The Branches' Sounds at 44100 Hz (Kind 2 Pre-Build Audit)

- **Reviewer**: Gemini
- **Date**: December 20, 2026
- **Scope**: `#668` (`tools/make_branches_sounds.py`, `tools/make_place_sounds.py`, `tools/sound_rates.py`, `tools/sounds.py` — next in Mac slot 2 queue after `#693`).
- **Method**: Static read-only code audit (Rule 6: no Godot or `git` execution; all evidence tagged `[READ file:line]`, `[MODELED]`, or `[UNCHECKED]`; new symbols marked `# [NEW]`).

## Verdict

**Two P0 traps will break `#668` if a `set_rate()` setter is wired naively:** (1) `tools/make_branches_sounds.py:11-12` imports `RATE` and `M` by value at module import time, so calling a setter in `make_place_sounds` leaves stale `22050`/`181912` bindings inside `make_branches_sounds.py` and crashes `loop()` with an `IndexError`; (2) changing `make_place_sounds.py`'s default `RATE` to `44100` would fail `tools/sound_rates.py`'s stale-`LOW` check if `place_*.wav` were regenerated.

## Findings

### 1. By-value `from make_place_sounds import (RATE, M, ...)` freezes `22050` inside `make_branches_sounds.py` (`P0`)

- `[READ tools/make_branches_sounds.py:11-12]` Imports `RATE` and `M` directly as local module globals at import time.
- `[READ tools/make_place_sounds.py:53-57, 65, 103-106, 112, 117, 124-126, 131, 141, 148, 153]` Every synthesis helper (`OnePole`, `loop`, `periodic`, `add`, `ring`, `burst`, `tone`) reads the module globals `RATE`, `FADE`, `N`, and `M` inside `make_place_sounds.py`.
- `[MODELED]` If `make_place_sounds.set_rate(44100)` (`# [NEW]`) updates `RATE`, `FADE`, `N`, and `M` inside `make_place_sounds.py` while `make_branches_sounds.py` keeps `from make_place_sounds import RATE, M`:
  - `canopy`, `water`, `motor`, `ventilation`, `lift` pass the stale `M = 181912` to `band_noise`, then call `loop()` which reads the new `N = 352800` and `FADE = 11025`, raising an immediate `IndexError` at `make_place_sounds.py:106` (`samples[N + i]`).
  - `cup`, `service`, `slide`, `birds`, `neighbours`, `shoe`, and `save` (`:63, 76, 84, 96, 98, 111, 123, 131, 137, 141, 152, 154-155, 173-174, 181`) allocate half-length buffers at `22050` and write `22050` into the WAV header (`setframerate(RATE)`), leaving R1 red or corrupting pitch/fade lengths.
- **Required fix**:
  1. Add `set_rate(rate)` (`# [NEW]`) in `tools/make_place_sounds.py` that recomputes all four globals (`RATE = rate`, `FADE = int(0.25 * RATE)`, `N = int(LOOP_S * RATE)`, `M = N + FADE`).
  2. Refactor `tools/make_branches_sounds.py` to `import make_place_sounds as mps`, call `mps.set_rate(44100)` before generating, and reference `mps.RATE` and `mps.M` everywhere (never `from make_place_sounds import RATE, M`).

### 2. Keep `make_place_sounds.py` default `RATE = 22050` unchanged (`P0`)

- `[READ tools/sound_rates.py:9-10, 38]` `LOW` lists `place_chapel`, `place_farm`, `place_metro`, `place_mill`, `place_pub`, and `place_quarry`, and `sound_rates.py` fails on any `LOW` entry whose `.wav` is already at `44100 Hz` so the list cannot go stale.
- None of the 16 `branches_*.wav` files are in `LOW` or `LOW_DIRS`, so keeping `make_place_sounds.py` at default `RATE = 22050` and overriding to `44100` only via `set_rate(44100)` in `make_branches_sounds.py` keeps `#668` cleanly scoped without breaking `place_*.wav`.

### 3. S6 loop-join and R2 cliff checks at 44100 Hz (`P1`)

- `[READ tools/sounds.py:98-107, 117-119]` Five files (`branches_canopy.wav`, `branches_water.wav`, `branches_motor.wav`, `branches_air.wav`, `branches_lift.wav`) belong to `"place: bed"` and are checked by S6 (`JOIN_S = 0.25`, `JOIN_DIP_DB = 1.0`). Because `make_branches_sounds.py` uses `periodic(i, cycles)` (which divides by `N`) and `at = rng.uniform(0, 8.25)` in `water()`, updating `RATE`, `FADE`, `N`, and `M` together preserves the exact 8.000 s loop length and 0.25 s equal-power crossfade.
- `[READ tools/sound_rates.py:112-115]` R2 rejects any `>= 44100 Hz` file with a >70 dB cliff above `11.6 kHz` relative to `8–10.5 kHz` (when `8–10.5 kHz` is above `-50 dB`). All 16 Branches generators use 1–3 pole `OnePole` filters (6–18 dB/octave), so native synthesis at 44100 Hz will not create a 22050 Hz Nyquist cliff.

## Verification Checklist for Implementer (Mac Slot 2)

1. `[UNCHECKED]` Run `python -B tools/make_branches_sounds.py` and verify all 16 files under `mods/base/sounds/branches/` are 44100 Hz, 16-bit mono WAVs (with the 5 beds exactly 352,800 frames = `8.000 s`).
2. `[UNCHECKED]` Run `python tools/sound_rates.py` -> `SOUND_RATES: PASS` (zero R1 and zero R2 faults), plus negative controls `--break=low` and `--break=cliff` still failing.
3. `[UNCHECKED]` Run `python tools/sounds.py` -> S4 (clipping) and S6 (join dip `<= 1.0 dB` on all 5 Branches beds) still pass.
