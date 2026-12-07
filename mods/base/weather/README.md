# weather/: what the sky is doing

The weather (DEVLOG, Iteration 287 for the design, Iteration 300 for this first step). `core/weather.gd`
is the one reader. Nothing in the game shows it yet: the light, the haze, the rain, grip, people and
sound come in later steps, each reading the record `core/weather.gd` gives.

| file | keys | read by |
|---|---|---|
| `states.json` | `states`: each weather by name, with only the numbers that differ from clear (the file's `about` lists every key and what it means); `wet_grip`, `hurry`, `sound_speed`; `spray`: [slow, fast] m/s, a car's spray off the back wheels is the wet times the open (W10) times its speed's share between the two (Part 7) | `core/weather.gd` (`value`, `record`) |
| `chain.json` | `spell`, `turn`, `anchor`, `fair`, `clear_first`; `start` and `then` (lists of `[state, weight]` pairs); `hours` (a span for a state that comes only at some hours) | `core/weather.gd` (`day_states`, `record`) |

| `sound.json` | `files` (the nine sounds by part), `bus`, the beds' levels (`rain_db`, `wind_db`, `roof_db`, `tin_db`), `under_roof_db`, `in_car_db`, the low-pass, the eases, `open_vehicles`, `thunder` (the file by distance, level, low-pass, voices); the file's `about` says each | `core/weather_sound.gd` (WS6, Iteration 311) |
| `lightning.json` | `cell` (metres) and `tick` (seconds of the trains' shared clock) that strikes are worked out in, `most_a_second` (never more flashes in any second), `see` (metres within which a strike is handed to the look, `core/bolt_look.gd`), `cloud_base`; the file's `about` says each | `core/lightning.gd` (WS7) |

Clear's cloud is `looks/sky.json`'s own `clouds`.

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
