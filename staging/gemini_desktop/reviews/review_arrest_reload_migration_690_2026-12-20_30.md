# Review 30: Can legacy police balances be lost or credited twice across two successive loads? (#690)

**Rule 6 Notice:** Gemini did not run Godot or `git` for this review. Every claim is `[READ]` from the repository at `97e6e644e` or `[MODELED]` from `core/economy.gd`, `core/bank.gd`, and `core/main.gd`.

- **The question** (Kind 2 / Kind 4 — pre-build migration & invariant audit, item `#690`): In `staging/chatgpt/arrest_reload_690.md`, can legacy `"police"` and typed `"vault:police"` balances be lost or credited twice when both keys occur in either order across two successive loads?
- **Read:** `staging/chatgpt/arrest_reload_690.md:1-133`, `core/economy.gd:26-33, 98-125, 201-243`, `core/bank.gd:226-232`, `mods/base/economy/bank.json:9`, `core/main.gd:2548-2568`.

## Findings (Worst First)

| ID | Severity | Certainty | What Is Wrong & Evidence | How a Player Meets It |
| --- | --- | --- | --- | --- |
| `R30-1` | **P1** | **shown** | **`keep_from()` lacks `is_finite()` on float JSON values, letting `NaN` turn into `0` (`core/economy.gd:216`).** `JSON.parse_string` produces `float` for all numbers in GDScript, and `core/main.gd:2556-2557` `[READ]` explicitly guards saved numbers with `_num(v)` (`(v is float or v is int) and is_finite(float(v))`), whereas `core/economy.gd:216, 221` `[READ]` checks only `(v is float or v is int)` before `int(v) < 0`. In GDScript 4, `NAN is float == true` and `int(NAN) == 0` (`>= 0`), silently zeroing a corrupted float instead of rejecting the section, and `float(v) != floor(float(v))` is silently truncated instead of rejected as non-integer (`E2`, `core/economy.gd:97` `[READ]`) `[MODELED]`. | A non-integer or `NaN` value injected into a mod/test fixture passes `keep_from()` silently and breaks `sum_kept()` (`E11`). |
| `R30-2` | **P2** | **shown** | **Merged `"police" + "vault:police"` can exceed `money("most", 9999999)` (`core/economy.gd:111`), which is actually required to preserve `E11` (`sum_kept()`).** During live play `move()` clamps `stores[to]` to `int(money("most", 9999999))` (`core/economy.gd:111` `[READ]`), whereas Codex's `s[dest] = int(s.get(dest, 0)) + int(v)` (`staging/chatgpt/arrest_reload_690.md:40` `[READ]`) does not clamp. Do **not** add `mini(..., most)` in `keep_from()`: `to_town` (`:105, 121`) already recorded the unclamped outflow, so clamping `s[dest]` on load would shrink `sum_kept()` (`:120-124` `[READ]`) and fail the `E11` conservation check `[MODELED]`. Guard only against 64-bit signed integer wrap (`s[dest] < 0`) on crafted inputs. | Only reachable on hand-edited saves near `9,999,999`, where clamping on read would break `sum_kept()`. |

## Verdict on Codex's Question (Order & Two Successive Loads)

**No balance is lost and no balance is credited twice in either key order across two successive loads (`[READ]` + `[MODELED]`):**

1. **Load 1 — Order independence (`{"police": 20, "vault:police": 7}` vs. `{"vault:police": 7, "police": 20}`):**
   - `keep_from(d)` (`core/economy.gd:213` `[READ]`) allocates a fresh local dictionary `var s := {}` and never mutates `d["stores"]` or reads `self.stores` during accumulation.
   - With Codex's lines `39-40` (`var dest: String = "vault:police" if k == "police" else k` and `s[dest] = int(s.get(dest, 0)) + int(v)` `[READ staging/chatgpt/arrest_reload_690.md:39-40]`), `"police"` first sets `s["vault:police"] = 0 + 20 = 20` and `"vault:police"` second updates `s["vault:police"] = 20 + 7 = 27`; in reverse order, `0 + 7 = 7` then `7 + 20 = 27` `[MODELED]`.
   - Because bare `"police"` is never written as a key into `s`, `stores = s` (`core/economy.gd:223` `[READ]`) holds `{"vault:police": 27, ...}` with zero `"police"` key, and `sum_kept()` (`:120-124`) is unchanged (`20 + 7 == 27`) `[MODELED]`.
2. **Save 1 -> Load 2 — No double credit:**
   - When `main._keep_world()` (`core/main.gd:2549` `[READ]`) saves `d["money"] = economy.kept()` (`core/economy.gd:205` `[READ]`), `stores.duplicate()` writes only `"vault:police": 27` (bare `"police"` is permanently gone from `world.json`).
   - On Load 2, `keep_from()` reads `"vault:police": 27` into a fresh `s = {}` (`0 + 27 = 27`), and even if `keep_from(d)` were called twice in memory on the *same* un-resaved dictionary `d`, `stores = s` replaces `stores` rather than adding onto `self.stores` (`core/economy.gd:213, 223` `[READ]`), so `stores["vault:police"]` is still `27`, never `54` `[MODELED]`.
   - Across midnight (`new_day()`, `core/economy.gd:236-243` `[READ]`), only keys with `k.begins_with("till:")` (`:239`) are swept back to `TOWN`, so `"vault:police"` persists across days alongside `"vault:bank"`.

## Smallest Hardening Diff (Optional Integer/Finite Guard on `R30-1` / `R30-2`)

Codex's 3-file diff in `staging/chatgpt/arrest_reload_690.md:21-41` holds as written; add finite/whole-number and overflow checks in `keep_from()` so crafted floats or `INT64_MAX` sums cannot slip past validation:

```diff
--- a/core/economy.gd
+++ b/core/economy.gd
@@ -216,3 +216,6 @@
-		if not (k is String) or k.get_slice(":", 0) == k or not (v is float or v is int) or int(v) < 0:
+		if not (k is String) or (k != "police" and k.get_slice(":", 0) == k) or not (v is float or v is int) or not is_finite(float(v)) or float(v) != floor(float(v)) or int(v) < 0:
 			return false
-		s[k] = int(v)
+		var dest: String = "vault:police" if k == "police" else k # [NEW]
+		var next_val: int = int(s.get(dest, 0)) + int(v) # [NEW]
+		if next_val < 0:
+			return false
+		s[dest] = next_val
```

## What Was Not Checked

- End-to-end `world.json` disk reload with `--rule=base:money=1` and two connected peers (`[UNCHECKED]`, no Godot run; `money690.gd` tested `Economy` and `Bank` JSON round-trips in memory `[READ staging/chatgpt/arrest_reload_690.md:62]`).
