# Who Started It (NAM-153)

When someone swings at a player and the player hits back, the player should not be the one the police want.

**What walaby settled (Dec 22):**
- People and police should know who started a fight.
- Killing in self-defense should not be treated the same as murdering someone who only threatened you. Defending someone else can be right too.
- Still true from Dec 7: firing a gun where police can see or hear it is one star, whatever it hits.

This page covers who started a fight. Gunfire heard from further away comes later. Nothing here has been run; every guess or unverified detail is marked as a guess.

---

## 1. What happens today

Today the game does not remember who threw the first punch. Every crime check looks only at the blow that just landed.

### What court knows about a killing today

While a player is wanted, `mods/base/scripts/police.gd:360-364` (`_on_crime`) counts witnessed crimes by crime-file name in `ledger[peer]`. When an officer catches the player at rungs 1 to 6, `_bust()` (`mods/base/scripts/police.gd:1254-1267`) reads `ledger[peer]` before `_forget()` clears it, scores the months with `sentence_of()` (`mods/base/scripts/police.gd:1272-1278`), and sends `busted` to that player's screen (`_show_trial()`, `mods/base/scripts/police.gd:2129-2181`).

For a killing, court only knows two crime names and their counts (`mods/base/police/court.json:15-16`):
- `"Murder"` — 60 months (`mods/base/crimes/murder.json:1`, event `npc_killed`, `heat: 2.0`, `"seen": true`).
- `"Killing an officer"` — 120 months (`mods/base/crimes/kill_officer.json:1`, event `officer_killed`, `heat: 1.0`, no `"seen"` check).

Court does not know who swung first, what weapon was used, whether the victim was attacking someone else, or whether the player was defending themselves. If a player got wanted only from a bystander phone call (`_called()`, `mods/base/scripts/police.gd:374-390`), nothing is written to `ledger` at all, and court prints `NO WITNESSED OFFENCE ON RECORD: RESISTING ARREST` (`mods/base/police/court.json:11`).

### Case 1: They punch you and you punch back

- **Their punch leaves no attacker on you.** A townsperson punches a player through `_fight()` (`core/npc.gd:3331`), which calls `combat.shoot(..., 0, [get_rid()], ..., _blame())`. Because `foe` is nonzero (a player), `_blame()` (`core/npc.gd:3339-3340`) returns `{}`. `core/combat.gd:319-320` calls `_hurt_player(peer, amount, 0, info)`, and `core/combat.gd:519` emits `player_hurt` with `by: 0` and no attacker ID. `core/npc.gd:3334` emits `npc_struck` (`entity`, `at: foe`, `hits`), which only `mods/base/scripts/people.gd:91, 464-466` reads for the person card. Nobody tracks that this person started a fight.
- **Your punch back is treated as Assault.** Your bare-hands swing goes through `core/player.gd:3196-3214` (`_fire`) -> `core/combat.gd:1229` (`pull_trigger`) -> `core/combat.gd:1491` (`shoot`) -> `core/combat.gd:321-324` (`damage`) -> `core/npc.gd:2343` (`hurt`).
  - `core/npc.gd:2435` emits `npc_hurt` with `by: peer` and `fatal: false`.
  - `mods/base/crimes/assault.json:1` matches `npc_hurt` (`heat: 1.0`, `cooldown: 4`, `unless: "fatal"`, no `"seen"` check). `mods/base/scripts/police.gd:339-365` gives you 1.0 heat (1 star, `mods/base/police/response.json:3`) and writes `"Assault"` (6 months) to `ledger[peer]`, even in an empty alley.
  - `core/npc.gd:2447` calls `_crowd_alarm(by)` (`core/npc.gd:2206-2219`), which calls `see_fight(global_position, by, false)` (`core/npc.gd:2166-2201`) on pedestrians within 14 meters (`mods/base/npcs/pedestrian.json:14`). Bold fighters (`temper >= 0.75`) jump in against you (`core/npc.gd:2173-2180`); calm bystanders (`temper < 0.3`) phone the police 4 seconds later (`core/npc.gd:2193-2201, 1147-1151`), emitting `crowd_called` -> `mods/base/scripts/police.gd:374-390` (`called_heat: 1.0`).
  - `core/npc.gd:2443` calls `_tell_friend_hurt()`, so the attacker's household, neighbors, workmates, or party within 12 meters (`mods/base/people/reactions.json:13-21`) may fight you, draw on you, or flee and call the police (`core/npc.gd:2502-2555`).
  - If your punch kills them (`core/npc.gd:2452, 3840`), `npc_hurt` carries `fatal: true` (skipped by `assault.json` at `mods/base/scripts/police.gd:417`), and `npc_killed` fires `mods/base/crimes/murder.json:1` (2.0 heat, 2 stars, `"Murder"`) if anyone within 25 meters sees it (`mods/base/scripts/police.gd:453-475`). Even if unseen, someone who later finds the body calls the police on `b.killed_by` (`core/npc.gd:3973-3979`).

### Case 2: You punch first

- Your first punch hits the exact same path as Case 1: `core/npc.gd:2435` (`npc_hurt`) -> `mods/base/crimes/assault.json:1` -> 1.0 heat (1 star) and `"Assault"` on `ledger`, with no witness needed.
- `_tell_friend_hurt()` (`core/npc.gd:2443`) alerts their friends and `_crowd_alarm(by)` (`core/npc.gd:2447`) alerts nearby watchers.
- If they survive and stay on their feet, `_provoked(by, info)` (`core/npc.gd:2462, 2792-2811`) sends them after you if `fighter` is true (30% of pedestrians, `mods/base/npcs/pedestrian.json:11`), or makes them run for 6 to 9 seconds if `flees` is true.
- If you kill them, `murder.json:1` adds 2.0 heat and `"Murder"` when seen within 25 meters.

### Case 3: You hit a mugger who is hitting somebody else

- There is no mugger character file in `input/` (`mods/base/npcs/mugger.json` does not exist). Today, one townsperson attacks another in two ways: a drunk picking a fight (`core/npc.gd:1298-1310`, calling `go_after_body`) or a bad-day `"fight"` / `"berserk"` break (`core/npc.gd:4295-4314`, `_brawl_step`).
- When attacker A hits victim B via `_fight()` (`core/npc.gd:3331`), `_blame()` passes `by = 0`, `by_who = A.person`, and `by_body = A`, so B runs `_provoked_by_person(A, info)` (`core/npc.gd:2464, 2841-2861`). When A hits B in `_brawl_step()` (`core/npc.gd:4308`), `combat.shoot()` is called with no `blame` dictionary at all, and line `4313` calls `B.struck_by_person(A)` (`core/npc.gd:4319-4334`).
- In both paths, `by` is `0`. `mods/base/scripts/police.gd:343` ignores `by == 0`, and bystanders only watch (`core/npc.gd:2173, 2193, 4331-4334`). Nothing marks A as the attacker.
- When you step in and punch A (`by = peer`):
  - `core/npc.gd:2435` emits `npc_hurt` with `by: peer`, giving you 1.0 heat and `"Assault"` (`mods/base/crimes/assault.json:1`).
  - `_provoked()` (`core/npc.gd:2802-2805`) switches A onto you (`foe = by`, `foe_body = null`).
  - `_crowd_alarm(by)` (`core/npc.gd:2447`) reports you to the crowd, so bystanders can jump you or phone the police on you.
  - Killing A in sight of anyone gives you 2.0 heat and `"Murder"` (`mods/base/crimes/murder.json:1`).

### Case 4: Your friend is hit and you step in

- Open City has no player-to-player friend list or party table in `input/` (only townsperson ties in `core/npc.gd:2565-2574` and `core/people.gd:462-473`).
- **A townsperson hits another player (your co-op friend), and you hit the townsperson:** Same as Case 1 and Case 3. The townsperson's blow on your friend passes `by = 0` and `{}` (`core/npc.gd:3331, 3339-3340`, `core/combat.gd:519`). Your punch on the townsperson emits `npc_hurt` with your peer ID (`core/npc.gd:2435`), giving you 1.0 heat, `"Assault"`, and crowd calls.
- **Player A hits Player B, and Player C hits Player A:** `core/combat.gd:319-320, 437` runs `_hurt_player` and emits `player_hurt` (`core/combat.gd:519`) and `player_killed` (`core/combat.gd:538`) with `by = A` (then `by = C`). Today, **no file in `mods/base/crimes/` listens to `player_hurt` or `player_killed`** (all 12 crimes listed in `mods/base/police/court.json:15-17` were opened and checked). Bare-hands fighting between players produces zero police heat today; only firing a gun within 40 meters of police (`mods/base/crimes/gunfire.json:1`) or near pedestrians (`core/npc.gd:2127-2151`) brings the police.

### Case 5: You shoot somebody who only punched you

- Their punch leaves no record (`core/npc.gd:3331, 3339-3340`; `core/combat.gd:519`).
- When you shoot them (`core/combat.gd:1491`):
  - `core/combat.gd:1594` emits `weapon_fired`. If any officer, police unit, or patrol car is within 40 meters (`mods/base/crimes/gunfire.json:1`, `mods/base/scripts/police.gd:424-431, 507-527`), you get at least 1.0 heat (1 star) and `"Gunfire"` (3 months, `mods/base/police/court.json:15`).
  - `core/combat.gd:1591` calls `hear_shot()` on nearby pedestrians with `missed_by = 0.0`. Armed pedestrians with `temper >= 0.6` (`mods/base/npcs/pedestrian.json:12`) within `0.6 * noise` draw on you (`core/npc.gd:2117-2124`); runners and watchers with `temper < 0.3` phone the police (`core/npc.gd:2140-2151, 2193-2201`).
  - If the shot wounds them, `npc_hurt` (`core/npc.gd:2435`) adds `"Assault"` (1.0 heat). If it kills them, `npc_killed` (`core/npc.gd:3840`) adds `"Murder"` (2.0 heat, 60 months) when seen within 25 meters (`mods/base/crimes/murder.json:1`).

### Case 6: A police officer hits you

- While you are wanted, `mods/base/scripts/police.gd:1333-1336` sets `o.hold_fire = not may_shoot(u["target"])` and calls `o.go_after(u["target"], 5.0)`. Below `shoot_level` (3) and `shoot_armed_level` (2 while armed, `mods/base/police/response.json:2`), `hold_fire` is true so officers try to arrest without hitting (`core/npc.gd:3310`). Above that, they shoot (`core/npc.gd:3289-3292, 3626`).
- While you are **not** wanted, an officer can still hit you in two ways:
  - A **rogue officer** whose regard hit bottom when the force stood down keeps chasing you with `_bump_mode = "fists"` and `hold_fire = false` (`core/npc.gd:1017-1027`, `core/mood.gd:316-323`).
  - Sprinting into an officer knocks them down (`core/npc.gd:2955-2976`), and `_answer_bump()` (`core/npc.gd:3196-3204`) can make them shove or fist-fight you.
- If you hit the officer back:
  - `core/npc.gd:2435` emits `npc_hurt` -> `"Assault"` (1.0 heat, 1 star).
  - If you kill an officer who carries `has_meta("police_unit")`, `mods/base/scripts/police.gd:290-293` emits `officer_killed`, triggering `mods/base/crimes/kill_officer.json:1` (`heat: 1.0`, no `"seen"` check, 120 months in `mods/base/police/court.json:15`), on top of `murder.json:1` if seen. Note: `mods/base/scripts/police.gd:292` only checks `has_meta("police_unit")`, while `npc.is_officer()` (`core/npc.gd:3631-3632`) also checks `def_id` containing `"officer"` and `roster == "police"`.
  - If your blow maims a human officer, `_tell_partner_maimed()` (`core/npc.gd:2445, 2585-2643`) can rout nearby officers and trigger a backup radio call that raises your wanted level by 1 rung (`mods/base/scripts/police.gd:682-714`).

---

## 2. The smallest memory that settles them

### Never mix player IDs and person IDs

Players are identified by peer ID (`1`, `2`, ...). Townsfolk carry `var person := 0` (`core/npc.gd:97`), which for non-residents (officers, drivers, test spawns) can be any small integer — including `1` or `2`, colliding with peer IDs. Two non-resident spawns can also share a `person` number or have `person == 0`.

Every fighter key in the fight memory is therefore a tagged string (following the same idea as `core/npc.gd:2477`, `"p%d"` / `"w%d"`, and `core/npc.gd:2589`, `"m%d" % get_instance_id()`):
- A player: `"p%d" % peer_id`
- A live townsperson body: `"n%d" % npc.get_instance_id()`

A player key can never equal an NPC key, and two live NPCs can never collide.

### One small record on the host

The host keeps one dictionary in **`core/combat.gd`**:

```gdscript
# Host only. Key: "<min_key>|<max_key>" for two fighters.
var fights: Dictionary = {}
```

Each entry holds one small record:

```gdscript
{
    "started_by": "n48291",   # tagged key of whoever committed the first hostile act
    "target":     "p1",       # tagged key of who they acted against
    "started_at": 102.4,      # host _now() of the opening act
    "last_at":    104.1,      # host _now() of the most recent blow between them
    "force":      "melee",    # highest force used by started_by: "melee" or "lethal"
    "told":       false,      # true once the defender was shown the self-defense feedback line
}
```

### Why it lives in `core/combat.gd`

- Every blow on a player or NPC — bare hands, melee, gun, blast, and car run-over (`core/npc.gd:2754, 2757`, `core/combat.gd:911`) — already passes through `core/combat.gd:313` (`damage()`) and `core/combat.gd:437` (`_hurt_player()`).
- `core/combat.gd` already cleans up per-player dictionaries on `player_left` (`core/combat.gd:269-290`) and player death (`core/combat.gd:524-540`), which `tools/rejoin.gd` (`K` verdict) checks.
- `core/combat.gd` is not being edited by `nam-172` or `nam-157` this week.

### When a fight is over, and what happens on leave or death

- **Timeout:** A fight expires when `_now() - record["last_at"] > memory_secs` (default **20.0 s**, matching `anger_time` in `core/npc.gd:114`). For stepping in to defend somebody else, `started_by` counts as an active aggressor only while `_now() - record["last_at"] <= assist_secs` (default **10.0 s**). Stale entries are pruned whenever a blow is recorded, so no per-frame tick is needed.
- **Someone dies:** When a player dies (`core/combat.gd:524`) or an NPC dies (`core/npc.gd:3828`), `_forget_fighter(key)` deletes every entry in `fights` that includes that key. (For an NPC dying on a player's blow, `self_defense` is decided inside `damage()` *before* `npc.hurt()` calls `_die()`, so the killing blow still gets its flag and cleanup happens right after.)
- **A player leaves:** In the `player_left` listener (`core/combat.gd:269`), `_forget_fighter("p%d" % info.id)` removes every entry referencing that peer. No dead peer ID is ever left in `fights`.
- **An NPC despawns:** If an NPC node is freed while walking away or streaming out, its `instance_id` entry naturally ages out after `memory_secs`, and any lookup checks `is_instance_valid(instance_from_id(id))` before using it.

---

## 3. The rule in plain words, then as data

### In plain words

1. **First hostile act sets `started_by`.** The first punch, melee hit, gunshot, blast, car hit, sprint bump-down, or gun aimed at someone creates the pair record with that person as `started_by`. Later hits between the same two refresh `last_at` but **never** flip `started_by`.
2. **Who can claim `self_defense`:** When player P hits target T, the blow gets `self_defense = true` only if **all** of these hold:
   - The `base:self_defense` rule is on.
   - T is **not** a police officer (`not T.is_officer()`).
   - Either:
     - **Defending yourself:** The active pair record for `(P, T)` (within `memory_secs`) has `started_by == T`, **or**
     - **Defending someone else:** T is `started_by` in any active fight (within `assist_secs`) against someone else — never against someone who is only defending themselves.
   - **Target is still a threat:** T is alive, not `downed`, not lying knocked down (`knocked <= 0.0`), not `legless`, and not running away (`not (T.scared > 0.0 and T.angry <= 0.0)`).
   - **Matched force:** The player's blow is not a higher force tier than `record["force"]`.
3. **Force tiers (how much force is still self-defense):**
   - `"melee"` (tier 1): bare hands and `"melee"` weapons.
   - `"lethal"` (tier 2): guns (`hitscan`, `launcher`, `flame`), blasts, and vehicles (`info.has("vehicle")` or `info.has("crash")`).
   - Punching back against punches (`melee <= melee`): **self-defense**.
   - Shooting back against a gun (`lethal <= lethal`): **self-defense** for Assault and Murder, **but** `mods/base/crimes/gunfire.json:1` still gives 1 star if police are within 40 meters (Dec 7 rule).
   - Shooting someone who only punched you (`lethal > melee`): **not self-defense** (too much force — still Assault or Murder, plus Gunfire if police are within 40 meters).
   - Hitting someone with a vehicle: **never self-defense** (`hit_pedestrian.json` has no `unless`, and vehicle damage never sets `self_defense`).
4. **When hitting back turns into a new attack:**
   - **They are down:** `T.downed` or `T.knocked > 0.0` or `T.legless`. Stomping or kicking someone on the ground sets `self_defense = false` (Assault / Murder).
   - **They are running away:** `T.scared > 0.0 and T.angry <= 0.0`. Chasing down someone who broke off and fled sets `self_defense = false`.
   - **The fight cooled off:** More than `memory_secs` (20 s) passed since `last_at`. Hitting them later starts a new fight with you as `started_by`.

### As data

**1. One new flag on the events:** `npc_hurt` (`core/npc.gd:2435`) and `npc_killed` (`core/npc.gd:3840`) carry `"self_defense": true/false` (and `player_hurt` / `player_killed` in `core/combat.gd:519, 538` can carry the same flag for future PvP crimes).

**2. Crime files (`mods/base/crimes/`):**

- `mods/base/crimes/assault.json`:
  ```json
  { "name": "Assault", "event": "npc_hurt", "heat": 1.0, "cooldown": 4, "unless": ["fatal", "self_defense"] }
  ```
- `mods/base/crimes/murder.json` (for full pass once walaby confirms Question 1):
  ```json
  { "name": "Murder", "event": "npc_killed", "heat": 2.0, "seen": true, "unless": "self_defense" }
  ```
- `mods/base/crimes/gunfire.json`: **unchanged** (no `"unless"` — firing a gun within 40 meters of police stays 1 star).
- `mods/base/crimes/hit_pedestrian.json` and `mods/base/crimes/kill_officer.json`: **unchanged** (never excused).

**3. Small data-reader change in `mods/base/scripts/police.gd:417-418` (`not_a_crime()`):**

Today `not_a_crime()` checks `crime["unless"]` as one string (`str(crime["unless"])`). Because `assault.json` already uses `"unless": "fatal"`, allow `"unless"` to be either a single string or an array of flag names (4 lines replaced with 5, net +3 lines; all existing mods keep working):

```gdscript
if crime.has("unless"):
	var flags: Array = crime["unless"] if crime["unless"] is Array else [crime["unless"]]
	for flag in flags:
		if bool(info.get(str(flag), false)):
			return "%s: another crime" % str(flag)
```

**4. Settings file (`mods/base/rules/self_defense.json`):**

*(Guess on rule-header key `"default"` vs `"value"`: no file in `mods/base/rules/` was in `input/`, so check `mods/base/rules/run_down.json` before writing the header keys.)*

```json
{
  "name": "Self-defense",
  "help": "Hitting back after somebody swings at you first is not a crime.",
  "type": "bool",
  "default": true,
  "memory_secs": 20.0,
  "assist_secs": 10.0,
  "nudge_limit": 3,
  "nudge_secs": 10.0,
  "toast_line": "Self-defense: they swung first.",
  "witness_words": [
    "They started it.",
    "Hey, they swung first!",
    "They had that coming."
  ]
}
```

---

## 4. How the player can tell

If you punch someone back and nothing shows up on screen, it looks like the police system broke (CLAUDE.md, question 6). Use what already exists:

1. **The top-of-screen message (`main.tell.rpc_id(peer, ...)` at `core/main.gd:6310-6314`):**
   - On the **first** self-defense blow of a fight (`not record["told"]`), the host sends the defending player `"Self-defense: they swung first."` (from `self_defense.json`).
   - It shows in the top-middle toast panel for 2.5 seconds (`core/main.gd:6318-6328`), works on both host and guest with no new `Net.share` key, and emits `player_told` (`core/main.gd:6312`) so headless checks can verify it.
2. **The status line (`main.status_line("wanted", ...)` at `core/main.gd:6744-6755`, `mods/base/scripts/police.gd:2104`):**
   - While you stay within self-defense, the top-left `WANTED` line stays absent.
   - The moment you cross the line (hit someone who is down or running away, or shoot someone who only punched you), `WANTED 1 / 7` appears right away, and the toast can tell you why if a fight record existed (e.g., `"They were down — that counts as assault."` or `"Too much force — gun against fists."`).
3. **A witness's words (`npc_word` at `core/npc.gd:3123, 3209` and the person card at `mods/base/scripts/people.gd:655`):**
   - In `_crowd_alarm()` (`core/npc.gd:2206-2219`), when a blow is `self_defense: true`, bystanders still turn and watch (`see_fight(global_position, 0, false)`), do **not** jump the player, and do **not** call the police.
   - One watching bystander (the nearest watcher who has not spoken yet) can emit `Hooks.emit("npc_word", {"entity": other, "at": by, "line": line})` using `"witness_words"` from `self_defense.json`. *(Guess: `core/barks.gd` — referenced at `core/main.gd:239` and `core/hooks.gd:80` — was not in `input/`, so I could not verify whether `barks.gd` already listens to `npc_word` to put speech over an NPC's head. Check `core/barks.gd` before wiring the witness line.)*
   - Inspecting the attacker with the person card (`core/person_card.gd`) already shows their deeds (`went_for`, `hit` from `mods/base/scripts/people.gd:90-91, 464-466`).
4. **The court charges (`mods/base/scripts/police.gd:2129-2181`, `mods/base/police/court.json`):**
   - If the player is later arrested in the same streak (for example, they fired a gun near police while defending against an armed attacker, or stole a car after), the court terminal lists only the real charges (`GUNFIRE x1`, 3 months) and leaves `ASSAULT` and `MURDER` off the sheet.

---

## 5. The smallest first piece

**Scope:** One case only — a townsperson swings first at a player, and the player hits back with bare hands (`combat.bare`).

**Core file count:** 3 core files at most (`core/combat.gd`, `core/npc.gd`, and 4 lines in `core/main.gd` for the check switch).

**Hot-file line count (to stay clear of `nam-172/top-wanted-warning` and `nam-157/one-car-theft`):**
- `core/npc.gd`: **~9 lines touched** (across `_blame`, `hurt`, and `_die`).
- `mods/base/scripts/police.gd`: **~5 lines touched** (lines `417-418` in `not_a_crime()` only — nowhere near wanted warnings or car theft).

### Exact files and functions

1. **`core/combat.gd`** (~45 lines added, host-only logic):
   - `var fights: Dictionary = {}` and `static var sd_break := OS.get_cmdline_user_args().has("--selfdefense-break=off")`.
   - `static func _fighter_key(peer: int, body: Node) -> String` — `"p%d"` for a player, `"n%d"` for an NPC's `get_instance_id()`.
   - `func _fight_key(a: String, b: String) -> String` — sorted `"a|b"` pair key.
   - `func _sd_conf() -> Dictionary` — reads `Mods.rules.get("base:self_defense", {})`.
   - `func note_blow(attacker_key: String, victim_key: String, force: String) -> void` — prunes expired records (`memory_secs`), creates a record if none exists, refreshes `last_at` if one exists without changing `started_by`.
   - `func is_self_defense(defender_peer: int, target: Node, info: Dictionary) -> bool` — returns `false` if `sd_break`, not server, rule off, `info.has("vehicle")`, `info.has("crash")`, weapon is not `"melee"`, `target` is dead/downed/`knocked > 0.0`/legless/`(scared > 0.0 and angry <= 0.0)`/`target.is_officer()`. Otherwise checks `fights[_fight_key("p%d" % defender_peer, "n%d" % target.get_instance_id())]` for `started_by == "n..."` and age `<= memory_secs`.
   - `func forget_fighter(key: String) -> void` — erases all entries in `fights` mentioning `key`. Called from `player_left` (`core/combat.gd:269`) and player death (`core/combat.gd:524`).
   - In `_hurt_player()` (`core/combat.gd:519`): when `not info.has("bleeding")` and `info.get("by_body") is Node`, call `note_blow(_fighter_key(0, info["by_body"]), _fighter_key(peer, null), _force_of(info))`.
   - In `damage()` (`core/combat.gd:321`): when `by > 0` and `target.is_in_group("npcs")`, if `is_self_defense(by, target, info)` set `info = info.duplicate(); info["self_defense"] = true` and (once per fight) call `main.tell.rpc_id(by, str(_sd_conf().get("toast_line", "Self-defense: they swung first.")))`; else call `note_blow(_fighter_key(by, null), _fighter_key(0, target), _force_of(info))`.
2. **`core/npc.gd`** (~9 lines touched):
   - `_blame()` (`core/npc.gd:3339-3340`, 1 line): return `{"by_who": person, "by_body": self}` unconditionally (instead of only when `foe_body != null and foe == 0`). Note: `by` is still `0` in `_fight()` (`core/npc.gd:3331`), and `_hurt_player()` does not use `by_who` or `by_body` today, so nothing existing changes.
   - `hurt()` (`core/npc.gd:2435`, 1 line): add `"self_defense": bool(info.get("self_defense", false))` to the `npc_hurt` event.
   - `hurt()` (`core/npc.gd:2447`, 2 lines): if `bool(info.get("self_defense", false))`, call `_crowd_alarm(0)` instead of `_crowd_alarm(by)` so bystanders watch without jumping the player or calling police.
   - `_die()` (`core/npc.gd:3840`, ~4 lines): clear `fights` via `combat.forget_fighter("n%d" % get_instance_id())` when the NPC dies on the host.
3. **`core/main.gd`** (4 lines touched):
   - Add an `elif arg == "--selfdefense" or arg == "--selfdefense=guest":` branch loading `res://tools/self_defense.gd` right beside `--brawl` (`core/main.gd:1402-1405`).
4. **`mods/base/scripts/police.gd`** (5 lines touched at `417-418`):
   - Support Array or String in `crime["unless"]` inside `not_a_crime()`.
5. **`mods/base/crimes/assault.json`** (1 line changed):
   - `"unless": ["fatal", "self_defense"]`.
6. **`mods/base/rules/self_defense.json`** (new data file):
   - Numbers for the first piece: `memory_secs: 20.0`, `toast_line: "Self-defense: they swung first."` (plus `assist_secs`, `nudge_limit`, `nudge_secs`, `witness_words` ready for the follow-up pieces).

### Host and guest

- **Host:** Owns `combat.fights`, evaluates `is_self_defense`, puts `self_defense` on `npc_hurt`, suppresses `_crowd_alarm` police calls, skips `assault.json`, and calls `main.tell.rpc_id(peer, ...)`.
- **Guest:** Sends its bare-hands punch as normal (`pull_trigger` -> `request_fire.rpc_id(1, combat.bare, aim, number)` at `core/combat.gd:1229, 1317`). On self-defense, the host shares no heat for that guest (`Net.shared["heat"]` has no entry for the guest, `police.own_charges` stays empty), and the guest receives the toast (`player_told`). On the reverse case (guest punches first), the host adds heat and shares `heat` and `charges`, so the guest sees `WANTED 1 / 7` and `own_charges["Assault"] == 1`. If the guest disconnects mid-fight, `player_left` wipes every entry with `"p<peer>"`.

---

## 6. The check for it

Add `tools/self_defense.gd` (modeled on `tools/brawl.gd` and `tools/court.gd`), wired to `--selfdefense` (and `--selfdefense=guest` for the two-copy check).

### Commands

- **Host headless run:**
  ```
  godot --headless --path . -- --host --selfdefense --port=24611
  ```
- **Made fault (must FAIL):**
  ```
  godot --headless --path . -- --host --selfdefense --selfdefense-break=off --port=24611
  ```
- **Guest check (two copies):**
  ```
  godot --headless --path . -- --host --selfdefense=guest --port=24611
  godot --headless --path . -- --join=127.0.0.1 --selfdefense=guest --port=24611
  ```
- **Required gate check before landing (`CLAUDE.md:60`):**
  ```
  godot --headless --path . -- --host --dump=8
  ```

### Stage and verdicts

Build a flat stage at `y = 320.0` (as in `tools/brawl.gd:241-250`), set `base:traffic = 0`, `base:pedestrians = 0`, `base:bleeding = 0`, keep `base:police = 1`, and set `cops.response["reinforce_every"] = 100000.0` (as in `tools/court.gd:50`).

- **S1 — Townsperson swings first, player hits back bare-handed (must stay 0 stars):**
  - Spawn fighter pedestrian `a` (`health = 1000`, `armed = false`, `fighter = true`) 3 meters from the player and calm bystander `w` (`temper = 0.1`, `nerve = 0.8`, `armed = false`) 5 meters away in plain sight.
  - Call `a.go_after(1, 20.0)` and wait until `a.strikes > 0` and `combat.health_of(1) < combat.max_health()`.
  - Punch `a` back using `combat.fire(1, combat.bare, a.global_position + Vector3.UP * 0.3)`.
  - Check: `npc_hurt` on `a` carried `self_defense == true`; `cops.level_of(1) == 0`; `cops.heat.get(1, 0.0) == 0.0`; `cops.ledger.get(1, {}).is_empty()`; `player_told` fired once; after waiting 5.5 seconds (`call_secs` is 4 s), `w.called == false` and `crowd_called` count is `0`.
  - *(With `=guest`: run S1 with the guest peer punching back and confirm the guest sees `heat == 0`, `own_charges == {}`, and `player_told`.)*
- **S2 — Reverse case: player punches first (must still give stars):**
  - Spawn fresh pedestrian `b` (`health = 1000`, `armed = false`) who has not hit the player. Clear `cops._crime_at`.
  - Punch `b` first with `combat.fire(1, combat.bare, b.global_position + Vector3.UP * 0.3)`.
  - Check: `npc_hurt` on `b` carried `self_defense == false`; `cops.level_of(1) >= 1`; `cops.ledger.get(1, {}).get("Assault", 0) >= 1`.
- **S3 — Still guilty after the victim swings back:**
  - Wait for `b` to punch the player back once, clear `cops._crime_at`, and punch `b` again.
  - Check: `npc_hurt` still carries `self_defense == false` (you started it, so you do not flip the record).
- **S4 — Cleanup on death:**
  - Clear `a` via `combat.damage(a, 2000.0, 0)` and check `combat.fights` has no entry containing `"n%d" % a.get_instance_id()`.

### Expected output lines

- Normal run: **`SELF_DEFENSE: PASS`** (and on `=guest`: **`SELF_DEFENSE_GUEST: PASS`** on host, **`SELF_DEFENSE guest: PASS`** on guest).
- With `--selfdefense-break=off` (`is_self_defense()` always returns `false`): S1 fails because the player gets 1 star, `"Assault"` on `ledger`, and a crowd call, while S2 still passes. Prints **`SELF_DEFENSE: FAIL (1)`**.

---

## 7. Ways to cheat it, and the answer to each

### Cheat 1: Nudging somebody until they swing

- **How it happens today:** Running into someone (`foot_v >= knocks_at`, default 6.5 m/s, `core/npc.gd:1173`) calls `_bump_down()` (`core/npc.gd:2955-2976`), and when they get up `_answer_bump()` (`core/npc.gd:3196-3204`) can send them after the player with a shove or fists. Repeated walking nudges (`_nudge()`, `core/npc.gd:2981-2988`) add `"shoved"` thoughts to their mood. Aiming a gun at an armed townsperson (`aimed_at()`, `core/npc.gd:3095-3101`) can make them draw and fire first.
- **Answer:** Treat provoking as starting the fight.
  - In `_bump_down(p)` (`core/npc.gd:2955`): call `combat.note_blow("p%d" % p.peer_id, "n%d" % get_instance_id(), "melee")`.
  - In `_nudge(by, ...)` (`core/npc.gd:2981`): count nudges per player in a short window (`nudge_secs: 10.0`). On the `nudge_limit`-th nudge (3rd within 10 s), call `combat.note_blow("p%d" % by.peer_id, "n%d" % get_instance_id(), "melee")`.
  - In `aimed_at(p)` (`core/npc.gd:3095`, `"draw"` branch): call `combat.note_blow("p%d" % by, "n%d" % get_instance_id(), "lethal")`.
  - Because `started_by` is now `"p<peer>"`, hitting them after they swing or draw is **not** self-defense.

### Cheat 2: Two players framing a third

- **How they could try:**
  - *Fake defense:* Player A punches Player C. Player C punches A back (self-defense). Player B (A's partner) then hits C claiming "C hit A, so I am defending A."
  - *Collusion bait:* Player A lightly taps Player B so one of them counts as an attacker, hoping to open free attacks on C.
  - *Stray swing:* Player A provokes a townsperson and hides behind Player C so the townsperson clips C.
- **Answer:**
  - Defense-of-others **only** grants `self_defense` against a target whose key is **`started_by`** (an original aggressor), never against a defender hitting back. So in the fake-defense case, C is not `started_by` in any fight, and B gets no self-defense.
  - Every record is keyed to the actual aggressor, so A hitting B only ever marks A as `started_by`, never C.
  - If an NPC accidentally clips C, that creates `started_by = "n<NPC>"`, `target = "p<C>"` — it only protects C if C hits that NPC back, and never blames C for anything.

### Cheat 3: Hitting somebody with a car first

- **How it happens today:** A car moving at 4.0 m/s or more knocks an NPC down (`core/npc.gd:1182-1198`, `npc_knocked` with `by = v.driver_id`) and hurts them via `_run_down(by)` (`core/npc.gd:2728-2758`, calling `combat.damage(..., by, {"crash": true, "floors": true, "vehicle": hit_by})`). A slower bump, or a driver bailing out right before impact, can still knock a person down with `v.driver_id == 0`.
- **Answer:**
  - Any vehicle damage (`info.has("vehicle")` or `info.has("crash")` in `core/combat.gd:313` and `core/combat.gd:898`) and any `npc_knocked` with `by != 0` (`core/npc.gd:1192`) records `note_blow("p%d" % by, victim_key, "lethal")`. The driver is `started_by` at `"lethal"` force, so stepping out to fight them is never self-defense.
  - A vehicle strike itself **never** gets `self_defense = true` (`hit_pedestrian.json` has no `unless`, and `is_self_defense()` rejects `info.has("vehicle")` and `info.has("crash")`), so you cannot run someone over in "self-defense" against fists.
  - *Gap noted:* If a driver jumps out of a rolling car before it hits an NPC, `v.driver_id` is `0` at impact (`core/npc.gd:1190`). Remembering the car's last driver for ~3 seconds in `core/vehicle.gd` would close that loophole too, but belongs in a later pass so the first piece stays within three core files.

---

## 8. Questions for walaby

1. **Killing in self-defense (same force, like fists vs. fists or gun vs. gun):** Should a witnessed self-defense killing give **(A) 0 Murder heat** (only the 1-star Gunfire charge if a gun went off within 40 meters of police), **(B) 1 star for "Self-defense killing"** (less than Murder's 2 stars / 60 months), or **(C) 0 heat, with a "Cleared (self-defense)" line** shown if arrested later?
   - **Pick: (A)** for the first piece (and **(C)** on the court screen later), because it keeps `murder.json` to one `"unless": "self_defense"` key and keeps the player unwanted when they only defended themselves.
2. **A rogue officer (`core/npc.gd:1017-1027`) punching an unwanted player:** When the police have stood down and one angry officer keeps chasing you with fists, should hitting them back be **(A) still a crime** (never self-defense against anyone with a badge) or **(B) self-defense** while your wanted level is 0 and `npc.rogue` is true?
   - **Pick: (A)** for the first piece so there is no edge-case loophole against officers; revisit **(B)** only if rogue officers feel unfair in play.
3. **Bare hands vs. melee weapons (bat, knife, power fist):** Should every `"melee"` weapon share **(A) one `"melee"` force tier** (so any melee weapon matches bare hands), or **(B) two tiers** where sharp or heavy weapons marked `"lethal": true` in their weapon file count as excessive force against bare hands?
   - **Pick: (A)** for the first piece (zero weapon-file edits needed, and weapon files were not in `input/`), then split into **(B)** once the melee weapon files are reviewed.

---

## What I looked for and did not find in `input/`

- `NOW.md` (not in `input/`, so active branch details for `nam-172` and `nam-157` beyond the prompt could not be read).
- `core/barks.gd` and `mods/base/people/barks.json` (referenced at `core/main.gd:239` and `core/hooks.gd:80`; needed to verify how over-the-head witness lines hook into `npc_word` or `npc_barked`).
- `mods/base/people/bumps.json`, `mods/base/people/moods.json`, `mods/base/people/manners.json`, and `mods/base/people/deeds.json` (referenced by `core/npc.gd`, `core/mood.gd`, and `mods/base/scripts/people.gd`; exact bump thresholds, drunk `picks_fights` numbers, and deed wording could not be opened).
- `mods/base/npcs/officer.json` and `mods/base/npcs/mugger.json` (`base:officer` is named in `mods/base/police/response.json:7`; no mugger NPC exists in `input/`).
- `mods/base/weapons/fists.json`, `mods/base/weapons/pistol.json`, and any other `mods/base/weapons/*.json` files (needed to check exact melee weapon kinds, damage, and bleed flags).
- `mods/base/rules/run_down.json`, `mods/base/rules/fight_back.json`, and `mods/base/rules/police.json` (needed to confirm the exact header key name for a rule's default value).
- `mods/base/scripts/ambient.gd`, `mods/base/scripts/talk.gd`, `mods/base/scripts/chases.gd`, and `mods/base/talk/talk.json`.
- `core/reactions.gd`, `core/body_health.gd`, `core/prop.gd`, and `core/net.gd`.
- `tools/police.gd`, `tools/crowd.gd`, `tools/crowd_fight.gd`, `tools/police_guns.gd`, `tools/bumps.gd`, `tools/friend_hurt.gd`, and `tools/sweep.json`.
- `docs/people.md`.
- Any player-on-player crime files (`mods/base/crimes/player_hurt.json`, `player_killed.json`, `player_murder.json`, `manslaughter.json` — none exist; confirmed against the full 12-crime list in `mods/base/police/court.json:15-17`).
