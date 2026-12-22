# cinemas/: a picture house

A file here is one cinema (item 796, for Oxgate): when it shows its film, its booth, its seats, its screen and
what its audience says. Read by `mods/base/scripts/cinema.gd`. A place in the world names it (below). Every
place is in the place's own metres: its origin on the floor, -Z toward the screen. Times are seconds unless said.

## Every key

| key | unit | base | what it does |
|---|---|---|---|
| `film` | name | "base:last_bus" | a file in a mod's `films/` folder, as `<mod>:<file>` |
| `shows` | hours | [18.0, 20.5, 23.0] | when the film starts, on the game's 24-hour clock |
| `doors` | hours | 0.5 | how long before each show the booth sells and people come in |
| `price` | money | 8 | a ticket, from the purse (the economy's own gate: with money off, nothing moves) |
| `till` | store | "town" | where the money goes (`core/economy.gd`) |
| `booth` | [x, y, z] | [0, 0, 6.5] | where a ticket is bought |
| `booth_reach` | metres | 1.4 | how near the booth a player stands to be offered one |
| `door` | [x, y, z] | [-5, 0, 6] | where the audience comes in and goes out |
| `aisle` | metres | -4.0 | the x the audience walks up and down |
| `voice` | [x, y, z] | [0, 3.2, 4] | where the house's words are shown |
| `screen` | record | | the screen: `at` and `size` |
| `at` | [x, y, z] | [0, 2.9, -7.5] | the screen's middle |
| `size` | metres | [6.4, 3.6] | the screen's width and height |
| `room_at` | [x, y, z] | [0, 2, -1] | the auditorium's middle |
| `room` | [x, y, z] | [5.5, 2, 6.5] | its half size: a player stood in it while the film runs is in the way |
| `rows` | list | three rows of six | rows of seats, each with `from`, `count` and `step` |
| `from` | [x, y, z] | [-2.5, 0.45, -2] | a row's first seat (y the seat's top) |
| `count` | count | 6 | seats in the row |
| `step` | metres | 1.0 | between two seats, along +X |
| `audience` | count | 6 | people who come to each show (never more than the free seats) |
| `walk` | m/s | 1.4 | their walking pace |
| `away` | metres | 14 | a ticket holder who sat and goes this far from the room's middle before the end walked out |
| `scene_after` | seconds | 4 | stood in the room this long while the film runs: the audience says so |
| `fed_up_after` | seconds | 10 | and this long: they get up and leave, one a second |
| `lines` | record | | what the house says, each of the rows below (`%s` or `%d` filled as the row says) |
| `closed` | text | "Next show at %s." | while closed: the next show's hour |
| `open` | text | "Now showing: %s. ..." | the doors open: the film's title |
| `sold` | text | "One for %s. Sit anywhere." | a ticket bought: the film's title |
| `have` | text | "You've got a ticket. Go on in." | asked again with a ticket |
| `short` | text | "It's %s, and you're short." | the purse is short: the price |
| `starting` | text | "Lights down. Phones away." | the film starts |
| `no_ticket` | text | "Seat %d, where's your ticket?" | a player sits with no ticket: the seat |
| `scene` | text | "Down in front!" | a player stands in the way |
| `fed_up` | text | "Forget it, we're going." | the audience starts to leave |
| `walked_out` | text | "Seat %d walked out. Their loss." | a ticket holder walked out: the seat |
| `ended` | text | "That's the show. Mind the step." | the film ends |

## Placing one

A cinema is a Node3D in the group `cinema_places` with the metadata `cinema`, anywhere in the world (in
practice in a block's scene, `mods/base/blocks/*.tscn`):

    [node name="Cinema" type="Node3D" parent="." groups=["cinema_places"]]
    transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, -6)
    metadata/cinema = "test_cinema"

The script draws the seats, the screen, the booth and the audience there; the room's walls are the building's.
A second cinema is a second file here with its own `id`; one file may be placed many times (each place is its
own, keyed by where it stands).

## In a mod

A cinema of your own, `mods/<mod>/cinemas/late_show.json`, showing your film twice a night:

    {"id": "late_show", "film": "<mod>:my_film", "shows": [21.0, 23.5], "doors": 0.25, "price": 5,
     "audience": 10, "rows": [{"from": [-3.5, 0.45, -1.0], "count": 8, "step": 1.0}], ...}

and the rest of the keys as `test_cinema.json` has them.
