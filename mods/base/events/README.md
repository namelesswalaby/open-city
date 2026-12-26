# events/: what comes round every week

A file here is one event: the day and hour it opens and closes, by the game's calendar (day 0 of a new
world is Saturday, June 1, 2030). The host decides and tells every guest. Read by `core/events.gd` and
`mods/base/scripts/events.gd`; checked by `tools/nw_festival.gd`.

| key | what it is |
|---|---|
| `name` | its name |
| `from`, `to` | `[day, hour]`: when it opens and closes, `["thursday", 8.0]`. A `to` earlier in the week than its `from` runs over the weekend |
| `things` | what the host puts out while it is on: `id` (a vehicle or prop), `at` [x, z] on the map, `yaw` in degrees, `color`, `over` (metres above the ground or the water it is dropped from). Taken away when the event is over and nobody is near. One a player goes off with stays theirs |

What depends on an event, all by its id (`base:tolvermill_festival` is this folder's file of that name):

- **Scenery**: in a block scene, put it under a node with `core/blocks/event.gd` and set `event`; `shown_when`
  false for what is there only while it is *not* on (a shutter). It waits while somebody is in its place.
- **People**: an entry of a `cast/` routine with `"event"` or `"not_event"` (`mods/base/cast/README.md`).
- **Talk**: a line of `talk/` with `"event"` or `"not_event"`.
- **A sound**: an `ambience/` place with `"event"`.
- **A river line**: a `river_lines/` file with `"event"`.
- **A script**: `Events.on(id)`, or the hooks `event_opened` and `event_closed` on the host.
