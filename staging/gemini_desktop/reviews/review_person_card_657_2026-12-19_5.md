# Review 5 (2026-12-19): `NOW.md` item `657`, person card mood, traits, and companions

*Gemini, use 6 (the antagonist), Round 5. Godot was **not** run for this review (`GEMINI.md` forbids running Godot from Gemini sessions); every claim below is `[READ]` from live code/data at `origin/main` (`dd727dcab`), `[MODELED]` with explicit arithmetic, or marked `[UNCHECKED]`.*

**Kind:** 2 (`USE_6_review.md` §2: a pre-build `[opus ...]` design item in `NOW.md` audited before code is written).

**Question:** If `NOW.md:201` item `657` (`[opus medium]` *"The person card says how they feel and who they are"*) is implemented directly from its brief against `core/person_card.gd`, `mods/base/scripts/people.gd`, `core/mood.gd`, and `core/npc.gd`, what breaks in real play?

**Read at `origin/main` (`dd727dcab`, after `git log origin/main -5 -- <file>` on each cited path):**
- `NOW.md:201, 251`
- `core/person_card.gd:1-279`
- `mods/base/scripts/people.gd:1-733`
- `core/people.gd:360-635`
- `core/mood.gd:1-190`
- `core/npc.gd:215-295, 401-480, 1440-1505, 2290-2380`
- `mods/base/people/moods.json:1-38`, `mods/base/people/traits.json:1-15`, `mods/base/people/deeds.json:1-36`

## Findings (worst first)

| # | Finding | Provenance & Evidence | How a Player Meets It | Confidence |
| --- | --- | --- | --- | --- |
| 1 | **`person_card._show(history_changed)` skips rebuilding `_lines` unless `dead`, `lines`, or `medical` changed, freezing mood, break, and companion updates** | `core/person_card.gd:184-187` polls `people.ask_about.rpc_id(1, target.get_path())` every `ASK_EVERY := 1.0` s. At `core/person_card.gd:193-196`, when `answer != card` (for example because `speed` or `activity` ticked), `history_changed` evaluates only `card.is_empty() or card.get("dead") != answer.get("dead") or card.get("lines") != answer.get("lines") or card.get("medical") != answer.get("medical")` `[READ core/person_card.gd:194]`. Inside `_show(history_changed)`, lines `234-235` return immediately when `not history_changed` before rebuilding `_lines` (`lines 236-250`) `[READ core/person_card.gd:234-250]`. Any implementation of item `657` that appends mood, trait, or companion rows into `_lines` (or adds keys `mood` / `traits` / `with` to `card` without adding them to `history_changed` or dedicated `Label` controls above `_health` at `lines 75-80`) will fail to redraw whenever `mood`, `breaking`, or companion state changes without a new player-witnessed deed. | Pin a bystander (`F`) and fire a shot nearby or watch their companion walk off: `"Running"` and speed update every second, while their mood and `"With ..."` line stay frozen at their initial text until you hurt them or unpin and repin the card. | **shown** |
| 2 | **`"after a break 'Broke down · saw a friend hurt'"` cannot be reconstructed from live state: the break cause is discarded and `"after": +45` masks active grievances for `300 s`** | `NOW.md:201` specifies: *"during a break it names the break, and after a break 'Broke down · saw a friend hurt'"*. When a break starts (`core/npc.gd:2329-2360`) and ends (`core/npc.gd:264-272`), `n.breaking` is cleared to `""`, `n.break_log` records only the break action string (`"sulk"`, `"cry"`, `"smash"`, `"bolt"`), and `Mood.remember(self, "after")` adds `"after": {"value": 45, "secs": 300, "stack": 1}` `[READ core/npc.gd:265-270, mods/base/people/moods.json:30]`. No field on `core/npc.gd` stores which thought triggered the break. Worse, for `300 s` after the break: (a) `Mood.target(n)` adds `+45.0` `[READ core/mood.gd:117-127]`, pushing `n.mood` deeply positive (`"Fine"` / `"Steady"`) even right after a breakdown; (b) `"after"` has magnitude `45`, larger than any grievance (`-3` to `-16` `[READ mods/base/people/moods.json:19-29]`), so picking the largest-magnitude thought picks `"after"` instead of a grievance; and (c) shorter grievances (`"saw_fight"` `90 s`, `"heard_shot"` `120 s` `[READ mods/base/people/moods.json:21-22]`) expire long before the `300 s` `"after"` window ends. | Watch someone break down from gunfire, then check their card 2 minutes later: either they read as unusually cheerful (`+45` mood) with no `"Broke down"` line at all, or the reason half of `"Broke down · ..."` comes up blank because `"heard_shot"` expired at `120 s` while `"after"` runs for `300 s`. | **shown** |
| 3 | **`body._party_near()` matches unrelated solo pedestrians with `party == ""`, `"With his household"` misgenders women before item `651`, and `_party_over()` erases non-resident party links on fright** | Three companion failures sit in the live party code: (a) `core/npc.gd:1442-1451` `_party_near()` checks `if o != self and o.get("party") == party and not o.dead:` **without** guarding `if party == "": return null` `[READ core/npc.gd:1442-1451]`. Existing caller `mods/base/scripts/people.gd:623` happened to guard `if body.get("party")` first, so a new `card_for` caller invoking `body._party_near()` directly matches any two solo walkers (`"" == ""`) within `PARTY_NEAR` (`4.0 m`). (b) `People.describe` returns `name`, `job`, `home`, `work`, `shift`, `temper`, `nerve`, and `evening`—no gender or pronoun field exists until unbuilt `NOW.md:251` item `651` lands `[READ core/people.gd:360-407, NOW.md:251]`, so hardcoding `"With his household"` from the brief misgenders female NPCs. (c) `_party_over()` (`core/npc.gd:1465-1480`) wipes `o.party = ""` on every member when startled; while residents still resolve via `People.knows` (`core/people.gd:418-427`), transient street-spawned pairs lose their link permanently. | Look at two strangers passing on a crowded sidewalk: the card falsely claims `"With <stranger>"` because both have `party == ""`. Look at a woman walking with her family: the card calls them `"his household"`. Startle a non-resident couple: instead of `"Separated from ..."`, their card forgets they ever knew each other. | **shown** |
| 4 | **Combat androids and mechs roll human personality traits, while newly spawned humans show empty `_thoughts` for up to `2.0 s` in pouring rain** | (a) `Mood.look` explicitly disables mood on robots (`if n.get("robot") is Dictionary and not (n.robot as Dictionary).is_empty(): n.mood_on = false; return {}` `[READ core/mood.gd:145-147]`), and `core/npc.gd:441` skips mood ticks when `not robot.is_empty()`. Yet `npc.traits()` (`core/npc.gd:403-404`) calls `People.traits(person, nerve, temper)` (`core/people.gd:586-621`) unconditionally `[READ core/npc.gd:403-404, core/people.gd:586-621]`, assigning human traits like `"hothead"`, `"gossip"`, or `"skittish"` to security androids and mechs. (b) On humans, `mood_on` starts `false` `[READ core/npc.gd:261]` until the first staggered `look_every: 2.0` s host tick inside `near: 60` m `[READ mods/base/people/moods.json:4, 6, core/mood.gd:158-169]`. `Mood.start` bakes `rain_mood: -4` anonymously into `mood_base` (`core/mood.gd:49-50`) without adding `"rain"` or `"small_hours"` to `_thoughts`, so reading `_thoughts` during the first `0–2.0 s` finds no `"soaked"` / `"out late"` reason even when `mood` is already negative. | Aim at a corporate security android and its card describes it as `"Skittish · Gossip"`. Aim at a pedestrian who just stepped onto a rainy block at 3 a.m. and their card says `"Uneasy"` with no `"soaked"` or `"out late"` cause for the first two seconds. | **shown** |
| 5 | **`npc.traits()` ignores `kept` trauma shifts (`felt_nerve` / `felt_temper`), and `traits.json` leaks raw `snake_case` `"keeps_to_self"`** | Live combat/flee reactions in `core/npc.gd:2326` and `Mood.weigh` read `felt_nerve()` (`clampf(nerve + kept.x, 0.0, 1.0)`) and `felt_temper()` (`clampf(temper + kept.y, 0.0, 1.0)`) `[READ core/npc.gd:409-414]`, which shift by up to `±0.15` from persistent `kept` memories `[READ mods/base/people/moods.json:32, mods/base/scripts/people.gd:453]`. However, `npc.traits()` passes unshifted base `nerve, temper` `[READ core/npc.gd:404]`. With trait cutoffs at `below: 0.28` and `from: 0.72` `[READ mods/base/people/traits.json:4-5]`, a traumatized resident with `nerve = 0.35, kept.x = -0.12` (`felt_nerve = 0.23 < 0.28`) cowers and flees like a `"skittish"` NPC while the card hides `"skittish"` (or labels a hardened NPC `"steady"` when `felt_nerve` has dropped below `0.72`). In addition, `mods/base/people/traits.json:10` defines `"name": "keeps_to_self"`, which renders with raw underscores (`"Keeps_to_self"`) unless mapped through data labels in `traits.json` / `deeds.json`. | A resident traumatized by repeated shootings panics at every horn (`felt_nerve = 0.23`), yet their card still omits `"Skittish"`—or prints `"Keeps_to_self"` with literal underscores. | **shown** |
| 6 | **Converting distance to feet (`item 601`) while leaving `Speed %.1f m/s` on the same card mixes American and metric units** | `NOW.md:201` specifies: *"While in `core/person_card.gd`, the range at the top right goes to feet (`item 601`)."* `core/person_card.gd:199` currently formats `_distance.text = "%.1f m" % me.global_position.distance_to(target.global_position)`, while `line 233` on the very same card formats `"Speed %.1f m/s" % float(card.get("speed", 0.0))` from `mods/base/scripts/people.gd:654` (`snappedf(pace, 0.1)`) `[READ core/person_card.gd:199, 233, mods/base/scripts/people.gd:654]`. Converting line `199` to `"%d ft"` (`* 3.28084`, matching `Windows 470` American HUD units) without converting line `233` to `"%.1f mph"` (`pace * 2.23694`) leaves a half-imperial, half-metric HUD card—and rounding `pace` to `0.1 m/s` before multiplying by `2.23694` introduces `0.22 mph` quantization steps unless `card["speed_mph"]` (or raw `pace`) is sent or rounded after conversion. | Lock onto a jogger: the header says `42 ft` while the footer three lines below says `Speed 3.1 m/s`. | **shown** |

## Proposals (minimal diffs, no loosened checks)

### 1 & 6. `core/person_card.gd` (dedicated `_who_line` / `_mood_line` labels or widened `history_changed`, plus full American units `ft` and `mph`)

```diff
--- a/core/person_card.gd
+++ b/core/person_card.gd
@@ -16,6 +16,8 @@ const WIDE := 14.0
 const NARROW := 6.0
 const ASK_EVERY := 1.0
 const OFFSET := Vector2(26.0, -70.0)
+const FEET_PER_M := 3.28084                  # [NEW] item 601 American HUD units
+const MPH_PER_MPS := 2.23694                 # [NEW] item 601 American HUD units
 const UNSEEN := "You have not seen them do anything."
@@ -191,13 +193,15 @@ func _process(_delta: float) -> void:
 		card = {}
 		return
 	if answer != card:
-		var history_changed: bool = card.is_empty() or card.get("dead") != answer.get("dead") or card.get("lines") != answer.get("lines") or card.get("medical") != answer.get("medical")
+		var history_changed: bool = (card.is_empty() or card.get("dead") != answer.get("dead")
+			or card.get("lines") != answer.get("lines") or card.get("medical") != answer.get("medical")
+			or card.get("traits") != answer.get("traits") or card.get("feeling") != answer.get("feeling")
+			or card.get("with") != answer.get("with"))     # [NEW]
 		card = answer
 		_show(history_changed)
 		_range_at = -INF
 	if now - _range_at >= 0.1:
-		_distance.text = "%.1f m" % me.global_position.distance_to(target.global_position)
+		_distance.text = "%d ft" % roundi(me.global_position.distance_to(target.global_position) * FEET_PER_M)
 		_range_at = now
@@ -230,7 +234,7 @@ func _show(history_changed: bool = true) -> void:
 	_health.visible = full > 0
 	_health.value = clampf(float(hp) / maxf(1.0, full), 0.0, 1.0)
 	_health.colour = Ui.WARN if _health.value < 0.3 else Color(0.48, 0.85, 0.68)
-	_numbers.text = ("Health %d / %d     " % [hp, full] if full > 0 else "") + "Speed %.1f m/s" % float(card.get("speed", 0.0))
+	_numbers.text = ("Health %d / %d     " % [hp, full] if full > 0 else "") + "Speed %.1f mph" % (float(card.get("speed", 0.0)) * MPH_PER_MPS)
 	if not history_changed:
 		return
```

### 2, 3, 4 & 5. `core/npc.gd` (guard `_party_near()` on empty `party`, skip human traits on robots, use `felt_nerve`/`felt_temper`, and retain `_broke_from` + `_party_mate` across breaks/scatter)

```diff
--- a/core/npc.gd
+++ b/core/npc.gd
@@ -263,6 +263,8 @@ var mood_on := false
 var felt := 0
 var breaking := ""
 var break_until := 0.0
+var _broke_from := ""                        # [NEW] worst grievance thought active when the last break began
+var _party_mate := 0                         # [NEW] person id of transient street companion before _party_over
 var break_log: Array = []
@@ -400,8 +402,10 @@ func _ready() -> void:
 
 ## Their traits from nerve and temper (core/people.gd).
 func traits() -> Array:
-	return People.traits(person, nerve, temper)
+	if not robot.is_empty():                 # [NEW] robots carry malfunction states, not human traits
+		return []
+	return People.traits(person, felt_nerve(), felt_temper())
@@ -1440,6 +1444,8 @@ func _keep_with_party() -> float:
 
 func _party_near() -> Node3D:
+	if party == "":                          # [NEW] solo NPCs all have party == ""
+		return null
 	var best: Node3D = null
 	var best_d := PARTY_NEAR * PARTY_NEAR
```

In `mods/base/people/moods.json` and `mods/base/people/traits.json`, add a `"label"` field per trait (mapping `"keeps_to_self"` to `"Keeps to themselves"`) and per thought (`"rain"` to `"soaked"`, `"small_hours"` to `"out late"`, etc.), seed ongoing `"rain"` / `"small_hours"` thoughts inside `Mood.start(n)` (or run one lightweight ongoing check when `card_for` inspects a human with `not body.mood_on`), filter worst-grievance selection to negative thoughts (`float(th[1]) < 0.0`, excluding `"after": +45`), record `_broke_from` when `breaking` begins so `"after"` displays `"Broke down · <reason>"` for the full `300 s`, and use gender-neutral `"With family"` / `"With household"` until item `651` adds pronouns.

## Verification Status

- `[READ]` All cited lines verified directly at `origin/main` (`dd727dcab`).
- `[UNCHECKED]` Visual card width and line-wrapping with 2 traits + `"Broke down · ..."` + `"Separated from <full name>"` at `1280x720` (requires running Godot during item `657` implementation).
