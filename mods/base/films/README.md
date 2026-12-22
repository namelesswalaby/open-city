# films/: a film for a cinema

A file here is one short film (item 796): pictures shown one after another on a cinema's screen, a caption under
each, and a sound from the first. A cinema (`mods/base/cinemas/`) names it as `<mod>:<file>`. Read by
`mods/base/scripts/cinema.gd`, which reads the pictures and the sound straight from their files: nothing is
imported, so a modder's film is this file and a folder of PNGs beside it. The base game's, "The Last Bus", is
drawn and scored by `tools/make_film.py`.

## Every key

| key | unit | base | what it does |
|---|---|---|---|
| `title` | text | "The Last Bus" | the film's name, said at the booth |
| `folder` | folder | "last_bus" | the pictures' and the sound's folder, beside this file |
| `sound` | file | "score.wav" | a .wav or .ogg played from the screen from the first shot (leave it out for a silent film) |
| `shots` | list | six | the shots in order, each with `picture`, `secs` and `caption` |
| `picture` | file | "shot_1.png" | a PNG in the folder, drawn 16:9 |
| `secs` | seconds | 4.0 | how long it is on the screen |
| `caption` | text | "Every night, the last bus." | written under it |

## In a mod

`mods/<mod>/films/my_film.json`, with `"folder": "my_film"` and `mods/<mod>/films/my_film/*.png`, and a cinema
file with `"film": "<mod>:my_film"`. A file of the same name as the base game's replaces it; a picture of the
same name in your mod's folder replaces the base game's picture.

    {"title": "My Film", "folder": "my_film", "sound": "theme.ogg",
     "shots": [{"picture": "a.png", "secs": 5.0, "caption": "It was raining."},
               {"picture": "b.png", "secs": 3.0, "caption": ""}]}
