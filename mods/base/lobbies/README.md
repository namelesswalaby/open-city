# lobbies/: who is on each floor of an office building

An office lobby's board (item 793). A block scene puts a board node (`core/blocks/board.gd`) in its
lobby and sets the node's `directory` to the id of one of these files (`base:sample_offices`); the
board then lists the file's floors, top first as written, and says `closed` after a floor whose
hours do not hold the game's hour. The hour is the host's, so every machine shows the same board.
The lobby's lift (`core/blocks/lift.gd` with `on_call` on) answers a press at any hour.

## Every key

| key | unit | default | what it does |
|---|---|---|---|
| `title` | text | none | the board's first line, the building's name |
| `floors` | list | `[]` | the floors, top first, one record each |
| `floors.floor` | text | `""` | what the board calls the floor (`4`, `G`) |
| `floors.who` | list of text | `[]` | the names on that floor, in order |
| `floors.open` | `[from, until]`, hours | always open | the floor's hours, as a span in `hours/`; outside them the board says `closed` |

## A worked example

A mod's own building, `mods/mymod/lobbies/feed_exchange.json`:

    {
      "title": "Feed Exchange",
      "floors": [
        { "floor": "2", "who": ["Grain futures desk"], "open": [7, 15] },
        { "floor": "G", "who": ["Lobby"] }
      ]
    }

and in its block scene a board node with `directory` = `mymod:feed_exchange`.
