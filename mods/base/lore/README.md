# Lore

The history of a map, as data: who built what, when, and why a road bends where it does.
Each file here is one map's lore; `city.json` is the base map's (`base:region`), and
`city.md` is the same story as a page to read.

**Nothing in the game reads these files yet.** DEVLOG, Windows 57, lists what will: a
district's name on the map and on the screen when you enter it, the names on signs, the
radio's stories, a place's description. Until then this is the one place the names are kept,
so that the map's makers, the sign painters and the radio all say the same thing.

Every name is made up for Open City. None is a real city's or any game's.

## A mod's lore

A mod's `lore/city.json` replaces the base map's lore whole; a file with another name is
the lore of that mod's own map (`"map": "<mod>:<map file>"`). Change a name here and
everything that reads lore says the new one.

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
| `districts` | `id`, `name`, `era`, `built_by`, `story` |
| `villages` | places older than the city round them: `id`, `name`, `on` (a road), `swallowed` (year), `inside_ring`, `story` |
| `towns` | `id`, `name`, `on` (a road), `built_by`, `story` |
| `landmarks` | `place` (its name in the layout), `name`, `era`, `story` |

A reader must ignore keys it does not know, so that a mod can add its own.
