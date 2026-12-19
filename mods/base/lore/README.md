# Lore

The history of a map, as data: who built what, when, and why a road bends where it does.
Each file here is one map's lore; `city.json` is the base map's (`base:region`), and
`city.md` is the same story as a page to read. `streets.json` takes the same city down to its
neighbourhoods ("Neighbourhoods", below); its page is the second half of `city.md`.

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
| `city` | `name`, `people_say` (the short name), `founded`, `story`, `now` (lines about the city today, for the radio, posters and people to say) |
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

## Neighbourhoods: the history street by street (`streets.json`)

A district is too big a thing to build a house from. A **neighbourhood** is the part of a district,
a swallowed village or a town that one builder laid out in one go: a mill owner's rows, a field's
grid, a council's estate. It is the scale the building codes and the map's fill work at
(`docs/building_codes.md`, to come; DEVLOG, Windows 156).

The base map's are in `streets.json`, a file with `"adds": true`, so the game reads it into
`city.json`'s lore like any mod's line. **Nothing in the game reads the neighbourhoods yet.** A tool
reads `city.json` first and then every `"adds"` file for the same map, in mod order, by the rule
above (an entry with the same `id` is written over, a new one is added).

| key | what it holds |
|---|---|
| `builder_kinds` | who builds: `id`, `name`, `what` (one line: how that kind of builder builds). A code may be written for a kind |
| `plans` | the kinds of layout: `id`, `name`, `what` |
| `survivals` | the ways an older building stays under a newer rule: `id`, `name`, `what` |
| `neighborhoods` (the old spelling `neighbourhoods` is still read) | the list below, **within each place in the order they were built** |

One neighbourhood:

| key | what it holds |
|---|---|
| `id`, `name` | its id (no district's, and no other neighbourhood's) and what people call it |
| `in` | the id of the district, village or town it is part of |
| `side` | where in that place: `n`, `ne`, `e`, `se`, `s`, `sw`, `w`, `nw`, `middle` or `all` |
| `by` | what it lies against, as ids the lore already has: a road's `way`, a water's `id`, a gate's `id`, a landmark's `place`, a village's `id`. May be empty |
| `built` | `[from, to]`, the years it went up |
| `era` | the era `built[0]` falls in (before the first era counts as the first) |
| `builder` | `kind` (one of `builder_kinds`) and `name` (who, in words) |
| `plan` | one of `plans` |
| `homes` | what was built, houses and businesses both: floors, materials, the lot. One line, no full stop |
| `tore_down` | what it replaced, or `"nothing"` and what the ground was |
| `survives` | at least one: `what`, `from` (the era the thing dates from; it may be older than the neighbourhood, or a later addition to it), `as` (one of `survivals`), `why` |
| `civic` | its public places: `kind`, `name`, `built` (a year), and optionally `story` and `place` (a landmark's `place`, when the map already has it). Kinds in use: `school`, `library`, `chapel`, `church`, `hall`, `institute`, `market`, `baths`, `museum`, `tv_station`, `clinic`, `cemetery`, `park`, `stadium`, `station`, `police`, `court`, `town_hall`, `prison`; a mod may use others |
| `shops` | where the shops are and what they sell, in a sentence or two. "None" is an answer |
| `oddities` | at least one: `what` you see and `why` it is so |
| `story` | one to three sentences, to be read out |

**The rules a neighbourhood keeps** (a check holds the base file to them; the same go for a mod's):

1. Every district, village and town has at least one, and each `in` names one of them.
2. In one place they come in the order of `built[0]`; `built` is within 1700 and the lore's `now`.
3. `era`, `builder.kind`, `plan`, `survives[].as` and `survives[].from` are ids that exist; every `by`
   and every civic `place` is an id the lore has.
4. Something survives in every one, with a reason; something is odd in every one, with a reason.
   A place with no reason for the way it looks has not been thought about yet.
5. Every name is made up: no real place's, no other game's.

**Adding one from a mod** is a file of the same form with only what is new:

    { "map": "base:region", "adds": true, "neighborhoods": [
      { "id": "tanners_yard", "name": "Tanners' Yard", "in": "industry", "side": "n", "by": ["main"],
        "built": [1866, 1879], "era": "rail", "builder": { "kind": "company", "name": "a tannery" },
        "plan": "terrace_rows", "homes": "...", "tore_down": "nothing", "survives": [ ... ],
        "civic": [], "shops": "...", "oddities": [ ... ], "story": "..." } ] }

A new kind of builder, plan or survival is added the same way, under its list, and can then be used.
To change one line of an existing neighbourhood, give its `id` and that key alone.
