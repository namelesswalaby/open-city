# Earthworks: the land cut, filled or set to a level over an area

A map's `earthworks` list (beside `heights` and `waters` in `maps/<map>.json`) shapes the land over
an area: a quarry's pit, a cutting, a level yard (Windows 84, Part 1; the Mac's half, Iteration 239).
`core/earthworks.gd` reads it and shapes the land; `tools/check_earth.py` checks a map's earthworks
against its ways and waters; `-- --host --earth` is the game's check. On the base game's region map
these are `old_pit` and `stanehollow_quarry`. Places are [x, z] metres on the map, heights metres.

## How the land is shaped

1. Start from the land as made, a block's patches and roll included.
2. Each level in the order written: d is how far inside its line a point is, t = smoothstep(0,
   `face`, d) (0 outside); "cut" lowers the land to `y` (never raises it), "fill" raises it to `y`
   (never lowers it), "set" puts it at `y` either way, each by t.
3. Lines may touch: where two run together their faces add up into one.
4. Each ramp after the levels: within half its `width` of its run the land is the run's own height;
   back to the levels' height 2 m further out.
5. Ways go last, on the shaped land.
6. `bare`: inside the first level's line there is no roll, and no field, hedge, wood or tree by rule.
7. Plain arithmetic on the map's numbers, so every machine makes the same land.

## Every key

The default is what the game uses when the key is left out. `tools/mod_docs.py` fails if a key the
game reads is missing here, or a row names a key nothing reads.

| key | unit | default | what it does |
|---|---|---|---|
| `name` | text | "earthwork N" | what logs and checks call it |
| `face` | metres | 3.0 (at least 0.1) | how far a level's edge takes to go from the land to its own height |
| `bare` | true/false | false | rule 6 above |
| `kind` | "pit" or "works" | "pit" | read only by `tools/check_earth.py`: "works" marks an earthwork beside a structure (Damhead's dam outlet and rowing bank), not a pit: its levels may lie side by side instead of nesting (E1), its own `ways` may cross it (E2), and E3 judges only where a level meets open land |
| `color` | colour | "" (none) | the ground's colour of a square whose middle is inside the first line |
| `face_color` | colour | "" | for where the ground is steeper than 50 degrees (read and kept; not drawn yet) |
| `levels` | list of records | [] | in the order written |
| `levels.y` | metres | required | the level's height |
| `levels.how` | "cut", "fill" or "set" | "cut" | rule 2 above |
| `levels.line` | list of [x, z] | required, 3 places or more | closed: the last place is not the first again |
| `ramps` | list of records | [] | a way down into it |
| `ramps.width` | metres | 8.0 (at least 1) | across |
| `ramps.run` | list of [x, z, y] | required, 2 places or more | straight between them |
| `ways` | way names | [] | the earthwork's own ways (its track in), which `tools/check_earth.py` lets come near it |
| `station` | record | none | a level bench kept for a metro station (the quarry's); only `tools/check_earth.py` reads it |
| `station.y` | metres | required | the bench's height: the levels must shape the land to it, to 0.05 m, all along `run` |
| `station.run` | two [x, z] | required | the platform's line, 120 m or more long, 5 m or more from every deeper level's line and ramp |
| `station.mouth` | [x, z] | required | the way in, within 15 m of the first line and nearer the run's first place |

A level with fewer than 3 places, no `y`, or a `how` that is not one of the three is left out, and
the game says so in its log.

## A worked example

A level yard set into a hillside at 40 m, with a ramp up from the road, in your map's file:

    "earthworks": [
      { "name": "hill_yard", "face": 4.0, "bare": true, "color": "#7a7468",
        "levels": [ { "y": 40.0, "how": "set",
                      "line": [[1000, 2000], [1080, 2000], [1080, 2060], [1000, 2060]] } ],
        "ramps":  [ { "width": 8.0, "run": [[1040, 2100, 36.0], [1040, 2060, 40.0]] } ],
        "ways": [] } ]

Then `python3 tools/check_earth.py` checks it against the map's ways and waters.
