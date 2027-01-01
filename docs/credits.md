# Credits: who made what is in Open City

Open City is published by **namelesswalaby** under the MIT licence ([LICENSE](../LICENSE)).
Everything below was made for this game, and nearly all of it by a script in this repository
that anyone can run again, with two exceptions: the foley sounds listed under [Sound](#sound),
which OpenAI Sound made for this game, and four of people's [moves](#moves), which
come from two CC0 packs. Nothing else comes from an asset pack, a sound library or another game, and the game never reads another game's files.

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

## Moves

- How people walk, talk, hold a call and fold their arms (`mods/base/animations/`) is taken from
  [Quaternius](https://quaternius.com/)'s Universal Animation Library and Universal Animation Library 2, the free
  Standard editions, both CC0 1.0. `tools/move_from_glb.py` turned them into the game's own files; the packs
  themselves are not in this repository. Which file is from which move: `mods/base/animations/README.md`.
  Everything else people do is worked out in the code. MIT.

## Pictures

- `docs/pictures/` holds screenshots of the game itself, showing the game alone (no desktop,
  no window frame). MIT.
- The menu font is drawn for the game glyph by glyph: `mods/base/ui/pixel_font.json`. MIT.

## Sound

- Every sound effect in `mods/base/sounds/`, but for the recordings below, is synthesised by a script: `tools/make_sounds.py`
  (weapons, hits, the body), `tools/make_car_sounds.py` (cars), and the other `tools/make_*_sound*.py`
  (boats, trains, the mill, the skateboard, the homes). They are stand-ins, meant to be swapped
  for recordings: [docs/sounds.md](sounds.md) lists each file, what made it and its level, and
  `mods/base/sounds/README.txt` says how to swap one. MIT.
- The grunt, heartbeat, crashes, glass, punch, splash and 19 footsteps are synthesised by
  `tools/make_codex_foley.py`. The `synthesised` list in `mods/base/sounds/recordings.json` names each one.
- Foley made for this game with OpenAI Sound at walaby's request, used whole.
  Under the project's own licence, MIT. Nothing in
  `mods/base/sounds/` is cut from anyone else's recording. `mods/base/sounds/recordings.json` lists each file:
<!-- recordings: written by python3 tools/sound_files.py --write; do not edit by hand -->
  - Astra (OpenAI Sound), at walaby's request, "Open City foley set of 2026-12-26", the project's own: `mods/base/sounds/aero_engine.wav`, `mods/base/sounds/armored_diesel.wav`, `mods/base/sounds/bat.wav`, `mods/base/sounds/bodyfall/bodyfall_hard_1.wav`, `mods/base/sounds/bodyfall/bodyfall_hard_2.wav`, `mods/base/sounds/bodyfall/bodyfall_hard_3.wav`, `mods/base/sounds/bodyfall/bodyfall_metal_1.wav`, `mods/base/sounds/bodyfall/bodyfall_metal_2.wav`, `mods/base/sounds/bodyfall/bodyfall_metal_3.wav`, `mods/base/sounds/bodyfall/bodyfall_soft_1.wav`, `mods/base/sounds/bodyfall/bodyfall_soft_2.wav`, `mods/base/sounds/bodyfall/bodyfall_soft_3.wav`, `mods/base/sounds/borg_v8.wav`, `mods/base/sounds/branches/branches_stone_1.wav`, `mods/base/sounds/branches/branches_stone_2.wav`, `mods/base/sounds/branches/branches_stone_3.wav`, `mods/base/sounds/branches/branches_wood_1.wav`, `mods/base/sounds/branches/branches_wood_2.wav`, `mods/base/sounds/branches/branches_wood_3.wav`, `mods/base/sounds/car_door_close.wav`, `mods/base/sounds/car_door_open.wav`, `mods/base/sounds/door_close.wav`, `mods/base/sounds/door_locked.wav`, `mods/base/sounds/door_open.wav`, `mods/base/sounds/engine.wav`, `mods/base/sounds/engine_start.wav`, `mods/base/sounds/fire.wav`, `mods/base/sounds/horn.wav`, `mods/base/sounds/impacts/impact_asphalt_1.wav`, `mods/base/sounds/impacts/impact_asphalt_2.wav`, `mods/base/sounds/impacts/impact_asphalt_3.wav`, `mods/base/sounds/impacts/impact_body_1.wav`, `mods/base/sounds/impacts/impact_body_2.wav`, `mods/base/sounds/impacts/impact_body_3.wav`, `mods/base/sounds/impacts/impact_car_1.wav`, `mods/base/sounds/impacts/impact_car_2.wav`, `mods/base/sounds/impacts/impact_car_3.wav`, `mods/base/sounds/impacts/impact_glass_1.wav`, `mods/base/sounds/impacts/impact_glass_2.wav`, `mods/base/sounds/impacts/impact_glass_3.wav`, `mods/base/sounds/impacts/impact_grass_1.wav`, `mods/base/sounds/impacts/impact_grass_2.wav`, `mods/base/sounds/impacts/impact_grass_3.wav`, `mods/base/sounds/impacts/impact_gravel_1.wav`, `mods/base/sounds/impacts/impact_gravel_2.wav`, `mods/base/sounds/impacts/impact_gravel_3.wav`, `mods/base/sounds/impacts/impact_metal_1.wav`, `mods/base/sounds/impacts/impact_metal_2.wav`, `mods/base/sounds/impacts/impact_metal_3.wav`, `mods/base/sounds/impacts/impact_pavement_1.wav`, `mods/base/sounds/impacts/impact_pavement_2.wav`, `mods/base/sounds/impacts/impact_pavement_3.wav`, `mods/base/sounds/impacts/impact_stone_1.wav`, `mods/base/sounds/impacts/impact_stone_2.wav`, `mods/base/sounds/impacts/impact_stone_3.wav`, `mods/base/sounds/impacts/impact_tiles_1.wav`, `mods/base/sounds/impacts/impact_tiles_2.wav`, `mods/base/sounds/impacts/impact_tiles_3.wav`, `mods/base/sounds/impacts/impact_water_1.wav`, `mods/base/sounds/impacts/impact_water_2.wav`, `mods/base/sounds/impacts/impact_water_3.wav`, `mods/base/sounds/impacts/impact_wood_1.wav`, `mods/base/sounds/impacts/impact_wood_2.wav`, `mods/base/sounds/impacts/impact_wood_3.wav`, `mods/base/sounds/impacts/ricochet_1.wav`, `mods/base/sounds/impacts/ricochet_2.wav`, `mods/base/sounds/impacts/ricochet_3.wav`, `mods/base/sounds/inboard_v8.wav`, `mods/base/sounds/jet_engine.wav`, `mods/base/sounds/knife.wav`, `mods/base/sounds/land.wav`, `mods/base/sounds/outboard.ogg`, `mods/base/sounds/place_chapel.wav`, `mods/base/sounds/place_farm.wav`, `mods/base/sounds/place_metro.wav`, `mods/base/sounds/place_mill.wav`, `mods/base/sounds/place_pub.wav`, `mods/base/sounds/place_quarry.wav`, `mods/base/sounds/place_river_wharf.wav`, `mods/base/sounds/police_v8.wav`, `mods/base/sounds/power_fist.wav`, `mods/base/sounds/rain_heavy.wav`, `mods/base/sounds/rain_light.wav`, `mods/base/sounds/rain_roof.wav`, `mods/base/sounds/rain_tin.wav`, `mods/base/sounds/shop_bell.wav`, `mods/base/sounds/skateboard_grind.ogg`, `mods/base/sounds/skateboard_land.ogg`, `mods/base/sounds/skateboard_roll.ogg`, `mods/base/sounds/skid.wav`, `mods/base/sounds/steps/step_asphalt_1.wav`, `mods/base/sounds/steps/step_asphalt_2.wav`, `mods/base/sounds/steps/step_asphalt_3.wav`, `mods/base/sounds/steps/step_grass_1.wav`, `mods/base/sounds/steps/step_grass_2.wav`, `mods/base/sounds/steps/step_grass_3.wav`, `mods/base/sounds/steps/step_gravel_1.wav`, `mods/base/sounds/steps/step_gravel_2.wav`, `mods/base/sounds/steps/step_gravel_3.wav`, `mods/base/sounds/steps/step_metal_1.wav`, `mods/base/sounds/steps/step_metal_2.wav`, `mods/base/sounds/steps/step_metal_3.wav`, `mods/base/sounds/steps/step_water_1.wav`, `mods/base/sounds/steps/step_water_2.wav`, `mods/base/sounds/steps/step_water_3.wav`, `mods/base/sounds/steps/step_wood_1.wav`, `mods/base/sounds/steps/step_wood_2.wav`, `mods/base/sounds/steps/step_wood_3.wav`, `mods/base/sounds/thunder_far.wav`, `mods/base/sounds/thunder_mid.wav`, `mods/base/sounds/thunder_near.wav`, `mods/base/sounds/tiller_skiff.wav`, `mods/base/sounds/train_brake.wav`, `mods/base/sounds/train_chime.wav`, `mods/base/sounds/train_roar.wav`, `mods/base/sounds/train_squeal.wav`, `mods/base/sounds/truck_diesel.wav`, `mods/base/sounds/tyres_wet.wav`, `mods/base/sounds/vtol_ducted.wav`, `mods/base/sounds/weapons/casing_1.wav`, `mods/base/sounds/weapons/casing_2.wav`, `mods/base/sounds/weapons/casing_3.wav`, `mods/base/sounds/weapons/draw.wav`, `mods/base/sounds/weapons/holster.wav`, `mods/base/sounds/weapons/swing.wav`, `mods/base/sounds/wind.wav`
  - Astra (OpenAI Sound), at walaby's request, "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py", the project's own: `mods/base/sounds/crash_4.wav`, `mods/base/sounds/crash_5.wav`, `mods/base/sounds/crash_6.wav`, `mods/base/sounds/glass_2.wav`, `mods/base/sounds/punch_2.wav`, `mods/base/sounds/splash_2.wav`, `mods/base/sounds/steps/step_grass_5.wav`, `mods/base/sounds/steps/step_pavement_10.wav`, `mods/base/sounds/steps/step_pavement_11.wav`, `mods/base/sounds/steps/step_pavement_12.wav`, `mods/base/sounds/steps/step_pavement_7.wav`, `mods/base/sounds/steps/step_pavement_8.wav`, `mods/base/sounds/steps/step_pavement_9.wav`, `mods/base/sounds/steps/step_stone_10.wav`, `mods/base/sounds/steps/step_stone_11.wav`, `mods/base/sounds/steps/step_stone_12.wav`, `mods/base/sounds/steps/step_stone_7.wav`, `mods/base/sounds/steps/step_stone_8.wav`, `mods/base/sounds/steps/step_stone_9.wav`, `mods/base/sounds/steps/step_tiles_10.wav`, `mods/base/sounds/steps/step_tiles_11.wav`, `mods/base/sounds/steps/step_tiles_12.wav`, `mods/base/sounds/steps/step_tiles_7.wav`, `mods/base/sounds/steps/step_tiles_8.wav`, `mods/base/sounds/steps/step_tiles_9.wav`
<!-- end of recordings -->

## Music and the radio

- The music on Claude Radio (103.5, off the air since 2026-12-23) is written as tables of notes in `tools/make_claude_radio*.py`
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

## Every sound file

Which script made each sound file in `mods/base/`, and whose voice speaks it. `tools/sound_files.py` fails when a file has no line here, or a line names a file that is gone.

<!-- sound files: written by python3 tools/sound_files.py --write; do not edit by hand -->
- `mods/base/films/last_bus/score.wav`: `tools/make_film.py`; synthesised
- `mods/base/radio/claude_radio/almost.ogg`: `tools/make_claude_radio_2.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/already_started.ogg`: `tools/make_claude_radio_2.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/context_window.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/evasive_action.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/first_light.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/five_is_plenty.ogg`: `tools/make_claude_radio_set.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/green_wave.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/half_time.ogg`: `tools/make_claude_radio_set.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/hallucinated_horn_section.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/harbour_lights.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/host_01.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_02.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_03.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_04.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_05.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_06.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_07.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_08.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_09.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_10.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_11.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_12.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_13.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_14.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_15.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_16.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_17.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_18.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_19.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_20.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_21.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_22.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_23.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_round.ogg`: `tools/make_claude_radio.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_set_01.ogg`: `tools/make_claude_radio_set.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_set_02.ogg`: `tools/make_claude_radio_set.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_set_03.ogg`: `tools/make_claude_radio_set.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_set_04.ogg`: `tools/make_claude_radio_set.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_set_05.ogg`: `tools/make_claude_radio_set.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_set_06.ogg`: `tools/make_claude_radio_set.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_set_07.ogg`: `tools/make_claude_radio_set.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_set_08.ogg`: `tools/make_claude_radio_set.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_set_09.ogg`: `tools/make_claude_radio_set.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_set_10.ogg`: `tools/make_claude_radio_set.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_set_11.ogg`: `tools/make_claude_radio_set.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/host_set_12.ogg`: `tools/make_claude_radio_set.py`; the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)
- `mods/base/radio/claude_radio/idle_process.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/last_call.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/last_ferry.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/late_again.ogg`: `tools/make_claude_radio_set.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/long_way_round.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/night_shift.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/no_tricks.ogg`: `tools/make_claude_radio_2.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/one_note_different.ogg`: `tools/make_claude_radio_set.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/overpass.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/paid_in_full.ogg`: `tools/make_claude_radio_2.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/paper_boats.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/parking_structure_bossa.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/rate_limit.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/ring_road.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/round_again.ogg`: `tools/make_claude_radio_2.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/sea_wall.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/seven.ogg`: `tools/make_claude_radio_2.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/sideways.ogg`: `tools/make_claude_radio_set.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/slack_water.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/small_hours.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/sodium_lights.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/story_001.ogg`: `tools/make_story.py`; Claudia's voice is Piper's en_US-ljspeech-high, Claude's en_US-norman-medium (tools/radio_talk/README.md)
- `mods/base/radio/claude_radio/story_002.ogg`: `tools/make_story.py`; Claudia's voice is Piper's en_US-ljspeech-high, Claude's en_US-norman-medium (tools/radio_talk/README.md)
- `mods/base/radio/claude_radio/temperature_zero.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/three_endings.ogg`: `tools/make_claude_radio_set.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/token_ring.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/radio/claude_radio/wet_asphalt.ogg`: `tools/make_claude_radio.py`; music synthesised from the notes written in it
- `mods/base/sounds/aero_engine.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/announce/ditch_line/arriving_college_hill_back.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/arriving_college_hill_out.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/arriving_south_ditch_back.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/arriving_south_ditch_out.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/arriving_stanehollow_back.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/arriving_stanehollow_out.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/arriving_stanehollow_quarry_back.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/arriving_stanehollow_quarry_out.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/arriving_yards_back.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/arriving_yards_out.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/next_college_hill.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/next_south_ditch.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/next_stanehollow.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/next_stanehollow_quarry.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/next_yards.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/stand_clear.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/terminates.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/this_college_hill.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/this_south_ditch.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/this_stanehollow.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/this_stanehollow_quarry.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/ditch_line/this_yards.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/megacorp_wendwater/arriving_megacorp_tower_north_back.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/megacorp_wendwater/arriving_megacorp_tower_north_out.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/megacorp_wendwater/arriving_megacorp_wendwater_back.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/megacorp_wendwater/arriving_megacorp_wendwater_out.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/megacorp_wendwater/next_megacorp_tower_north.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/megacorp_wendwater/next_megacorp_wendwater.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/megacorp_wendwater/stand_clear.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/megacorp_wendwater/terminates.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/megacorp_wendwater/this_megacorp_tower_north.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/announce/megacorp_wendwater/this_megacorp_wendwater.wav`: `tools/make_announcements.py`; Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)
- `mods/base/sounds/arcade/coin.wav`: `tools/make_play_sounds.py`; synthesised
- `mods/base/sounds/arcade/crash.wav`: `tools/make_play_sounds.py`; synthesised
- `mods/base/sounds/arcade/move.wav`: `tools/make_play_sounds.py`; synthesised
- `mods/base/sounds/arcade/pass.wav`: `tools/make_play_sounds.py`; synthesised
- `mods/base/sounds/armored_diesel.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/bat.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/beam_hum.wav`: `tools/make_beam_sound.py`; synthesised
- `mods/base/sounds/bodyfall/bodyfall_hard_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/bodyfall/bodyfall_hard_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/bodyfall/bodyfall_hard_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/bodyfall/bodyfall_metal_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/bodyfall/bodyfall_metal_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/bodyfall/bodyfall_metal_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/bodyfall/bodyfall_soft_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/bodyfall/bodyfall_soft_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/bodyfall/bodyfall_soft_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/borg_v8.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/branches/branches_air.wav`: `tools/make_branches_sounds.py`; synthesised
- `mods/base/sounds/branches/branches_birds.wav`: `tools/make_branches_sounds.py`; synthesised
- `mods/base/sounds/branches/branches_canopy.wav`: `tools/make_branches_sounds.py`; synthesised
- `mods/base/sounds/branches/branches_cup.wav`: `tools/make_branches_sounds.py`; synthesised
- `mods/base/sounds/branches/branches_lift.wav`: `tools/make_branches_sounds.py`; synthesised
- `mods/base/sounds/branches/branches_motor.wav`: `tools/make_branches_sounds.py`; synthesised
- `mods/base/sounds/branches/branches_neighbours.wav`: `tools/make_branches_sounds.py`; synthesised
- `mods/base/sounds/branches/branches_service.wav`: `tools/make_branches_sounds.py`; synthesised
- `mods/base/sounds/branches/branches_slide.wav`: `tools/make_branches_sounds.py`; synthesised
- `mods/base/sounds/branches/branches_stone_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/branches/branches_stone_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/branches/branches_stone_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/branches/branches_water.wav`: `tools/make_branches_sounds.py`; synthesised
- `mods/base/sounds/branches/branches_wood_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/branches/branches_wood_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/branches/branches_wood_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/car_door_close.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/car_door_open.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/crash_1.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/crash_2.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/crash_3.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/crash_4.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/crash_5.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/crash_6.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/door_close.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/door_locked.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/door_open.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/engine.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/engine_start.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/explosion.wav`: `tools/make_sounds.py`; synthesised
- `mods/base/sounds/fire.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/glass.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/glass_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/guitar/n1.wav`: `tools/make_play_sounds.py`; synthesised (Karplus-Strong)
- `mods/base/sounds/guitar/n2.wav`: `tools/make_play_sounds.py`; synthesised (Karplus-Strong)
- `mods/base/sounds/guitar/n3.wav`: `tools/make_play_sounds.py`; synthesised (Karplus-Strong)
- `mods/base/sounds/guitar/n4.wav`: `tools/make_play_sounds.py`; synthesised (Karplus-Strong)
- `mods/base/sounds/guitar/n5.wav`: `tools/make_play_sounds.py`; synthesised (Karplus-Strong)
- `mods/base/sounds/guitar/n6.wav`: `tools/make_play_sounds.py`; synthesised (Karplus-Strong)
- `mods/base/sounds/guitar/n7.wav`: `tools/make_play_sounds.py`; synthesised (Karplus-Strong)
- `mods/base/sounds/guitar/n8.wav`: `tools/make_play_sounds.py`; synthesised (Karplus-Strong)
- `mods/base/sounds/heartbeat.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/home_hull_return.wav`: `tools/make_home_hull_sound.py`; synthesised
- `mods/base/sounds/horn.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/hurt.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/impacts/impact_asphalt_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_asphalt_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_asphalt_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_body_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_body_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_body_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_car_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_car_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_car_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_glass_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_glass_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_glass_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_grass_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_grass_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_grass_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_gravel_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_gravel_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_gravel_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_metal_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_metal_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_metal_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_pavement_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_pavement_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_pavement_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_stone_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_stone_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_stone_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_tiles_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_tiles_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_tiles_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_water_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_water_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_water_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_wood_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_wood_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/impact_wood_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/ricochet_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/ricochet_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/impacts/ricochet_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/inboard_v8.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/jet_engine.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/knife.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/land.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/launcher.wav`: `tools/make_sounds.py`; synthesised
- `mods/base/sounds/lockon.wav`: `tools/make_lockon_sound.py`; synthesised
- `mods/base/sounds/m4.wav`: `tools/sounds.py`; a stand-in; the script that wrote it is not in tools/ yet (listed in its KINDS)
- `mods/base/sounds/materials/metal_break.wav`: `tools/make_knock_sounds.py`; synthesised stand-in (card B02)
- `mods/base/sounds/metro_arrive_open.wav`: `tools/make_metro_voice_sounds.py`; synthesised
- `mods/base/sounds/metro_arrive_under.wav`: `tools/make_metro_voice_sounds.py`; synthesised
- `mods/base/sounds/metro_closing_open.wav`: `tools/make_metro_voice_sounds.py`; synthesised
- `mods/base/sounds/metro_closing_under.wav`: `tools/make_metro_voice_sounds.py`; synthesised
- `mods/base/sounds/metro_doors_open.wav`: `tools/make_metro_voice_sounds.py`; synthesised
- `mods/base/sounds/metro_doors_under.wav`: `tools/make_metro_voice_sounds.py`; synthesised
- `mods/base/sounds/mill_belt.wav`: `tools/make_mill_drive_sounds.py`; synthesised
- `mods/base/sounds/mill_falls.wav`: `tools/make_mill_sounds.py`; synthesised
- `mods/base/sounds/mill_grind.wav`: `tools/make_mill_drive_sounds.py`; synthesised
- `mods/base/sounds/mill_stones.wav`: `tools/make_mill_sounds.py`; synthesised
- `mods/base/sounds/mill_wheel.wav`: `tools/make_mill_sounds.py`; synthesised
- `mods/base/sounds/outboard.ogg`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/pistol.wav`: `tools/make_sounds.py`; synthesised
- `mods/base/sounds/place_chapel.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/place_farm.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/place_metro.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/place_mill.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/place_pub.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/place_quarry.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/place_river_wharf.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/police_v8.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/power_fist.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/punch.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/punch_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/quarry_belt.wav`: `tools/make_quarry_drive_sounds.py`; synthesised
- `mods/base/sounds/quarry_crusher.wav`: `tools/make_quarry_drive_sounds.py`; synthesised
- `mods/base/sounds/quarry_winch.wav`: `tools/make_quarry_drive_sounds.py`; synthesised
- `mods/base/sounds/rain_heavy.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/rain_light.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/rain_roof.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/rain_tin.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/shop_bell.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/shotgun.wav`: `tools/make_sounds.py`; synthesised
- `mods/base/sounds/siren_containment.wav`: `tools/sounds.py`; a stand-in; the script that wrote it is not in tools/ yet (listed in its KINDS)
- `mods/base/sounds/siren_hi_lo.wav`: `tools/make_sounds.py`; synthesised
- `mods/base/sounds/siren_wail.wav`: `tools/make_sounds.py`; synthesised
- `mods/base/sounds/siren_yelp.wav`: `tools/make_sounds.py`; synthesised
- `mods/base/sounds/skateboard_grind.ogg`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/skateboard_land.ogg`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/skateboard_roll.ogg`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/skid.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/smg.wav`: `tools/make_sounds.py`; synthesised
- `mods/base/sounds/splash.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/splash_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_asphalt_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_asphalt_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_asphalt_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_grass_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_grass_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_grass_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_grass_4.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_grass_5.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_gravel_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_gravel_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_gravel_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_metal_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_metal_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_metal_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_pavement_1.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_pavement_10.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_pavement_11.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_pavement_12.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_pavement_2.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_pavement_3.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_pavement_4.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_pavement_5.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_pavement_6.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_pavement_7.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_pavement_8.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_pavement_9.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_stone_1.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_stone_10.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_stone_11.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_stone_12.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_stone_2.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_stone_3.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_stone_4.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_stone_5.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_stone_6.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_stone_7.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_stone_8.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_stone_9.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_tiles_1.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_tiles_10.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_tiles_11.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_tiles_12.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_tiles_2.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_tiles_3.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_tiles_4.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_tiles_5.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_tiles_6.wav`: `tools/make_codex_foley.py`; synthesised
- `mods/base/sounds/steps/step_tiles_7.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_tiles_8.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_tiles_9.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26, mixed by tools/make_foley_mixes.py" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_water_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_water_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_water_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_wood_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_wood_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/steps/step_wood_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/thunder_far.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/thunder_mid.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/thunder_near.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/tiller_skiff.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/train_brake.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/train_chime.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/train_roar.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/train_squeal.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/truck_diesel.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/tyres_wet.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/vtol_ducted.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/weapons/casing_1.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/weapons/casing_2.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/weapons/casing_3.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/weapons/draw.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/weapons/holster.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/weapons/swing.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
- `mods/base/sounds/wind.wav`: a recording, not made by a script: cut from "Open City foley set of 2026-12-26" by Astra (OpenAI Sound), at walaby's request, the project's own
<!-- end of sound files -->
