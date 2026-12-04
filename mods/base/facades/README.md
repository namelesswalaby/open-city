# Facades

A facade is how a building's walls and windows are drawn. Each file here is one facade;
its id is `<mod>:<file name>`, for example `base:brick`. Nothing here is a picture: the
wall pattern and the windows are worked out by the one material every building shares,
from the numbers in the file. So a new facade is a new file, and costs nothing to draw.

A building wears the facade its block file names (`"facade": "base:brick"`); or one of
the list its block offers (`"facades": ["base:brick", "base:boards"]`, beside
`"buildings"`); or, with neither, one of those whose `suits` covers its height. The
choice is always the same for the same building, on every player's machine.
`"facade": "none"` gives the plain default: painted wall, cross-barred windows.

Every field is optional.

| field | what it does | default |
|---|---|---|
| `name` | for people | |
| `pattern` | the wall: `plain`, `brick` (courses, staggered), `boards` (level, lapped), `ribs` (upright stripes, half light and half dark: sheet metal, planks), `panels` (a grid; follows the bays and floors on a windowed wall) | `plain` |
| `pattern_size` | `[length, height]` of one brick, board, rib or panel, in metres | `[0.7, 0.26]` |
| `pattern_strength` | how much darker the joints are than the wall, 0 to 0.9 | `0.25` |
| `window.width` | of one bay, 0.05 to 1. At 1 the windows join into a ribbon | `0.52` |
| `window.height` | of one floor | `0.46` |
| `window.sill` | how far up the floor the window starts, as a share of the floor | `0.34` |
| `window.bars` | glazing bars: `none`, `cross`, `upright`, `level`, `frame`, `grid` | `cross` |
| `window.ledge` | a light ledge under each window | `true` |
| `band` | a light band at every floor line, this share of a floor thick | `0` |
| `base` | the ground floor's shade: 1 the same, 0.85 a little darker | `1` |
| `ground_windows` | windows on the ground floor | `true` |
| `lit` | share of windows lit at night, 0 to 1 | `0.45` |
| `glass` | the colour of the glass | a dark blue-grey |
| `floor_height`, `window_spacing` | metres per floor and per bay, unless the building says | `3.2`, `2.8` |
| `suits` | `{"height": [least, most]}`: offers itself to any building that tall whose block says nothing. Leave it out for a facade that is only worn when asked for | not offered |

Patterns are sized in metres and fade to their average shade far off, where a brick is
smaller than a dot of the picture, so walls do not sparkle in the distance.

There is room for 47 facades across all loaded mods. A building with `"windows": false`
wears its facade's wall pattern only. A building you can walk into wears the pattern on
its outside faces; its real door and window gaps are untouched.
