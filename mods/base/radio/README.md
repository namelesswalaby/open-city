# Radio stations

Each folder here is a station. Cars play them (`,` and `.` or the mouse wheel turn the
dial while you drive). Any mod can add stations the same way: `<your mod>/radio/<station>/`.

Three stations come with the game, and nothing in them is anyone else's recording:

- `low_tide` and `grid_99` are stand-ins made by formula (`python tools/make_radio.py`).
  Replace them.
- `claude_radio` (Claude Radio, 103.5) is half an hour that goes round: ten written pieces
  and a host between them (`python tools/make_claude_radio.py`; the songs are tables in that
  file, and it says how to add one). The host's words are in `claude_radio/host_script.txt`.
  **His voice is a stand-in**, this computer's built-in speech voice: record the lines
  yourself (that file says where to put them), or check that voice's licence, before any
  release.

## The quickest way to make a station

1. Make a folder here, for example `my_station/`.
2. Put audio files in it: `.ogg`, `.wav` or `.mp3`.

That is a station. It is named after the folder, the tracks play in file-name order, and
each is titled after its file name.

## station.json (optional)

Put this in the folder to name things and choose the order:

```json
{
  "name": "Low Tide 88",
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
