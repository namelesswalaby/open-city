# Review 3 (2026-12-19), how the four save checks pass while a single-player save breaks: checked

*Claude on the PC, 2026-12-19, 14:53, at `92e016b4e` (the review read `87e4fb751`; the files it cites are unchanged between them). Read only: a copy of the game was running on this PC (`tools/active_ragdoll.tscn -- --solo`, not mine), so nothing was run. 35 claims checked: 31 held, 2 partly, 1 wrong, 1 not checked. The best review so far: one question, every fault traced from the player's button to the file, Godot's own source cited for its two engine claims. It did not say whether it ran Godot (rule 6).*

## The four checks' blind spot

| The claim | Verdict | Evidence |
| --- | --- | --- |
| `world` runs `--host` on `base:city`, forces its own folder and `keep`, quits by `get_tree().quit()` | **Held** | `tools/world.gd:130-131` |
| `worldkeeps` runs `--host` on `base:region` with `--world-folder`, claims `cottage_spawn` only | **Held** | `tools/world_keeps.gd:20`, `tools/world_keeps.py:34, 49, 55` |
| `savecompat` stands a houseboat on land with no `"vehicle"` | **Held** | `tools/save_compat.gd:140` |
| `homedoor` the same, with `keep` false | **Held** | `tools/home_door.gd:74`; `plays_only()` false |
| `homedoor` "never reads `world.json` at all" | **Partly** | `begin()` reads the map's file whether or not `keep` is set (`world_save.gd:111`); it never writes |
| None of the four runs `_host_solo()` or `leave_to_title()` | **Held** | `tools/title.gd` does leave to the title, but checks no file |

## Fault 1: "Leave to the title screen" writes a reset world over the save

| The claim | Verdict | Evidence |
| --- | --- | --- |
| `leave_to_title()` runs `Net.reset()` and `Rules.reset()`, then `reload_current_scene()` | **Held** | `core/main.gd:3844-3855` |
| `Net.reset()` clears `shared` and leaves an offline peer, so `is_server()` stays true | **Held** | `core/net.gd:237-244`; the offline peer is number 1 (Godot's source, cited) |
| `Rules.reset()` puts the hour back to 16.5 | **Held** | `core/rules.gd:67-69`; `rules/time_of_day.json` default 16.5 |
| The old scene's `world_save._exit_tree()` then saves, `keep` and `_begun` still set | **Held** | `world_save.gd:221-223`; Godot 4 removes the old scene at once |
| The file gets hour 16.5, `trains.late` `{}` beside the kept `meets`, `hours_broken` `{}` | **Held** | `main.gd:2538-2557` (`_keep_world`) reads `Rules` and `Net.shared`, both already reset |
| The bad file stays: the title's new `WorldSave` never began | **Held** | `world_save.gd:222` |
| The four checks quit without leaving | **Held** | as above |

**So**: a player who leaves by the menu comes back at 16:30 with the broken shop locks mended and the trains on time. Quitting the window does not do it. **Read, not run.**

## Fault 2: the houseboat home

| The claim | Verdict | Evidence |
| --- | --- | --- |
| `base:region`'s `wend_houseboat` is a home that moves (`"vehicle"`) | **Held** | `mods/base/maps/region.json` |
| Out of a game, `_place_moving()` waits for `in_game`; only `attach()`, deferred, adds the place | **Held** | `core/home.gd:221-230, 246-266`; `core/vehicle.gd:514` |
| `_host_solo()` and `_host()` take the mark and add the player before `_enter_game()` | **Held** | `main.gd:2098-2121` (`_host`, `_host_solo`) |
| `homes._on_joined` returns for the host's own player, trusting `come_back_at` | **Held** | `home.gd:659-661` |
| `wake_of()` needs `places`, so the owner wakes at the map's spawn, 877 m away | **Held** | `home.gd:403`; `[-200, -559]` to `[-1016.5, -238.7]` |
| `home_berth._on_joined` skips the place, so a kept boat or car is not stood and not told | **Held** | `home_berth.gd:259-271` |
| Nothing runs the join work again once `attach()` adds the place | **Held** | `home.gd:246-276` |
| The checks miss it: land houseboats and a cottage only | **Held** | as above; `tools/houseboat.gd` tests a live claim, not a load |

**So**: whoever keeps the houseboat starts each game 877 m from it, and its mooring and bay start empty. **Read, not run.**

## Fault 3: an arrest with money on

| The claim | Verdict | Evidence |
| --- | --- | --- |
| An arrest sends the purse to `bank.json`'s `arrest.to`, `"police"` | **Held** | `mods/base/economy/bank.json:9`; `core/bank.gd:228-231` |
| `move()` writes a store named plain `police` | **Held** | `core/economy.gd:111` |
| `keep_from()` rejects a store name with no kind, and with it all the money | **Held** | `economy.gd:216`; `get_slice` gives the whole name back when there is no `:` |
| A fresh economy is then saved over the old money | **Held** | `main.gd` `keep_back()`, then the next save |
| `tools/bank.gd` never arrests | **Held** | no `busted` in it; line 140 checks that `nokind` is refused |
| The rules are not saved, so Money is off again on every load | **Held**, a design question | `FIELDS` has no rules; `core/rules.gd` writes no file |
| Dropped cash piles are not saved, and the next death "collides" | **Partly** | Their positions are lost (`purse_loss.piles`), but the money is not: the next death's `cash:died_1` adds to the old store, and that pile shows both (`purse_loss.gd:53`) |

**So**: with Money on, one arrest with cash in hand wipes every purse, account and till in the world at the next load. **Read, not run.**

## Fault 4: the first visit

| The claim | Verdict | Evidence |
| --- | --- | --- |
| A new world marks the player `arrival: pending` and starts them at North Arrivals | **Held** | `north_arrivals.gd:52-59, 75-77` |
| Quit before taking the Kestrel, and the next game starts at the map's spawn, 9.85 km south | **Held** | `fresh` is filled only for a new resident |
| "Permanently stranded", the entitlement orphaned | **Wrong** | The desk still serves a `pending` player who comes within 14 m of the release point (`north_arrivals.gd:210-216`), and says "Please wait here" at the desk (line 352). The key waits; only the start is lost |

## Fault 5: what the file never keeps

| The claim | Verdict |
| --- | --- |
| Where the player stood, their vehicle, their weapon, race bests | **Held**: not in `FIELDS`; the game starts players at home or the map's spawn by design |
| Props left out of a chest | **Held**: kept only in the cells' `stash` (`city.gd:2753`) |
| `people.gd`'s `to_data()` and `from_data()` are called only by `tools/folk.gd` | **Held**: `people.gd:700`, "for the day the game has saves" |
| The fixes' details (a disarm in `leave_to_title`, `fund:police`, saved rules, a solo phase in `worldkeeps`) | **Not checked**: proposals |

## Found while checking

- **A guest's money is kept under their network number** (`"peer %d" % peer`, `core/purse_loss.gd:52, 67, 116`), which a guest gets anew each time they join, so a guest's purse and account would not come back. Read, not run; whether it is meant (item 325) is not checked.

## What went on the list

| Item | What |
| --- | --- |
| 688 (Mac) | Fault 1: leaving to the title writes a reset world over the save |
| 689 (Mac) | Fault 2: the houseboat's owner wakes 877 m away, its berths empty |
| 690 (Mac) | Fault 3: one arrest with Money on loses all the world's money at the next load |
| For walaby | Fault 4 (start an unfinished first visit at North Arrivals again?), fault 5 (keep the rules, a player's place?), the guest's money |
