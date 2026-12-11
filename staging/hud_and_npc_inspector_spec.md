# Open City — HUD & `[I]` NPC Inspector UI Spec

**Status:** Approved design target (queue after Saturday's weekly reset; do not interrupt `433` or `434`).
**Scope:** Clean up the player HUD for readability in night and daylight, apply auto-hide rules to status bars, and evolve `core/person_card.gd` into a two-layer NPC Inspector.

---

## 1. Visual Language
* **Style:** Crisp PS2-era translucent slate panels (`rgba(14, 18, 24, 0.84)`), 1 px subtle border, high-contrast typography, tabular numerals for all counters/telemetry.
* **Color States:**
  * Healthy: crisp white (player) / green (vehicle)
  * Damaged (`30%–60%`): amber
  * Critical (`< 30%`) or severe warning: red

---

## 2. Player HUD Layout

### Top-Left: Debug Telemetry (`F3` Toggle)
* Hidden by default during normal play.
* Toggling `F3` reveals the raw dev line: build version, mode, FPS, worst frame ms, CPU/GPU ms, and `x / z / h` coordinates.

### Top-Right: Framed Minimap & Location Strip
* **Minimap:** `160x160` framed with a 1 px solid border; lock the `N` compass pip cleanly onto the top border edge.
* **Location Strip (directly below minimap):** Dark-backed strip displaying:
  * District name (e.g., `Megacorp Tower`, `The Circle`)
  * Clock + weather (e.g., `1 Jun 2030 · 01:33 CLEAR`)
  * Compass heading (e.g., `S 159°`)

### Bottom-Left: Auto-Hide Status Bars (Player & Vehicle)
* **Unified style:** Identical bar height, border, label, numeric value, and color rules. Stack `HELI` / vehicle integrity directly above `HEALTH` when in a vehicle.
* **Auto-Hide Rules (`HUD Bars: Auto / Always / Off` setting, default `Auto`):**
  * **Player Health:** Hidden at `100%` when calm. Pops in immediately on damage, healing, weapon draw, wanted level, or status-check tap. **Never fades out while below `100%`.**
  * **Vehicle Health:** Hidden at `100%` during normal travel. Pops in on impact, damage, engine/rotor fault, or entering an already-damaged vehicle. Fades out after 5 s only if intact; stays visible while damaged.

### Bottom-Center: Flight Telemetry Strip (Aircraft Only)
* Dark translucent pill behind `AIRSPEED`, `HEIGHT`, `CLIMB`, `ENGINE`, and `ROTOR`.
* Warning color states:
  * `CLIMB`: amber at `<= -1.5 m/s`, red at `<= -4.0 m/s`.
  * `ROTOR`: amber `< 75%`, red `< 40%`.
  * `ENGINE`: green `ON`, red `OFF`.

### Bottom-Right: Transient Radio Pop-In
* Hidden during normal play.
* Pops in for **5 seconds** when switching stations (`Q` / `E`) or on track change, showing station name, track title, and legible keycap hints, then fades out.

---

## 3. Two-Layer `[I]` NPC Inspector (`core/person_card.gd`)

### Layer 1: Quick Card (`[I]` — ~280 px wide, 2-second read)
* **Header:** Name, age, role + home district, current activity.
* **Status Strip:**
  * Physical state pill (e.g., `Healthy`, `Limping`, `Wounded`)
  * Opinion of player pill (e.g., `Neutral (+5)`, `Grudge (-42)`)
  * Mood bar with a visible vertical **break-threshold tick mark**.
* **Active Modifiers:** Top 2–3 highest-weight mood thoughts or active wounds.
* **Footer:** Prompt to open Full Dossier (`Tab`).

### Layer 2: Full Sheet (`Tab` while inspecting — ~360 px wide, 4 compact tabs)
1. **Bio:** Home district, current action, daily schedule, core traits (nerve, temper, etc.).
2. **Health:** Body-part integrity grid, active wounds, and the persistent **Medical History** from Item `434` (times downed, scar count, lost limbs, dated wound log; scars remain record-only, not drawn on skin).
3. **Mind:** Mood bar with break threshold + full list of dated thoughts and weights.
4. **Social:** Opinion of player with reason, friends, rivals, and grudges.

---

## 4. Implementation Notes
* Keep `434` (medical history data + basic `[I]` display) independent; this spec upgrades the presentation once `434` and the upcoming physical/social data fields are in place.
* Do not alter map-check logic or break existing headless tests.

---

## 5. Engineering Reconciliation Addendum (Binding Implementation Rules)

Where `docs/people.md` and this UI spec meet, follow these four rules:

1. **Zero Continuous Network Overhead (Reconciling `docs/people.md` Sections 7 & 13):**
   * Do **NOT** add `mood`, `nerve`, `temper`, `regard`, `traits`, or `_thoughts` to `Npc._net_extras()` or `MultiplayerSynchronizer`.
   * Instead, compute and pack the inspector payload on the host inside `mods/base/scripts/people.gd` `ask_about` -> `told` (`core/person_card.gd:99`), which only polls at `1 Hz` (`ASK_EVERY = 1.0`) for the **single** pinned NPC.
   * `told` dictionary additions (ignored by existing `tools/card.gd` checks):
     * `"district"`: string from `city.district_name_at(pos)` (inner-city named district or outer town/district name).
     * `"traits"`: `Array` of `{ "id": String, "name": String, "desc": String }` (2-3 deterministic traits from `Figure.number_for(person, "traits")` + `mods/base/people/traits.json`).
     * `"mood"`: `{ "now": int(round(npc.mood)), "target": int(round(Mood.target(npc))), "break_line": int(round(-Mood.line(npc))), "tier": String, "thoughts": Array }` where each thought row is `{ "id": String, "label": String, "delta": int(round(val)), "secs_left": int }`.
     * `"regard"`: `{ "score": int, "label": String }` for the requesting `peer` (`Grudge`, `Cold`, `Neutral`, `Warm`, `Friend`), backed by cast-persisted `regard` (`docs/people.md` Job 11).
     * `"social"`: `Array` of `{ "who": int, "name": String, "relation": String }` using `People.knows(person, other)` (`"Household"`, `"Neighbour"`, `"Workmate"`) + current `party` companion flag + witnessed deeds involving the requesting player.
     * `"health_parts"`: structured body-part & condition rows from `npc` / `people.gd` medical record (`Whole` / hurt / scarred / severed / bleeding) + Item `434` persistent medical history counts, alongside the existing `"medical"` summary string.

2. **`[Tab]` Input Isolation (`core/person_card.gd` & `core/main.gd`):**
   * Handle `KEY_TAB` inside `PersonCard._unhandled_key_input(event)` **strictly when a person is pinned (`target != null`) and `not OneMenu.is_open`**: toggle Layer 2 (`expanded = not expanded`) and call `get_viewport().set_input_as_handled()` so Godot's `Control` focus traversal never highlights buttons or steals `WASD`.
   * Switch the 4 tabs (`1. Bio`, `2. Health`, `3. Mind`, `4. Social`) via `[1]`-`[4]` only while `expanded == true`, keeping `WASD` movement live so the player can walk beside a moving NPC while inspecting.

3. **`core/ui.gd` Styling & Existing Check Compatibility:**
   * Keep `F3` `PlayInfo` line contents compatible with `tools/playinfo.gd` (`playinfo`, `playinfo_guest`)—when `F3` is toggled off in normal play, `tools/playinfo.gd` (or `--playinfo`) must still see/toggle the diagnostic readout it expects.
   * Preserve `person_card.target`, `person_card.card`, `person_card.hold`, and Layer 1's `"Card"` node hierarchy so `python3 tools/check.py card card_guest` pass untouched.

4. **Required Build Order (Post-Reset):**
   1. Inner-city named districts (`Batch B`) so `"district"` resolves everywhere in downtown/suburbs as well as outer towns.
   2. `docs/people.md` Job 11 (`regard` persisted in cast) + Section 13 data (`mods/base/people/traits.json` + human-readable `"label"` fields on `mods/base/people/moods.json` `"thoughts"`).
   3. HUD cleanup & Layer 2 `[Tab]` 4-tab Dossier (`Parked Item 435`).
