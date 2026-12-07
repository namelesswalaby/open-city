# Every sound the game plays, and its level

Written by `python3 tools/sounds.py --write` (pool P15); do not edit by hand, run it again.
The check itself (`SOUNDS: PASS`) is in the sweep. What each column means is at the top of
`tools/sounds.py`. In short: **peak** is the sample peak, **rms** the whole file's RMS, **loud** a
gated loudness (BS.1770's gates, but not K-weighted, so read it against the same kind only: low
rumbles read a few dB high), all in dBFS; **off** is how far loud sits from its kind's median;
**clip** counts runs of full-scale samples. A stand-in more than 10 dB off its kind fails the check.

To swap a stand-in for your own recording, keep its name (or point the data at yours) and aim
near its kind's median below; the game's gains in the data then do the rest. The level a player
hears is the file's level plus its gain in the data: the sirens read hot here (about 7.5 dB over
the vehicle loops) and their `siren_gain_db` of -10 to -12 in `vehicles/*.json` brings them down.

## The mix, as a player hears it

Each sound as a player meets it, with the listener where the game puts it (3.5 m behind the body on
foot, the vehicle's chase distance in a car): its file's K-weighted loudness (**LUFS**, BS.1770) plus
its **gain** in the data, Godot's distance law at its **reach** (capped at +3 dB) and its **bus** as
shipped, every bus it sends through added. **heard** is the sum, in LUFS before Master. Read from
the data and the scripts, so a gain mended there moves it. A recording swapped in is judged here too.

| who | what | file | LUFS | gain | bus | bus dB | where | heard |
|---|---|---|---:|---:|---|---:|---|---:|
| gun | a Pistol fired by you | sounds/pistol.wav | -20.1 | +0.0 | Gunfire | +0.0 | reach 14.0 at 3.5 m | -17.2 |
| gun | a Shotgun fired by you | sounds/shotgun.wav | -22.7 | +0.0 | Gunfire | +0.0 | reach 22.0 at 3.5 m | -19.9 |
| gun | a SMG fired by you | sounds/smg.wav | -19.5 | +0.0 | Gunfire | +0.0 | reach 16.0 at 3.5 m | -16.6 |
| foley | you land hard | sounds/land.wav | -19.2 | -5.0 | Foley | +0.0 | reach 4.0 at 3.5 m | -23.6 |
| foley | you splash into water | sounds/splash.wav | -22.9 | -6.0 | Foley | +0.0 | reach 5.0 at 3.5 m | -26.3 |
| foley | you are hurt (flat) | sounds/hurt.wav | -19.1 | -6.0 | Foley | +0.0 | flat | -25.1 |
| engine | your car's engine, foot down, half way up the revs | sounds/engine.wav | -15.2 | -4.5 | Engines | -3.0 | reach 9.0 at 7.0 m | -21.2 |
| radio | your car radio, its loudest song | radio/claude_radio/three_endings.ogg | -15.4 | -2.0 | RadioMusic | -5.0 | flat | -22.4 |
| radio | your car radio, its loudest talk | radio/claude_radio/story_001.ogg | -17.6 | -2.0 | RadioHosts | -5.0 | flat | -24.6 |

| rule | the loudest under | heard | the quietest over | heard | gap (dB) | at least | |
|---|---|---:|---|---:|---:|---:|---|
| footsteps under the guns | you land hard | -23.6 | a Shotgun fired by you | -19.9 | 3.8 | 3.0 | ok |
| the radio under the engine | your car radio, its loudest song | -22.4 | your car's engine, foot down, half way up the revs | -21.2 | 1.2 | 0.0 | ok |

Each bus as shipped (dB, with the buses it sends through): Crashes -3.0, Engines -3.0, Explosions +0.0, Foley +0.0, Gunfire +0.0, Horns -3.0, Master +0.0, RadioHosts -5.0, RadioMusic -5.0, RadioOutsideMusic -9.0, Sirens -3.0, Voices +0.0.

## Kinds

| kind | median loud (dBFS) | files |
|---|---:|---:|
| loop: place | -20.0 | 8 |
| loop: vehicle | -17.3 | 13 |
| mod | -14.6 | 1 |
| one-shot: gun | -21.3 | 5 |
| one-shot: hit | -18.1 | 12 |
| one-shot: signal | -17.8 | 5 |
| one-shot: step | -25.8 | 27 |
| one-shot: voice | -14.6 | 6 |
| place: bed | -24.0 | 6 |
| radio: song | -16.0 | 35 |
| radio: talk | -20.7 | 39 |
| weather: bed | -19.1 | 6 |
| weather: thunder | -22.7 | 3 |

## The stand-ins (`mods/base/sounds/`)

| file | kind | made by | peak | rms | loud | off | clip | length (s) | ch | Hz |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| aero_engine.wav | loop: vehicle | `tools/make_car_sounds.py` | -6.0 | -15.1 | -15.1 | +2.2 | 0 | 1.00 | 1 | 44100 |
| bat.wav | one-shot: hit | `tools/make_sounds.py` | -1.0 | -17.6 | -17.6 | +0.6 | 0 | 0.20 | 1 | 44100 |
| crash_1.wav | one-shot: hit | `tools/make_car_sounds.py` | -1.0 | -16.6 | -16.6 | +1.5 | 0 | 0.35 | 1 | 44100 |
| crash_2.wav | one-shot: hit | `tools/make_car_sounds.py` | -1.0 | -20.7 | -20.8 | -2.7 | 0 | 0.70 | 1 | 44100 |
| crash_3.wav | one-shot: hit | `tools/make_car_sounds.py` | -1.0 | -20.9 | -20.6 | -2.5 | 0 | 1.10 | 1 | 44100 |
| engine.wav | loop: vehicle | `tools/make_car_sounds.py` | -6.0 | -13.7 | -13.7 | +3.6 | 0 | 1.00 | 1 | 44100 |
| explosion.wav | one-shot: gun | `tools/make_sounds.py` | -1.0 | -20.8 | -19.2 | +2.0 | 0 | 1.90 | 1 | 44100 |
| fire.wav | loop: vehicle | `tools/make_sounds.py` | -6.0 | -21.3 | -21.4 | -4.0 | 0 | 4.00 | 1 | 44100 |
| glass.wav | one-shot: hit | `tools/make_sounds.py` | -3.0 | -22.1 | -23.5 | -5.4 | 0 | 0.90 | 1 | 44100 |
| heartbeat.wav | one-shot: signal | `tools/make_sounds.py` | -3.0 | -16.8 | -17.8 | +0.0 | 0 | 0.50 | 1 | 44100 |
| home_hull_return.wav | one-shot: signal | `tools/make_home_hull_sound.py` | -6.0 | -17.9 | -18.3 | -0.5 | 0 | 1.60 | 1 | 44100 |
| horn.wav | loop: vehicle | `tools/make_car_sounds.py` | -6.0 | -16.5 | -16.5 | +0.8 | 0 | 0.50 | 1 | 44100 |
| hurt.wav | one-shot: hit | `tools/make_sounds.py` | -3.0 | -17.2 | -17.2 | +0.9 | 0 | 0.24 | 1 | 44100 |
| jet_engine.wav | loop: vehicle | `tools/make_car_sounds.py` | -6.0 | -19.6 | -19.6 | -2.3 | 0 | 2.00 | 1 | 44100 |
| knife.wav | one-shot: hit | `tools/make_sounds.py` | -1.0 | -17.7 | -17.7 | +0.5 | 0 | 0.13 | 1 | 44100 |
| land.wav | one-shot: hit | `tools/make_sounds.py` | -1.0 | -16.3 | -16.3 | +1.8 | 0 | 0.24 | 1 | 44100 |
| launcher.wav | one-shot: gun | `tools/make_sounds.py` | -1.0 | -16.8 | -16.8 | +4.4 | 0 | 0.40 | 1 | 44100 |
| metro_arrive_open.wav | one-shot: voice |  | -3.0 | -16.1 | -15.3 | -0.7 | 0 | 1.60 | 1 | 22050 |
| metro_arrive_under.wav | one-shot: voice | `tools/make_metro_voice_sounds.py` | -3.0 | -15.4 | -13.9 | +0.7 | 0 | 2.40 | 1 | 22050 |
| metro_closing_open.wav | one-shot: voice |  | -3.0 | -8.1 | -7.9 | +6.8 | 0 | 1.10 | 1 | 22050 |
| metro_closing_under.wav | one-shot: voice | `tools/make_metro_voice_sounds.py` | -3.0 | -8.5 | -8.2 | +6.4 | 0 | 1.10 | 1 | 22050 |
| metro_doors_open.wav | one-shot: voice |  | -3.0 | -17.1 | -16.8 | -2.2 | 0 | 0.96 | 1 | 22050 |
| metro_doors_under.wav | one-shot: voice | `tools/make_metro_voice_sounds.py` | -3.0 | -16.5 | -15.7 | -1.0 | 0 | 1.44 | 1 | 22050 |
| mill_belt.wav | loop: place | `tools/make_mill_drive_sounds.py` | -6.0 | -27.1 | -27.2 | -7.2 | 0 | 4.00 | 1 | 22050 |
| mill_falls.wav | loop: place | `tools/make_mill_sounds.py` | -6.0 | -16.7 | -16.7 | +3.2 | 0 | 4.00 | 1 | 22050 |
| mill_grind.wav | loop: place | `tools/make_mill_drive_sounds.py` | -6.0 | -20.3 | -20.3 | -0.3 | 0 | 4.00 | 1 | 22050 |
| mill_stones.wav | loop: place | `tools/make_mill_sounds.py` | -6.0 | -19.5 | -19.6 | +0.4 | 0 | 4.00 | 1 | 22050 |
| mill_wheel.wav | loop: place | `tools/make_mill_sounds.py` | -6.0 | -23.3 | -22.6 | -2.6 | 0 | 5.00 | 1 | 22050 |
| outboard.ogg | loop: vehicle | `tools/make_boat_sound.py` | -6.0 | -17.9 | -17.8 | -0.5 | 0 | 2.00 | 2 | 44100 |
| pistol.wav | one-shot: gun | `tools/make_sounds.py` | -1.0 | -21.3 | -21.3 | -0.0 | 0 | 0.35 | 1 | 44100 |
| place_chapel.wav | place: bed | `tools/make_place_sounds.py` | -6.6 | -24.0 | -23.5 | +0.5 | 0 | 8.00 | 1 | 22050 |
| place_farm.wav | place: bed | `tools/make_place_sounds.py` | -8.9 | -24.0 | -23.9 | +0.0 | 0 | 8.00 | 1 | 22050 |
| place_metro.wav | place: bed | `tools/make_place_sounds.py` | -13.9 | -24.0 | -24.0 | -0.0 | 0 | 8.00 | 1 | 22050 |
| place_mill.wav | place: bed | `tools/make_place_sounds.py` | -9.9 | -24.0 | -24.0 | +0.0 | 0 | 8.00 | 1 | 22050 |
| place_pub.wav | place: bed | `tools/make_place_sounds.py` | -6.6 | -24.0 | -24.0 | -0.1 | 0 | 8.00 | 1 | 22050 |
| place_quarry.wav | place: bed | `tools/make_place_sounds.py` | -9.1 | -24.0 | -24.0 | -0.0 | 0 | 8.00 | 1 | 22050 |
| power_fist.wav | one-shot: hit | `tools/make_sounds.py` | -1.0 | -17.0 | -18.6 | -0.5 | 0 | 0.50 | 1 | 44100 |
| punch.wav | one-shot: hit | `tools/make_sounds.py` | -1.0 | -16.1 | -16.1 | +2.1 | 0 | 0.16 | 1 | 44100 |
| quarry_belt.wav | loop: place | `tools/make_quarry_drive_sounds.py` | -6.0 | -25.5 | -25.6 | -5.6 | 0 | 4.00 | 1 | 22050 |
| quarry_crusher.wav | loop: place | `tools/make_quarry_drive_sounds.py` | -6.0 | -19.6 | -19.6 | +0.4 | 0 | 4.00 | 1 | 22050 |
| quarry_winch.wav | loop: place | `tools/make_quarry_drive_sounds.py` | -6.0 | -19.6 | -19.6 | +0.3 | 0 | 4.00 | 1 | 22050 |
| rain_heavy.wav | weather: bed | `tools/make_weather_sounds.py` | -6.0 | -17.6 | -17.6 | +1.5 | 0 | 8.00 | 1 | 44100 |
| rain_light.wav | weather: bed | `tools/make_weather_sounds.py` | -6.0 | -22.1 | -22.1 | -3.0 | 0 | 8.00 | 1 | 44100 |
| rain_roof.wav | weather: bed | `tools/make_weather_sounds.py` | -6.0 | -19.0 | -19.0 | +0.0 | 0 | 8.00 | 1 | 44100 |
| rain_tin.wav | weather: bed | `tools/make_weather_sounds.py` | -6.0 | -19.1 | -19.1 | -0.0 | 0 | 6.00 | 1 | 44100 |
| shop_bell.wav | one-shot: signal | `tools/make_shop_bell_sound.py` | -6.0 | -16.9 | -16.9 | +0.8 | 0 | 1.00 | 1 | 44100 |
| shotgun.wav | one-shot: gun | `tools/make_sounds.py` | -1.0 | -21.9 | -22.3 | -1.0 | 0 | 0.70 | 1 | 44100 |
| siren_hi_lo.wav | loop: vehicle | `tools/make_sounds.py` | -6.0 | -9.7 | -9.7 | +7.6 | 0 | 1.20 | 1 | 44100 |
| siren_wail.wav | loop: vehicle | `tools/make_sounds.py` | -6.0 | -9.8 | -9.8 | +7.5 | 0 | 3.00 | 1 | 44100 |
| skateboard_grind.ogg | loop: vehicle | `tools/make_skateboard_sounds.py` | -6.3 | -21.2 | -21.2 | -3.9 | 0 | 2.00 | 2 | 44100 |
| skateboard_land.ogg | one-shot: hit | `tools/make_skateboard_sounds.py` | -0.9 | -23.0 | -21.2 | -3.1 | 0 | 0.60 | 2 | 44100 |
| skateboard_roll.ogg | loop: vehicle | `tools/make_skateboard_sounds.py` | -6.0 | -17.4 | -17.3 | +0.0 | 0 | 2.00 | 2 | 44100 |
| skid.wav | loop: vehicle | `tools/make_car_sounds.py` | -6.0 | -19.6 | -19.6 | -2.3 | 0 | 1.20 | 1 | 44100 |
| smg.wav | one-shot: gun | `tools/make_sounds.py` | -1.0 | -21.3 | -21.3 | +0.0 | 0 | 0.22 | 1 | 44100 |
| splash.wav | one-shot: hit | `tools/make_sounds.py` | -3.0 | -20.8 | -21.2 | -3.0 | 0 | 0.90 | 1 | 44100 |
| thunder_far.wav | weather: thunder | `tools/make_weather_sounds.py` | -6.0 | -24.7 | -22.4 | +0.3 | 0 | 8.00 | 1 | 44100 |
| thunder_mid.wav | weather: thunder | `tools/make_weather_sounds.py` | -6.0 | -24.7 | -22.7 | +0.0 | 0 | 6.00 | 1 | 44100 |
| thunder_near.wav | weather: thunder | `tools/make_weather_sounds.py` | -6.0 | -26.0 | -24.2 | -1.6 | 0 | 4.00 | 1 | 44100 |
| train_brake.wav | one-shot: signal | `tools/make_train_sounds.py` | -3.0 | -19.6 | -19.0 | -1.2 | 0 | 1.60 | 1 | 22050 |
| train_chime.wav | one-shot: signal | `tools/make_train_sounds.py` | -3.0 | -15.5 | -14.9 | +2.8 | 0 | 1.40 | 1 | 22050 |
| train_roar.wav | loop: vehicle | `tools/make_train_sounds.py` | -6.0 | -18.7 | -18.7 | -1.4 | 0 | 4.00 | 1 | 22050 |
| train_squeal.wav | loop: vehicle | `tools/make_train_sounds.py` | -6.0 | -15.0 | -14.9 | +2.4 | 0 | 3.00 | 1 | 22050 |
| tyres_wet.wav | weather: bed | `tools/make_weather_sounds.py` | -6.0 | -17.5 | -17.6 | +1.5 | 0 | 4.00 | 1 | 44100 |
| wind.wav | weather: bed | `tools/make_weather_sounds.py` | -6.0 | -22.0 | -22.0 | -3.0 | 0 | 12.00 | 1 | 44100 |
| steps/step_asphalt_1.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -28.3 | -28.3 | -2.5 | 0 | 0.38 | 1 | 22050 |
| steps/step_asphalt_2.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -25.5 | -25.5 | +0.3 | 0 | 0.38 | 1 | 22050 |
| steps/step_asphalt_3.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -26.4 | -26.4 | -0.6 | 0 | 0.38 | 1 | 22050 |
| steps/step_grass_1.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -21.6 | -21.6 | +4.2 | 0 | 0.38 | 1 | 22050 |
| steps/step_grass_2.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -21.4 | -21.4 | +4.4 | 0 | 0.38 | 1 | 22050 |
| steps/step_grass_3.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -22.1 | -22.1 | +3.8 | 0 | 0.38 | 1 | 22050 |
| steps/step_gravel_1.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -27.4 | -27.9 | -2.1 | 0 | 0.50 | 1 | 22050 |
| steps/step_gravel_2.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -27.9 | -28.1 | -2.3 | 0 | 0.50 | 1 | 22050 |
| steps/step_gravel_3.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -27.2 | -28.0 | -2.2 | 0 | 0.50 | 1 | 22050 |
| steps/step_metal_1.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -23.2 | -24.7 | +1.1 | 0 | 0.50 | 1 | 22050 |
| steps/step_metal_2.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -19.6 | -19.8 | +6.0 | 0 | 0.50 | 1 | 22050 |
| steps/step_metal_3.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -20.6 | -21.4 | +4.4 | 0 | 0.50 | 1 | 22050 |
| steps/step_pavement_1.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -30.6 | -30.6 | -4.8 | 0 | 0.38 | 1 | 22050 |
| steps/step_pavement_2.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -29.2 | -29.2 | -3.4 | 0 | 0.38 | 1 | 22050 |
| steps/step_pavement_3.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -28.2 | -28.2 | -2.4 | 0 | 0.38 | 1 | 22050 |
| steps/step_stone_1.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -27.6 | -27.6 | -1.8 | 0 | 0.38 | 1 | 22050 |
| steps/step_stone_2.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -25.8 | -25.8 | +0.0 | 0 | 0.38 | 1 | 22050 |
| steps/step_stone_3.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -26.7 | -26.7 | -0.9 | 0 | 0.38 | 1 | 22050 |
| steps/step_tiles_1.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -26.0 | -26.0 | -0.2 | 0 | 0.38 | 1 | 22050 |
| steps/step_tiles_2.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -27.4 | -27.4 | -1.6 | 0 | 0.38 | 1 | 22050 |
| steps/step_tiles_3.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -26.3 | -26.3 | -0.5 | 0 | 0.38 | 1 | 22050 |
| steps/step_water_1.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -22.2 | -22.5 | +3.3 | 0 | 0.50 | 1 | 22050 |
| steps/step_water_2.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -22.7 | -22.6 | +3.2 | 0 | 0.50 | 1 | 22050 |
| steps/step_water_3.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -22.7 | -22.8 | +3.0 | 0 | 0.50 | 1 | 22050 |
| steps/step_wood_1.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -23.2 | -23.2 | +2.6 | 0 | 0.38 | 1 | 22050 |
| steps/step_wood_2.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -23.2 | -23.2 | +2.6 | 0 | 0.38 | 1 | 22050 |
| steps/step_wood_3.wav | one-shot: step | `tools/make_step_sounds.py` | -6.0 | -22.9 | -22.9 | +3.0 | 0 | 0.38 | 1 | 22050 |

## The radio, and mods

| file | kind | made by | peak | rms | loud | off | clip | length (s) | ch | Hz |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| base/radio/claude_radio/almost.ogg | radio: song |  | -0.6 | -16.0 | -16.0 | -0.0 | 0 | 155.07 | 2 | 44100 |
| base/radio/claude_radio/already_started.ogg | radio: song |  | 0.3 | -16.0 | -15.8 | +0.2 | 2 | 175.07 | 2 | 44100 |
| base/radio/claude_radio/context_window.ogg | radio: song |  | -1.0 | -16.0 | -15.8 | +0.2 | 0 | 158.35 | 2 | 44100 |
| base/radio/claude_radio/evasive_action.ogg | radio: song |  | -1.1 | -16.0 | -16.0 | +0.0 | 0 | 115.73 | 2 | 44100 |
| base/radio/claude_radio/first_light.ogg | radio: song |  | -0.5 | -16.0 | -16.0 | -0.0 | 0 | 151.68 | 2 | 44100 |
| base/radio/claude_radio/five_is_plenty.ogg | radio: song |  | -1.0 | -16.0 | -16.0 | -0.0 | 0 | 159.19 | 2 | 44100 |
| base/radio/claude_radio/green_wave.ogg | radio: song |  | -0.6 | -16.0 | -16.0 | -0.0 | 0 | 133.44 | 2 | 44100 |
| base/radio/claude_radio/half_time.ogg | radio: song |  | -1.0 | -16.0 | -16.0 | -0.0 | 0 | 173.19 | 2 | 44100 |
| base/radio/claude_radio/hallucinated_horn_section.ogg | radio: song |  | -0.7 | -16.0 | -16.0 | -0.0 | 0 | 164.57 | 2 | 44100 |
| base/radio/claude_radio/harbour_lights.ogg | radio: song |  | -0.3 | -16.0 | -15.9 | +0.1 | 0 | 165.33 | 2 | 44100 |
| base/radio/claude_radio/host_01.ogg | radio: talk |  | -1.6 | -21.0 | -20.8 | -0.0 | 0 | 28.41 | 2 | 44100 |
| base/radio/claude_radio/host_02.ogg | radio: talk |  | -1.1 | -21.1 | -20.7 | +0.0 | 0 | 27.01 | 2 | 44100 |
| base/radio/claude_radio/host_03.ogg | radio: talk |  | -1.4 | -20.8 | -20.4 | +0.3 | 0 | 25.66 | 2 | 44100 |
| base/radio/claude_radio/host_04.ogg | radio: talk |  | -1.4 | -21.0 | -20.8 | -0.1 | 0 | 27.00 | 2 | 44100 |
| base/radio/claude_radio/host_05.ogg | radio: talk |  | -1.4 | -21.1 | -20.8 | -0.1 | 0 | 30.59 | 2 | 44100 |
| base/radio/claude_radio/host_06.ogg | radio: talk |  | -1.2 | -21.0 | -20.8 | -0.0 | 0 | 30.04 | 2 | 44100 |
| base/radio/claude_radio/host_07.ogg | radio: talk |  | -1.2 | -20.8 | -20.7 | +0.1 | 0 | 27.35 | 2 | 44100 |
| base/radio/claude_radio/host_08.ogg | radio: talk |  | -1.2 | -21.1 | -20.9 | -0.2 | 0 | 27.63 | 2 | 44100 |
| base/radio/claude_radio/host_09.ogg | radio: talk |  | -1.1 | -21.0 | -20.7 | +0.0 | 0 | 26.51 | 2 | 44100 |
| base/radio/claude_radio/host_10.ogg | radio: talk |  | -1.3 | -20.9 | -20.7 | +0.1 | 0 | 28.24 | 2 | 44100 |
| base/radio/claude_radio/host_11.ogg | radio: talk |  | -0.9 | -20.9 | -20.6 | +0.1 | 0 | 36.13 | 2 | 44100 |
| base/radio/claude_radio/host_12.ogg | radio: talk |  | -0.8 | -20.9 | -20.6 | +0.1 | 0 | 30.93 | 2 | 44100 |
| base/radio/claude_radio/host_13.ogg | radio: talk |  | -1.3 | -21.0 | -20.6 | +0.1 | 0 | 29.65 | 2 | 44100 |
| base/radio/claude_radio/host_14.ogg | radio: talk |  | -1.5 | -20.9 | -20.6 | +0.1 | 0 | 31.85 | 2 | 44100 |
| base/radio/claude_radio/host_15.ogg | radio: talk |  | -1.2 | -20.9 | -20.7 | +0.0 | 0 | 33.32 | 2 | 44100 |
| base/radio/claude_radio/host_16.ogg | radio: talk |  | -1.3 | -21.0 | -20.8 | -0.1 | 0 | 37.17 | 2 | 44100 |
| base/radio/claude_radio/host_17.ogg | radio: talk |  | -1.5 | -21.2 | -20.9 | -0.2 | 0 | 33.03 | 2 | 44100 |
| base/radio/claude_radio/host_18.ogg | radio: talk |  | -1.5 | -20.9 | -20.6 | +0.1 | 0 | 29.57 | 2 | 44100 |
| base/radio/claude_radio/host_19.ogg | radio: talk |  | -1.1 | -21.1 | -20.8 | -0.1 | 0 | 29.39 | 2 | 44100 |
| base/radio/claude_radio/host_20.ogg | radio: talk |  | -1.2 | -20.9 | -20.8 | -0.0 | 0 | 27.73 | 2 | 44100 |
| base/radio/claude_radio/host_21.ogg | radio: talk |  | -1.3 | -20.8 | -20.5 | +0.2 | 0 | 28.40 | 2 | 44100 |
| base/radio/claude_radio/host_22.ogg | radio: talk |  | -1.1 | -21.0 | -20.7 | -0.0 | 0 | 28.27 | 2 | 44100 |
| base/radio/claude_radio/host_23.ogg | radio: talk |  | -1.1 | -21.0 | -20.6 | +0.1 | 0 | 27.97 | 2 | 44100 |
| base/radio/claude_radio/host_round.ogg | radio: talk |  | -1.4 | -21.0 | -20.7 | +0.1 | 0 | 21.74 | 2 | 44100 |
| base/radio/claude_radio/host_set_01.ogg | radio: talk |  | -1.0 | -21.2 | -20.9 | -0.2 | 0 | 34.50 | 2 | 44100 |
| base/radio/claude_radio/host_set_02.ogg | radio: talk |  | -1.3 | -21.2 | -21.0 | -0.3 | 0 | 26.72 | 2 | 44100 |
| base/radio/claude_radio/host_set_03.ogg | radio: talk |  | -1.5 | -21.4 | -21.0 | -0.3 | 0 | 33.20 | 2 | 44100 |
| base/radio/claude_radio/host_set_04.ogg | radio: talk |  | -0.9 | -20.9 | -20.6 | +0.2 | 0 | 31.29 | 2 | 44100 |
| base/radio/claude_radio/host_set_05.ogg | radio: talk |  | -1.1 | -21.1 | -20.8 | -0.1 | 0 | 22.97 | 2 | 44100 |
| base/radio/claude_radio/host_set_06.ogg | radio: talk |  | -1.4 | -21.1 | -20.8 | -0.0 | 0 | 30.80 | 2 | 44100 |
| base/radio/claude_radio/host_set_07.ogg | radio: talk |  | -1.3 | -21.1 | -20.7 | -0.0 | 0 | 28.52 | 2 | 44100 |
| base/radio/claude_radio/host_set_08.ogg | radio: talk |  | -1.5 | -21.0 | -20.7 | +0.0 | 0 | 33.28 | 2 | 44100 |
| base/radio/claude_radio/host_set_09.ogg | radio: talk |  | -1.3 | -21.3 | -21.0 | -0.3 | 0 | 31.48 | 2 | 44100 |
| base/radio/claude_radio/host_set_10.ogg | radio: talk |  | -1.6 | -21.1 | -20.8 | -0.0 | 0 | 24.31 | 2 | 44100 |
| base/radio/claude_radio/host_set_11.ogg | radio: talk |  | -1.5 | -21.1 | -20.8 | -0.1 | 0 | 25.03 | 2 | 44100 |
| base/radio/claude_radio/host_set_12.ogg | radio: talk |  | -1.4 | -20.8 | -20.6 | +0.1 | 0 | 30.35 | 2 | 44100 |
| base/radio/claude_radio/idle_process.ogg | radio: song |  | -1.0 | -16.0 | -16.0 | +0.0 | 0 | 155.11 | 2 | 44100 |
| base/radio/claude_radio/last_call.ogg | radio: song |  | -1.2 | -16.0 | -16.0 | -0.0 | 0 | 151.09 | 2 | 44100 |
| base/radio/claude_radio/last_ferry.ogg | radio: song |  | -0.2 | -16.0 | -15.9 | +0.1 | 0 | 150.94 | 2 | 44100 |
| base/radio/claude_radio/late_again.ogg | radio: song |  | -0.3 | -16.0 | -15.9 | +0.1 | 0 | 153.67 | 2 | 44100 |
| base/radio/claude_radio/long_way_round.ogg | radio: song |  | -0.7 | -16.0 | -16.0 | -0.0 | 0 | 152.42 | 2 | 44100 |
| base/radio/claude_radio/night_shift.ogg | radio: song |  | -0.3 | -16.0 | -16.0 | +0.0 | 0 | 141.80 | 2 | 44100 |
| base/radio/claude_radio/no_tricks.ogg | radio: song |  | 0.4 | -16.0 | -16.0 | -0.0 | 19 | 196.84 | 2 | 44100 |
| base/radio/claude_radio/one_note_different.ogg | radio: song |  | -0.9 | -16.0 | -16.0 | -0.0 | 0 | 159.64 | 2 | 44100 |
| base/radio/claude_radio/overpass.ogg | radio: song |  | -0.8 | -16.0 | -16.0 | -0.0 | 0 | 137.07 | 2 | 44100 |
| base/radio/claude_radio/paid_in_full.ogg | radio: song |  | -0.4 | -16.0 | -15.9 | +0.1 | 0 | 177.89 | 2 | 44100 |
| base/radio/claude_radio/paper_boats.ogg | radio: song |  | -1.2 | -16.0 | -16.0 | +0.0 | 0 | 152.27 | 2 | 44100 |
| base/radio/claude_radio/parking_structure_bossa.ogg | radio: song |  | -0.6 | -16.0 | -16.0 | -0.0 | 0 | 134.07 | 2 | 44100 |
| base/radio/claude_radio/rate_limit.ogg | radio: song |  | -0.1 | -16.0 | -15.7 | +0.2 | 0 | 182.15 | 2 | 44100 |
| base/radio/claude_radio/ring_road.ogg | radio: song |  | -1.3 | -16.0 | -16.0 | -0.0 | 0 | 129.37 | 2 | 44100 |
| base/radio/claude_radio/round_again.ogg | radio: song |  | -0.8 | -16.0 | -16.0 | -0.0 | 0 | 155.61 | 2 | 44100 |
| base/radio/claude_radio/sea_wall.ogg | radio: song |  | -0.6 | -16.0 | -15.9 | +0.1 | 0 | 142.03 | 2 | 44100 |
| base/radio/claude_radio/seven.ogg | radio: song |  | -0.4 | -16.0 | -15.9 | +0.1 | 0 | 167.68 | 2 | 44100 |
| base/radio/claude_radio/sideways.ogg | radio: song |  | -0.9 | -16.0 | -16.0 | +0.0 | 0 | 158.33 | 2 | 44100 |
| base/radio/claude_radio/slack_water.ogg | radio: song |  | -1.1 | -16.0 | -15.9 | +0.1 | 0 | 124.52 | 2 | 44100 |
| base/radio/claude_radio/small_hours.ogg | radio: song |  | 0.0 | -16.0 | -16.0 | +0.0 | 2 | 142.40 | 2 | 44100 |
| base/radio/claude_radio/sodium_lights.ogg | radio: song |  | -0.6 | -16.0 | -16.0 | -0.0 | 0 | 146.39 | 2 | 44100 |
| base/radio/claude_radio/story_001.ogg | radio: talk |  | -0.4 | -18.3 | -17.6 | +3.1 | 0 | 116.41 | 2 | 44100 |
| base/radio/claude_radio/story_002.ogg | radio: talk |  | -0.6 | -18.4 | -17.7 | +3.0 | 0 | 116.46 | 2 | 44100 |
| base/radio/claude_radio/temperature_zero.ogg | radio: song |  | -0.4 | -16.0 | -16.0 | +0.0 | 0 | 141.77 | 2 | 44100 |
| base/radio/claude_radio/three_endings.ogg | radio: song |  | 0.2 | -16.0 | -15.7 | +0.3 | 2 | 160.56 | 2 | 44100 |
| base/radio/claude_radio/token_ring.ogg | radio: song |  | -0.4 | -16.0 | -16.0 | -0.0 | 0 | 149.44 | 2 | 44100 |
| base/radio/claude_radio/wet_asphalt.ogg | radio: song |  | -0.4 | -16.0 | -16.0 | -0.0 | 0 | 149.95 | 2 | 44100 |
| example/radio/open_frequency/notice.ogg | radio: talk |  | -1.2 | -20.8 | -20.6 | +0.2 | 0 | 30.56 | 2 | 44100 |
| example/sounds/runabout_horn.wav | mod |  | -7.3 | -14.6 | -14.6 | +0.0 | 0 | 0.50 | 1 | 22050 |

## Faults

None.

## Notes

- clipped (reported): mods/base/radio/claude_radio/already_started.ogg (0 runs at full scale, 2 samples over)
- clipped (reported): mods/base/radio/claude_radio/no_tricks.ogg (0 runs at full scale, 19 samples over)
- clipped (reported): mods/base/radio/claude_radio/small_hours.ogg (0 runs at full scale, 2 samples over)
- clipped (reported): mods/base/radio/claude_radio/three_endings.ogg (0 runs at full scale, 2 samples over)
- named by nothing: mods/base/radio/claude_radio/host_01.ogg
- named by nothing: mods/base/radio/claude_radio/host_02.ogg
- named by nothing: mods/base/radio/claude_radio/host_13.ogg
- over on its own (reported): mods/base/radio/claude_radio/already_started.ogg peaks at +0.27 dBFS in the file, -1.73 as played, through its gain_db of -2.0
- over on its own (reported): mods/base/radio/claude_radio/no_tricks.ogg peaks at +0.35 dBFS in the file, -1.65 as played, through its gain_db of -2.0
- over on its own (reported): mods/base/radio/claude_radio/small_hours.ogg peaks at +0.04 dBFS in the file, -1.96 as played, through its gain_db of -2.0
- over on its own (reported): mods/base/radio/claude_radio/three_endings.ogg peaks at +0.20 dBFS in the file, -1.80 as played, through its gain_db of -2.0

166 files on disk, 199 names in the data and the core's defaults.
