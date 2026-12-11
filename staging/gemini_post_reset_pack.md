# Staged Post-Reset Pack: Inner-City Districts + People Traits/Regard + HUD & Layer 2 Dossier

Prepared for Saturday's weekly budget reset (`2026-12-12 23:00`). All joins audited against `.test/gd_mirror/`.
Where this pack and live code after Friday's sprint disagree, live code wins; write a failing check (`--*-break`) first on every item.

---

## Item 1: [bea] Named Inner-City Districts & Street-Wall Polish (Batch B + `staging/street_reference_notes.md`)

### Goal
Right now outer towns (`Oxgate`, `Stanehollow`, `Tolvermill`, `Wendwater`) have district names, while the main inner-city grid has unnamed/generic cells. Both the Top-Right HUD Location Strip and the NPC Dossier header need `city.district_name_at(pos)` to return a real neighbourhood name everywhere in the city.

### Surgical Scope
1. **`mods/base/districts/` & `tools/make_map.py` (or region/district table):**
   - Define named inner-city districts covering the urban grid so every inhabited city block resolves to a named district:
     - `Megacorp Tower` / `Megacorp Plaza` (central corporate core)
     - `The Circle` (central roundabout / civic & shopping ring)
     - `Civic Square` (town hall, courts, police HQ, hospital)
     - `The Row` (older 3-5 storey brick mixed storefronts & tenements; incorporate `staging/street_reference_notes.md` Takeaways 1 & 2: ~15% surface parking / service-alley breaks and `0.08-0.12` `"empty"`/`"FOR LEASE"` shopfront share in outer commercial rings)
     - `Rail Yard` / `Works End` (industrial & warehouse belt)
     - `Harbourside` / `Docks` (waterfront / container & dock blocks)
     - `Northgate` & `Southside` (residential avenues, bungalows, housing estates)
2. **Helper in `core/city.gd`:**
   - Expose `func district_name_at(world_pos: Vector3) -> String` (returning the named district/town at `cell_of(world_pos)`, or `"Open Country"` / highway corridor name outside town boundaries—never `""`).
3. **Map & Check (`core/map_view.gd`, `tools/districts.gd` or `tools/map_labels.gd`):**
   - Render inner-city district labels cleanly at medium map zoom without overlapping town labels.
   - Add a check with `--break` asserting `district_name_at` returns non-empty distinct district names across central tower, commercial row, industrial works, residential suburbs, and Oxgate, and confirm `check.py load` (`389` `DUMP` lines) and `map` checks stay green.

---

## Item 2: [bea] Cast-Persisted `regard` (Job 11) + Deterministic NPC Traits & Readable Thought Labels (`docs/people.md` Section 13)

### Goal
Populate the data model needed by the 2-Layer NPC Inspector (`Bio`, `Health`, `Mind`, and `Social` tabs) so traits, active thoughts, and player opinions are real gameplay data rather than UI placeholders.

### Surgical Scope
1. **`docs/people.md` Job 11 — Persist `regard` in the Cast (`mods/base/scripts/people.gd`, `core/mood.gd:233`, `core/npc.gd`):**
   - Currently `npc.regard` (`Dictionary`: `peer_id -> float`) lives only on the spawned `Npc` node and vanishes when the walker despawns (`core/mood.gd:231-237`).
   - Store lasting per-player `regard` in `mods/base/scripts/people.gd` cast records (saved in `to_data()` / `from_data()` so world saves keep grudges and goodwill).
   - When an `Npc` with `person > 0` spawns in `ambient.gd` / `people.went_out`, hydrate `npc.regard` from the cast table; whenever `Mood.regard_by(n, peer, what)` updates `n.regard[peer]`, write through to the cast record.
   - Extend `moods.json` `"regard"` triggers to include `"aimed_at"` (`-12`), `"helped"` / `"saved_from_attacker"` (`+20`, when a player downs an `Npc` whose `foe_body` was attacking this person), alongside `"hurt"`, `"knocked_down"`, and `"bumped"`.
2. **Deterministic RimWorld-Style Trait Chips (`mods/base/people/traits.json`, `core/people.gd`):**
   - Create `mods/base/people/traits.json` with 10-12 moddable traits that nudge `temper`, `nerve`, `mood_base`, and break weights (e.g. `steady`, `hot_headed`, `timid`, `scrappy`, `optimist`, `gloomy`, `kind`, `night_owl`) plus a `"conflicts"` list.
   - Add pure static `People.traits_of(who: int) -> Array` drawing 2-3 non-conflicting traits deterministically via `Figure.number_for(who, "trait_0")` / `"trait_1"`, and apply their `temper`/`nerve`/`mood` offsets during `Npc` setup so traits visibly govern behaviour.
3. **Human-Readable Thought Labels (`mods/base/people/moods.json`):**
   - Ensure every entry under `"thoughts"` in `mods/base/people/moods.json` (`rain`, `small_hours`, `shot_near`, `aimed_at`, `hurt`, `bumped`, `after_break`, etc.) has a concise `"label"` string (e.g. `"Caught in the rain"`, `"Out in the small hours"`, `"Gunfire nearby"`, `"Held at gunpoint"`, `"Let off steam"`).
4. **Host-to-Guest On-Demand Inspector Payload (`mods/base/scripts/people.gd` `ask_about` / `told`):**
   - Extend `ask_about` -> `told` (`1 Hz` single-target RPC only; **nothing** added to `MultiplayerSynchronizer`) with `"district"`, `"traits"`, `"mood"` (`now`, `target`, `break_line`, `tier`, `thoughts`), `"regard"` (`score`, `label`), `"social"` (`People.knows` ties + witnessed deeds), and `"health_parts"`.
5. **Check (`tools/regard.gd` + `--regard` in `core/main.gd` + `tools/sweep.json`):**
   - Host + guest check verifying: shoving/aiming at a resident lowers `regard`, despawning and respawning that resident preserves `regard` (and across world save/load), saving a resident from a Job 2 attacker raises `regard`, `traits_of(who)` is deterministic and shifts `Mood.line(n)`, `ask_about` delivers the structured dictionary to a guest, and `--regard-break` fails cleanly.

---

## Item 3: [bea] Parked Item 435 — HUD Cleanup & Two-Layer (`[I]` / `[Tab]`) NPC Inspector (`staging/hud_and_npc_inspector_spec.md`)

### Goal
Deliver the complete `staging/hud_and_npc_inspector_spec.md` HUD layout (Top-Right framed minimap + location/clock/heading strip, Bottom-Left auto-hide player/vehicle bars, Bottom-Center aircraft pill, Bottom-Right 5 s radio pop-in, `F3` telemetry toggle) and the Two-Layer NPC Inspector (`Layer 1` Quick Card + `Layer 2` `[Tab]` 4-tab `Bio | Health | Mind | Social` Full Sheet) on top of Item 440 and Items 1-2.

### Surgical Scope
1. **HUD Pass (`core/minimap.gd`, `core/play_info.gd`, `core/ui.gd`, vehicle/radio HUD nodes):**
   - Implement Sections 1 & 2 of `staging/hud_and_npc_inspector_spec.md`, including `HUD Bars: Auto / Always / Off` (default `Auto`) and keeping `tools/playinfo.gd` (`playinfo`, `playinfo_guest`) green.
2. **Layer 1 Upgrade & Layer 2 `[Tab]` Full Sheet (`core/person_card.gd`):**
   - Upgrade Layer 1 Quick Card (`~280 px`) with physical state pill, opinion pill, mood bar with vertical break-threshold tick, top 2-3 modifiers, and `[Tab] Full Dossier` footer.
   - Pressing `Tab` (`_unhandled_key_input`, consuming via `set_input_as_handled()` ONLY while a person is pinned) toggles Layer 2 (`~360 px`, 4 tabs: `1. Bio`, `2. Health`, `3. Mind`, `4. Social`, keeping `WASD` movement live).
3. **Check (`tools/dossier.gd` + `--dossier` in `core/main.gd` + `tools/sweep.json`):**
   - Host + guest check verifying: HUD auto-hide rules, location strip district/date/heading readout, pinning an NPC and toggling `Tab` opens Layer 2 without stealing `WASD`, all 4 tabs (`Bio`, `Health`, `Mind`, `Social`) populate live data on host and guest within `1.0 s`, unpinning or walking `> 45 m` closes Layer 2 cleanly, `card`, `card_guest`, `playinfo`, `playinfo_guest` stay 100% PASS, and `--dossier-break` fails cleanly.
