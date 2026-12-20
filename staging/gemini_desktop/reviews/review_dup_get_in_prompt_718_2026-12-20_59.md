# Review 59 — Pre-Build Audit of `#718` (Duplicate `[E] Get in` Prompt: `core/hints.gd` vs. `core/offers.gd`)

**Question:** How should `#718` eliminate the duplicate `[E] Get in` prompt shown when standing beside a vehicle without breaking `tools/hints.gd` or `tools/offers.gd`, and what hidden cross-file traps exist before building?  
**Method:** Static cross-file source audit at `HEAD 20992f10`. **Not run in Godot; read from source only.**  
**Handoffs:** Claude owns the Mac build (`core/hints.gd`, `mods/base/hints/get_in.json`, `tools/hints.gd`) and windowed visual confirmation (`2_by_a_car.png` before/after); Codex owns the headless `tools/hints.gd` + `tools/offers.gd` regression and `--break` verification.

---

## Verdict

**2 P0 traps, 1 P1 bug** found before building. Do **not** simply delete `mods/base/hints/get_in.json` or strip `near_car` from `core/hints.gd` without updating `tools/hints.gd` and preserving a negative-control break switch.

---

## Findings

### P0-1 — Removing `base:get_in` or `near_car` directly breaks `tools/hints.gd` on two assertions
- **[READ `core/offers.gd:49-61, 97-98, 138-153`]**: When on foot within `conf()["car_reach"]` (`4.0` m) of an available vehicle, `Offers` shows `OfferPrompt` (`CanvasLayer` layer `4`, `PRESET_CENTER_BOTTOM`, `position.y -= 150`) with text `"[E] Get in"` (or `"[E] Get in beside"` / `"[E] Ride"`).
- **[READ `core/hints.gd:44-85, 141-145, 177-186` & `mods/base/hints/get_in.json:1-8`]**: At the exact same `4.0` m radius (`v.driver_id == 0 and not v.wrecked and v.reach_from(me.global_position) < 4.0`), `Hints.situations()` sets `out["near_car"] = true`, triggering `mods/base/hints/get_in.json` (`"when": "near_car"`, `"order": 20`, `"times": 3`, `"text": "[E]  get in"`) in `main.bottom` child `0`. Both prompts appear on screen simultaneously.
- **[READ `tools/hints.gd:15, 52, 70-85`]**: `tools/hints.gd` hardcodes `near_car` in `KNOWN` (`:15`) and explicitly asserts:
  - Line `77`: `gap and hints.showing == "base:get_in" and hints.situations().has("near_car")`
  - Line `84`: `hints.showing == "" and not hints.situations().has("near_car")`
- **Trap:** If the builder suppresses `near_car` in `core/hints.gd` (or deletes `get_in.json`) to fix `#718`, `tools/hints.gd` immediately fails at line `77` unless updated in the same commit to assert that `Offers` owns the `[E] Get in` prompt (and `Hints` does **not** duplicate it while `Offers` is showing a `"car"`/`"ride"` offer).

### P0-2 — Suppressing `near_car` unconditionally hides the prompt only when `Offers` is actually active; gate on `main.offers` (or retire `get_in.json` cleanly)
- **[READ `core/offers.gd:85-98, 138-153` & `core/hints.gd:141-145`]**: `Offers` runs on every client in game whenever `me != null and not Net.ui_open and not bool(me.get("dead"))` and `seat == ""`. It covers both driver doors (`"verb": "car"`, `"label": "Get in"` / `"Get in beside"`) and passenger-only doors (`"verb": "ride"`, `"label": "Ride"`).
- **Recommended clean fix (choose one, do not half-suppress):**
  1. **Option A (cleanest):** Gate `near_car` hint emission in `core/hints.gd` (or suppress any hint whose `when == "near_car"` while `main.offers != null and not main.offers.winner.is_empty()` and `str(main.offers.winner.get("verb", "")) in ["car", "ride"]`), OR
  2. **Option B (simplest, zero dead data):** Remove `mods/base/hints/get_in.json` entirely since `Offers` is permanently on in-game and already adapts to keyboard/gamepad bindings via `Controls.bound_text()`.
- **Trade-off:** Option B eliminates a redundant hint file and avoids a race on the 0.1 s `Offers` tick (`every: 0.1` at `core/offers.gd:66`) vs. 0.2 s `Hints` tick (`_tick = 0.2` at `core/hints.gd:154`) where `get_in` could briefly flash for one tick before `Offers` picks a winner. If choosing Option B, update `tools/hints.gd:70-85` to test another situation-scoped hint (such as `near_loose` -> `base:pick_up` or `in_car` -> `base:get_out`) for the "goes when situation leaves" assertion, and add a dedicated assertion proving `offers.prompt_text()` shows `[E] Get in` while `hints.showing != "base:get_in"` (no duplicate prompt).

### P1 — `mods/base/hints/get_in.json` hardcodes `[E]` instead of `<use>`
- **[READ `mods/base/hints/get_in.json:6` & `core/hints.gd:236-253`]**: `get_in.json` writes `"text": "[E]  get in"` (literal `[E]` with double space) instead of `"<use>  get in"`.
- **Impact:** If the player rebinds `use` (e.g., to `F`) in Options -> Keys, `core/offers.gd:97` updates to `"[F] Get in"`, while `get_in.json` still displays `"[E]  get in"` — showing two conflicting keys at once. Option B (retiring `get_in.json`) fixes this automatically; if keeping `get_in.json` under Option A, change `"[E]"` to `"<use>"`.

---

## Negative-Control (`--break`) Design

- Add `--hints-break=dup_car` (or `--offers-break=dup_hint`) that re-enables `base:get_in` while `offers.prompt_text()` is visible (`# [NEW]`).
- **Pass condition:** Standing `2.6` m from an empty sedan/police car after `Hints.FIRST` + `GAP`:
  - `main.offers.prompt_text()` is non-empty and contains `"Get in"` (`[READ core/offers.gd:97, 152]`).
  - `main.hints.showing` is **not** `"base:get_in"`, and `main.hints.text.to_lower()` does not contain `"get in"` while `main.offers.prompt_text()` is visible.
- **Fail condition (`--hints-break=dup_car`):** Both `main.offers.prompt_text()` and `main.hints.text` simultaneously display `"get in"`, causing the check to print `FAIL`.
- **Visual confirmation handoff (Claude):** Capture `2_by_a_car.png` in a windowed run (`--host --hints`) on current `main` (confirming the duplicate prompt appears on screen per `NOW.md` Week 2 requirement) and again after the fix (confirming only `OfferPrompt` appears).
