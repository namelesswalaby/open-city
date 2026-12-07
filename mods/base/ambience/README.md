# The sound of each place

One file per place. Each gives the place a bed: one loop, played flat on the Foley bus (the
options' "Footsteps, city air"), at full level near the place, fading to silence at its reach, and
stopped beyond it. core/place_sound.gd reads these files and says every setting at its top.

```json
{
  "title": "The pub: talk and glasses through the walls",
  "at": {"blocks": ["base:stanehollow_pub"]},
  "sound": "sounds/place_pub.wav",
  "gain_db": -10.0,
  "full_within": 20.0,
  "reach": 60.0,
  "where": "above"
}
```

- `at`: `{"blocks": [...]}`, every square of the map holding one of those blocks (measured from the
  square's middle), or `{"stations": "metro"}`, every station of a line of that kind that lies under
  the land.
- `sound`: from your mod's root. To change only the sound, put a file of the same name in your own
  mod (`mods/<yours>/sounds/place_pub.wav`), or replace the stand-in here.
- `gain_db` at full; full within `full_within` metres of the nearest spot; silent at `reach`.
- `where`: `"above"` is heard only above the land (silent in a tunnel); `"under"` only under it.
- `ease_s` (optional, 0.5): how long a change of level takes.

A new place is a new file here. To silence one, a mod can give a file of the same name a
`"reach"` of 0. The check is `godot --headless --path . -- --host --placesound --map=base:region`.
