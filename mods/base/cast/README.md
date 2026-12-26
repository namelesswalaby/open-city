# cast/: named people with a week of their own

A file here names people and says where they are, hour by hour. Read by `mods/base/scripts/cast.gd` (the
host puts them out when a player is near) and `core/people.gd` (their name and job, on every machine).
Checked by `tools/nw_festival.gd`. The rule `base:pedestrians` at 0 leaves everybody at home.

`"people"`: an id for each (`"marge_counter"`), with

| key | what it is |
|---|---|
| `name`, `job` | as their card and their talk box say it |
| `body` | `"man"` or `"woman"`: which of the drawn bodies they get (left out: either) |
| `npc` | the npcs/ file they are made from (`base:pedestrian`) |
| `nerve`, `temper`, `colors` | their own, if they should not be drawn by lot |
| `home` | the square they live in, for people reading the file |
| `routine` | a list: the **first** entry that holds now is where they are. None holds: they are at home |

An entry of a routine: `hours` [from, until]; `days` (`["friday", "saturday"]`); `event` or `not_event` (an
`events/` file that is on, or is not); `at`, a list of [x, z] places on the map, one to stand at or more to
walk round; `face` in degrees (0 south, 90 east); `doing`, the words on their card; `under`, how many metres
over the land to look for the floor from (2.2; more for a high deck).

What they say is in `talk/`: a line with `"role": "cast:<id>"`. Give everybody at least one line with no other
condition, so they always answer.

`"crowds"`: people with no name for an event: `event`, `hours`, `role` (the talk role) and `places`, an entry
for each person.
