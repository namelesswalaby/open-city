# Lore

The history of a map, as data: who built what, when, and why a road bends where it does.
Each file here is one map's lore; `city.json` is the base map's (`base:region`), and
`city.md` is the same story as a page to read.

**What reads it** (`core/lore.gd`): the districts' and towns' names, on a card at the top of
the screen as you cross into one, and on the whole map (M). The host's lore is the one a game
uses: a guest is sent the host's names. Still to come (DEVLOG, Windows 57): the names on
signs, the radio's stories, a place's description. Until then this is the one place the names
are kept, so that the map's makers, the sign painters and the radio all say the same thing.

Every district the game has installed (`mods/<mod>/districts/`) needs an entry under
`districts` or `towns`, and every entry a district: `--lore` checks it.

## A mod's lore

A mod's lore file whose `"map"` is the base map's (`"base:region"`) replaces the base map's lore
whole; a file for another map is the lore of that map (`"map": "<mod>:<map file>"`). Change a name
here and everything that reads lore says the new one.

**One line of lore** from a mod: a file with `"adds": true` changes only what it names and keeps
the rest. In a list an entry with the same `id` (or `place`, `way`, `side`) has its keys written
over and a new one is added; `city` and `card` have their keys written over (`added` in
`core/lore.gd`; `mods/example/README.md` has one).

    { "map": "base:region", "adds": true, "districts": [{ "id": "college", "story": "..." }] }

## The form

Ids are the ones the map's own files use (`art/map/layout.json`, `maps/region.json`): an
era's, a district's, a way's name, a town's, a place's. Names are for people. Every
`story` is one to three sentences, written to be read out. Keys starting with `_` are notes.

| key | what it holds |
|---|---|
| `map` | the map this is the lore of |
| `now` | the year the game is set in |
| `city` | `name`, `people_say` (the short name), `founded`, `story` |
| `waters` | each river, canal and lake: `id`, `name`, `story` |
| `eras` | in order: `id`, `name`, `years` `[from, to]`, `story` |
| `roads` | each named way: `way` (its name in the map), `name`, `built` (a year, or `[from, to]`), `to` and `gate` for a road to a town, `story`, and `why_it_bends` (a list, one line a bend) |
| `gates` | the old ways out of the first town: `id`, `name`, `corner`, `story` |
| `ditches` | the old edge, side by side: `side`, `name`, `now` |
| `card` | optional, the name card's timings in seconds: `settle` (in a new district this long before its card shows), `show` (how long it stays up), `again_after` (before the same district's card may show again) |
| `districts` | `id`, `name`, `era`, `built_by`, `story`, and `"card": false` for a district named on the map but given no card |
| `villages` | places older than the city round them: `id`, `name`, `on` (a road), `swallowed` (year), `inside_ring`, `story` |
| `towns` | `id`, `name`, `on` (a road), `built_by`, `story` (a town is a district: it gets a card too) |
| `landmarks` | `place` (its name in the layout), `name`, `era`, `story` |
| `lines` | each railway of the map's `"lines"`: `id` (the line's name in the map), `name`, `built`, `kept` (optional), `story`, and `stations`: `id` (the station's name in the map), `name` (what the map says, the same as the station's `title` in the map: `python tools/check_lines.py` holds the two to it), `story` |
| `ferries` | each ferry route of `mods/<mod>/ferries/`: `id` (the route's `name`), `name`, `since` (a year), `story`, and `stops`: `id` (the stop's `name` in the route), `name` (its `title`), `story` |

A reader must ignore keys it does not know, so that a mod can add its own.
