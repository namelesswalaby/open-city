# Drivers

Each file here is a kind of driver. Every traffic car is given one when it appears, so
the cars on a road do not all behave alike. Only the host uses these.

| field | what it does | default |
|---|---|---|
| `name` | for people | |
| `share` | how common: 2 is twice as common as 1, 0 never | `1` |
| `speed` | `[least, most]`: each car takes a number between them and drives at that many times the road's speed | `[1, 1]` |
| `corner` | times the usual speed through a junction (4.5 m/s) | `1` |
| `stop` | at a stop line: `full` comes to a halt, `roll` arrives at a crawl and goes straight on if the junction is clear and nobody is waiting | `full` |
| `pause` | `[least, most]` seconds a `full` driver stands at the line before going | `[0.5, 1]` |
| `gap` | how far ahead they look for the car in front: above 1 hangs back, below 1 tailgates | `1` |
| `temper` | `[least, most]`: each car takes a number between, 0 to 1. Hit by a player's vehicle, it turns on them with a chance of temper times the rage's `chance`, horn going, and drives at them to ram them back for `secs` times (0.5 + temper) seconds (item 298, mods/base/scripts/ambient.gd `_rammed`) | `[0, 0]` |
| `rage` | `{"chance", "secs", "speed", "from_speed", "gives_up"}`: what an angered driver does: the chance as above, how long, how fast (m/s), the least crash speed that counts, and the metres past which they give up | `{"chance": 0.9, "secs": 14, "speed": 16, "from_speed": 2, "gives_up": 90}` |
| `wet` | `{"speed", "gap"}`: shares of their speed (corners too) and of `gap` on a road wet through under the sky; a damp road takes part of each, a road under a deck none (the weather, Iteration 287, Part 7) | `{"speed": 0.85, "gap": 1.4}` |

The road's speed comes from the blocks either side of it (`"road_speed"` in a block
file, metres a second; the slower of the two; 9 if neither says, or the map's
`"road_speed"`). A vehicle file can set `"traffic_speed"` (0.9 for a slow van) and
`"traffic_share"` (how common it is in traffic).

Whatever the driver, cars at a junction's stop lines cross one at a time, in the order
they arrived, and nobody waits more than nine seconds.

## Who goes first

The map says which roads are main roads (`"main_roads"` in the map file: runs of
junctions, each with an optional `"speed"` and `"rank"`). From that the city works out
every junction (`city.line_at(a, b)`, `city.right_of_way(a, b)`):

- **A main road meets a lesser one:** the main road's traffic does not stop or slow to go
  straight on. The lesser road gets a broken give-way line. A driver there slows to a
  crawl and goes without standing if nothing is coming; otherwise waits for a gap of
  about three and a half seconds (25 seconds at most).
- **Equal roads meet** (two side streets, or two main roads): every lane gets a solid
  stop line and cars take turns, as above.
- **A road only bends or carries on:** no line, and nobody slows more than the bend needs.
- **Traffic lights** (`"traffic_lights"` in the map file; by default wherever three or
  more arms of a junction are main roads): a solid line and a light on a post for every
  road in. The host keeps one clock for the whole town: green one way, amber, a moment
  with every light red, then the other way (`city.light_for(a, b)` says what a lane is
  shown; `city.signal_times()` how long each lasts). A driver stops at the line on red.
  On amber a driver stops if slowing at 3 m/s/s is enough to, and otherwise carries on;
  the choice is kept until the car has stopped or crossed.
  On green it is as if there were no line: a car going straight on keeps its speed.
- **Turning across the oncoming lane** (traffic keeps right, so a left turn), where
  nothing makes the car stop anyway: it waits before the junction for oncoming traffic
  that is in the junction or within about three and a half seconds of it, for up to 12
  seconds. Two cars turning left from opposite ways do not wait for each other.

A car picks its next road before it reaches the junction. On a main road, carrying
straight on is three times as likely as each turning.
