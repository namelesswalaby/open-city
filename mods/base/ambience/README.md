# The sound of each place

One file per place. Each gives the place a bed: one loop, played flat on the Ambience bus (the
options' "Ambience"), at full level near the place, fading to silence at its reach, and
stopped beyond it. core/place_sound.gd reads these files and says every setting at its top.

## Every key

The default is what the game uses when a place's file leaves the key out. `tools/mod_docs.py` fails
if a key the game reads is missing here, or a row names a key nothing reads.

| key | unit | default | what it does |
|---|---|---|---|
| `title` | text | the file's name | what logs and checks call it |
| `at` | record | {} (nowhere) | where the place is: one of the two below |
| `at.blocks` | block ids | [] | every square of the map holding one of these blocks (measured from the square's middle) |
| `at.stations` | line kind | - | every station under the land of a line of this kind (`"metro"`) |
| `sound` | file, from the mod's root | "" (silent) | the loop; a mod's file of the same name wins (`mods/<yours>/sounds/place_pub.wav`) |
| `station` | a radio station's id, `"mod:folder"` | - | in place of `sound`: the place plays that station's broadcast, the same song at the same moment as a car tuned to it (`mods/namelesswalaby/ambience/pub_music.json`) |
| `gain_db` | dB | -6.0 | the level at full |
| `full_within` | metres | 30 | at full level within this of the nearest spot ... |
| `reach` | metres | 90 | ... fading to silence here, stopped beyond; 0 silences the place |
| `where` | "above" or "under" | "above" | heard only above the land (silent in a tunnel), or only under it |
| `ease_s` | seconds | 0.5 | how long a change of level takes |

## In a mod

A new place is a new file here. The pub's, `mods/base/ambience/pub.json`:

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

To silence one, a mod can give a file of the same name a
`"reach"` of 0. The check is `godot --headless --path . -- --host --placesound --map=base:region`.
