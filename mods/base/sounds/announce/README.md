# The metro's spoken announcements

One `.wav` per ride and key, said after the platform's chime or inside the car
(`core/metro_voice.gd`, item 323):

    <ride>/arriving_<station>_<out|back>.wav   "The train to {to} is now arriving."  (platform, with the arrival chime)
    <ride>/stand_clear.wav                     "Please stand clear of the doors."    (platform, with the closing warning)
    <ride>/next_<station>.wav                  "The next station is {name}."         (inside, after leaving a stop)
    <ride>/this_<station>.wav                  "This is {name}."                     (inside, as the doors open)
    <ride>/terminates.wav                      "This train terminates here."         (inside, at the way's last station)

`announce.json` lists every key's words. The words themselves are data: `voice.spoken` in
`mods/base/lines/metro.json`.

- **Made by** `python3 tools/make_announcements.py`, in Claudia's Piper voice (the radio's own,
  `tools/radio_talk/claudia.json`; never a voice built into macOS or Windows). It speaks only what
  is missing or whose words changed. `python3 tools/make_announcements.py check` ends
  `ANNOUNCE: PASS` when every key has its file.
- **Swappable**: put your own recording (16-bit `.wav`) in place of any file, same name. The tool
  will not speak over a file whose words have not changed.
- **Missing a file?** The game plays the chime and shows the words alone, as it did before.
