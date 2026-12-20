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

# Riff Machine (98.3), and the music on the metro's platforms

A second station in this mod: metal and rock **generated with Suno** from guitar riffs
namelesswalaby wrote (Source Riff, Family Name, I Almost Lost, Come Through the Dry Ground,
Came Up Wrong), shuffled. The riffs are his; the performances, voices and words are the
machine's. A sixth piece made the same way, Laid-back Lounge, is not on the dial: it plays
quietly on every metro platform under the land (`ambience/platform_music.json`, the same
kind of file as the base game's places in `mods/base/ambience/`).

The note on the licence above holds for these six as well.

- The files are the downloads' own audio, copied without coding it again, with every tag
  and the cover picture taken out.
- Five of the six sit at -14.8 to -16.0 LUFS. Family Name came at -11.5 LUFS with decoded
  peaks 0.6 dB over full scale, so it is trimmed down 3.5 dB in `station.json`.
- The platform's music plays at -16 dB under the Ambience level, at full within 25 m of a
  platform's middle and gone at 70 m, the same reach as the hall's own hum.

# Steel & Dust (94.5), and the music in the pub

A third station, made the same way as Riff Machine: two country instrumentals generated
with Suno from namelesswalaby's riffs (Low-B Shuffle, Pedal Steel Shuffle), shuffled. A
bossa nova made the same way, A Little Wild Friend, plays quietly at Stanehollow's pub
(`ambience/pub_music.json`), under the base game's talk and glasses. The licence note at
the top holds for these three as well.

- The audio is copied without coding it again, tags and cover picture taken out.
- The two shuffles came at -13.1 and -11.1 LUFS with peaks just over full scale, so they
  are trimmed down 2 and 4 dB in `station.json`, to about -15 LUFS. The bossa nova is
  -15.7 LUFS and plays at -16 dB under the Ambience level, full within 20 m of the pub
  and gone at 60 m, the same reach as the pub's own sound.

# Low Light (100.7), and more for the other two

A fourth station, made the same way: electronic, trip hop and a bossa nova (Smoke Town,
Uneasy Brew, Longing for Pistachios, Spy-film Tension, Spy Film Noir, Rio Afternoon),
shuffled. Riff Machine gains That First Fall, Measured Rise and Neon Shadows (industrial);
Steel & Dust gains Dus Counterline, Western Lead Guitar, Coffee Shop Country and Kangaroo,
Slow Down. The licence note at the top holds for these thirteen as well.

- The audio is copied without coding it again, tags and cover picture taken out.
- All thirteen came at -13.9 to -16.2 LUFS with peaks under -2 dBFS, so only Uneasy Brew
  is trimmed (down 1 dB).

# Bossa Azul (89.9)

A fifth station, for the bossa nova: Rio Afternoon (moved here from Low Light) and A Little
Wild Friend, which still plays at Stanehollow's pub as well (the same file, kept twice:
once in `sounds/` for the pub, once in the station's folder). More is one file and one
line each.

# The platform and the pub play Bossa Azul

Bossa Azul holds three songs now: Laid-back Lounge joined it. The metro's platforms and
Stanehollow's pub no longer loop one song each: `ambience/platform_music.json` and
`ambience/pub_music.json` name the station (`"station": "namelesswalaby:bossa_azul"`), and
the place plays the station's broadcast, the same song at the same moment as a car tuned
to 89.9. The `sounds/` folder is gone: every song is in its station's folder, once. Any
mod's place can name any station the same way.

# Current rotation

See the [recording catalogue](../../docs/music/recordings.md) for the individual files and the
[five artist profiles](../../docs/music/README.md) for their stories and working credits.
The table below supersedes the earlier track lists. Times are rounded once per rotation.
Uneasy Brew now plays on Steel & Dust. Smoke Town uses the original file rounded_sub_bass.mp3.

| FM | Station | Tracks | Duration |
|---|---|---:|---:|
| 89.9 | Bossa Azul | 5 | 16:56 |
| 90.7 | Small Hours | 3 | 9:20 |
| 91.7 | namelesswalaby Radio | 3 | 14:54 |
| 92.9 | Yard Echo | 4 | 14:56 |
| 94.5 | Steel & Dust | 8 | 27:08 |
| 95.7 | Blue Current | 2 | 7:41 |
| 98.3 | Riff Machine | 10 | 36:22 |
| 100.7 | Low Light | 7 | 26:16 |
| 101.9 | Breakline | 4 | 12:51 |
| 105.9 | After Five | 9 | 30:47 |

After Five absorbed Brass Circuit's Hallucinated Horns. Pulse Width is off the dial.
Its playlist and STATIC's Still Got Spring chiptune demo are preserved together in
`off_air/pulse_width/`. To bring it back, move that folder into `radio/` after
checking that 107.3 is free.

## Credits

Claude wrote the original Claude Radio compositions. The new arrangements were
made in Suno. The original programme remains intact on 103.5. In the game,
Polyester plays math rock on Seven. The Andy's are an android band whose
Low Light tracks are Smoke Town and Sodium Lights. Downtime, a computer in a
steel cabinet that makes music and a light show in its spare cycles, plays Idle
Process here and on 103.5. STATIC plays
Fries in the Bag (It's Over) and the Breakline Jungle Mix of Longing for Pistachios.
Onomatopoeia plays Already Started, Five Is Plenty and Round Again (Not Really).
Harbor Lights reworks Harbour Lights and Hallucinated Horns reworks Hallucinated
Horn Section. The recordings are separate from the game's MIT licence.
