# `sound_rates`

*Measured on Apple Silicon Mac (Blender's Python 3.13 with numpy), at commit `1488d9f9a`.*

## The question

Why does `sound_rates` (`python3 tools/sound_rates.py`, 46 h red in `STATUS.md`) fail with 16 R1 errors?

## Still red?

**Yes — red at `1488d9f9a`** (`2s` on Apple Silicon Mac using Blender's bundled Python 3.13 with `numpy`; system `python3` has no `numpy`):
```text
SOUND_RATES 146 files: 47 at 44100 Hz or more judged for a cliff (0 found), 83 listed at a low rate (LOW, to be made again: ...)
SOUND_RATES FAIL: R1 mods/base/sounds/branches/branches_air.wav is stored at 22050 Hz (44100 wanted)
SOUND_RATES FAIL: R1 mods/base/sounds/branches/branches_birds.wav is stored at 22050 Hz (44100 wanted)
SOUND_RATES FAIL: R1 mods/base/sounds/branches/branches_canopy.wav is stored at 22050 Hz (44100 wanted)
SOUND_RATES FAIL: R1 mods/base/sounds/branches/branches_cup.wav is stored at 22050 Hz (44100 wanted)
SOUND_RATES FAIL: R1 mods/base/sounds/branches/branches_lift.wav is stored at 22050 Hz (44100 wanted)
SOUND_RATES FAIL: R1 mods/base/sounds/branches/branches_motor.wav is stored at 22050 Hz (44100 wanted)
SOUND_RATES FAIL: R1 mods/base/sounds/branches/branches_neighbours.wav is stored at 22050 Hz (44100 wanted)
SOUND_RATES FAIL: R1 mods/base/sounds/branches/branches_service.wav is stored at 22050 Hz (44100 wanted)
SOUND_RATES FAIL: R1 mods/base/sounds/branches/branches_slide.wav is stored at 22050 Hz (44100 wanted)
SOUND_RATES FAIL: R1 mods/base/sounds/branches/branches_stone_1.wav is stored at 22050 Hz (44100 wanted)
SOUND_RATES FAIL: R1 mods/base/sounds/branches/branches_stone_2.wav is stored at 22050 Hz (44100 wanted)
SOUND_RATES FAIL: R1 mods/base/sounds/branches/branches_stone_3.wav is stored at 22050 Hz (44100 wanted)
SOUND_RATES FAIL: R1 mods/base/sounds/branches/branches_water.wav is stored at 22050 Hz (44100 wanted)
SOUND_RATES FAIL: R1 mods/base/sounds/branches/branches_wood_1.wav is stored at 22050 Hz (44100 wanted)
SOUND_RATES FAIL: R1 mods/base/sounds/branches/branches_wood_2.wav is stored at 22050 Hz (44100 wanted)
SOUND_RATES FAIL: R1 mods/base/sounds/branches/branches_wood_3.wav is stored at 22050 Hz (44100 wanted)
SOUND_RATES: FAIL (16)
```

## Expected and actual

- **Expected**: `SOUND_RATES: PASS` (every new `.wav` under `mods/base/` stored at `>= 44100 Hz` with no upsampling cliff).
- **Actual** (at `1488d9f9a`): `SOUND_RATES: FAIL (16)` — all 16 files in `mods/base/sounds/branches/` are stored at `22050 Hz`.

## Where it broke

Exact commit: **`cefa4f19b`** (Main chat, 2026-12-16 11:38 — *"The Branches, playable Grand Hall walkthrough (544)"*, matching `STATUS.md`'s 46 h red age).

## The smallest way to see it

```sh
python3 tools/sound_rates.py
```
Takes ~2 s (requires `numpy`).

## The cause (**shown**)

`tools/make_branches_sounds.py:11-12` imports its sample rate and helpers from the legacy `tools/make_place_sounds.py`:
```python
from make_place_sounds import (RATE, M, TAU, add, band_noise, burst,
                               loop, lowpass, norm, periodic, ring, tone)
```
`tools/make_place_sounds.py:53` still sets `RATE = 22050` (its older `place_*.wav` files are grandfathered in `tools/sound_rates.py:38`'s `LOW` list). Because `make_branches_sounds.py` inherited `RATE = 22050`, all 16 newly generated `mods/base/sounds/branches/*.wav` files were synthesized at `22050 Hz`, violating R1 (`tools/sound_rates.py:99-107`).

## A fix (diff, not applied)

Override `make_place_sounds.RATE` to `44100` (and its derived `FADE`, `N`, `M`) in `tools/make_branches_sounds.py`, then re-run `python3 -B tools/make_branches_sounds.py` to natively synthesize all 16 `branches_*.wav` files at `44100 Hz` (without upsampling, so R2 stays clean, and without touching `tools/sound_rates.py`'s `LOW` list).

```diff
--- a/tools/make_branches_sounds.py
+++ b/tools/make_branches_sounds.py
@@ -8,8 +8,14 @@ from pathlib import Path
 import random
 import wave
 
-from make_place_sounds import (RATE, M, TAU, add, band_noise, burst,
-                               loop, lowpass, norm, periodic, ring, tone)
+import make_place_sounds as _ps
+
+_ps.RATE = 44100
+_ps.FADE = int(0.25 * _ps.RATE)
+_ps.N = int(_ps.LOOP_S * _ps.RATE)
+_ps.M = _ps.N + _ps.FADE
+RATE, M, TAU = _ps.RATE, _ps.M, _ps.TAU
+from make_place_sounds import (add, band_noise, burst, loop, lowpass, norm, periodic, ring, tone)
 
 OUT = Path(__file__).resolve().parents[1]/"mods/base/sounds/branches"
```

## What you did not check

- Did not run `python3 -B tools/make_branches_sounds.py` with the diff applied (no game files edited) to verify all 16 regenerated 44100 Hz WAVs pass both R1/R2 of `tools/sound_rates.py` and `tools/sounds.py` (loop join / RMS / peak checks).
- Did not verify whether any helper in `tools/make_place_sounds.py` besides `OnePole`, `tone`, `add`, `loop`, `periodic` captures `RATE`, `FADE`, `N`, or `M` as default arguments at import time (worth checking lines 90–160 of `make_place_sounds.py` when landing).
