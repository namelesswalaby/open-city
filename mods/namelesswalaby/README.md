# namelesswalaby Radio (91.7)

A station of original music by namelesswalaby, who owns and steers Open City: three of his
own recordings (Verisimilitude, Emergent Properties, Dusty Roads), shuffled.

**These songs are not under the game's MIT licence.** They are namelesswalaby's. They may be
shared as part of Open City, credited to namelesswalaby. For any other use (selling, remixing,
using them somewhere else), ask the artist.

The station is a mod of its own, so the base game keeps only music made for it
(`mods/base/radio/README.md`). Take this folder out of `mods/` to remove the station.

## The files

- `verisimilitude.ogg` is Ogg Vorbis (256 kbit/s asked for) made from the 32-bit float bounce.
  The two `.mp3` files are the bounces' own audio, copied without coding them again.
  None of the three carries a tag.
- The audio is not levelled or processed. The masters peak near -5.5 dBFS and sit at
  -15.8, -20.5 and -24.9 LUFS, so the two quieter ones are trimmed up 4.5 dB in
  `station.json` (`gain_db`), which leaves every peak under -1 dBFS as played. Dusty Roads
  still plays about 4.5 LU under the others: more trim would take its peaks over.
- To add a song: put the file in `radio/namelesswalaby_radio/` and a line in `station.json`.
