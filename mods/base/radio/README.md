# Radio stations

Each folder here is a station. Cars play them (`,` and `.` or the mouse wheel turn the
dial while you drive). Any mod can add stations the same way: `<your mod>/radio/<station>/`.

The stations a player can tune to come from two mods: ten in `mods/namelesswalaby/radio/`, each
one genre or mood ([what they play](../../namelesswalaby/README.md)), and the example mod's.

- `claude_radio` is **off the air** (`"off_air": true`) since 2026-12-23, "in favor for the remix
  tracks" (walaby). Its files stay here, and nothing plays them. What it was:

- `claude_radio` (Claude Radio, 103.5) was nearly two hours that go round: thirty-five written pieces
  and a host between them (`python tools/make_claude_radio.py` and `tools/make_claude_radio_set.py`;
  the songs are tables in those files). The host's words are in `claude_radio/host_script.txt`.
  **His voice is a computer's**: Piper speaking in a voice trained on public-domain
  LibriVox recordings, made a robot's (`tools/radio_talk/claude.json` has the voice, its
  licence and the robot's settings). Record the lines yourself to replace it (that file
  says where to put them).
  Now and then, in the place of one of his lines, a **story** (`story_NNN.ogg`): Claudia and
  Claude together telling a part of how the game was made, a minute or two, from the build log.
  Their words are `tools/radio_talk/stories/NNN.txt`, and `python3 tools/make_story.py` speaks
  them. Claudia's voice is Piper's `en_US-ljspeech-high`, trained on public-domain recordings
  (LJ Speech: Linda Johnson reading for LibriVox); `tools/radio_talk/README.md` has both voices'
  credits, their licences and where they were read.
  (Until 2026-12-06 Claudia had a talk station of her own, 107.3, and Claude answered it here.
  walaby merged them; the old rounds are in `tools/radio_talk/` and in git's history.)
- The example mod has the smallest station there can be, `mods/example/radio/open_frequency/`
  (Open Frequency, 88.1): one spoken notice and a `station.json`. Copy it to start your own.

## What drivers see

The driving HUD shows the station, track title and artist on separate lines.
Put the artist credit in each track's `by` field. An empty credit hides the row.
For a station badge, place a small square `logo.svg` beside `station.json`.
It appears at 26 HUD pixels, so use simple shapes. Without a badge the name
gets the space. Restart the game after changing the badge.

## The quickest way to make a station

1. Make a folder here, for example `my_station/`.
2. Put audio files in it: `.ogg`, `.wav` or `.mp3`.

That is a station. It is named after the folder, the tracks play in file-name order, and
each is titled after its file name.

## station.json (optional)

Put this in the folder to name things and choose the order:

```json
{
  "name": "My Station",
  "dial": 88.1,
  "about": "Slow evening music.",
  "order": "list",
  "gain_db": 0,
  "tracks": [
    { "file": "harbour_lights.ogg", "title": "Harbour Lights", "by": "the house machine", "gain_db": 0 },
    { "file": "slack_water.ogg", "title": "Slack Water", "by": "the house machine" }
  ]
}
```

- `name`: what the screen shows.
- `dial`: where the station sits on the dial. Stations are stepped through in this order.
- `order`: `"list"` plays the tracks as listed, round and round. `"shuffle"` plays them in
  a different order each time round (the same order on every player's machine).
- `gain_db`: trim for the whole station or for one track, in dB. Leave it out for 0.
- `kind`: `"music"` or `"hosts"` (talk), for the whole station or for one track: which of
  the options' two radio levels ("Radio music", "Radio hosts") it plays under. Left out,
  a track whose `by` is the station's own name counts as the host, and the rest as music.
- `off_air`: `true` keeps the station's files and takes it off the dial: no car, place or guide has it.
- `tracks`: leave the whole list out to play every audio file in the folder by name.
  Station idents, adverts and talk are just more tracks.

## How it behaves

- A station is a broadcast: it runs round the clock whether anyone is listening, so
  getting into a car drops you into the middle of a track, and everyone tuned to a
  station hears the same moment of it.
- Because of that, **every player needs the same files**. Joining a game already checks
  that both machines have the same mods, and that covers these.
- Nothing is resampled or processed on the way: what you put in the folder is what plays.

## Levels and formats

- The stand-in tracks are levelled to about -16 dBFS RMS with peaks under -1 dBFS. Master
  yours to something similar and the stations will sit at one loudness; or trim with
  `gain_db`.
- Stereo is fine and is kept: the radio of the car you are in is played as plain stereo.
- 44.1 or 48 kHz. `.ogg` is the best fit for long tracks: `.wav` files are read whole
  into memory when a station is first tuned to (on a background thread, so the game does
  not pause, but the station is silent until its files are in).
- Two mixer buses are made for this, and you can put your own effects on them:
  `Radio` (the car you are in) and `RadioOutside` (other cars' radios heard from the
  street: placed in the world, low-passed at 800 Hz and 4 dB down).
- Loudness on your own machine: start the game with `--radio-volume=-5` (dB; the default).

## Playing a station outside the game

Each station folder has a playlist in the station's own order (`claude_radio/claude_radio.m3u8`
and so on): open it in a player such as VLC. The `.ogg` files carry tags (title, artist, the
station as the album, the track number), written from `station.json` by
`python tools/radio_tags.py`. The game reads neither; run that tool again after you change a
station's list.
