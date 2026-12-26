# talk/: what people say when a player talks to them

A player on foot who faces somebody near them sees a prompt, `[T] Talk` (the `talk` control,
`controls/default.json`); pressing it opens a box with the person's name and one line they say.
The same key closes it, and so does walking off. The world does not stop, and only the player who
spoke sees the box. The host picks the line (`mods/base/scripts/talk.gd`), so a guest and the host
are told the same thing. Item 177, DEVLOG Iteration 366.

How a line is picked: every line whose conditions all hold for this person now is a candidate.
A line weighs `weight` times (1 + 2 x how much it names): a mood, the hour or the weather count 1,
a job or a manner 2, something seen lately 3. So in the rain a line about the rain usually beats a
plain one, and somebody who just saw a crime usually speaks of it. Which candidate is drawn comes
from the person's number and how often they have been spoken to: two people differ, and the same
person does not say the same line twice running.

Somebody who is frightened, angry, holding a gun, down or dead does not stop: they say one of the
`declines` lines for why, and walk or run on. Somebody who does talk stops and faces the speaker
for `stops_for` seconds.

A file here is read with every other mod's `talk/` files: their `lines` are added to these (a line
whose `id` is one already read replaces it), their `declines` added to these, their `roles` and
`hears` merged over these, and any other key replaces this one.

## Every key

The settings (`talk.json`):

| key | unit | base | default | what it does |
|---|---|---|---|---|
| `reach` | metres | 2.6 | 2.6 | somebody this near can be talked to |
| `facing` | degrees | 55 | 55 | ... if they are within this of where the player's body looks |
| `close_at` | metres | 4.5 | 4.5 | the box closes when the player is this far from them |
| `stops_for` | seconds | 8.0 | 8.0 | somebody who talks stands and faces the speaker this long |
| `lately` | seconds | 300 | 300 | what somebody saw is talked about for this long |
| `crash_speed` | m/s | 9.0 | 9.0 | a car's crash this hard is something people near it saw |
| `fresh_secs` | seconds | 900 | 900 | a person does not say a line again for this long while they have another to say; when all have been said, the longest ago comes round first (item 298) |
| `hears` | record | below | {} (40 m each) | how near somebody must be to a thing to have seen it |
| `hears.crime` | metres | 30 | 40 | a crime, from the player who did it |
| `hears.crash` | metres | 40 | 40 | a crash, from the car |
| `hears.fire` | metres | 60 | 40 | a car going up, or any explosion |
| `roles` | npc id -> record | below | {} | who has lines of their own, by their kind (`npcs/`) |
| `roles.role` | text | "police" | "person" | the role; a line's `role` must name it. A shop's keeper is "keeper" by `core/hours_keeper.gd`, whatever their kind |
| `roles.name` | text | "Officer {last}" | the person's name | what the box calls them; `{first}` and `{last}` are their names |
| `roles.job` | text | "Police officer" | the person's job | their job, in place of the one the census gave their number |
| `moods` | list of records | below | [] (all "plain") | the first whose bounds a person's nerve and temper meet is their mood |
| `moods.mood` | text | "short" | "plain" | the mood's name; a line's `mood` names it |
| `moods.temper_over` | 0 to 1 | 0.72 | - | only somebody with more temper than this |
| `moods.temper_under` | 0 to 1 | 0.35 | - | only somebody with less temper than this |
| `moods.nerve_over` | 0 to 1 | 0.45 | - | only somebody with more nerve than this |
| `moods.nerve_under` | 0 to 1 | 0.28 | - | only somebody with less nerve than this |
| `declines` | why -> list of text | below | {} ("...") | what somebody who will not stop says |
| `declines.afraid` | list of text | 3 lines | - | frightened, running |
| `declines.angry` | list of text | 2 lines | - | after somebody |
| `declines.armed` | list of text | 1 line | - | a gun drawn |
| `declines.down` | list of text | "..." | - | knocked down, limp or dead |
| `lines` | list of records | 52 lines | [] | what people say |

A line (`lines`); every key but `text` is a condition, and a line holds only when all of its
conditions do:

| key | unit | default | what it does |
|---|---|---|---|
| `text` | text | required | what they say. `{first}` their first name, `{name}` what the box calls them, `{job}` their job, `{crime}` the crime they saw |
| `id` | text | none | its name; a later mod's line of the same `id` replaces it |
| `role` | text | "person" | only somebody of this role (`roles.role`, or "keeper") |
| `mood` | list of text | any | only somebody in one of these moods |
| `job` | list of text | any | only somebody with one of these jobs (`people/jobs.json`'s names) |
| `manner` | text | any | only somebody with this manner (`people/manners.json`: "drunk") |
| `trait` | text or list | any | only somebody with this trait, or any of a list (`people/traits.json`: "nosy", "brave"; `core/people.gd` traits()); counts 2 |
| `hours` | [from, to] hours | any | only between these hours of the game's clock (a pair past midnight wraps) |
| `weather` | list of text | any | only in one of these weathers (`weather/states.json`'s names) |
| `days` | list of text | any | only on these days of the week (`["friday", "saturday"]`) |
| `event`, `not_event` | text | any | only while an `events/` file is on ("mod:file"), or only while it is not |
| `saw` | text | any | only somebody who saw this lately: "crime", "crash", "fire", or "fright" (they ran from something: a shot, a killing, a fight) |
| `weight` | count | 1 | how much more often it is drawn than a line that names as much |
| `edge_within` | metres | any | only somebody standing within this of the map's edge, where the perimeter runs (item 624); names nothing |
| `edge_beyond` | metres | any | only somebody standing further than this from the map's edge (item 624); names nothing |
| `chance` | 0 to 1 | 1 | the share of conversations the line is in the draw at all, for a line meant to be rare (item 624) |
| `then` | record | {} | what comes after the line: passed to the speaker's machine as the answer's `then`, and nothing reads it yet (below) |

## Every key: barks (`barks.json`)

Barks are lines people say unasked when something happens to them, shown as words over the head on
every machine whose player is within `earshot` of them, and on no other (`core/barks.gd`;
`docs/people.md` Job 7; DEVLOG Iteration 646). The host picks the line and sends it. They are kept
rare: one person barks at most once in `bark_every` seconds, at most one bark is heard within any
player's earshot in `earshot_every` seconds, and of the barks offered at one moment the one nearest a
player goes first. Nobody barks where no player can hear. Any `talk/` file may hold `barks`: the lines
of each event are added to the base game's, and the numbers replace them.

| key | unit | base | default | what it does |
|---|---|---|---|---|
| `earshot` | metres | 22 | 22 | a bark is heard (shown and sent) by a player this near |
| `bark_every` | seconds | 8 | 8 | one person barks at most once in this long |
| `earshot_every` | seconds | 3 | 3 | at most one bark within one player's earshot in this long |
| `shown_for` | seconds | 3.2 | 3.2 | the words stay over the head this long |
| `above` | metres | 0.45 | 0.45 | the words sit this far over the top of the body |
| `greet_within` | metres | 3.5 | 3.5 | two residents who know each other this near greet (one says the line) |
| `greet_again` | seconds | 90 | 90 | the same two do not greet again for this long |
| `barks` | event -> list of lines | below | {} | the lines for each event |
| `barks.aimed_at` | lines | 8 | none | a gun pointed at them (`people/reactions.json` `aimed_at`; `do` is their answer: `hands_up`, `flee`, `word`, `back_off`, `draw`) |
| `barks.friend_hurt` | lines | 4 | none | one they know hurt in front of them (`do`: `fight`, `draw`, `help`, `flee`; `{other}` is the friend) |
| `barks.body_found` | lines | 6 | none | a body found (`do`: `help`, `gather`, `call`, `film`, `flee`) |
| `barks.bumped` | lines | 6 | none | a player walked into them (`people/bumps.json`; `do`: `word`, `shove`, `fight`, `flee`) |
| `barks.car_close` | lines | 5 | none | a car (or a plane, or a boat) came straight at them and they got out of its way |
| `barks.person_fights` | lines | 3 | none | they stopped to watch a person fight a person |
| `barks.break` | lines | 18 | none | a bad day begun (`people/moods.json` breaks; `do` is the break: `sulk`, `cry`, `wander`, `run_off`, `fight`, `smash`, `berserk`, `set_alight`) |
| `barks.knew_you` | lines | 6 | none | somebody who holds a grudge against the player knows them again (`people/deeds.json` `knew_fought`, `knew_ran`; `do`: `fight` or `run`) |
| `barks.greeting` | lines | 7 | none | they pass one they know (`people/` `knows`: household, neighbour, workmate); `{other}` is the other's first name |

`gun_seen` (a gun in a player's hand near them, not pointed at them) holds lines in `barks.json`, and
nothing tells it yet: its job (`docs/people.md` section 4) has not landed, and its lines wait for it.

A bark's line: `text` is what they say (`{first}` their first name, `{other}` the one it is about).
Every other key is a condition, and a line is drawn only when all of them hold; a line that names more
weighs more:

| key | unit | default | what it does |
|---|---|---|---|
| `bark.text` | text | required | what they say, at most 160 characters |
| `bark.do` | text or list | any | only when their answer to the event was this (above) |
| `bark.weather` | list of text | any | only in one of these weathers |
| `bark.job` | text or list | any | only somebody with this job |
| `bark.manner` | text or list | any | only somebody with this manner ("drunk") |
| `bark.knows` | text | any | only when they know the one it is about this way ("household", "neighbour", "workmate", "party"; "any") |
| `bark.hours` | [from, to] | any | only between these hours (a pair past midnight wraps) |
| `bark.trait` | text or list | any | only somebody with this trait, or any of a list (`people/traits.json`, `core/people.gd` traits()) |
| `bark.weight` | count | 1 | how much more often it is drawn |
| `bark.sound` | file | none | a sound to play with it: kept for when the voices are chosen, and nothing plays it yet |

The numbers `nerve_below`, `nerve_from`, `temper_below` and `temper_from` (0 to 1) hold as they do in
`people/reactions.json`. A bark of your own, in `mods/<your mod>/talk/more_barks.json`:

    { "barks": { "car_close": [ { "text": "My shopping!", "nerve_below": 0.4, "hours": [9, 18] } ] } }

## How this is meant to grow

None of it is built. A line's `then` record is the hook, carried untouched to the machine of the
player who spoke:

- `choices`: a short list of replies the player picks from, each naming the `id` of the line it leads
  to (a conversation of two or three steps);
- `favour`: something the person asks the player to do, an id in a `favours/` folder (fetch, drive,
  frighten somebody off), with what they give for it;
- `shop`: a keeper's goods, a `shops/` id: talking to a keeper opens the counter;
- `lead`: a place or person the line points to, marked on the big map.

Each would be a key of `then` read by `mods/base/scripts/talk.gd` on the machine that shows the box,
with the host deciding what the choice does, as it decides the line.

## In a mod

More lines, as `mods/<your mod>/talk/more.json`: only `lines` is needed, and they are added to the
base game's.

    { "lines": [
        { "id": "mymod_rain_baker", "job": ["Baker"], "weather": ["rain", "storm"],
          "text": "Rain's good for one thing. Nobody notices the bread's a day old." },
        { "id": "plain_4", "text": "Lovely weather for ducks, and for me." },
        { "id": "mymod_medic_late", "role": "medic", "hours": [0, 5],
          "text": "Nights are the worst. Everything that can go wrong waits for dark." }
    ] }

The second replaces the base game's `plain_4`. A medic of your own (`npcs/medic.json`) gets the
`medic` lines once `roles` names its kind:

    { "roles": { "mymod:medic": { "role": "medic", "name": "{first} {last}", "job": "Paramedic" } } }

Check the lines with `python3 tools/mod_docs.py` and, in the game,
`godot --headless --path . -- --host --talk --talk-alone`.
