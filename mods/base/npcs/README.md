# People on foot (`npcs/`)

One file is one kind of person on foot: `mods/base/npcs/pedestrian.json` is everybody in the base
game's street. The police's officers and the soldier are kinds too, with `"no_ambient": true` so that
the street never puts them out (their own keys are the police's: `mods/base/police/`). The code that
reads a kind is `core/npc.gd` (its long comment at the top says the same as this, in more words).

**A file you add is in the street at once.** The game's street filler (`mods/base/scripts/ambient.gd`)
puts out every kind in every mod's `npcs/` that does not say `"no_ambient": true`, each its
`street_share` of the walkers, under the Pedestrians rule. Nothing else needs registering.

How a person is drawn from the file: each number given as a range, `[low, high]`, is drawn once for each
person, and the same person (a resident of the city, or a stranger by where they first stand) always
draws the same, on every machine. A single number is that number for all of them.

## Nerve and temper: who runs, who fights

- **nerve** (0 to 1) is how hard they are to frighten. A shot is heard as a danger from `1.5 - nerve`
  times as far as the weapon's noise carries (a timid 0.1 runs from 1.4 times its reach, a bold 0.9
  only from 0.6), and they run for that much longer. A death or a car running someone down within
  `sees_harm` metres frightens them the same way. In a fight they see, nerve under `crowd.flee_below` runs.
- **temper** (0 to 1) is how quick they are to anger. Once after you, they keep at it for
  `anger_time` times `0.5 + temper` seconds and strike more often. In a fight they see, one who hits
  back with temper of `crowd.joins_temper` or more joins in against the player who threw the blow.
  Temper under `crowd.calls_below` calls the police.
- **fights_back** is the share who hit back when you hit them. Which ones is settled by the same
  number as their nerve, so those who hit back are the boldest of the kind. The rest run.

## Every key

| key | unit | default | what it does |
|---|---|---|---|
| `name` | text | `""` | the kind's name, as the spawn menu shows it |
| `corpse_time` | seconds | 20 | how long one of this kind lies dead before the body is cleared (people standing round it keep it a while longer); the base pedestrian has 90 (item 605, Windows 480) |
| `street_share` | share | 1 | how much of the street is this kind, beside the others' shares (the base pedestrian is 1, so one kind of 0.2 beside it is one walker in six; the example's two kinds of 0.2 are one in seven each) |
| `own_clothes` | true/false | false | true: they wear their own `colors`, `looks` and `pieces` everywhere. false: the wardrobe (`mods/base/people/clothes.json`) dresses them for the place, the hour, the job and the weather, over their own colours |
| `roster` | string | omitted | Pick a nonresident whose first name is listed in this roster under `rosters` in the people data. The base human police use `police`. Other people keep their normal picks. |
| `pieces` | {group: piece} | {} | with `own_clothes`, the figure's pieces they always wear: `{"hair": "hat"}` is a hat (the groups and pieces are the figure's: `mods/base/figures/person.json`, "variants") |
| `figure` | id | none | the model in parts they are drawn with, `"base:person"`; left out, a capsule with a head |
| `street_looks` | true/false | false | true: drawn with the human rig's street bodies, one picked by their own number, and a build (body type) from its list, instead of being dressed by the wardrobe (Iteration 710, item 554) |
| `shape` | `capsule` or `box` | `box` | the body's shape for physics |
| `radius` | m | 0.4 | the body's radius |
| `height` | m | 1.7 | how tall the body is |
| `mass` | kg | 10 | how heavy (what a car or a throw does to them) |
| `speed` | m/s | 1.6 | walking pace |
| `brisk` | m/s | walking pace | fastest walk to clear a crossing during one green |
| `pace_range` | multipliers | [1, 1] | a person's own share of this range times `speed` |
| `older_styles` | street design numbers | [] | which designs get the older pace |
| `older_pace` | multiplier | 1 | further change for those designs |
| `run_speed` | m/s | 4.5 | running pace (running away, or after you) |
| `health` | points | 100 | what it takes to kill one |
| `nerve` | 0 to 1, or a range | 0.5 | how hard to frighten: above |
| `temper` | 0 to 1, or a range | 0.5 | how quick to anger: above |
| `fights_back` | share | 0 | the share who hit back when hit, the boldest of them |
| `fights_with` | weapon id | `""` (fists) | what those who fight use; a gun only for those who are `armed` |
| `armed` | share | 1 | with a gun in `fights_with`: the share who carry it (those who carry fight anybody who hurts them, and do not run from shots) |
| `draws_at` | 0 to 1 | 2 (never) | armed, with at least this temper: goes for a player who fires a gun near them, hurt or not |
| `shoots_from` | m | 16 | armed: nearer than this, with a clear view, they stand and fire |
| `aim_spread` | degrees | 4 | armed: how far their shots scatter |
| `aim_damage` | share | 0.6 | armed: the share of the weapon's harm their shots do |
| `strike_every` | s | 0.9 | seconds between their blows (shorter with temper) |
| `anger_time` | s | 20 | how long they keep after you (times `0.5 + temper`) |
| `stands_blows` | points | 25 | a hand blow weaker than this does not put them down |
| `blocks` | share | 0 | in a fight with fists up, the share of hand blows from in front they take on the guard |
| `sees_harm` | m | 14 | a killing or a running-down this near, in plain sight, frightens them like a shot (scaled by nerve; 0 never) |
| `crowd` | record | {} | what they do about a fight in front of them; its keys below. Left out: they ignore fights they see |
| `crowd.sees_blow` | m | 0 | a blow this near, with nothing built between, is seen |
| `crowd.joins_temper` | 0 to 1 | 2 (never) | one who hits back, with this temper or more, joins in against the player |
| `crowd.flee_below` | 0 to 1 | 0 | nerve under this runs |
| `crowd.watch_secs` | s, a range | [6, 10] | the rest stand and watch this long |
| `crowd.calls_below` | 0 to 1 | -1 (never) | a watcher with temper under this calls the police |
| `crowd.call_secs` | s | 4 | how long after the blow they call |
| `crowd.runner_calls` | s | 0 (never) | one who ran, with temper under `calls_below`, calls this long after, once clear |
| `crowd.looks_within` | share | 0 | a shot heard from too far to run from, within this share of its noise, stops them to watch |
| `crowd.shot_at_within` | m | none | only a shot passing this near a person is phoned in |
| `in_rain` | record | {} | how they mind the weather; its keys below. Left out: they mind none of it |
| `in_rain.umbrella_from` | 0 to 1 | 0.2 | an umbrella up from this much rain |
| `in_rain.hurry_from` | 0 to 1 | 0.5 | they hurry from this much rain |
| `in_rain.cover_till` | 0 to 1 | 0.4 | one with no umbrella sheltering in a doorway waits until the rain is under this |
| `in_rain.cover_within` | m | 30 | how far they go for a doorway |
| `in_rain.cover_most` | s | 45 | the longest they shelter |
| `skin` | colour | `#d9a77f` | the skin when `looks.skin` gives none |
| `colors` | colours | [] | the shirts to pick from, one for each person |
| `looks` | {role: colours} | {} | colours to pick from for each other part of them, one each; the roles below |
| `looks.hat` | colours | none | a hat's, when they wear one |
| `looks.hair` | colours | none | the hair's (also a group of `pieces`: `"hat"`, `"hair_long"`, ...) |
| `looks.trousers` | colours | none | the trousers' |
| `looks.shoes` | colours | none | the shoes' |
| `build` | record | {} | how much they differ in size: `build.height` and `build.width` |
| `build.width` | share, a range | [1, 1] | broader or slighter than the model (`build.height` the same for height) |

## In a mod

`mods/example_people/` is a mod made from this README alone: two kinds, each in one file, nothing else.
The Dockhand is bold and short-tempered, and the Jogger is timid and never fights:

    {
      "name": "Jogger",
      "street_share": 0.2,
      "own_clothes": true,
      "shape": "capsule", "radius": 0.28, "height": 1.7, "mass": 60,
      "speed": 2.8, "run_speed": 6.2, "health": 80,
      "nerve": [0.0, 0.15], "temper": [0.0, 0.1],
      "fights_back": 0, "sees_harm": 20,
      "crowd": { "sees_blow": 20, "joins_temper": 2.0, "flee_below": 0.3, "watch_secs": [3, 5] },
      "figure": "base:person",
      "colors": ["#19c3d9", "#e83a8c", "#9be83a"],
      "looks": { "trousers": ["#14141a"], "shoes": ["#f2f2ee", "#19c3d9"] }
    }

Put it in `mods/<your_mod>/npcs/jogger.json`, with a `mod.json` beside the folder, and start the game:
about one walker in six is now a Jogger in bright kit who bolts when you raise a fist. Its id is
`<your_mod>:jogger`, for the spawn menu or a script's `spawn_entity`.

- To make a kind that never walks the street (only spawned by a script or the spawn menu), add
  `"no_ambient": true`, as the officers do.
- To change the base game's own pedestrian, add `npcs/pedestrian.json` to your mod: a later mod's file
  of the same name replaces the earlier one's.
- The check `modpeople` in `tools/sweep.json` (`python3 tools/check.py modpeople`) loads the example,
  and fails unless both kinds walk the street in their share, keep their own clothes on the host and on a
  guest, and answer a punch and a distant shot by their nerve and temper.
- How people answer what happens near them is in `people/reactions.json` (`core/reactions.gd`). For each event
  (`aimed_at`, a gun held on them; `friend_hurt`, one they know hurt; `body_found`, a body lying still once the
  danger is 10 s gone, answered by up to six: kneel, run, call, film or gather) it gives the first answer whose conditions a person meets. A kind may carry its
  own `"reactions"`, which replaces that event for that kind. Poses any person may take (`hands_up` and the rest) are in
  `people/poses.json`.
- Errands people take in the street (into an open shop and out, carrying shopping home, standing about, outside the
  pub in its hours) are in `people/street_errands.json` (`core/street_errand.gd`): a list of steps (`go`, `wait`,
  `carry`), tried in order by share, hours and an open place near; any reaction drops one. (`people/errands.json`
  is something else: where walkers go across the city.)
