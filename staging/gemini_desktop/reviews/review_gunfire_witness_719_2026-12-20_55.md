# Review 55 — #719 Pre-Build Design Audit: Gunfire Witness, No-Witness & Nearby-Patrol Cases

**Date:** 2026-12-20  
**Reviewer:** Gemini (read-only code audit; Rule 6 compliant — no Godot or git executed)  
**Question (Kind 2 — Design Before Build):** How should item `#719` ("Witnesses call in gunfire", approved 2026-12-20) handle the witness, no-witness, and nearby-patrol cases without breaking `tools/police_guns.gd`, silently failing on `"heard"` in `gunfire.json`, dropping rocket blasts (`by == 0`), or colliding unannounced with `tools/scenery_shots.gd` (`item 169`)?  
**Read:** `mods/base/crimes/gunfire.json`, `mods/base/scripts/police.gd` (`:299-477`), `core/npc.gd` (`:1089-1094, 1975-2075`), `core/combat.gd` (`:1251, 1339, 1798-1805`), `tools/police_guns.gd` (`:1-138`), `tools/scenery_shots.gd` (`:1-120`) at `20992f10` (`20992f1002cd9c73320512a562299336937d772e`).

---

## Findings

| # | Severity | Finding | Evidence | Player Impact | Confidence |
| --- | --- | --- | --- | --- | --- |
| 1 | **P0** | Putting `"heard"` into `mods/base/crimes/gunfire.json` either **does nothing** (if `"police_within": 40` stays) or **grants instant 0-second heat through walls and breaks `tools/police_guns.gd`** (if `"police_within"` is replaced). | `[READ mods/base/scripts/police.gd:388-391]` checks `if crime.has("police_within"): return _police_unheard(...)` **before** `if crime.has("heard"):`, so `"heard"` is dead code beside `"police_within"`. Replacing `"police_within"` with `"heard": 95` calls `_unheard()` (`:430-448`), which grants instant `0.0 s` heat with no phone delay, ignores walls, and breaks `[READ tools/police_guns.gd:116-121]` (officer `60 m` away must give `0` stars). | Either witnesses still never call in gunfire, or gunfire anywhere within `95 m` of a hidden indoor NPC gives an instant psychic star with no chance to silence/flee before a call completes. | **shown** |
| 2 | **P0** | Rocket and explosion impacts call `hear_shot()` without `by` (`by = 0`), so witnesses at a blast site can never phone the police on the shooter. | `[READ core/combat.gd:1800-1801]` calls `get_tree().call_group("npcs", "hear_shot", at, float(b.get("noise", 120.0)))` omitting `by` (even though line `1801` passes `"by": by` to `Hooks.emit("explosion", ...)`). `[READ core/npc.gd:1978, 2020, 2066]` defaults `by: int = 0` and requires `by != 0` in both `_runner_call()` and `see_fight()`. | Firing a launcher downrange into a crowded intersection panics pedestrians at the blast (`120 m` radius), yet zero witnesses near the explosion can dial `crowd_called` because `by == 0`. | **shown** |
| 3 | **P0** | Unconditionally setting `tells = true` on every single heard shot in `core/npc.gd:1999` will immediately turn **`tools/scenery_shots.gd` (`--sceneryshots`, item 169) RED** across all ~30 street props. | `[READ core/npc.gd:1975-1977, 1999]` sets `var tells := missed_by <= float(_crowd.get("shot_at_within", INF))` specifically for item 169. `[READ tools/scenery_shots.gd:8-13, 69-106]` places 4 temper-0 callers `15 m` and `35 m` behind the player, shoots 20+ street props and fires 1 shot into the air, and asserts `heat stays 0 and nobody calls`. | Landing `#719` by deleting `shot_at_within` without either a multi-shot/blast threshold or an explicit `tools/scenery_shots.gd` update will turn the sweep red immediately. | **shown** |
| 4 | **P1** | In the no-witness / silenced-witness case, `core/npc.gd:1089-1093` already cancels the call if the dialling witness dies or is knocked down before `_call_in` expires — preserve that path rather than scheduling an unstoppable timer in `police.gd`. | `[READ core/npc.gd:1062-1093]` returns early when `dead`, `downed`, or `knocked > 0.0` before ticking `_call_in -= delta`, and `[READ mods/base/scripts/police.gd:339-342]` ignores calls from an earlier player life (`incident_us < _life_start_us`). | Routing `#719` through `npc.gd` (`_call_in` -> `crowd_called`) preserves systemic sandbox counterplay: isolated country gunfire has zero callers, and knocking down a lone witness mid-dial stops the call. | **shown** |

---

## Architecture for the Three Required Cases (`witness`, `no-witness`, `nearby-patrol`)

1. **Nearby-Patrol Case (`<= 40 m`, instant response — keep `gunfire.json` untouched):**
   - Leave `mods/base/crimes/gunfire.json` (`"police_within": 40, "heat": 1.0, "least": true`) unchanged `[READ mods/base/crimes/gunfire.json:1]`.
   - Result: Firing a gun within `40 m` of an officer on foot, active police unit, or ambient traffic patrol (`group "patrols"`, `[READ mods/base/scripts/police.gd:466-475]`) raises `1` star immediately (`0 s` delay), while an officer at `60 m` with no civilians around gives `0` stars (`tools/police_guns.gd` A & G stay 100% green).

2. **No-Witness Case (countryside / deserted street / lone witness stopped mid-dial):**
   - Keep witness reporting strictly inside `core/npc.gd` (`hear_shot` -> `_runner_call` / `see_fight` -> `_call_in` countdown -> `crowd_called`), **never** via `_unheard()` in `police.gd`.
   - Require the witness to be a living, conscious non-police NPC (`not has_meta("police_unit")`, since officers use `police_within: 40`) within earshot (`away <= radius`) — and for hidden/indoor callers, require either clear sight to `from` (or within close street earshot `gunfire_call_within` `# [NEW]` in `crowd` data) so an NPC sealed inside an unrelated building block far away does not psychically identify `by`. With zero qualifying NPCs (or if the dialling NPC is knocked/killed before `call_secs` / `runner_calls` elapses), `heat` remains `0.0`.

3. **Witness Case + Reconciling `tools/scenery_shots.gd` (`item 169`) and Rockets (`core/combat.gd:1800`):**
   - **Fix explosion attribution (`core/combat.gd:1800`):** Pass `by` and `0.0` (`missed_by = 0.0`, an explosion is always call-worthy):
     ```diff
     -	get_tree().call_group("npcs", "hear_shot", at, float(b.get("noise", 120.0)))
     +	get_tree().call_group("npcs", "hear_shot", at, float(b.get("noise", 120.0)), by, 0.0)
     ```
   - **Settle `scenery_shots.gd` explicitly (two clean options for the builder):**
     - **Option A (Recommended — reconciles both Dec 7 item 169 and Dec 20 `#719`):** Track `_shot_burst_n` / `_shot_burst_at` `# [NEW]` per shooter (or per witness within `gunfire_burst_secs := 8.0` `# [NEW]` in `crowd` data): 1 isolated non-explosive shot aimed away from people (`missed_by > shot_at_within`) startles/turns witnesses without dialling (keeping `tools/scenery_shots.gd`'s single hydrant shot quiet!), while **a 2nd shot within `8 s` (any automatic burst or repeated pistol fire), any explosion (`missed_by == 0.0`), or any shot within `shot_at_within` (`2.5 m`) of a person** sets `tells = true` and starts the `4–6 s` witness phone call!
     - **Option B (1st witnessed shot always calls):** Set `tells = true` on the very first heard gunshot within `gunfire_call_within` `# [NEW]`, and **update `tools/scenery_shots.gd` in the same commit** (recording in `DEVLOG.md` that `#719` supersedes item 169's witnessed-hydrant exemption while keeping `(a) nobody in earshot -> heat 0` and `--crowd-break=nocall` negative controls).

---

## Required Verification Matrix for `#719`

1. **No-witness control:** Player fires 5 rifle rounds and 1 rocket on an empty stage (`0` NPCs, `0` police within `40 m`) -> wait `8 s` -> `heat == 0`, `calls == 0` `[UNCHECKED]`.
2. **Nearby-patrol control (`tools/police_guns.gd`):** Officer or patrol car at `25 m`, `0` civilians -> `1` star immediately (`< 0.5 s`); officer at `60 m`, `0` civilians -> `0` stars (`--policeguns-break=deaf` fails) `[UNCHECKED]`.
3. **Civilian-witness case:** `0` police within `100 m`, civilian witness at `25 m` -> player fires downtown burst / rocket -> `heat == 0` at `0.5 s` (not instant!), witness enters `watching`/`fled` with `_call_in > 0`, and after `call_secs`/`runner_calls` (`~4–6 s`), `crowd_called` raises player to `1` star (`--crowd-break=nocall` or `--gunfire-witness-break` `# [NEW]` fails) `[UNCHECKED]`.

---

## What Was Not Checked
- Live downtown crowd call-in feel in a windowed playtest (per owner's B3 note: *"tried, tested and shown to him before it stays"*).
