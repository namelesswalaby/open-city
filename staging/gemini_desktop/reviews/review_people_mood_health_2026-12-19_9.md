# Review 9 (2026-12-19): People, mood, and body health (`core/npc.gd`, `core/mood.gd`, `core/body_health.gd`, `mods/base/people/body.json`)

*Gemini, use 6 (the antagonist), Round 9. Godot was **not** run for this review (`GEMINI.md` forbids running Godot from Gemini sessions); every claim below is `[READ]` from live code/data at `origin/main` (`dd727dcab`), `[MODELED]` with explicit arithmetic, or marked `[UNCHECKED]`.*

**Kind:** 3 (`USE_6_review.md` §3: system rotation #3, people and mood: `core/npc.gd`, `core/mood.gd`, `core/body_health.gd`).

**Question:** Do `BodyHealth` shock, unhelped downed recovery (`comes_round`), wound bleeding, and car run-down wounds (`core/body_health.gd`, `core/npc.gd`, `mods/base/people/body.json`) work as designed on `100 HP` humans?

**Read at `origin/main` (`dd727dcab`):**
- `core/body_health.gd:1-258`
- `mods/base/people/body.json:1-57`
- `core/npc.gd:1013-1065, 2177-2287, 2418-2456, 3236-3342`
- `core/combat.gd:924-955`

## Findings (worst first)

| # | Finding | Provenance & Evidence | How a Player Meets It | Confidence |
| --- | --- | --- | --- | --- |
| 1 | **Unhelped downed recovery (`BodyHealth.comes_round`) is mathematically unreachable before bleed-out for average and high-nerve `100 HP` humans** | `core/body_health.gd:22-23` claims: *"Left alone, they come round when their pain (fading 'fades' a second while down) falls under 'wake_pain', after 'least_secs' at least, if they have not bled out first."* Check the live numbers in `mods/base/people/body.json:10, 17, 42-46`: for an average human (`nerve = 0.5, temper = 0.5`), `shock_line` is `75.0` (`35.0` at `0, 0` up to `115.0` at `1, 1`) `[READ core/body_health.gd:105-107, mods/base/people/body.json:17]`. Crossing `75.0` pain with bullets (`pain: 1.25, bleed: 0.04` per HP `[READ mods/base/people/body.json:10]`) takes at least `60.0` damage, leaving `<= 40.0 HP` on a `100 HP` person and `2.40 HP/s` wound bleed. While downed, wounds **do not clot**, `downed.bleed` adds `+1.20 HP/s` (`3.60 HP/s` total), pain fades at `downed.fades = 0.8/s`, and `comes_round` requires `pain < wake_pain` (`30.0`) `[READ core/body_health.gd:138-153, mods/base/people/body.json:43-46]`. Fading pain from `75.0` to `30.0` takes **`(75.0 - 30.0) / 0.8 = 56.25 s`**, during which `3.60 HP/s` drains **`202.5 HP`** (killing a `40 HP` survivor in **`11.1 s`**) `[MODELED]`. Even with **zero** wound bleed (`s["bleed"] == 0`), `downed.bleed` (`1.2 HP/s`) alone drains **`56.25 * 1.2 = 67.5 HP`**, which exceeds the `<= 40..53 HP` remaining after any blast (`1.3` pain/HP) or burn (`1.6` pain/HP) hit capable of reaching `75` pain `[MODELED: 100 - 75/1.6 = 53.1 HP < 67.5 HP]`! Only extreme cowards (`nerve < 0.15`) can ever self-wake. | Shoot or blast a normal civilian or officer into the crawling downed state and walk away: despite the documented self-recovery mechanic, 100% of average or tough `100 HP` NPCs lie there for 10–35 seconds and bleed to death; nobody ever comes round on their own. | **shown** |
| 2 | **Blunt weapons (`"pain": 0.7`) and cuts (`"pain": 1.0`) can never put an average or tough `100 HP` human into `downed`—they always die (`health <= 0`) first** | In `core/npc.gd:2271-2276`, `BodyHealth.on_hurt` is called **only** when `health > 0.0 and not fatal` after `health -= amount` (`line 2239`) `[READ core/npc.gd:2239, 2271-2276]`. In `mods/base/people/body.json:11-12`, `"blunt"` (all melee fists/clubs, crashes, and car strikes `[READ core/body_health.gd:99-100]`) gives `0.7` pain per point of damage, and `"cut"` gives `1.0` pain per point of damage `[READ mods/base/people/body.json:11-12]`—while pain fades by `3.0/s` between blows (`body.json:17`). To reach `shock_line = 75.0` (average `0.5, 0.5` human) with blunt blows requires **at least `75.0 / 0.7 = 107.14` damage** (plus `3.0/s` fade during the fight), and for a high-nerve fighter (`shock_line = 105..115`) **`150..164` damage** `[MODELED]`. Because a human has `100 HP`, `health` hits `0` (`_die`) before `pain` can ever reach `75.0`! Even `"cut"` (`1.0` pain/HP) requires `> 75` damage with zero fade gap, and `"cut"` has `"bleed": 0.0` in `body.json:11` so `BodyHealth` tracks zero blood loss for knife wounds. | Beat an average or tough pedestrian in a fistfight or hit them with a car: they are knocked down (`knocked = 4.0`) and pop right back up at full fighting strength until the exact blow that kills them (`0 HP`), never entering the non-lethal `downed` state. | **shown** |
| 3 | **`npc.help_up()` clears `BodyHealth` bleed and `cut_left`, but forgets `npc.bleed` (`r["bleed"]` from limb/artery hits), so rescued NPCs immediately bleed to death after standing up** | `core/npc.gd` maintains **two separate bleeding accumulators** subtracted back-to-back in `_physics_process` (`lines 1017-1025`): (1) `var losing: float = bleed + (cut if cut_left > 0.0 else 0.0)` (`bleed` added by `combat.hit_body` limb/trunk hits at `line 2229-2230`, `cut` set by weapon `"bleeds"` at `2241-2243`), which **never clots**; and (2) `BodyHealth.step(body, delta)` (`body["bleed"]`, clotted at `0.2/s` while standing) `[READ core/npc.gd:1017-1025, 2229-2245]`. When a friend or partner rescues a downed NPC via `help_up()` (`core/npc.gd:3277-3286`, advertised as *"wounds bound, pain eased"*), `help_up` calls `BodyHealth.help_up(body)` (setting `body["bleed"] = 0.0` and raising `health` to `>= 25.0`) and sets `cut_left = 0.0`, **but never clears `bleed = 0.0`** `[READ core/npc.gd:3280-3282, core/body_health.gd:166-172]`! | A companion kneels for `2.0 s` to bind a downed friend's gunshot/sever wound and pulls them to their feet at `25 HP`: `npc.bleed` keeps draining unclotted every frame, and the "rescued" friend drops dead seconds after thanking their helper. | **shown** |
| 4 | **`_run_down()` applies two separate `combat.damage()` hits on one car strike (`>= 14 m/s`), double-counting medical history wounds, scars, pain, and assault/hurt deeds** | When a vehicle strikes an NPC at `speed >= limbs_from` (`14.0 m/s`), `core/npc.gd:2446-2455` calls `combat_here.damage(self, limb_harm, by, {"at": low, "crash": true, "floors": true, "vehicle": hit_by})` at `line 2451`, and then **in the very same function** if `not dead` calls `combat_here.damage(self, amount, by, {"crash": true, "floors": true, "vehicle": hit_by})` a second time at `line 2454` `[READ core/npc.gd:2446-2455]`. Each `combat.damage` call into `npc.hurt` independently emits `Hooks.emit("npc_hurt", ...)` (`line 2259`, logging two `"hurt"` deeds / charges and running `_tell_friend_hurt` twice) and independently calls `BodyHealth.on_hurt` (`line 2272`, recording one `"blunt"` wound on the leg **plus** a second `"blunt"` wound on `""` `"body"`, rolling scars twice, and subtracting both `60 * part_scale` AND full `(speed - 3) * 6` from `health`). | Clip a pedestrian at `14.5 m/s` (`32 mph`) and inspect their person card if they survive: a single bumper impact logs `"Bruised on the left shin."` **and** `"Bruised on the body."` plus duplicate hurt records and `~105+` combined damage instead of `(14.5 - 3) * 6 = 69`. | **shown** |

## Proposals (minimal diffs, no loosened checks)

### 1 & 2. `mods/base/people/body.json` (make `downed.fades` vs. `downed.bleed` survivable for unhelped `75`-pain shock, and raise `blunt`/`cut` pain so non-lethal beatdowns can down `100 HP` humans before `0 HP`)

```diff
--- a/mods/base/people/body.json
+++ b/mods/base/people/body.json
@@ -8,8 +8,8 @@
     "arm_loss": 0.75,
     "kinds": {
       "bullet": { "pain": 1.25, "bleed": 0.04, "scar": 0.4 },
-      "cut":    { "pain": 1.0,  "bleed": 0.0,  "scar": 0.6 },
-      "blunt":  { "pain": 0.7,  "bleed": 0.0,  "scar": 0.05 },
+      "cut":    { "pain": 1.15, "bleed": 0.03, "scar": 0.6 },
+      "blunt":  { "pain": 1.15, "bleed": 0.0,  "scar": 0.05 },
       "burn":   { "pain": 1.6,  "bleed": 0.0,  "scar": 0.8 },
       "blast":  { "pain": 1.3,  "bleed": 0.03, "scar": 0.5 },
       "plain":  { "pain": 0.6,  "bleed": 0.0,  "scar": 0.0 }
@@ -40,8 +40,8 @@
       }
     },
     "downed": {
-      "bleed": 1.2,
-      "fades": 0.8,
+      "bleed": 0.45,
+      "fades": 2.2,
       "wake_pain": 30,
       "least_secs": 6,
```

*(With `downed.fades = 2.2` and `downed.bleed = 0.45`, an average `75`-pain downed civilian fades to `30` pain in `20.5 s`: someone downed by blunt trauma loses `9.2 HP` and comes round; someone downed at `40 HP` by two pistol rounds loses `(2.4 + 0.45) * 20.5 = 58.4 HP` and still bleeds out unless helped, while a single-wound `50 HP` blast/cut victim survives with `~10 HP` and wakes up—matching `core/body_health.gd:22-23`. Check `tools/body_health.gd` thresholds before tuning final numbers.)*

### 3 & 4. `core/npc.gd` (bind `bleed = 0.0` in `help_up()`, and deliver `_run_down` as a single targeted `combat_here.damage` hit at `low` rather than two separate hits)

```diff
--- a/core/npc.gd
+++ b/core/npc.gd
@@ -2443,15 +2443,13 @@ func _run_down(by: int) -> float:
 	var combat_here = get_tree().current_scene.get("combat")
 	if combat_here == null:
 		return speed
+	var amount := (speed - from + 1.0) * float(conf.get("harm", 6.0))
+	var hit_info := {"crash": true, "floors": true, "vehicle": hit_by}
 	if speed >= float(conf.get("limbs_from", 14.0)) and figure:
 		var toward: Vector3 = hit_by.global_position - global_position
 		toward.y = 0.0
-		var low: Vector3 = global_position + Vector3.UP * (float(conf.get("bumper", 0.45)) - 0.9) + toward.normalized() * 0.12
-		combat_here.damage(self, float(conf.get("limb_harm", 60.0)), by, {"at": low, "crash": true, "floors": true, "vehicle": hit_by})
-	var amount := (speed - from + 1.0) * float(conf.get("harm", 6.0))      # (damage() scales it by base:damage)
+		hit_info["at"] = global_position + Vector3.UP * (float(conf.get("bumper", 0.45)) - 0.9) + toward.normalized() * 0.12
+		amount = maxf(amount, float(conf.get("limb_harm", 60.0)))
 	if amount > 0.0 and not dead:
-		combat_here.damage(self, amount, by, {"crash": true, "floors": true, "vehicle": hit_by})
+		combat_here.damage(self, amount, by, hit_info)
 	return speed
@@ -3278,6 +3276,7 @@ func help_up(_by: Node = null) -> bool:
 	if not downed or dead:
 		return false
 	health = maxf(health, BodyHealth.help_up(body))
+	bleed = 0.0                                  # [NEW] bind arterial/part bleed alongside BodyHealth bleed
 	cut_left = 0.0
 	downed = false
```

## Verification Status

- `[READ]` & `[MODELED]` All equations and line numbers verified directly against `core/body_health.gd`, `mods/base/people/body.json`, and `core/npc.gd` at `origin/main` (`dd727dcab`).
- `[UNCHECKED]` Running `godot --headless -- --bodyhealth`, `--medical`, and `--rundown` against the proposed `body.json` numbers (requires Claude on the Windows PC or the Mac check runner).
