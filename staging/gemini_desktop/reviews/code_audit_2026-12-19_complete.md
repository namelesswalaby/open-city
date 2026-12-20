# Open City 2030 — Complete Antagonistic Code Audit (2026-12-19)

*Prepared by Gemini (`staging/gemini_desktop/USE_6_review.md`, Use 6: the antagonist) for cross-agent review and verification by Claude (on the Windows PC) and ChatGPT/Codex (on the Mac).*

*Rule 6 Execution Notice: Godot was **not** run during this audit (`GEMINI.md` forbids launching Godot from Gemini sessions). Every claim in this document is `[READ]` directly from live code and data at `main` (`a86c8db96`, earlier passes at `c9157b601`, `f87cb722f`, and `dd727dcab`, plus Godot's C++ source `core/math/basis.cpp:1031-1054` at commit `a3088fe`), `[MODELED]` with explicit arithmetic, or marked `[UNCHECKED]` where runtime or GPU rendering verification is required.*

## 1. Audit Scope & Full `USE_6_review.md` Ledger (All 4 Kinds Across 4 Multi-Level Passes, Rounds 4–25)

This master document consolidates the entire 2026-12-19 antagonistic code audit across **every** audit kind and **every** core system in `staging/gemini_desktop/USE_6_review.md`, plus second-, third-, and fourth-level passes (Rounds 4–25):
- **Kind 1 (`§1` Recent pushes vs. `DEVLOG.md`)**:
  - Round 4 (`Windows 503` `63400fb04` 4–6 star police helicopter).
  - Round 14 (`Iteration 720` speed-sensitive steering, item `628`, `core/controls.gd`, `core/vehicle.gd`, `tools/steer_feel.gd`).
  - Round 18 (`Windows 496` god-mode harm recorder & harm ladder, item `621`, `core/harm_recorder.gd`, `core/combat.gd:416-470`, `tools/harm_ladder.gd`).
  - Round 22 (`Windows 542` & `Windows 547` Branches East 1 `TrailLift`, lift calls, visit panel, and SVG garage/trail signage, `mods/base/sets/branches_trail_lift.gd`, `mods/base/sets/branches_lift.gd`, `mods/base/scripts/branches_service.gd`, `tools/branches_visit.gd`, `mods/base/sets/branches_garage.gd`).
- **Kind 2 (`§2` Pre-build `[opus ...]` designs in `NOW.md`)**:
  - Round 5 (`NOW.md:201` item `657` person card mood, traits, companions, and American HUD units).
  - Round 15 (`NOW.md:251` item `651` *"A name that fits the face"* bodies, beards, census ordering, and district rosters).
  - Round 19 (`NOW.md:205` item `656` *"Cops cannot panic"* `flees` / `runs_below` trap, `police.gd` `0.5 s` `go_after` override, `pulped`/`opened` hooks, and officer ties).
  - Round 23 (`NOW.md:329` item `685` *"Water as a shape, before the reservoir is redrawn"* south-dam overhang, `13` unlisted runtime/CI readers, 2D arm-union triangulation, and exact polygon `water_at` / `water_over`).
- **Kind 3 (`§3` All 7 Primary Systems + Second-, Third- & Fourth-Level Core Subsystems)**:
  1. Weather and rain (`core/rain.gd`, `core/weather_keeper.gd`, `core/wet_look.gd`, `core/weather_sound.gd`) — Round 6.
  2. The police (`mods/base/scripts/police.gd`: ground pursuit, roadblocks, remounts, partner rescue, and gunfire) — Round 8 (complementing Round 4's air unit audit).
  3. People, mood, and body health (`core/npc.gd`, `core/mood.gd`, `core/body_health.gd`, `mods/base/people/body.json`) — Round 9.
  4. Traffic and far crowd (`mods/base/scripts/ambient.gd`, `core/far_crowd.gd`) — Round 10.
  5. Vehicles (`core/vehicle.gd`: fire-engine hose, upside-down burn, bike crash throw, and boarding) — Round 11.
  6. Bake and streaming (`core/baked.gd`, `core/bake_ahead.gd`, `core/city.gd`) — Round 12.
  7. Multiplayer and the host-decides rule (`core/net.gd`, `core/net_body.gd`, `"any_peer"` RPCs across `core/` and `mods/base/`) — Round 13.
  8. Metro, trains, city buses, and `Aboard` carrier space (`core/trains.gd`, `core/aboard.gd`, `mods/base/scripts/buses.gd`) — Round 16.
  9. Player homes, beds, chests, vehicle berths, wardrobes, and moving houseboat (`core/home.gd`, `core/home_bed.gd`, `core/home_chest.gd`, `core/home_berth.gd`, `core/home_hull.gd`, `core/wardrobe.gd`) — Round 20.
  10. Map-edge perimeter barriers, spike strips, treeline sentinel rushes, and Planetary tractor beam (`mods/base/scripts/perimeter.gd`, `mods/base/rules/perimeter.json`, `mods/base/ways/west_cut.gd`) — Round 24.
- **Kind 4 (`§4` `"core": true` checks in `tools/sweep.json` passing while broken — or broken red by unverified cross-system interactions)**:
  - Round 7 (`solo` / `--title=solo`, `tools/title.gd`, `core/title_desktop.gd` taskbar `Start` button & item `635` zero-icon desktop).
  - Round 17 (`load_solo` & `parkedtheft` in `tools/sweep.json:6, 21`, `tools/parkedtheft.gd`, `core/vehicle.gd:2958-2980`, `mods/base/scripts/police.gd:381-424`).
  - Round 21 (`broken_mods` & `mod` in `tools/sweep.json:263-264`, `core/mod_loader.gd`, `core/mod_guard.gd`, `core/hooks.gd`, `tools/broken_mods.py`, `tools/mod.py`), complementing Round 3 (`--world-save` / `--save`).
  - Round 25 (`comeback` in `tools/sweep.json:251` + `home` in `tools/sweep.json:377` vs. item `607` `mods/base/scripts/wake_places.gd` & `mods/base/wake/places.json`).

Across **Rounds 4 through 25** (`22` standalone single-question review files), this audit identifies **93 newly verified, unqueued findings** (`92` `shown`, `1` `argued`, `0` `guess`: `22` P0, `49` P1, `22` P2), none of which duplicate items already queued in `NOW.md` (`662` through `690`). Each round has its own standalone single-question file under `staging/gemini_desktop/reviews/` per `USE_6_review.md` Rule 4.

| Round | `USE_6_review.md` Kind / System | Target Audited | Companion File | Status & Count |
| --- | --- | --- | --- | --- |
| 1 | Prior baseline (structural) | Five structural risks across core systems | `staging/gemini_desktop/reviews/review_five_structural_2026-12-19_1_checked.md` | Checked (`37/44` held); queued `679`, `680` |
| 2 | Prior baseline (multiplayer/UI) | Guest rings, audio buses, UI focus | `staging/gemini_desktop/reviews/review_guest_rings_audio_focus_2026-12-19_2_checked.md` | Checked (`25/41` held); queued `683`, `684` |
| 3 | Prior baseline (Kind 4: checks) | Save integrity & `--world-save` / `--save` checks | `staging/gemini_desktop/reviews/review_save_checks_2026-12-19_3_checked.md` | Checked (`31/35` held); queued `688`, `689`, `690` |
| **4** | **Kind 1: Recent push vs. `DEVLOG.md`** | `63400fb04` (`Windows 503`): 4–6 star police helicopter | `staging/gemini_desktop/reviews/review_police_helicopter_2026-12-19_4.md` | **New — 6 findings (`6 shown`)** |
| **5** | **Kind 2: Pre-build `[opus ...]` design** | `NOW.md:201` item `657`: person card mood, traits & companions | `staging/gemini_desktop/reviews/review_person_card_657_2026-12-19_5.md` | **New — 6 findings (`6 shown`)** |
| **6** | **Kind 3, System #1: Weather & rain** | `core/rain.gd`, `weather_keeper.gd`, `wet_look.gd`, `weather_sound.gd` | `staging/gemini_desktop/reviews/review_weather_rain_2026-12-19_6.md` | **New — 5 findings (`4 shown`, `1 argued`)** |
| **7** | **Kind 4: `"core": true` check `solo`** | `tools/sweep.json:5`, `tools/title.gd`, `core/title_desktop.gd` | `staging/gemini_desktop/reviews/review_title_solo_2026-12-19_7.md` | **New — 3 findings (`3 shown`)** |
| **8** | **Kind 3, System #2: The police** | `mods/base/scripts/police.gd` (ground pursuit, roadblocks, gunfire) | `staging/gemini_desktop/reviews/review_police_system_2026-12-19_8.md` | **New — 4 findings (`4 shown`)** |
| **9** | **Kind 3, System #3: People & health** | `core/body_health.gd`, `core/npc.gd`, `core/mood.gd`, `body.json` | `staging/gemini_desktop/reviews/review_people_mood_health_2026-12-19_9.md` | **New — 4 findings (`4 shown`)** |
| **10** | **Kind 3, System #4: Traffic & far crowd** | `mods/base/scripts/ambient.gd`, `core/far_crowd.gd` | `staging/gemini_desktop/reviews/review_traffic_ambient_2026-12-19_10.md` | **New — 4 findings (`4 shown`)** |
| **11** | **Kind 3, System #5: Vehicles** | `core/vehicle.gd` (hose, roof burn, bike throw, `request_enter`) | `staging/gemini_desktop/reviews/review_vehicles_2026-12-19_11.md` | **New — 4 findings (`4 shown`)** |
| **12** | **Kind 3, System #6: Bake & streaming** | `core/baked.gd`, `core/bake_ahead.gd`, `core/city.gd` | `staging/gemini_desktop/reviews/review_bake_streaming_2026-12-19_12.md` | **New — 4 findings (`4 shown`)** |
| **13** | **Kind 3, System #7: Multiplayer & RPCs** | `core/net.gd`, `core/net_body.gd`, `"any_peer"` RPCs & `Net.share` | `staging/gemini_desktop/reviews/review_multiplayer_net_2026-12-19_13.md` | **New — 5 findings (`5 shown`)** |
| **14** | **Kind 1: Recent push vs. `DEVLOG.md`** | `Iteration 720` (item `628`): speed-sensitive steering & `steer_feel` | `staging/gemini_desktop/reviews/review_steering_628_2026-12-19_14.md` | **New — 4 findings (`4 shown`)** |
| **15** | **Kind 2: Pre-build `[opus ...]` design** | `NOW.md:251` item `651`: *"A name that fits the face"* | `staging/gemini_desktop/reviews/review_names_faces_651_2026-12-19_15.md` | **New — 4 findings (`4 shown`)** |
| **16** | **Kind 3, System #8: Transit & `Aboard`** | `core/trains.gd`, `core/aboard.gd`, `mods/base/scripts/buses.gd` | `staging/gemini_desktop/reviews/review_transit_aboard_2026-12-19_16.md` | **New — 4 findings (`4 shown`)** |
| **17** | **Kind 4: `"core": true` `load_solo` & `parkedtheft`** | `tools/sweep.json:6, 21`, `tools/parkedtheft.gd`, `police.gd` | `staging/gemini_desktop/reviews/review_core_checks_solo_theft_2026-12-19_17.md` | **New — 4 findings (`4 shown`)** |
| **18** | **Kind 1: Recent push vs. `DEVLOG.md`** | `Windows 496` (item `621`): harm recorder & `harm_ladder.gd` | `staging/gemini_desktop/reviews/review_harm_recorder_621_2026-12-19_18.md` | **New — 4 findings (`4 shown`)** |
| **19** | **Kind 2: Pre-build `[opus ...]` design** | `NOW.md:205` item `656`: *"Cops cannot panic"* | `staging/gemini_desktop/reviews/review_cops_panic_656_2026-12-19_19.md` | **New — 4 findings (`4 shown`)** |
| **20** | **Kind 3, System #9: Player homes** | `core/home*.gd`, `core/wardrobe.gd` (beds, chests, berths, hull) | `staging/gemini_desktop/reviews/review_player_homes_2026-12-19_20.md` | **New — 4 findings (`4 shown`)** |
| **21** | **Kind 4: `"core": true` `broken_mods` & `mod`** | `tools/sweep.json:263-264`, `mod_loader.gd`, `mod_guard.gd`, `hooks.gd` | `staging/gemini_desktop/reviews/review_mod_guard_checks_2026-12-19_21.md` | **New — 4 findings (`4 shown`)** |
| **22** | **Kind 1: Recent push vs. `DEVLOG.md`** | `Windows 542` & `547`: Branches East 1 `TrailLift`, calls & signage | `staging/gemini_desktop/reviews/review_branches_lift_542_2026-12-19_22.md` | **New — 4 findings (`4 shown`)** |
| **23** | **Kind 2: Pre-build `[opus ...]` design** | `NOW.md:329` item `685`: *"Water as a shape"* (`DAMHEAD_LAKE`) | `staging/gemini_desktop/reviews/review_water_shape_685_2026-12-19_23.md` | **New — 4 findings (`4 shown`)** |
| **24** | **Kind 3, System #10: Perimeter** | `mods/base/scripts/perimeter.gd`, `perimeter.json`, `west_cut.gd` | `staging/gemini_desktop/reviews/review_perimeter_lockdown_2026-12-19_24.md` | **New — 4 findings (`4 shown`)** |
| **25** | **Kind 4: `"core": true` `comeback` & `wake_places`** | `tools/sweep.json:251, 377`, `come_back.gd`, `home.gd`, `wake_places.gd` | `staging/gemini_desktop/reviews/review_comeback_wake_2026-12-19_25.md` | **New — 4 findings (`4 shown`)** |

## 2. Master Prioritized Findings Table (93 Findings Across Rounds 4–25, Ranked P0 to P2)

Severity tiers:
- **P0 (Critical Live Bug / Security / Physics Corruption / Player Lockout):** Visibly broken primary gameplay right now, `NaN` physics/clock corruption, passenger gunfire immunity, map-cache corruption, broken multiplayer train boarding, corrupted escalation-tuning metrics, inverted pre-build architecture, unguarded mod script parse crashes, or input lockout.
- **P1 (High Gameplay, Visual, or Pre-Build Design Defect):** Major mechanic failure under common play conditions (bridges, indoor garages, downed recovery, partner rescue, scene reloads, bus theft, witness X-ray vision, home wardrobes/berths, schema-unguarded mod rules/maps, or queued `NOW.md` items `651`, `656`, and `657`).
- **P2 (Moderate Edge Case, Performance Waste, Modding Bug, or Check Blindness):** Audio voice eviction, per-frame SHA-256 waste on title, unthrottled RPCs, rider slot overlap, chest undo deletion, or missing negative controls.

| ID | Sev | File & Lines | Defect Summary | Conf. |
| --- | --- | --- | --- | --- |
| **R4-1** | **P0** | `mods/base/scripts/police.gd:762-766, 744` | Police helicopter faces **180° backwards** (`Basis.looking_at(face)` points `-Z` tail rotor at player, `+Z` nose away; searchlight shines backward through hull; departs tail-first). | **shown** |
| **R7-1** | **P0** | `core/title_desktop.gd:367, 340-346` | Taskbar `"Start"` button ignores single left-clicks (`_bind_shortcut` requires a **double-click** when `"single_click": false`); hidden because `tools/title.gd:198` double-clicks `Start`. | **shown** |
| **R8-1** | **P0** | `mods/base/scripts/police.gd:1405`, `core/npc.gd:3198` | Sitting in any **passenger seat** (`riders`, `driver_id != peer`) makes a wanted player **100% immune** to all police cruiser gunfire and all on-foot officer/NPC gunfire. | **shown** |
| **R6-1** | **P0** | `core/wet_look.gd:35, 87-88, 196-211` | `WetLook.ground_done` is a `static` bool guarding per-scene `city._ground_shader` (`core/square.gd:124`); after a wet title tour or `leave_to_title()`, all road/puddle/gutter shaders stay **permanently dry**. | **shown** |
| **R12-1** | **P0** | `core/baked.gd:117-125, 543-596` | `Baked` static caches (`_seen`, `_index`, `_trusted`, `_cache_*`) are never cleared on map switches (`Baked.forget()` has zero callers in `core/`), poisoning `"base:city"` / mod maps with `"base:region"` stamps. | **shown** |
| **R10-1** | **P0** | `mods/base/scripts/ambient.gd:1138-1144, 1927-1928` | `_hairpin_target` divides by zero (`det == 0.0`) on `180°` parallel-lane turnarounds (`dout == -din`), injecting **`NaN`** straight into `v.in_steer` and Jolt `VehicleBody3D` transforms. | **shown** |
| **R16-1** | **P0** | `core/trains.gd:630-669, 1800`, `core/aboard.gd:240` | Host metro cars (`shown[key]`) and `riders[key]` spawn **only** within `450 m` of `peer 1` (`main.local_player()`), leaving any guest boarding a train `> 450 m` away without a host `Train_*` node, riders, doorway holds, or police boarding. | **shown** |
| **R16-2** | **P0** | `core/trains.gd:1104-1132` | Train `_clear()` (`28 s` plough timeout) calls `p.teleport` + `body.queue_free()` without `clear_driver()` / `drop_rider()`, and calls `put_out_driver(0)` without checking `body.autopilot` (spawning a phantom pedestrian from empty parked cars). | **shown** |
| **R14-1** | **P0** | `tools/steer_feel.gd:49`, `default.json:73`, `vehicle.gd:2681` | `steer_feel.gd:49` snaps stick `0` to `-1` in 1 frame (`> 0.4` `key_jump`), testing keyboard rate instead of `fast_rate_max`; real `3–4` frame stick snaps reach full lock at `30 m/s` in **`0.125 s`** (half the `>= 0.25 s` floor). | **shown** |
| **R18-1** | **P0** | `core/harm_recorder.gd:57-61, 77-85`, `harm_ladder.gd:80` | `shadow` and `since_full` never reset when wanted `level` changes, inflating `DEVLOG.md:73607`'s Level 3 `"Full to dead"` by `3x` (`8.6 s` vs. `~2.7 s` from a Level-1 spawn fall `+80 s` earlier) and poisoning item `622`'s `TARGETS`. | **shown** |
| **R15-1** | **P0** | `core/human_geometry.gd:78-81`, `core/npc.gd:541` | Pre-build trap (`item 651`): `01..45.json` never attach `person.json` beards — only `00.json` (`id == 0`) does, and `npc.gd:541` (`pieces.is_empty()`) forces all rain walkers, `80%` of Oxgate hat-wearers, drivers, and workers onto bearded `00.json`. | **shown** |
| **R19-1** | **P0** | `core/npc.gd:510, 2000, 2341, 2755`, `officer.json:54` | Pre-build trap (`item 656`): removing `"flees": false` still locks `65%` of armed officers to `flees = false` via `runs_below = 0.35` (`npc.gd:510`), while making `35%` cower/flee from ordinary gunshots, aimed pistols, and corpses when `angry == 0`. | **shown** |
| **R19-2** | **P0** | `mods/base/scripts/police.gd:940-944`, `core/npc.gd:942` | Pre-build trap (`item 656`): `_manage_units` calls `o.go_after(..., 5.0)` every `0.5 s` on all crew, unconditionally resetting `o.scared = 0.0` and `relentless = true` and aborting any officer panic within `<= 0.5 s`. | **shown** |
| **R21-1** | **P0** | `core/hooks.gd:94-101`, `mod_loader.gd:127`, `broken_mods.py:66` | Broken `scripts/*.gd` emit unguarded `SCRIPT ERROR: Parse Error` without calling `Mods.refuse`, while `Mods._load_mod` registers `100%`-refused mods in `Mods.mods` (running their scripts and failing guest `MODCHECK`). | **shown** |
| **R13-1** | **P0** | `mods/base/scripts/races.gd:144-152` | `races._tell_best` (`Windows 500`) trusts any guest's self-reported `1.001 s` finish time and arbitrary `title` strings, rebroadcasting unbounded fake keys to every peer via `Net.share("race_best")`. | **shown** |
| **R13-3** | **P0** | `core/debug_menu.gd:206-250` | `debug_menu.ask` passes guest `NaN` / `INF` floats through `clampf` and `fposmod`, setting `debug_time.scale = NAN`, `base:time_of_day = NAN`, and `base:day_length = 0.0` across all machines. | **shown** |
| **R13-2** | **P0** | `core/main.gd:5690-5701` | `main.request_undo` (`Z` key) skips `in_use_by_other` and calls `node.queue_free()` on vehicles, helicopters, benches, and boards while other players are driving or sitting in them. | **shown** |
| **R4-2** | **P0** | `mods/base/scripts/police.gd:619, 689, 751-753` | Helicopter `"behind": 25` tracking is **dead code**: `_was_at[peer] = here` runs at line `619` before `_fly_air` reads `p.global_position - _was_at[peer]` at line `751` (`move == Vector3.ZERO` every frame). | **shown** |
| **R4-3** | **P0** | `mods/base/scripts/police.gd:701, 736` | Severing `"rotor"` (`140` wear) or `"tail_rotor"` (`60` wear) leaves hull `health = 148 > 0` (`wrecked == false`), so a **bladeless helicopter fuselage keeps levitating and chasing at `40 m/s`**. | **shown** |
| **R7-2** | **P0** | `core/title_desktop.gd:537-539, 555, 588` | Removing desktop icons for `NOW.md` item `635` (`"icons": []`) empties the `Start` menu (populated only from `shortcuts`) and crashes `open_app` / `minimize` with `shortcuts[id]` key errors. | **shown** |
| **R25-1** | **P0** | `mods/base/scripts/wake_places.gd:23-44`, `come_back.gd:76, 100`, `home.gd:125, 134` | Live `"core": true` CI regression: `wake_places.gd` hooks Step 1 (`"player_comes_back"`, `by = "hook"`) instead of a rule-gated post-home wake tier, breaking `comeback` (`C3`, `C6`) and `home` (`K8`, `K9`) red on `main` and clobbering earlier mod scripts. | **shown** |
| **R23-1** | **P0** | `tools/make_town_plan.py:29`, `NOW.md:329-331`, `core/city.gd:3020-3068` | Pre-build trap (`item 685`): `DAMHEAD_LAKE`'s `320 m`-wide south arm (`[6400, -5500]`) overruns the pinned `z = -5470` dam wall by `36.2 m` (butt cap) to `130.0 m` (round cap) in mid-air at `y = 30.0 m` and breaks `_outlet_sheet`'s `100 x 100 m` cell-hole contract. | **shown** |
| **R9-1** | **P1** | `core/body_health.gd:105-153`, `body.json:10, 17, 43-46` | Unhelped downed recovery (`BodyHealth.comes_round`) is mathematically unreachable for average/tough `100 HP` humans (`56.25 s` fade to `wake_pain` drains `67.5..202.5 HP` vs. `<= 40..53 HP` left). | **shown** |
| **R9-2** | **P1** | `mods/base/people/body.json:11-12`, `core/npc.gd:2272` | Blunt melee (`0.7` pain/HP) and cuts (`1.0` pain/HP) require `107.1 HP` and `75+ HP` to reach `shock_line = 75`, killing `100 HP` humans before non-lethal `downed` can ever trigger in brawls. | **shown** |
| **R9-3** | **P1** | `core/npc.gd:1017-1025, 2230, 3277-3286` | `npc.help_up()` clears `BodyHealth` bleed and `cut_left` **but forgets `npc.bleed = 0.0`**, so rescued friends/partners immediately bleed to death right after being helped to their feet. | **shown** |
| **R8-2** | **P1** | `mods/base/scripts/police.gd:1026, 1116, 1146` | `put_roadblock`, `roadblock_place`, and ground unit spawns use `main.ground(...)` (`city.height()`) instead of `city.road_height(...)`, spawning roadblocks **under bridges and in rivers**. | **shown** |
| **R8-3** | **P1** | `mods/base/scripts/police.gd:940-944`, `core/npc.gd:935, 3297` | `_manage_units` calls `o.go_after(..., 5.0)` every `0.5 s` on all crew, pinning `o.angry = 5.0` so police partners **never** help downed officers (`_call_helper`), aborting `_help_step`, and re-aggroing downed cops. | **shown** |
| **R8-4** | **P1** | `mods/base/scripts/police.gd:954-964, 902-909` | Driving `> remount_beyond` when officers chased `>= 12 m` from their doors wipes `u["crew"] = []` with `crew_in == 0`, erasing the unit and leaving a healthy cruiser derelict in the road. | **shown** |
| **R14-2** | **P1** | `core/vehicle.gd:2688, 2702` | `_steer_rate` divides `absf(steering)` by `max_steer` instead of `_steer_limit()`, disabling the `1.5x` `"centre"` return pull across the upper **`59%–60%`** of stick return travel at highway speed (`0.40..1.0`). | **shown** |
| **R14-3** | **P1** | `core/vehicle.gd:2694-2695`, `core/player.gd:908-940` | `_player_steers()` (`driver_id != 0 and not autopilot`) throttles player **Self-Drive** (`N` key) and `auto_drive` harnesses (`drivenet`, item `648`) from `2.5 rad/s` & `100%` lock down to `0.45 rad/s` & `40%` lock. | **shown** |
| **R18-2** | **P1** | `core/harm_recorder.gd:176-177, 186, 200` | `HarmRecorder.summary()` divides total damage by wall-clock `t1 - t0` across the entire session, collapsing `"damage a second while hit"` across separate chases or open-plus-cover phases (`NOW.md:63`). | **shown** |
| **R18-3** | **P1** | `core/combat.gd:419-447`, `core/harm_recorder.gd:8-10` | `combat._hurt_player` returns for god mode at line `424` before melee guard (`lines 433-446`, contradicting `harm_recorder.gd:9`) and skips all weapon `"bleeds"` afterburn (`_cuts`, `_bleed`). | **shown** |
| **R15-2** | **P1** | `core/people.gd:335-370`, `mods/base/scripts/people.gd:106` | Pre-build trap (`item 651`): `People.describe(who)` runs for the ~3,000-resident census at map load before any `Figure` exists; `"reads"` must be derived statically from `who` (`1 + number_for(who, "street body") % 45`). | **shown** |
| **R15-3** | **P1** | `mods/base/districts/farm_town.json:71`, `people.gd:323, 361` | Pre-build trap (`item 651`): Oxgate `settlers.people.first` overrides `names.json` with a single unsplit 20-name array (`Ruth`/`Martha` + `Amos`/`Silas`), and `rosters.police` requires `reads = "man"` on `00.json`. | **shown** |
| **R19-3** | **P1** | `core/combat.gd:525-548`, `people.gd:418`, `robot.gd:40-50` | Pre-build trap (`item 656`): `pulped` and `opened` emit zero `Hooks` events, `People.knows` returns `""` for all non-resident police IDs, and `planetary_enforcer.json:53` (`"robot"`) makes all Rung-7 Stewards `100%` robot. | **shown** |
| **R19-4** | **P1** | `core/npc.gd:2018-2023, 2360-2371`, `police.gd` | Pre-build trap (`item 656`): `"break to cover behind the car and call for help"` has no vehicle-cover target seeker in `npc.gd` and `"calls"` only emits civilian `1`-star `crowd_called`. | **shown** |
| **R16-3** | **P1** | `mods/base/scripts/buses.gd:327-328, 452-461, 715` | Stealing a city bus leaves `c` in `buses` and `c["riders"]` frozen aboard forever (`_keep` skips `!ambient.cars.has(c)`), permanently draining `people_out()` pedestrian budget across the map. | **shown** |
| **R17-1** | **P1** | `tools/sweep.json:5-6`, `core/main.gd:473-482` | `"core": true` gate `load_solo` omits `"ERROR|"` from `"fail"` (`"Parse Error"` only) and passes `"--host"` alongside `"--solo"`, letting solo-only runtime `ERROR:`s pass green and skipping standalone `--solo`. | **shown** |
| **R17-2** | **P1** | `core/vehicle.gd:2971`, `tools/parkedtheft.gd:24, 40` | `parkedtheft` tests only `autopilot == false` cruisers; stealing a dismounted/derelict police cruiser (`was_driven == true`) skips `police_car_stolen` (`0` stars after crew wipe, or `1` star instead of `2`). | **shown** |
| **R17-3** | **P1** | `mods/base/scripts/police.gd:402-424`, `parkedtheft.gd:45` | `police._unseen` gives patrol cars and empty `units` **wall-piercing X-ray vision** (`<= 25 m`, zero raycast), gives pedestrians `360°` rear-head sight, yet blinds officers standing `26 m` away (`12.5 m` in fog). | **shown** |
| **R20-1** | **P1** | `core/wardrobe.gd:31, 45, 303-330` | `Wardrobe` omits `nearest_mark` priority (`2.0 m` reach hijacks `<use>` and locks `Net.ui_open` at adjacent beds/chests) and caches freed `_marks[pid]` nodes forever after a houseboat hull respawn. | **shown** |
| **R20-2** | **P1** | `core/home_berth.gd:164-166, 219-222, 259-271` | `HomeBerth` keys saved `"berths"` only by bare `berth_name` (colliding across homes), uses `main.ground()` raw terrain under built pads, and spawns kept boats without draft offset. | **shown** |
| **R20-3** | **P1** | `core/home_hull.gd:109, 182`, `core/home.gd:486-502` | `HomeHull` snaps the houseboat back to its mooring while `hull.riders` or cabin visitors (`aboard`) are inside, and `Home._put_out` teleports seated vehicle intruders without ejecting them on the host first. | **shown** |
| **R21-2** | **P1** | `core/mod_loader.gd:162-170, 348-356` | `rules/*.json`, `maps/*.json`, and cross-filename `id` overrides in `Mods.data_by_id()` completely bypass `ModGuard.shape_wrong` and `Mods.refuse`, letting bad rule/map/home overrides crash startup. | **shown** |
| **R21-3** | **P1** | `core/mod_guard.gd:96, 108-125` | `ModGuard.wheels_wrong` passes `mass <= 0` boats (Jolt `ERROR`), `INF` values, `NaN` track/body dimensions, cars omitting all wheel keys, and `0`-byte/corrupt `.glb` files. | **shown** |
| **R11-1** | **P1** | `core/vehicle.gd:1510-1523` | Fire engine `_hose_step` (`item 616`) sets `to.y = 0.0` with zero raycast, dousing burning cars **through solid brick walls and 25 m highway bridges overhead**. | **shown** |
| **R11-2** | **P1** | `core/vehicle.gd:2958-2980` | `request_enter` allows boarding burning (`fire == 1`), `flooded`, and `wrecked` cars as driver—spawning a fresh living pedestrian (`put_out_driver`) out of sunken/burnt autopilot hulks. | **shown** |
| **R11-3** | **P1** | `core/vehicle.gd:1496-1505, 2434` | Motorcycle `_throw_rider` (`item 611`) leaves pillion passengers (`riders`) glued upright on the crashing bike and waits an RPC round-trip (or forever if dead) to clear host `driver_id`. | **shown** |
| **R4-4** | **P1** | `mods/base/scripts/police.gd:716-718, 747` | Police helicopter has `reserved_for == 0`; pressing `E` when it clips a tower/hill traps the player in a frozen kinematic puppet until `v.queue_free()` deletes it with them aboard. | **shown** |
| **R6-2** | **P1** | `core/rain.gd:230-240, 254-275` | `_place_beads` checks zero sky cover and `Beads0..5` disable heightfield collision while `rain_node.open == 1.0` (`Windows 531`), spraying rain beads off dry cars inside garages, showrooms, and canopies. | **shown** |
| **R6-3** | **P1** | `core/rain.gd:344, 351, 356-363` | `streaks.restart()` (`3.64 s` preprocess) runs before `GPUParticlesCollisionHeightField3D` bakes the new roof heightmap on camera cuts, bursting rain indoors; a second cut within `1.0 s` is dropped. | **argued** |
| **R6-4** | **P1** | `core/weather_keeper.gd:78, 102-105, 155-158` | On the title desktop (`!main.in_game`), `_settling()` returns `true` every frame: runs 60-step SHA-256 `Weather.now()` at 60–240 Hz and overwrites `title_hour` night lighting back to `13.0` midday. | **shown** |
| **R10-2** | **P1** | `core/far_crowd.gd:360-361, 554, 564-568` | `far_crowd` wraps every linear highway `way` in a loop (`fposmod(..., whole)`), streaming distant cars straight into perimeter dead-end barriers and across `traffic_closed` gaps. | **shown** |
| **R10-3** | **P1** | `mods/base/scripts/ambient.gd:898-913, 974-977` | `_walk_net` cache signature hashes only `(size, loops[0][0], loops[-1][0])` with a `4.0 s` cooldown, aliasing middle-square swaps and routing walkers across unloaded blocks. | **shown** |
| **R12-2** | **P1** | `core/baked.gd:1060-1075` | `Baked.load_file` creates, writes, flushes, loads, and deletes a temporary `read.*.part.res` file on disk on the main thread for **every single warm-cache square read**. | **shown** |
| **R5-1** | **P1** | `core/person_card.gd:194, 234-250` | Pre-build trap (`item 657`): `_show(history_changed)` skips rebuilding `_lines` unless `dead`, `lines`, or `medical` changed, freezing mood/companion lines whenever speed/activity ticks first. | **shown** |
| **R5-2** | **P1** | `core/npc.gd:265-272`, `core/mood.gd:117-127` | Pre-build trap (`item 657`): break cause is discarded when a break ends, `"after": +45` (`300 s`) makes post-break mood positive and outweighs grievances, and `90–120 s` thoughts expire before `300 s`. | **shown** |
| **R5-3** | **P1** | `core/npc.gd:1442-1451, 1465-1480` | Pre-build trap (`item 657`): `npc._party_near()` lacks `if party == "": return null` (matching unrelated solo walkers), `"With his household"` misgenders women before `651`, and `_party_over()` wipes street ties. | **shown** |
| **R5-4** | **P1** | `core/npc.gd:403-404`, `core/mood.gd:145-169` | Pre-build trap (`item 657`): `npc.traits()` rolls human traits (`"hothead"`, `"gossip"`) on robots/mechs, and lazy `2.0 s` `mood_on` leaves newly spawned wet/night walkers without `"rain"` / `"small_hours"`. | **shown** |
| **R13-4** | **P1** | `core/net.gd:179-188`, `police.gd:874, 1845` | `Net.share` caches one-shot events `"lockon"` and `"busted"` forever, replaying stale level-7 lock-on audio/lights to every late joiner and broadcasting full arrest charge sheets to all peers. | **shown** |
| **R22-1** | **P1** | `mods/base/scripts/branches_service.gd:17, 26-55`, `branches_lift.gd:79-91` | Unthrottled `request` RPC + unbounded `branches_calls`, `_ride_time` lag vs. `lift.now()` dispatch split, dead corpses/below-cab walkers falsely blocking calls while `32` Branches NPCs are ignored, and British `"Lift"` HUD strings (`item 601`). | **shown** |
| **R22-2** | **P1** | `core/blocks/lift.gd:139`, `branches_lift.gd:75, 132`, `branches_trail_lift.gd:68` | All `12` non-trail Branches lifts lack `TrailLift`'s `0.025 m` sill interlock and unlock landing-door collision at `open > 0.5` (`63 cm` gap) instead of `> 0.9` with zero `car.position.y` sill check. | **shown** |
| **R22-3** | **P1** | `tools/branches_visit.gd:131-134, 223, 296`, `branches_trail_access.tscn:23` | Visit mode `_inside()` hardcodes `car_size.x * 0.5 - 0.36`, shrinking East 1 `TrailLift` (`1.5 m` deep) to `+-0.39 m` (`5 cm` past the rear-wall player capsule), ignoring floor keys in the front half and aborting rides during door close. | **shown** |
| **R23-2** | **P1** | `NOW.md:329`, `city_shape.gd:46`, `city.gd:410`, `baked.gd:381`, `tools/check_*.py` | Pre-build trap (`item 685`): `NOW.md:329` omits `13` additional water readers (`water_over`, `city_shape`, `ads`, `map_view`, `--autotest`, `Baked.inputs_of`, and `6` Python CI checks that crash with `KeyError: 'cells'` or break `"The Sump"`). | **shown** |
| **R23-3** | **P1** | `tools/make_town_plan.py:29-35`, `core/city.gd:3031-3047` | Pre-build trap (`item 685`): all `5` side coves of `DAMHEAD_LAKE` originate `160 m` inside the `320 m`-wide main arm; per-arm translucent quad strips double-composite alpha and Z-fight unless 2D-unioned and outlet-clipped first. | **shown** |
| **R23-4** | **P1** | `core/city.gd:408-420`, `core/square.gd:140-147` | Pre-build trap (`item 685`): cell-quantized `_water_of[Vector2i]` floods dry hillsides, side ravines, and the downstream dam toe (`z in [-5470, -5450]`) inside straddling `100 m` squares whenever `height(x, z) < 30.0 m`. | **shown** |
| **R24-1** | **P1** | `mods/base/scripts/perimeter.gd:93, 109-116, 140, 533`, `perimeter.json:29-34, 47` | Tractor-beam target (`lock_at 15 m + pull 150 m = 150..165 m`) exceeds sleep threshold (`150 m`), aborting solo pulls at `150.01 m` without `_free_until` or `stats["let_go"]`, while pilotless/NPC craft never wake the perimeter. | **shown** |
| **R24-2** | **P1** | `mods/base/scripts/perimeter.gd:328-368, 494-501` | `_spikes()` treats helicopters, planes, and boats as wheeled road cars (`v.get("tyres") != null`) and checks center-of-mass `absf(d.y) <= 1.6 m`, spiking low-flying aircraft in mid-air while missing high-COM trucks and buses. | **shown** |
| **R24-3** | **P1** | `mods/base/scripts/perimeter.gd:178-194, 374-412, 416-483` | `tree_where()` ignores altitude (`p.y`) and aircraft state (warning pilots at `300 m` and spawning `4` foot sentinels on the ground below), and `_find_sites()` leaks `rushes`, `_holds`, and `_shows` across map switches. | **shown** |
| **R25-2** | **P1** | `mods/base/scripts/wake_places.gd:67-85`, `core/city_shape.gd:182-214` | `spot_for()` filters `road_segments_near([middle], 100.0)` by segment midpoint (`<= 100 m`), spawning players at `(0, 0)` inside superblock buildings when long perimeter ways lack midpoints within `100 m`, and ignores `cell["turn"]`. | **shown** |
| **R25-3** | **P1** | `mods/base/wake/places.json:3-4`, `oxgate_clinic_a1.tscn:10` | `places.json` lists zero police stations outside `"base:police_station"` (`oxgate_police_station.glb` unwired) and omits `oxgate_clinic_a1..a2`, remanding Oxgate arrestees `11.3 km` across the region to downtown. | **shown** |
| **R18-4** | **P2** | `core/harm_recorder.gd:122-135`, `harm_ladder.gd:86` | `HarmRecorder._source()` attributes cruiser shots (`car + UP * 1.5`) to seated crew NPCs, and `harm_ladder.gd:86` passes its CSV check on stale same-day files (`--harm-break=off`). | **shown** |
| **R20-4** | **P2** | `core/home_chest.gd:132-138, 174-180` | `HomeChest.try_take` appends withdrawn chest items to `main.spawned_by[peer]` (pressing `Z` undo destroys saved items instead of returning them), and `try_put` drops `color` and welds. | **shown** |
| **R21-4** | **P2** | `core/mod_loader.gd:565-581`, `tools/mod.py:46` | `Mods.replaced(path)` skips unnormalized Windows `\` separators on external `--mod-root` paths, and `tools/mod.py:46` synthesizes a `22,050 Hz` WAV template violating `sound_rates.py` (`44,100 Hz`). | **shown** |
| **R14-4** | **P2** | `core/vehicle.gd:2681, 3296` | `_steer_rate` ignores per-vehicle `_steer_own` for `"key_jump"`, leaks `stick_speed` across driver changes, and still lerps remote `steer_seen` (`1/8` steps) at fixed `2.5 rad/s`. | **shown** |
| **R15-4** | **P2** | `core/figure.gd:149, 529-532`, `person.json:106` | Pre-build trap (`item 651`): `Figure` skips `HumanRig` in `--headless` (blinding naive NPC sweeps), and `voice_pitch()` rolls `[0.86, 1.2]` independent of `"reads"`. | **shown** |
| **R16-4** | **P2** | `mods/base/scripts/buses.gd:582-585, 701` | `buses._seat` picks `k = c["riders"].size()` (stacking new boarders into occupied `(x, z)` spots after an alight), and `_put_waiting` uses `city.ground()` under elevated decks. | **shown** |
| **R17-4** | **P2** | `core/vehicle.gd:2971-2972`, `police.gd:381-382` | Unseen parked-car entry permanently stamps `taken_by = driver_id` (making later blatant re-entry in front of police `0` heat), and `has_meta("spawned_by")` legalizes stealing *other* players' spawned cars. | **shown** |
| **R9-4** | **P2** | `core/npc.gd:2446-2455` | `_run_down` (`>= 14 m/s`) calls `combat.damage()` twice on one car impact, double-counting medical history wounds, scars, hurt deeds, and combined HP loss. | **shown** |
| **R11-4** | **P2** | `core/vehicle.gd:1483-1489` | `_roof_step` (`item 606` rolled car fire) blames `driver_id` (`0` once the player exits the rolled car), so the `11 s` explosion kills bystanders with `by == 0` (zero stars/crimes). | **shown** |
| **R10-4** | **P2** | `mods/base/scripts/ambient.gd:1707, 1746-1751` | Ghost traffic freezes suspension bounce height `ghost_off` permanently and queries `city.road_height(c["a"], c["b"], ...)` past junction `b` while `_thinks_later` skips `_drive`. | **shown** |
| **R12-3** | **P2** | `core/baked.gd:482-492` | `_block_part` reads `.tscn` synchronously during `warm()` deferral, recompiles `RegEx` per call, and misses nested `.tscn` / `.tres` dependencies in block stamps. | **shown** |
| **R12-4** | **P2** | `core/bake_ahead.gd:257-270`, `title_desktop.gd:432` | `BakeAhead._say` puts `BakeCount` inside `windows["game"]` (`Menu`), which starts hidden on the title desktop so players never see title bake progress. | **shown** |
| **R13-5** | **P2** | `talk.gd:198`, `people.gd:571`, `trains.gd:173` | `"any_peer"` RPCs `talk_to`, `ask_about`, and `_ping` have zero rate limits (and `talk_to` / `ask_about` accept arbitrary scene `NodePath`s rather than `Net.child_named`). | **shown** |
| **R5-5** | **P2** | `core/npc.gd:404, 409-414`, `traits.json:10` | Pre-build trap (`item 657`): `npc.traits()` ignores `kept` trauma shifts (`felt_nerve`, `felt_temper` `±0.15`), and `traits.json:10` leaks raw underscore `"keeps_to_self"`. | **shown** |
| **R5-6** | **P2** | `core/person_card.gd:199, 233` | Pre-build trap (`item 657` / `601`): converting `_distance` to feet (`ft`) while leaving `_numbers` at `Speed %.1f m/s` mixes imperial and metric units on one card. | **shown** |
| **R4-5** | **P2** | `mods/base/scripts/police.gd:542, 549, 606, 689` | `_air_sees` ignores masked crouched stealth (`140 m` vs. `84 m`), and mode-paused police (`paused`) skip `_fly_air`, freezing the helicopter in mid-air with its beam still tracking. | **shown** |
| **R4-6** | **P2** | `core/car_sound.gd:53-54, 428-438`, `response.json:23` | Helicopter at `51.5 m` slant range is silent beyond `75 m`, evicted when `8` street/police cars sit closer than `51.5 m`, and still spawns civilian `"base:helicopter"` instead of `police_helicopter.glb`. | **shown** |
| **R7-3** | **P2** | `tools/sweep.json:5`, `tools/title.gd:262-307` | `"core": true` check `solo` has no `"break"` negative control, calls `main._host()` / `leave_to_title()` directly in script instead of clicking UI buttons, and runs with `world_save.keep == false`. | **shown** |
| **R6-5** | **P2** | `core/weather_sound.gd:63-72, 80` | `WeatherSound.read_conf()` merges `weather/sound.json` across mods, but `stream_of()` hardcodes `Mods.dir_of("base").path_join(rel)`, silencing mod-supplied weather audio. | **shown** |
| **R22-4** | **P2** | `mods/base/sets/branches_garage.gd:122-130`, `branches_access_faces.tscn:16` | East 1's `27` unshaded `StandardMaterial3D` garage plates and `23` custom-shader SVG blades omit `Look.with_snap()` and `oc_night`, glowing at full daylight brightness at night and floating unsnapped over retro geometry. | **shown** |
| **R24-4** | **P2** | `mods/base/scripts/perimeter.gd:552-567, 627-636` | `_on_shared("beam", ...)` returns early before `main.world` exists on a joining guest and `_draw()` never lazily builds `_shows[path]`, leaving late-joining guests with an invisible, silent tractor beam. | **shown** |
| **R25-4** | **P2** | `mods/base/scripts/wake_places.gd:85`, `core/player.gd:3457-3470` | `wake_places.gd` evaluates `main.ground(...)` (`city.height`) on unloaded squares up to `20 km` away while `_restand_on_ground` ignores elevated `BlockScene` plazas/aprons not in the `"ground"` `banks.gd` group. | **shown** |

## 3. Ready-to-Queue `NOW.md` Items & Multi-Agent Lane Split

Every Companion Review File (`4` through `25`) contains ready-to-apply minimal diffs with `# [NEW]` markers. Below is the cleanest non-overlapping `NOW.md` queue breakdown for Claude (on the Windows PC) and ChatGPT/Codex (on the Mac), avoiding files currently open in hand (`602` Branches parking drive from ring, `599` level-7 roof/heli, `687` `tools/active_ragdoll*`, `648` `tools/drive_net.gd`):

1. **Urgent `"core": true` Respawn Gate Fix: `wake_places.gd` vs. `comeback` & `home` (`Round 25`, `[sonnet low]`, Mac or Windows PC — run FIRST to turn `comeback` and `home` green):**
   - Files: `mods/base/scripts/wake_places.gd`, `mods/base/rules/wake_places.json` `[NEW]`, `mods/base/wake/places.json`, `core/player.gd:3466-3490`, `tools/come_back.gd`, `tools/home.gd`.
   - Closes: **R25-1..R25-4** (`base:wake_places` rule + `info.get("at") != null` guard so `comeback` `C3`/`C6` and `home` `K8`/`K9` pass without loosening assertions and mod overrides win, `cell_size * 3.0` + `turn`-aware front sidewalk selection in `spot_for`, Oxgate precinct/clinic wiring, and plaza floor restand).
2. **Branches Elevator Interlock, Service Dispatch, Visit Cab Threshold & Snapped SVG Signage (`Round 22`, `[sonnet low]`, Windows PC, coordinate after `602`):**
   - Files: `mods/base/scripts/branches_service.gd`, `mods/base/sets/branches_lift.gd`, `tools/branches_visit.gd`, `mods/base/sets/branches_garage.gd`, `mods/base/sets/branches_access_faces.tscn`, `tools/branches_trail.gd`.
   - Closes: **R22-1..R22-4**.
3. **Perimeter Tractor-Beam Sleep Threshold, Ground-Only Spike Strips, Airborne Treeline Filter & Guest Beam Visuals (`Round 24`, `[sonnet low]`, Mac or Windows PC):**
   - Files: `mods/base/scripts/perimeter.gd`, `tools/perimeter.gd`.
   - Closes: **R24-1..R24-4**.
4. **Police Air, Ground Pursuit & Witness LOS Fixes (`Rounds 4, 8 & 17`, `[opus medium]`, Mac or Windows PC):**
   - Files: `mods/base/scripts/police.gd`, `core/car_sound.gd`, `core/city.gd:800-816`, `mods/base/police/response.json`, `mods/base/crimes/police_car_theft.json`, `mods/base/vehicles/police_helicopter.json` `[NEW]`, `tools/pursuit.gd`, `tools/parkedtheft.gd`.
   - Closes: **R4-1..R4-6**, **R8-1..R8-4**, and **R17-2..R17-4**.
5. **Harm Recorder Per-Level Reset & Combat Span Fix Before Item `622` (`Round 18`, `[sonnet low]`, Mac — run BEFORE tuning `622`):**
   - Files: `core/harm_recorder.gd`, `core/combat.gd:419-447`, `tools/harm_ladder.gd`.
   - Closes: **R18-1..R18-4**.
6. **Speed-Sensitive Steering & Vehicle Fixes (`Rounds 11 & 14`, `[sonnet medium]`, Mac):**
   - Files: `core/vehicle.gd`, `core/player.gd`, `mods/base/controls/default.json`, `tools/steer_feel.gd`.
   - Closes: **R14-1..R14-4** and **R11-1..R11-4**.
7. **Metro Multiplayer Culling, Plough Eject & Stolen-Bus Rider Cleanup (`Round 16`, `[sonnet medium]`, Mac):**
   - Files: `core/trains.gd`, `mods/base/scripts/buses.gd`.
   - Closes: **R16-1..R16-4**.
8. **Player Homes Wardrobe Priority, Berth Scoping, Houseboat Return & Chest Undo (`Round 20`, `[sonnet medium]`, Mac, coordinate with `NOW.md` items `680` & `689`):**
   - Files: `core/wardrobe.gd`, `core/home_berth.gd`, `core/home_hull.gd`, `core/home.gd`, `core/home_chest.gd`.
   - Closes: **R20-1..R20-4**.
9. **Mod Loader & `ModGuard` Hardening (`Round 21`, `[sonnet medium]`, Mac):**
   - Files: `core/hooks.gd`, `core/mod_loader.gd`, `core/mod_guard.gd`, `tools/broken_mods.py`, `tools/mod.py`.
   - Closes: **R21-1..R21-4**.
10. **Weather, Rain & Wet Ground Reload Fixes (`Round 6`, `[sonnet medium]`, Mac or Windows PC):**
    - Files: `core/wet_look.gd`, `core/rain.gd`, `core/weather_keeper.gd`, `core/weather_sound.gd`, `tools/weather_look.gd`.
    - Closes: **R6-1..R6-5**.
11. **Title Taskbar `Start` Single-Click, `load_solo` Fail Gate + Fold Into `NOW.md` Item `635` (`Rounds 7 & 17`, `[sonnet low]`, Mac or Windows PC):**
    - Files: `core/title_desktop.gd`, `tools/title.gd`, `tools/sweep.json`.
    - Closes: **R7-1..R7-3** and **R17-1**.
12. **BodyHealth Downed Survivability, Bleeding Bind & Run-Down Deduplication (`Round 9`, `[sonnet medium]`, Mac):**
    - Files: `mods/base/people/body.json`, `core/npc.gd`, `tools/body_health.gd`.
    - Closes: **R9-1..R9-4**.
13. **Traffic `180°` U-Turn `NaN` Guard, Linear Highway Far-Crowd Endpoints & WalkNet Hash (`Round 10`, `[sonnet medium]`, Mac):**
    - Files: `mods/base/scripts/ambient.gd`, `core/far_crowd.gd`.
    - Closes: **R10-1..R10-4**.
14. **Baked Map-Switch Cache Isolation, Direct Read Verification & Nested Scene Stamps (`Round 12`, `[sonnet medium]`, Mac, coordinate with `NOW.md` item `678`):**
    - Files: `core/baked.gd`, `core/title_desktop.gd`.
    - Closes: **R12-1..R12-4**.
15. **Multiplayer Host-Decides Hardening (`Round 13`, `[sonnet medium]`, Mac):**
    - Files: `mods/base/scripts/races.gd`, `core/debug_menu.gd`, `core/main.gd`, `mods/base/scripts/police.gd`, `mods/base/scripts/talk.gd`, `mods/base/scripts/people.gd`, `core/trains.gd`, `tools/troll.gd`.
    - Closes: **R13-1..R13-5**.
16. **Pre-Build Design Guardrails Folded Into `NOW.md` Items `657`, `651`, `656` & `685` (`Rounds 5, 15, 19 & 23`, Mac & Windows PC):**
    - Item `657` (`Round 5`): closes **R5-1..R5-6**.
    - Item `651` (`Round 15`): closes **R15-1..R15-4**.
    - Item `656` (`Round 19`): closes **R19-1..R19-4**.
    - Item `685` (`Round 23`, feeding item `686` `DAMHEAD_LAKE`): closes **R23-1..R23-4** (`clip_poly` at the pinned `z = -5470` south dam + `6.0 m` rising-bank sheet skirt + `outlet.cell` `Rect2` subtraction before `_outlet_sheet`, all `20` runtime and Python `check_*.py` water readers documented with backward-compatible `"cells"` + `"arms"` schema, 2D `Geometry2D.merge_polygons` arm union before translucent sheet triangulation, and exact 2D polygon membership in `water_at` / `water_over`).

## 4. Verification Checklist for Reviewing Agents (`[UNCHECKED]` Runtime Confirmations)

When Claude (on the Windows PC) or ChatGPT/Codex (on the Mac) reviews this audit and lands fixes, run these targeted headless/windowed checks to close every `[UNCHECKED]` runtime item:

1. **Line-by-Line Rebuttal (`USE_6_review.md` protocol):** Verify each `[READ file:line]` citation against `main` (`a86c8db96` / `c9157b601` / `f87cb722f` / `dd727dcab`) and record held/partial/wrong counts in `<review_file>_checked.md` and `USE_6_review.md` §"The score".
2. **Respawn, Branches Lift & Perimeter (`Rounds 22, 24 & 25`):** `godot --headless -- --host --comeback` + `--join=127.0.0.1 --comeback` (confirm red `C3`/`C6` before fix and green `7/7` after), `--host --home` + `--join=127.0.0.1 --home`, `--host --wakeplaces`, `tools/branches_trail.tscn -- --solo --map=base:region --no-capture`, `--visit --solo --map=base:region`, and `--host --perimeter`.
3. **Police Air, Ground, Theft Witnesses & Harm Ladder (`Rounds 4, 8, 17, 18 & 19`):** `godot --headless -- --pursuit`, `--wanted`, `--policeahead`, `--policeguns`, `--host --parkedtheft`, and `--host --harmladder` (plus `--harmladder --harm-break=off`).
4. **Steering & Vehicles (`Rounds 11 & 14`):** `godot --headless -- --host --steer-feel`, `--drivenet`, `--carfire`, and `--blaze`.
5. **Transit & Aboard (`Round 16`):** `godot --headless -- --trains`, `--trainriders`, `--trainpolice`, `--buses`, plus a two-peer `--host` / `--join` metro boarding check `> 600 m` from peer `1`.
6. **Player Homes & Mod Guard (`Rounds 20 & 21`):** `godot --headless -- --homedoor`, `--bedchest`, `--homeberth`, `--wardrobe`, `--houseboat`, `python3 tools/broken_mods.py`, and `python3 tools/mod.py`.
7. **Weather, Title, People, Traffic, Bake & Multiplayer (`Rounds 6, 7, 9, 10, 12, 13 & 15`):** `godot --headless -- --weather-look`, `--dump=8 --solo`, `--title=desktop`, `--title=solo`, `--bodyhealth`, `--medical`, `--rundown`, `--waytraffic`, `--junctiontraffic`, `--bake`, `--bakestamp`, `--bakefiles`, and `--host --troll`.
