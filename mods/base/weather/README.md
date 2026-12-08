# weather/: what the sky is doing

The weather (DEVLOG, Iteration 287 for the design, Iteration 300 for this first step). `core/weather.gd`
is the one reader. Nothing in the game shows it yet: the light, the haze, the rain, grip, people and
sound come in later steps, each reading the record `core/weather.gd` gives.

| file | keys | read by |
|---|---|---|
| `states.json` | `states`: each weather by name, with only the numbers that differ from clear (the file's `about` lists every key and what it means); `wet_grip`, `hurry`, `sound_speed`; `spray`: [slow, fast] m/s, a car's spray off the back wheels is the wet times the open (W10) times its speed's share between the two (Part 7) | `core/weather.gd` (`value`, `record`) |
| `chain.json` | `spell`, `turn`, `anchor`, `fair`, `clear_first`; `start` and `then` (lists of `[state, weight]` pairs); `hours` (a span for a state that comes only at some hours) | `core/weather.gd` (`day_states`, `record`) |

| `sound.json` | `files` (the nine sounds by part), `bus`, the beds' levels (`rain_db`, `rain_law_db`, `wind_db`, `roof_db`, `tin_db`), `under_roof_db`, `in_car_db`, the low-pass, the eases, `open_vehicles`, `thunder` (the file by distance, level, low-pass, voices); the file's `about` says each | `core/weather_sound.gd` (WS6, Iteration 311) |
| `lightning.json` | `cell` (metres) and `tick` (seconds of the trains' shared clock) that strikes are worked out in, `most_a_second` (never more flashes in any second), `see` (metres within which a strike is handed to the look, `core/bolt_look.gd`), `cloud_base`; the file's `about` says each | `core/lightning.gd` (WS7) |

Clear's cloud is `looks/sky.json`'s own `clouds`.

## Every key

The default is the base game's value: a mod's file replaces only the keys it names, so a key it
leaves out keeps that value. A state in `states` names only what differs from clear; the default
given for a state's key is clear's, which a state that leaves it out reads. `tools/mod_docs.py`
fails if a key the game reads is missing here, or a row names a key nothing reads.

`states.json`, at the top:

| key | unit | default | what it does |
|---|---|---|---|
| `states` | name -> a state | the six below | every weather, by a name you choose; the order is the order "Weather: hold" counts them in (1 the first) |
| `wet_grip` | share | 0.72 | a car's grip on wet open road at wet 1 (a vehicle's own file may say another) |
| `hurry` | times | 1.35 | how much faster walkers without a hurry of their own walk in hard rain |
| `sound_speed` | m/s | 343 | how fast thunder comes from a strike |
| `spray` | [m/s, m/s] | [6, 25] | a car's spray off its back wheels is the wet times the open times its speed's share between the two |

`states.json`, each state (`states.<name>.<key>`):

| key | unit | default (clear's) | what it does |
|---|---|---|---|
| `state.name` | text | the state's own name | shown in the options and logs ("Storm") |
| `state.cloud` | 0 to 1 | `looks/sky.json`'s `clouds` | the sky's cover |
| `state.light` | share | 1 | the day's light left |
| `state.sun` | share | 1 | the sun's own strength left |
| `state.rain` | 0 to 1 | 0 | how hard it falls |
| `state.sight` | metres | 0 (the haze's own) | where the air hides everything |
| `state.top` | metres | 0 | how high above the ground that air ends |
| `state.wind` | 0 to 1 | 0 | the wind, for the trees, the rain's slant and the wind's bed |
| `state.wets` | share an hour | 0 | how fast the open ground gets wet while this is over 0 |
| `state.dries` | share an hour | 0.5 | how fast it dries while `wets` is 0 |
| `state.thunder` | strikes a minute a cell | 0 | strikes in each `lightning.json` `cell` |
| `state.on_foot` | share | 1 | the people on foot, times the hour's share |
| `state.cars` | share | 1 | the traffic, times the hour's share |
| `state.umbrellas` | share | 0 | walkers who carry one |
| `state.seen` | share | 1 | of the distance at which a crime is seen |
| `state.lamps` | true/false | false | street lamps and headlights on whatever the hour |

`chain.json`:

| key | unit | default | what it does |
|---|---|---|---|
| `spell` | hours | 2 | how long one weather lasts before the next draw |
| `turn` | hours | 0.5 | how long each number takes to go from one spell's state to the next's |
| `anchor` | hour of day | 4 | when the weather day begins |
| `fair` | state name | "clear" | the spell when every weight is 0, and the first hours' |
| `clear_first` | hours | 4 | spells holding any moment of a game's first hours are `fair` |
| `start` | list of [state, weight] | clear 6, overcast 2, fog 3, drizzle 1 | the draw for the day's first spell |
| `then` | state -> list of [state, weight] | one list a state | the draw for the spell after a spell of that state |
| `hours` | state -> [from, until] | fog [2, 9], storm [12, 2] | a state with a span here has weight 0 outside it |

`sound.json` (every level in dB, each file from the mod's root, a mod's file of the same name wins):

| key | unit | default | what it does |
|---|---|---|---|
| `files` | part -> file | the nine below | the weather's sounds |
| `files.light` | file | sounds/rain_light.wav | light rain's open bed |
| `files.heavy` | file | sounds/rain_heavy.wav | heavy rain's open bed (crossed with light at equal power by rain) |
| `files.roof` | file | sounds/rain_roof.wav | rain on a roof over you |
| `files.tin` | file | sounds/rain_tin.wav | rain on a car's roof, from inside |
| `files.wind` | file | sounds/wind.wav | the wind's bed |
| `files.near` | file | sounds/thunder_near.wav | thunder nearer than `near_m` |
| `files.mid` | file | sounds/thunder_mid.wav | thunder nearer than `mid_m` |
| `files.far` | file | sounds/thunder_far.wav | thunder nearer than `far_m` |
| `bus` | bus name | "Foley" | the bus every bed ends on (the options' "Footsteps, city air") |
| `rain_db` | dB | -11 | the open bed at rain 1 in the open; `rain_law_db` log10(rain) below that |
| `rain_law_db` | dB a tenfold | 15 | how far every rain bed falls for each tenfold less rain (10 would follow the rain's share; 15 puts a storm well over drizzle, item 215) |
| `wind_db` | dB | -20 | the wind's bed at wind 1; 20 log10(wind) below that |
| `roof_db` | dB | -12 | the roof's bed at rain 1, fully under |
| `tin_db` | dB | -10 | the tin bed at rain 1, in a car with a roof |
| `under_roof_db` | dB | -10 | the open bed's fall under a roof |
| `in_car_db` | dB | -12 | the open bed's fall in a car with a roof |
| `open_lowpass_hz` | Hz | 20000 | the open bed's low-pass in the open |
| `roof_lowpass_hz` | Hz | 2500 | the open bed's low-pass fully under |
| `roof_ease_s` | seconds | 0.3 | how long the listener's "open" takes to go across |
| `under_land_s` | seconds | 0.5 | how long every bed takes to fall silent under the land |
| `open_vehicles` | vehicle ids | dirtbike, motorcycle, motorboat | vehicles with no roof (the id after the colon) |
| `thunder` | record | the keys below | thunder's numbers |
| `thunder.near_m` | metres | 600 | nearer than this the near file plays |
| `thunder.mid_m` | metres | 2500 | nearer than this the mid file |
| `thunder.far_m` | metres | 8000 | nearer than this the far file; none beyond |
| `thunder.gain_db` | dB | -2 | its level at `ref_m` |
| `thunder.ref_m` | metres | 300 | from here it falls 6 dB a doubling |
| `thunder.floor_db` | dB | -30 | it never falls lower |
| `thunder.lowpass` | list of [metres, Hz] | [[0, 20000], [600, 20000], [2000, 1500], [6000, 300]] | its low-pass by distance, between points in log of Hz |
| `thunder.voices` | count | 3 | thunders sounding at once |
| `thunder.under_land_db` | dB | -18 | more fall under the land |
| `thunder.under_land_hz` | Hz | 200 | the low-pass under the land is no higher |
| `thunder.place_m` | metres | 30 | how far off the voice is put on the strike's bearing |

`files.tyres` (sounds/tyres_wet.wav) is in the file but nothing plays it yet.

`lightning.json`:

| key | unit | default | what it does |
|---|---|---|---|
| `cell` | metres | 2000 | strikes are worked out in squares this wide |
| `tick` | seconds | 4 | ... and in ticks of the trains' shared clock this long |
| `most_a_second` | count | 3 | never more flashes in any second |
| `see` | metres | 8000 | a strike nearer than this is handed to the look (`core/bolt_look.gd`) |
| `cloud_base` | metres | 600 | the height a bolt falls from |

## A worked example

A wetter, darker storm that empties the streets, as `mods/<your mod>/weather/states.json`. `states`
is replaced whole, so the file gives all six:

    { "states": {
        "clear":    { "name": "Clear" },
        "overcast": { "name": "Overcast", "cloud": 0.85, "light": 0.72, "sun": 0.35, "wind": 0.3, "dries": 0.3 },
        "drizzle":  { "name": "Drizzle", "cloud": 0.9, "light": 0.62, "sun": 0.2, "rain": 0.25, "sight": 650,
                      "top": 500, "wind": 0.3, "wets": 1.0, "on_foot": 0.8, "umbrellas": 0.4, "seen": 0.9, "lamps": true },
        "rain":     { "name": "Rain", "cloud": 1.0, "light": 0.5, "sun": 0.1, "rain": 0.7, "sight": 450,
                      "top": 500, "wind": 0.5, "wets": 3.0, "on_foot": 0.5, "umbrellas": 0.6, "seen": 0.75, "lamps": true },
        "storm":    { "name": "Storm", "cloud": 1.0, "light": 0.2, "sun": 0.0, "rain": 1.0, "sight": 200,
                      "top": 500, "wind": 1.0, "wets": 6.0, "thunder": 5, "on_foot": 0.05, "cars": 0.5,
                      "umbrellas": 0.1, "seen": 0.4, "lamps": true },
        "fog":      { "name": "Fog", "cloud": 0.6, "light": 0.75, "sun": 0.25, "sight": 140, "top": 120,
                      "wind": 0.05, "wets": 0.15, "on_foot": 0.9, "seen": 0.5, "lamps": true } } }

Then `-- --weather=storm` on the command line holds it, to see.

## How it turns

- The weather day runs from `anchor` (04:00) to the next 04:00, in spells of `spell` hours (2, so
  twelve a day). Spell 0 is drawn from `start`, each later spell from `then` of the spell before.
  Each day forgets the day before.
- **A draw** is the first eight hex digits of the SHA-256 of `weather/<seed>/<weather day>/<spell>`,
  over 2^32: never Godot's random numbers, so that every machine, and `tools/weather.py`, agree to the
  last digit. The state is the first pair whose running total passes draw x total, in the file's
  order. That is why every list is an array of pairs and never a dictionary.
- A state whose `hours` do not hold at the spell's first hour has weight 0 for that draw (fog comes
  only from 02:00 to 09:00, a storm from noon to 02:00). If every weight is 0 the spell is `fair`.
- The spells that hold any moment of a game's first `clear_first` hours are `fair`, so the first
  dusk is seen under a clear sky.
- For the first `turn` hours of a spell every number goes from the last spell's state to this one's.
  `sight` goes through in its reciprocal (the fog's thickness in a straight line), and `lamps`
  switch at the turn's middle.
- **The wet** (0 to 1, how wet the open ground is) rises by the state's `wets` an hour while that is
  over 0, and otherwise falls by its `dries`. It is summed in tenths of an hour from six spells back,
  beginning dry.

## The rules

- **The weather turns** (`base:weather`, on). Off: clear for ever, which is the game exactly as it
  was before the weather. Every test and tool stands there, as it stands at 13:00 (the pin in
  `core/main.gd`).
- **Weather: hold** (`base:weather_hold`, 0): 0 lets the chain run; N holds the N-th state of
  `states.json` (1 clear, 2 overcast, 3 drizzle, 4 rain, 5 storm, 6 fog).
- **Lightning strikes** (`base:lightning_strikes`, off): in a storm the host aims a strike near each
  player under the open sky now and then, and one that lands on somebody hurts them. Its numbers
  (`aim_every`, `odds`, `near`, `harm`, `radius`, `reach`, ...) are in `rules/lightning_strikes.json`.
  Off, lightning only flashes and rumbles. The worked-out strikes (`lightning.json`) never hurt anybody.
- `--weather=NAME` on the command line holds that state (for a test or a picture), as `--time=` stands
  an hour.

## In a mod

A mod's `weather/states.json` or `weather/chain.json` replaces only the keys it names, whole, in the
order the mods load (base first). A key is replaced whole: a mod that adds a weather (a sandstorm)
gives the whole `states` list with its new state in it, and names it in `then` (also whole). To make
every day begin in fog, a mod needs only:

    { "start": [["fog", 1]] }

saved as `mods/<your mod>/weather/chain.json`.

Nothing here goes into a kept square's stamp, so changing the weather never bakes the map again.
