# gates/: somebody at every closed gate says why

Item 303 (walaby, 2026-12-08): where the map closes a place, nobody turns you back or takes your guns
without a word. Each gate here puts a guard by the gate while its block is built round a player
(`mods/base/scripts/gates.gd`, on the host; every guest sees the guard as anybody else). Talk to them
(`T`) and they say why the place is closed and what would change that: a pass, a job, an hour.
Their words replace a line from `talk/`.

| key | unit | example | what it does |
|---|---|---|---|
| `name` | text | "Wendwater Laboratories, main gate" | for people reading the file |
| `block` | block id | "base:wendwater_e1" | the block the gate is in (its scene in `blocks/`) |
| `at` | node path | "Buildings/Barrier1" | the node of the block's scene the guard stands by (on the first clear spot 2 to 8 m round it) |
| `guard` | kind id | "base:megacorp_staff" | who stands there (a file in `npcs/`) |
| `title` | text | "Gatekeeper {last}" | what the talk box calls them; `{first}` and `{last}` are their names |
| `why` | text | | said first: why the place is closed |
| `changes` | text | | said after: what would let you through |
| `hours` | [from, to] hours | [14, 16] | optional: between these hours of the clock (a pair past midnight wraps)... |
| `in_hours` | text | | ...this is said in place of both: the place is open, and on what terms |

A mod adds gates with a file of its own: `{ "gates": { "my_gate": { ... } } }`. A key that is already
here replaces this one's gate.

`python3 tools/check_gates.py` fails on a block scene with a barrier or a gatehouse that no gate names, a
gate without `why` or `changes`, or an `at` its block does not have. In the game:
`godot --headless --path . -- --host --gates=words` and `-- --host --gates=map --map=base:region`.
