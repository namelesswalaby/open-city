# Credits: who made what is in Open City

Open City is published by **namelesswalaby** under the MIT licence ([LICENSE](../LICENSE)).
Everything below was made for this game, and nearly all of it by a script in this repository
that anyone can run again. Nothing comes from an asset pack, a sound library or another game,
and the game never reads another game's files.

The game was directed by walaby and built with Claude (Anthropic's AI model) on two machines;
[DEVLOG.md](../DEVLOG.md) records who wrote each part and when.

## Code

- The game: `core/`, `mods/`, `tools/`. MIT, as [LICENSE](../LICENSE).
- The engine: [Godot](https://godotengine.org/) 4.7, MIT, by Juan Linietsky, Ariel Manzur and
  the Godot contributors. It is not in this repository; a build made by `tools/pack.ps1` carries
  its licence beside it (`licences/`).

## Models

- Every model in `mods/base/models/` is built in Blender by the scripts in [art/](../art/README.md)
  (`python3 art/build.py <name>`), from measurements written in those scripts. The pictures of
  each in `art/data/` are drawn by the same build. MIT.
- Blender is the tool, not a part of the game: nothing of Blender's is shipped.

## Pictures

- `docs/pictures/` holds screenshots of the game itself, showing the game alone (no desktop,
  no window frame). MIT.
- The menu font is drawn for the game glyph by glyph: `mods/base/ui/pixel_font.json`. MIT.

## Sound

- Every sound effect in `mods/base/sounds/` is synthesised by a script: `tools/make_sounds.py`
  (weapons, hits, the body), `tools/make_car_sounds.py` (cars), and the other `tools/make_*_sound*.py`
  (boats, trains, the mill, the skateboard, the homes). They are stand-ins, meant to be swapped
  for recordings: [docs/sounds.md](sounds.md) lists each file, what made it and its level, and
  `mods/base/sounds/README.txt` says how to swap one. MIT.

## Music and the radio

- The music on Claude Radio (103.5) is written as tables of notes in `tools/make_claude_radio*.py`
  and synthesised by them. MIT.
- The voices are made by [Piper](https://github.com/rhasspy/piper), a speech program run on the
  machine that makes the files (Piper itself is not shipped):
  - the host, and the notice on the example mod's station (`mods/example/radio/open_frequency/`):
    Piper's `en_US-norman-medium`, trained on public-domain LibriVox recordings, made a robot's;
    its licence and where it was read are in `tools/radio_talk/claude.json`;
  - Claudia, in the stories between songs: Piper's `en_US-ljspeech-high`, trained on the
    public-domain LJ Speech recordings (Linda Johnson reading for LibriVox);
    [tools/radio_talk/README.md](../tools/radio_talk/README.md) has its credit and licence.
  The words they speak are written for the game (`tools/radio_talk/stories/`,
  `mods/base/radio/claude_radio/host_script.txt`).
- No voice built into macOS or Windows is used anywhere, and no recording of a real person.

## Found something that is not ours?

Open an issue on GitHub saying which file. It will be taken out or replaced.
