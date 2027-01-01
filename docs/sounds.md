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
| gun | a M4 fired by you | sounds/m4.wav | -19.4 | +0.0 | Gunfire | +0.0 | reach 20.0 at 3.5 m | -16.5 |
| foley | you land hard | sounds/land.wav | -19.6 | -5.0 | Foley | +0.0 | reach 4.0 at 3.5 m | -24.1 |
| foley | your round meets metal 10 m off | sounds/impacts/impact_metal_1.wav | -20.4 | -8.0 | Foley | +0.0 | reach 4.0 at 10.0 m | -37.9 |
| foley | your round meets asphalt 10 m off | sounds/impacts/impact_asphalt_1.wav | -20.4 | -6.0 | Foley | +0.0 | reach 4.0 at 10.0 m | -35.9 |
| foley | you are hurt (flat) | sounds/hurt.wav | -17.3 | -6.0 | Foley | +0.0 | flat | -23.3 |
| engine | your car's engine, foot down, half way up the revs | sounds/engine.wav | -18.6 | -4.5 | Engines | -3.0 | reach 9.0 at 7.0 m | -24.6 |
| engine | the helicopter's engine at a hover, lever centred | sounds/aero_engine.wav | -20.9 | -3.1 | Engines | -3.0 | reach 22.0 at 13.0 m | -23.8 |
| song | your car radio, its loudest song | esswalaby/radio/low_light/fries_in_the_bag.mp3 | -11.6 | -0.6 | RadioMusic | -5.0 | flat | -17.2 |
| radio | your car radio, its loudest talk | le/radio/open_frequency/notice.ogg | -21.1 | +0.0 | RadioHosts | -5.0 | flat | -26.1 |

| rule | the loudest under | heard | the quietest over | heard | gap (dB) | at least | |
|---|---|---:|---|---:|---:|---:|---|
| footsteps under the guns | you are hurt (flat) | -23.3 | a Shotgun fired by you | -19.9 | 3.5 | 3.0 | ok |
| the radio under the engine | your car radio, its loudest talk | -26.1 | your car's engine, foot down, half way up the revs | -24.6 | 1.5 | 0.0 | ok |

Each bus as shipped (dB, with the buses it sends through): Crashes -3.0, Engines -3.0, Explosions +0.0, Foley +0.0, Gunfire +0.0, Horns -3.0, Master +0.0, RadioHosts -5.0, RadioMusic -5.0, RadioOutsideMusic -9.0, Sirens -3.0, Voices +0.0.

## Kinds

| kind | median loud (dBFS) | files |
|---|---:|---:|
| loop: place | -19.6 | 9 |
| loop: vehicle | -17.3 | 22 |
| mod | -14.6 | 5 |
| one-shot: arcade | -14.4 | 4 |
| one-shot: guitar | -26.2 | 8 |
| one-shot: gun | -20.2 | 6 |
| one-shot: hit | -20.5 | 79 |
| one-shot: place | -23.7 | 5 |
| one-shot: signal | -18.3 | 6 |
| one-shot: step | -26.4 | 62 |
| one-shot: voice | -14.6 | 6 |
| place: bed | -24.0 | 12 |
| radio: song | -16.0 | 90 |
| radio: talk | -20.7 | 39 |
| voice: announcement | -19.6 | 32 |
| weather: bed | -21.5 | 6 |
| weather: thunder | -25.1 | 3 |

## The stand-ins (`mods/base/sounds/`)

| file | kind | made by | peak | rms | loud | off | clip | length (s) | ch | Hz |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| aero_engine.wav | loop: vehicle | a recording: credits.md | -6.0 | -17.5 | -17.5 | -0.2 | 0 | 1.00 | 1 | 44100 |
| armored_diesel.wav | loop: vehicle | a recording: credits.md | -6.0 | -14.7 | -14.7 | +2.6 | 0 | 2.00 | 1 | 44100 |
| bat.wav | one-shot: hit | a recording: credits.md | -1.0 | -19.3 | -19.3 | +1.2 | 0 | 0.30 | 1 | 44100 |
| beam_hum.wav | loop: place | `tools/make_beam_sound.py` | -6.0 | -13.1 | -13.7 | +5.9 | 0 | 2.00 | 1 | 44100 |
| borg_v8.wav | loop: vehicle | a recording: credits.md | -6.0 | -16.5 | -16.6 | +0.7 | 0 | 3.00 | 1 | 44100 |
| car_door_close.wav | one-shot: hit | a recording: credits.md | -4.8 | -22.6 | -21.8 | -1.3 | 0 | 0.74 | 1 | 44100 |
| car_door_open.wav | one-shot: hit | a recording: credits.md | -1.3 | -18.5 | -17.8 | +2.7 | 0 | 0.50 | 1 | 44100 |
| crash_1.wav | one-shot: hit | `tools/make_codex_foley.py` | -2.1 | -16.8 | -18.4 | +2.1 | 0 | 0.60 | 1 | 44100 |
| crash_2.wav | one-shot: hit | `tools/make_codex_foley.py` | -3.0 | -19.9 | -22.1 | -1.6 | 0 | 0.61 | 1 | 44100 |
| crash_3.wav | one-shot: hit | `tools/make_codex_foley.py` | -4.9 | -22.7 | -22.4 | -1.9 | 0 | 1.52 | 1 | 44100 |
| crash_4.wav | one-shot: hit | a recording: credits.md | -1.8 | -18.1 | -18.4 | +2.1 | 0 | 0.60 | 1 | 44100 |
| crash_5.wav | one-shot: hit | a recording: credits.md | -3.6 | -20.9 | -22.1 | -1.6 | 0 | 0.70 | 1 | 44100 |
| crash_6.wav | one-shot: hit | a recording: credits.md | -3.1 | -21.7 | -22.4 | -1.9 | 0 | 1.50 | 1 | 44100 |
| door_close.wav | one-shot: hit | a recording: credits.md | -1.0 | -23.1 | -21.8 | -1.3 | 0 | 0.74 | 1 | 44100 |
| door_locked.wav | one-shot: hit | a recording: credits.md | -1.0 | -21.6 | -21.2 | -0.7 | 0 | 0.78 | 1 | 44100 |
| door_open.wav | one-shot: hit | a recording: credits.md | -1.0 | -18.5 | -18.5 | +2.0 | 0 | 0.38 | 1 | 44100 |
| engine.wav | loop: vehicle | a recording: credits.md | -6.0 | -15.4 | -15.4 | +1.9 | 0 | 1.00 | 1 | 44100 |
| engine_start.wav | one-shot: hit | a recording: credits.md | -3.0 | -18.4 | -17.8 | +2.7 | 0 | 2.18 | 1 | 44100 |
| explosion.wav | one-shot: gun | `tools/make_sounds.py` | -1.0 | -20.8 | -19.2 | +1.0 | 0 | 1.90 | 1 | 44100 |
| fire.wav | loop: vehicle | a recording: credits.md | -6.0 | -19.3 | -19.4 | -2.0 | 0 | 4.00 | 1 | 44100 |
| glass.wav | one-shot: hit | `tools/make_codex_foley.py` | -1.9 | -22.8 | -23.9 | -3.4 | 0 | 1.24 | 1 | 44100 |
| glass_2.wav | one-shot: hit | a recording: credits.md | -3.4 | -24.0 | -23.9 | -3.4 | 0 | 1.25 | 1 | 44100 |
| heartbeat.wav | one-shot: signal | `tools/make_codex_foley.py` | -3.6 | -16.6 | -18.3 | -0.0 | 0 | 0.52 | 1 | 44100 |
| home_hull_return.wav | one-shot: signal | `tools/make_home_hull_sound.py` | -6.0 | -17.9 | -18.3 | +0.0 | 0 | 1.60 | 1 | 44100 |
| horn.wav | loop: vehicle | a recording: credits.md | -6.0 | -17.1 | -17.2 | +0.1 | 0 | 0.50 | 1 | 44100 |
| hurt.wav | one-shot: hit | `tools/make_codex_foley.py` | -1.1 | -15.0 | -17.2 | +3.3 | 0 | 0.55 | 1 | 44100 |
| inboard_v8.wav | loop: vehicle | a recording: credits.md | -6.0 | -18.2 | -18.1 | -0.8 | 0 | 2.00 | 1 | 44100 |
| jet_engine.wav | loop: vehicle | a recording: credits.md | -6.0 | -17.9 | -17.9 | -0.6 | 0 | 2.00 | 1 | 44100 |
| knife.wav | one-shot: hit | a recording: credits.md | -1.0 | -18.5 | -18.5 | +2.0 | 0 | 0.29 | 1 | 44100 |
| land.wav | one-shot: hit | a recording: credits.md | -1.0 | -18.7 | -18.7 | +1.8 | 0 | 0.38 | 1 | 44100 |
| launcher.wav | one-shot: gun | `tools/make_sounds.py` | -1.0 | -16.8 | -16.8 | +3.4 | 0 | 0.40 | 1 | 44100 |
| lockon.wav | one-shot: signal | `tools/make_lockon_sound.py` | -6.0 | -12.1 | -12.8 | +5.5 | 0 | 0.62 | 1 | 44100 |
| m4.wav | one-shot: gun |  | -1.6 | -18.9 | -18.9 | +1.3 | 0 | 0.36 | 1 | 44100 |
| metro_arrive_open.wav | one-shot: voice |  | -3.0 | -16.1 | -15.3 | -0.7 | 0 | 1.60 | 1 | 22050 |
| metro_arrive_under.wav | one-shot: voice | `tools/make_metro_voice_sounds.py` | -3.0 | -15.4 | -13.9 | +0.7 | 0 | 2.40 | 1 | 22050 |
| metro_closing_open.wav | one-shot: voice |  | -3.0 | -8.1 | -7.9 | +6.8 | 0 | 1.10 | 1 | 22050 |
| metro_closing_under.wav | one-shot: voice | `tools/make_metro_voice_sounds.py` | -3.0 | -8.5 | -8.2 | +6.4 | 0 | 1.10 | 1 | 22050 |
| metro_doors_open.wav | one-shot: voice |  | -3.0 | -17.1 | -16.8 | -2.2 | 0 | 0.96 | 1 | 22050 |
| metro_doors_under.wav | one-shot: voice | `tools/make_metro_voice_sounds.py` | -3.0 | -16.5 | -15.7 | -1.0 | 0 | 1.44 | 1 | 22050 |
| mill_belt.wav | loop: place | `tools/make_mill_drive_sounds.py` | -6.0 | -27.1 | -27.2 | -7.5 | 0 | 4.00 | 1 | 22050 |
| mill_falls.wav | loop: place | `tools/make_mill_sounds.py` | -6.0 | -16.7 | -16.7 | +2.9 | 0 | 4.00 | 1 | 22050 |
| mill_grind.wav | loop: place | `tools/make_mill_drive_sounds.py` | -6.0 | -20.3 | -20.3 | -0.7 | 0 | 4.00 | 1 | 22050 |
| mill_stones.wav | loop: place | `tools/make_mill_sounds.py` | -6.0 | -19.5 | -19.6 | +0.1 | 0 | 4.00 | 1 | 22050 |
| mill_wheel.wav | loop: place | `tools/make_mill_sounds.py` | -6.0 | -23.3 | -22.6 | -2.9 | 0 | 5.00 | 1 | 22050 |
| outboard.ogg | loop: vehicle | a recording: credits.md | -6.6 | -19.9 | -20.1 | -2.8 | 0 | 2.00 | 2 | 44100 |
| pistol.wav | one-shot: gun | `tools/make_sounds.py` | -1.0 | -21.3 | -21.3 | -1.1 | 0 | 0.35 | 1 | 44100 |
| place_chapel.wav | place: bed | a recording: credits.md | -8.9 | -23.5 | -23.5 | +0.5 | 0 | 8.00 | 1 | 22050 |
| place_farm.wav | place: bed | a recording: credits.md | -6.0 | -25.6 | -25.5 | -1.5 | 0 | 8.00 | 1 | 22050 |
| place_metro.wav | place: bed | a recording: credits.md | -11.8 | -24.0 | -24.0 | +0.0 | 0 | 8.00 | 1 | 22050 |
| place_mill.wav | place: bed | a recording: credits.md | -8.8 | -24.1 | -24.0 | -0.0 | 0 | 8.00 | 1 | 22050 |
| place_pub.wav | place: bed | a recording: credits.md | -10.5 | -24.1 | -24.0 | -0.0 | 0 | 8.00 | 1 | 22050 |
| place_quarry.wav | place: bed | a recording: credits.md | -6.9 | -24.0 | -24.0 | -0.0 | 0 | 8.00 | 1 | 22050 |
| place_river_wharf.wav | place: bed | a recording: credits.md | -6.0 | -22.6 | -22.6 | +1.4 | 0 | 4.00 | 1 | 44100 |
| police_v8.wav | loop: vehicle | a recording: credits.md | -6.0 | -15.8 | -15.9 | +1.5 | 0 | 3.00 | 1 | 44100 |
| power_fist.wav | one-shot: hit | a recording: credits.md | -1.0 | -18.1 | -19.7 | +0.8 | 0 | 0.50 | 1 | 44100 |
| punch.wav | one-shot: hit | `tools/make_codex_foley.py` | -1.2 | -15.3 | -15.3 | +5.2 | 0 | 0.25 | 1 | 44100 |
| punch_2.wav | one-shot: hit | a recording: credits.md | -1.9 | -15.3 | -15.3 | +5.2 | 0 | 0.26 | 1 | 44100 |
| quarry_belt.wav | loop: place | `tools/make_quarry_drive_sounds.py` | -6.0 | -25.5 | -25.6 | -5.9 | 0 | 4.00 | 1 | 22050 |
| quarry_crusher.wav | loop: place | `tools/make_quarry_drive_sounds.py` | -6.0 | -19.6 | -19.6 | +0.1 | 0 | 4.00 | 1 | 22050 |
| quarry_winch.wav | loop: place | `tools/make_quarry_drive_sounds.py` | -6.0 | -19.6 | -19.6 | +0.0 | 0 | 4.00 | 1 | 22050 |
| rain_heavy.wav | weather: bed | a recording: credits.md | -6.0 | -20.6 | -20.6 | +0.9 | 0 | 8.00 | 1 | 44100 |
| rain_light.wav | weather: bed | a recording: credits.md | -6.0 | -21.6 | -21.6 | -0.2 | 0 | 8.00 | 1 | 44100 |
| rain_roof.wav | weather: bed | a recording: credits.md | -6.0 | -21.3 | -21.3 | +0.2 | 0 | 8.00 | 1 | 44100 |
| rain_tin.wav | weather: bed | a recording: credits.md | -6.0 | -22.9 | -22.8 | -1.4 | 0 | 6.00 | 1 | 44100 |
| shop_bell.wav | one-shot: signal | a recording: credits.md | -6.0 | -18.8 | -19.1 | -0.8 | 0 | 1.00 | 1 | 44100 |
| shotgun.wav | one-shot: gun | `tools/make_sounds.py` | -1.0 | -21.9 | -22.3 | -2.0 | 0 | 0.70 | 1 | 44100 |
| siren_containment.wav | loop: vehicle |  | -6.0 | -12.7 | -12.7 | +4.6 | 0 | 1.60 | 1 | 44100 |
| siren_hi_lo.wav | loop: vehicle | `tools/make_sounds.py` | -6.0 | -9.7 | -9.7 | +7.6 | 0 | 1.20 | 1 | 44100 |
| siren_wail.wav | loop: vehicle | `tools/make_sounds.py` | -6.0 | -9.8 | -9.8 | +7.5 | 0 | 3.00 | 1 | 44100 |
| siren_yelp.wav | loop: vehicle | `tools/make_sounds.py` | -6.0 | -9.8 | -9.8 | +7.5 | 0 | 0.32 | 1 | 44100 |
| skateboard_grind.ogg | loop: vehicle | a recording: credits.md | -6.7 | -19.7 | -19.7 | -2.4 | 0 | 2.00 | 2 | 44100 |
| skateboard_land.ogg | one-shot: hit | a recording: credits.md | -1.7 | -24.1 | -23.5 | -3.0 | 0 | 0.60 | 2 | 44100 |
| skateboard_roll.ogg | loop: vehicle | a recording: credits.md | -6.7 | -17.4 | -17.4 | -0.1 | 0 | 2.00 | 2 | 44100 |
| skid.wav | loop: vehicle | a recording: credits.md | -6.0 | -17.2 | -18.2 | -0.9 | 0 | 1.20 | 1 | 44100 |
| smg.wav | one-shot: gun | `tools/make_sounds.py` | -1.0 | -21.3 | -21.3 | -1.0 | 0 | 0.22 | 1 | 44100 |
| splash.wav | one-shot: hit | `tools/make_codex_foley.py` | -3.3 | -23.7 | -23.0 | -2.5 | 0 | 3.74 | 1 | 44100 |
| splash_2.wav | one-shot: hit | a recording: credits.md | -6.6 | -24.6 | -23.0 | -2.5 | 0 | 2.00 | 1 | 44100 |
| thunder_far.wav | weather: thunder | a recording: credits.md | -6.0 | -26.3 | -25.1 | +0.0 | 0 | 8.00 | 1 | 44100 |
| thunder_mid.wav | weather: thunder | a recording: credits.md | -6.0 | -26.8 | -23.5 | +1.6 | 0 | 6.00 | 1 | 44100 |
| thunder_near.wav | weather: thunder | a recording: credits.md | -6.0 | -28.3 | -25.4 | -0.3 | 0 | 4.00 | 1 | 44100 |
| tiller_skiff.wav | loop: vehicle | a recording: credits.md | -6.0 | -18.8 | -18.7 | -1.4 | 0 | 2.00 | 1 | 44100 |
| train_brake.wav | one-shot: signal | a recording: credits.md | -7.3 | -19.4 | -19.0 | -0.7 | 0 | 1.60 | 1 | 22050 |
| train_chime.wav | one-shot: signal | a recording: credits.md | -7.5 | -15.9 | -15.6 | +2.7 | 0 | 1.40 | 1 | 22050 |
| train_roar.wav | loop: vehicle | a recording: credits.md | -6.0 | -18.6 | -18.6 | -1.3 | 0 | 4.00 | 1 | 22050 |
| train_squeal.wav | loop: vehicle | a recording: credits.md | -6.0 | -16.4 | -16.3 | +1.0 | 0 | 3.00 | 1 | 22050 |
| truck_diesel.wav | loop: vehicle | a recording: credits.md | -6.0 | -16.3 | -16.3 | +1.1 | 0 | 3.00 | 1 | 44100 |
| tyres_wet.wav | weather: bed | a recording: credits.md | -6.0 | -19.5 | -19.5 | +2.0 | 0 | 4.00 | 1 | 44100 |
| vtol_ducted.wav | loop: vehicle | a recording: credits.md | -6.0 | -18.8 | -18.8 | -1.5 | 0 | 2.00 | 1 | 44100 |
| wind.wav | weather: bed | a recording: credits.md | -6.0 | -23.4 | -23.3 | -1.9 | 0 | 12.00 | 1 | 44100 |
| announce/ditch_line/arriving_college_hill_back.wav | voice: announcement |  | -3.0 | -19.6 | -19.3 | +0.3 | 0 | 2.27 | 1 | 22050 |
| announce/ditch_line/arriving_college_hill_out.wav | voice: announcement |  | -3.0 | -17.1 | -16.8 | +2.7 | 0 | 2.60 | 1 | 22050 |
| announce/ditch_line/arriving_south_ditch_back.wav | voice: announcement |  | -3.0 | -18.0 | -17.7 | +1.9 | 0 | 2.24 | 1 | 22050 |
| announce/ditch_line/arriving_south_ditch_out.wav | voice: announcement |  | -3.0 | -17.2 | -16.9 | +2.7 | 0 | 2.66 | 1 | 22050 |
| announce/ditch_line/arriving_stanehollow_back.wav | voice: announcement |  | -3.0 | -20.4 | -20.2 | -0.6 | 0 | 2.26 | 1 | 22050 |
| announce/ditch_line/arriving_stanehollow_out.wav | voice: announcement |  | -3.0 | -19.6 | -19.3 | +0.3 | 0 | 2.67 | 1 | 22050 |
| announce/ditch_line/arriving_stanehollow_quarry_back.wav | voice: announcement |  | -3.0 | -20.6 | -20.3 | -0.8 | 0 | 2.30 | 1 | 22050 |
| announce/ditch_line/arriving_stanehollow_quarry_out.wav | voice: announcement |  | -3.0 | -18.5 | -18.3 | +1.3 | 0 | 2.31 | 1 | 22050 |
| announce/ditch_line/arriving_yards_back.wav | voice: announcement |  | -3.0 | -17.6 | -17.3 | +2.3 | 0 | 2.74 | 1 | 22050 |
| announce/ditch_line/arriving_yards_out.wav | voice: announcement |  | -3.0 | -16.8 | -16.5 | +3.0 | 0 | 2.55 | 1 | 22050 |
| announce/ditch_line/next_college_hill.wav | voice: announcement |  | -3.0 | -22.6 | -22.8 | -3.2 | 0 | 2.12 | 1 | 22050 |
| announce/ditch_line/next_south_ditch.wav | voice: announcement |  | -3.0 | -21.2 | -21.2 | -1.6 | 0 | 2.07 | 1 | 22050 |
| announce/ditch_line/next_stanehollow.wav | voice: announcement |  | -3.0 | -18.5 | -18.4 | +1.1 | 0 | 1.73 | 1 | 22050 |
| announce/ditch_line/next_stanehollow_quarry.wav | voice: announcement |  | -3.0 | -20.9 | -20.8 | -1.2 | 0 | 2.45 | 1 | 22050 |
| announce/ditch_line/next_yards.wav | voice: announcement |  | -3.0 | -20.8 | -20.8 | -1.2 | 0 | 1.88 | 1 | 22050 |
| announce/ditch_line/stand_clear.wav | voice: announcement |  | -3.0 | -20.0 | -20.0 | -0.4 | 0 | 2.12 | 1 | 22050 |
| announce/ditch_line/terminates.wav | voice: announcement |  | -3.0 | -18.2 | -18.4 | +1.2 | 0 | 1.58 | 1 | 22050 |
| announce/ditch_line/this_college_hill.wav | voice: announcement |  | -3.0 | -19.6 | -19.6 | -0.0 | 0 | 1.27 | 1 | 22050 |
| announce/ditch_line/this_south_ditch.wav | voice: announcement |  | -3.0 | -20.9 | -22.1 | -2.5 | 0 | 1.30 | 1 | 22050 |
| announce/ditch_line/this_stanehollow.wav | voice: announcement |  | -3.0 | -19.1 | -19.4 | +0.2 | 0 | 1.06 | 1 | 22050 |
| announce/ditch_line/this_stanehollow_quarry.wav | voice: announcement |  | -3.0 | -18.5 | -18.7 | +0.8 | 0 | 1.40 | 1 | 22050 |
| announce/ditch_line/this_yards.wav | voice: announcement |  | -3.0 | -18.7 | -18.7 | +0.9 | 0 | 1.13 | 1 | 22050 |
| announce/megacorp_wendwater/arriving_megacorp_tower_north_back.wav | voice: announcement |  | -3.0 | -19.6 | -19.5 | +0.0 | 0 | 2.90 | 1 | 22050 |
| announce/megacorp_wendwater/arriving_megacorp_tower_north_out.wav | voice: announcement |  | -3.0 | -19.5 | -19.3 | +0.2 | 0 | 2.86 | 1 | 22050 |
| announce/megacorp_wendwater/arriving_megacorp_wendwater_back.wav | voice: announcement |  | -3.0 | -20.2 | -19.9 | -0.4 | 0 | 2.79 | 1 | 22050 |
| announce/megacorp_wendwater/arriving_megacorp_wendwater_out.wav | voice: announcement |  | -3.0 | -19.5 | -19.2 | +0.4 | 0 | 2.87 | 1 | 22050 |
| announce/megacorp_wendwater/next_megacorp_tower_north.wav | voice: announcement |  | -3.0 | -20.9 | -21.0 | -1.5 | 0 | 2.31 | 1 | 22050 |
| announce/megacorp_wendwater/next_megacorp_wendwater.wav | voice: announcement |  | -3.0 | -21.5 | -22.0 | -2.5 | 0 | 2.45 | 1 | 22050 |
| announce/megacorp_wendwater/stand_clear.wav | voice: announcement |  | -3.0 | -20.1 | -19.9 | -0.4 | 0 | 2.18 | 1 | 22050 |
| announce/megacorp_wendwater/terminates.wav | voice: announcement |  | -3.0 | -20.1 | -20.4 | -0.9 | 0 | 1.57 | 1 | 22050 |
| announce/megacorp_wendwater/this_megacorp_tower_north.wav | voice: announcement |  | -3.0 | -20.8 | -20.6 | -1.0 | 0 | 1.56 | 1 | 22050 |
| announce/megacorp_wendwater/this_megacorp_wendwater.wav | voice: announcement |  | -3.0 | -19.6 | -20.1 | -0.5 | 0 | 1.66 | 1 | 22050 |
| arcade/coin.wav | one-shot: arcade | `tools/make_play_sounds.py` | -8.0 | -13.0 | -13.0 | +1.4 | 0 | 0.34 | 1 | 44100 |
| arcade/crash.wav | one-shot: arcade | `tools/make_play_sounds.py` | -6.0 | -12.6 | -13.6 | +0.8 | 0 | 0.70 | 1 | 44100 |
| arcade/move.wav | one-shot: arcade | `tools/make_play_sounds.py` | -10.5 | -15.2 | -15.2 | -0.8 | 0 | 0.06 | 1 | 44100 |
| arcade/pass.wav | one-shot: arcade | `tools/make_play_sounds.py` | -10.5 | -15.2 | -15.2 | -0.8 | 0 | 0.08 | 1 | 44100 |
| bodyfall/bodyfall_hard_1.wav | one-shot: hit | a recording: credits.md | -1.0 | -18.1 | -18.0 | +2.5 | 0 | 0.48 | 1 | 44100 |
| bodyfall/bodyfall_hard_2.wav | one-shot: hit | a recording: credits.md | -1.0 | -19.6 | -19.4 | +1.1 | 0 | 0.48 | 1 | 44100 |
| bodyfall/bodyfall_hard_3.wav | one-shot: hit | a recording: credits.md | -2.5 | -19.6 | -20.4 | +0.1 | 0 | 0.48 | 1 | 44100 |
| bodyfall/bodyfall_metal_1.wav | one-shot: hit | a recording: credits.md | -1.3 | -19.3 | -20.4 | +0.1 | 0 | 0.64 | 1 | 44100 |
| bodyfall/bodyfall_metal_2.wav | one-shot: hit | a recording: credits.md | -2.6 | -20.3 | -20.5 | +0.0 | 0 | 0.64 | 1 | 44100 |
| bodyfall/bodyfall_metal_3.wav | one-shot: hit | a recording: credits.md | -1.0 | -22.2 | -20.9 | -0.4 | 0 | 0.64 | 1 | 44100 |
| bodyfall/bodyfall_soft_1.wav | one-shot: hit | a recording: credits.md | -1.0 | -18.5 | -19.0 | +1.5 | 0 | 0.42 | 1 | 44100 |
| bodyfall/bodyfall_soft_2.wav | one-shot: hit | a recording: credits.md | -1.0 | -16.9 | -18.6 | +1.9 | 0 | 0.42 | 1 | 44100 |
| bodyfall/bodyfall_soft_3.wav | one-shot: hit | a recording: credits.md | -3.2 | -18.4 | -18.8 | +1.7 | 0 | 0.42 | 1 | 44100 |
| branches/branches_air.wav | place: bed | `tools/make_branches_sounds.py` | -10.5 | -24.0 | -24.0 | +0.0 | 0 | 8.00 | 1 | 44100 |
| branches/branches_birds.wav | one-shot: place | `tools/make_branches_sounds.py` | -12.2 | -24.0 | -22.9 | +0.8 | 0 | 1.60 | 1 | 44100 |
| branches/branches_canopy.wav | place: bed | `tools/make_branches_sounds.py` | -9.7 | -24.0 | -24.0 | +0.0 | 0 | 8.00 | 1 | 44100 |
| branches/branches_cup.wav | one-shot: place | `tools/make_branches_sounds.py` | -3.5 | -27.1 | -26.6 | -2.9 | 0 | 4.30 | 1 | 44100 |
| branches/branches_lift.wav | place: bed | `tools/make_branches_sounds.py` | -13.0 | -24.0 | -24.0 | +0.0 | 0 | 8.00 | 1 | 44100 |
| branches/branches_motor.wav | place: bed | `tools/make_branches_sounds.py` | -13.2 | -24.0 | -24.0 | -0.0 | 0 | 8.00 | 1 | 44100 |
| branches/branches_neighbours.wav | one-shot: place | `tools/make_branches_sounds.py` | -9.2 | -24.0 | -23.7 | +0.0 | 0 | 7.60 | 1 | 44100 |
| branches/branches_service.wav | one-shot: place | `tools/make_branches_sounds.py` | -3.5 | -27.5 | -25.1 | -1.4 | 0 | 1.45 | 1 | 44100 |
| branches/branches_slide.wav | one-shot: place | `tools/make_branches_sounds.py` | -8.6 | -24.0 | -23.0 | +0.7 | 0 | 1.34 | 1 | 44100 |
| branches/branches_stone_1.wav | one-shot: step | a recording: credits.md | -1.0 | -29.1 | -28.1 | -1.7 | 0 | 0.50 | 1 | 44100 |
| branches/branches_stone_2.wav | one-shot: step | a recording: credits.md | -1.0 | -28.7 | -27.7 | -1.3 | 0 | 0.50 | 1 | 44100 |
| branches/branches_stone_3.wav | one-shot: step | a recording: credits.md | -3.5 | -28.1 | -27.1 | -0.7 | 0 | 0.50 | 1 | 44100 |
| branches/branches_water.wav | place: bed | `tools/make_branches_sounds.py` | -10.3 | -24.0 | -24.0 | -0.0 | 0 | 8.00 | 1 | 44100 |
| branches/branches_wood_1.wav | one-shot: step | a recording: credits.md | -2.2 | -25.5 | -27.1 | -0.7 | 0 | 0.50 | 1 | 44100 |
| branches/branches_wood_2.wav | one-shot: step | a recording: credits.md | -1.0 | -25.9 | -27.6 | -1.2 | 0 | 0.50 | 1 | 44100 |
| branches/branches_wood_3.wav | one-shot: step | a recording: credits.md | -1.0 | -25.6 | -27.2 | -0.8 | 0 | 0.50 | 1 | 44100 |
| guitar/n1.wav | one-shot: guitar |  | -6.0 | -22.3 | -23.4 | +2.9 | 0 | 1.60 | 1 | 44100 |
| guitar/n2.wav | one-shot: guitar |  | -6.0 | -21.3 | -21.9 | +4.3 | 0 | 1.60 | 1 | 44100 |
| guitar/n3.wav | one-shot: guitar |  | -6.0 | -23.6 | -24.5 | +1.7 | 0 | 1.60 | 1 | 44100 |
| guitar/n4.wav | one-shot: guitar |  | -6.0 | -25.6 | -27.0 | -0.7 | 0 | 1.60 | 1 | 44100 |
| guitar/n5.wav | one-shot: guitar |  | -6.0 | -26.6 | -28.0 | -1.7 | 0 | 1.60 | 1 | 44100 |
| guitar/n6.wav | one-shot: guitar |  | -6.0 | -25.9 | -26.9 | -0.7 | 0 | 1.60 | 1 | 44100 |
| guitar/n7.wav | one-shot: guitar |  | -6.0 | -26.3 | -27.3 | -1.1 | 0 | 1.60 | 1 | 44100 |
| guitar/n8.wav | one-shot: guitar | `tools/make_play_sounds.py` | -6.0 | -24.6 | -25.5 | +0.7 | 0 | 1.60 | 1 | 44100 |
| impacts/impact_asphalt_1.wav | one-shot: hit | a recording: credits.md | -1.0 | -21.5 | -21.5 | -1.0 | 0 | 0.25 | 1 | 44100 |
| impacts/impact_asphalt_2.wav | one-shot: hit | a recording: credits.md | -1.0 | -19.2 | -19.2 | +1.3 | 0 | 0.25 | 1 | 44100 |
| impacts/impact_asphalt_3.wav | one-shot: hit | a recording: credits.md | -1.0 | -19.4 | -19.4 | +1.1 | 0 | 0.25 | 1 | 44100 |
| impacts/impact_body_1.wav | one-shot: hit | a recording: credits.md | -1.0 | -19.1 | -19.1 | +1.4 | 0 | 0.20 | 1 | 44100 |
| impacts/impact_body_2.wav | one-shot: hit | a recording: credits.md | -1.0 | -21.0 | -21.0 | -0.5 | 0 | 0.20 | 1 | 44100 |
| impacts/impact_body_3.wav | one-shot: hit | a recording: credits.md | -2.4 | -18.8 | -18.8 | +1.7 | 0 | 0.20 | 1 | 44100 |
| impacts/impact_car_1.wav | one-shot: hit | a recording: credits.md | -4.9 | -20.5 | -20.5 | +0.0 | 0 | 0.31 | 1 | 44100 |
| impacts/impact_car_2.wav | one-shot: hit | a recording: credits.md | -4.7 | -20.3 | -20.3 | +0.2 | 0 | 0.31 | 1 | 44100 |
| impacts/impact_car_3.wav | one-shot: hit | a recording: credits.md | -2.3 | -19.5 | -19.5 | +1.0 | 0 | 0.31 | 1 | 44100 |
| impacts/impact_glass_1.wav | one-shot: hit | a recording: credits.md | -1.0 | -22.8 | -22.3 | -1.8 | 0 | 0.44 | 1 | 44100 |
| impacts/impact_glass_2.wav | one-shot: hit | a recording: credits.md | -1.1 | -21.3 | -21.8 | -1.3 | 0 | 0.44 | 1 | 44100 |
| impacts/impact_glass_3.wav | one-shot: hit | a recording: credits.md | -1.0 | -22.6 | -22.8 | -2.3 | 0 | 0.44 | 1 | 44100 |
| impacts/impact_grass_1.wav | one-shot: hit | a recording: credits.md | -3.4 | -18.2 | -18.2 | +2.3 | 0 | 0.25 | 1 | 44100 |
| impacts/impact_grass_2.wav | one-shot: hit | a recording: credits.md | -1.0 | -19.8 | -19.8 | +0.7 | 0 | 0.25 | 1 | 44100 |
| impacts/impact_grass_3.wav | one-shot: hit | a recording: credits.md | -1.0 | -20.7 | -20.7 | -0.2 | 0 | 0.25 | 1 | 44100 |
| impacts/impact_gravel_1.wav | one-shot: hit | a recording: credits.md | -1.0 | -22.4 | -22.4 | -1.9 | 0 | 0.31 | 1 | 44100 |
| impacts/impact_gravel_2.wav | one-shot: hit | a recording: credits.md | -1.0 | -21.4 | -21.4 | -0.9 | 0 | 0.31 | 1 | 44100 |
| impacts/impact_gravel_3.wav | one-shot: hit | a recording: credits.md | -1.0 | -19.3 | -19.3 | +1.2 | 0 | 0.31 | 1 | 44100 |
| impacts/impact_metal_1.wav | one-shot: hit | a recording: credits.md | -1.0 | -18.9 | -21.5 | -1.0 | 0 | 0.41 | 1 | 44100 |
| impacts/impact_metal_2.wav | one-shot: hit | a recording: credits.md | -1.0 | -19.7 | -22.2 | -1.7 | 0 | 0.41 | 1 | 44100 |
| impacts/impact_metal_3.wav | one-shot: hit | a recording: credits.md | -1.0 | -18.1 | -20.7 | -0.2 | 0 | 0.41 | 1 | 44100 |
| impacts/impact_pavement_1.wav | one-shot: hit | a recording: credits.md | -1.3 | -21.2 | -21.2 | -0.7 | 0 | 0.22 | 1 | 44100 |
| impacts/impact_pavement_2.wav | one-shot: hit | a recording: credits.md | -1.2 | -21.8 | -21.8 | -1.3 | 0 | 0.22 | 1 | 44100 |
| impacts/impact_pavement_3.wav | one-shot: hit | a recording: credits.md | -1.0 | -22.6 | -22.6 | -2.1 | 0 | 0.22 | 1 | 44100 |
| impacts/impact_stone_1.wav | one-shot: hit | a recording: credits.md | -1.0 | -23.3 | -23.3 | -2.8 | 0 | 0.28 | 1 | 44100 |
| impacts/impact_stone_2.wav | one-shot: hit | a recording: credits.md | -1.1 | -21.8 | -21.8 | -1.3 | 0 | 0.28 | 1 | 44100 |
| impacts/impact_stone_3.wav | one-shot: hit | a recording: credits.md | -1.0 | -22.7 | -22.7 | -2.2 | 0 | 0.28 | 1 | 44100 |
| impacts/impact_tiles_1.wav | one-shot: hit | a recording: credits.md | -2.0 | -20.5 | -20.5 | -0.0 | 0 | 0.29 | 1 | 44100 |
| impacts/impact_tiles_2.wav | one-shot: hit | a recording: credits.md | -1.4 | -20.1 | -20.1 | +0.4 | 0 | 0.29 | 1 | 44100 |
| impacts/impact_tiles_3.wav | one-shot: hit | a recording: credits.md | -1.0 | -22.7 | -22.7 | -2.2 | 0 | 0.29 | 1 | 44100 |
| impacts/impact_water_1.wav | one-shot: hit | a recording: credits.md | -1.0 | -20.5 | -20.5 | -0.0 | 0 | 0.34 | 1 | 44100 |
| impacts/impact_water_2.wav | one-shot: hit | a recording: credits.md | -1.0 | -21.1 | -21.1 | -0.6 | 0 | 0.34 | 1 | 44100 |
| impacts/impact_water_3.wav | one-shot: hit | a recording: credits.md | -1.6 | -19.8 | -19.8 | +0.7 | 0 | 0.34 | 1 | 44100 |
| impacts/impact_wood_1.wav | one-shot: hit | a recording: credits.md | -1.0 | -19.8 | -19.8 | +0.7 | 0 | 0.27 | 1 | 44100 |
| impacts/impact_wood_2.wav | one-shot: hit | a recording: credits.md | -1.0 | -19.8 | -19.8 | +0.7 | 0 | 0.27 | 1 | 44100 |
| impacts/impact_wood_3.wav | one-shot: hit | a recording: credits.md | -1.0 | -21.0 | -21.0 | -0.5 | 0 | 0.27 | 1 | 44100 |
| impacts/ricochet_1.wav | one-shot: hit | a recording: credits.md | -1.0 | -19.9 | -19.6 | +0.9 | 0 | 0.61 | 1 | 44100 |
| impacts/ricochet_2.wav | one-shot: hit | a recording: credits.md | -1.3 | -18.8 | -19.1 | +1.4 | 0 | 0.61 | 1 | 44100 |
| impacts/ricochet_3.wav | one-shot: hit | a recording: credits.md | -1.0 | -19.9 | -19.7 | +0.8 | 0 | 0.61 | 1 | 44100 |
| materials/metal_break.wav | one-shot: hit | `tools/make_knock_sounds.py` | -6.0 | -25.3 | -26.0 | -5.5 | 0 | 0.90 | 1 | 44100 |
| steps/step_asphalt_1.wav | one-shot: step | a recording: credits.md | -17.3 | -28.0 | -28.1 | -1.7 | 0 | 0.50 | 1 | 44100 |
| steps/step_asphalt_2.wav | one-shot: step | a recording: credits.md | -16.3 | -25.5 | -25.5 | +0.9 | 0 | 0.50 | 1 | 44100 |
| steps/step_asphalt_3.wav | one-shot: step | a recording: credits.md | -17.1 | -26.5 | -26.4 | -0.0 | 0 | 0.50 | 1 | 44100 |
| steps/step_grass_1.wav | one-shot: step | a recording: credits.md | -8.3 | -24.7 | -24.1 | +2.3 | 0 | 0.50 | 1 | 44100 |
| steps/step_grass_2.wav | one-shot: step | a recording: credits.md | -1.2 | -24.2 | -24.1 | +2.3 | 0 | 0.50 | 1 | 44100 |
| steps/step_grass_3.wav | one-shot: step | a recording: credits.md | -3.6 | -24.7 | -24.1 | +2.3 | 0 | 0.50 | 1 | 44100 |
| steps/step_grass_4.wav | one-shot: step | `tools/make_codex_foley.py` | -5.8 | -21.6 | -21.6 | +4.8 | 0 | 0.38 | 1 | 44100 |
| steps/step_grass_5.wav | one-shot: step | a recording: credits.md | -2.1 | -21.6 | -21.6 | +4.8 | 0 | 0.42 | 1 | 44100 |
| steps/step_gravel_1.wav | one-shot: step | a recording: credits.md | -5.2 | -28.4 | -27.9 | -1.5 | 0 | 0.50 | 1 | 44100 |
| steps/step_gravel_2.wav | one-shot: step | a recording: credits.md | -1.6 | -28.3 | -28.1 | -1.7 | 0 | 0.50 | 1 | 44100 |
| steps/step_gravel_3.wav | one-shot: step | a recording: credits.md | -2.8 | -28.3 | -28.0 | -1.6 | 0 | 0.50 | 1 | 44100 |
| steps/step_metal_1.wav | one-shot: step | a recording: credits.md | -6.6 | -23.5 | -24.7 | +1.7 | 0 | 0.50 | 1 | 44100 |
| steps/step_metal_2.wav | one-shot: step | a recording: credits.md | -4.8 | -23.0 | -24.1 | +2.3 | 0 | 0.50 | 1 | 44100 |
| steps/step_metal_3.wav | one-shot: step | a recording: credits.md | -3.5 | -22.4 | -24.1 | +2.3 | 0 | 0.50 | 1 | 44100 |
| steps/step_pavement_1.wav | one-shot: step | `tools/make_codex_foley.py` | -11.7 | -27.5 | -27.5 | -1.1 | 0 | 0.23 | 1 | 44100 |
| steps/step_pavement_10.wav | one-shot: step | a recording: credits.md | -7.5 | -27.5 | -27.5 | -1.1 | 0 | 0.34 | 1 | 44100 |
| steps/step_pavement_11.wav | one-shot: step | a recording: credits.md | -7.5 | -27.5 | -27.5 | -1.1 | 0 | 0.34 | 1 | 44100 |
| steps/step_pavement_12.wav | one-shot: step | a recording: credits.md | -7.7 | -27.5 | -27.5 | -1.1 | 0 | 0.34 | 1 | 44100 |
| steps/step_pavement_2.wav | one-shot: step | `tools/make_codex_foley.py` | -9.9 | -27.5 | -27.5 | -1.1 | 0 | 0.39 | 1 | 44100 |
| steps/step_pavement_3.wav | one-shot: step | `tools/make_codex_foley.py` | -11.4 | -27.5 | -27.5 | -1.1 | 0 | 0.29 | 1 | 44100 |
| steps/step_pavement_4.wav | one-shot: step | `tools/make_codex_foley.py` | -8.4 | -27.5 | -27.5 | -1.1 | 0 | 0.29 | 1 | 44100 |
| steps/step_pavement_5.wav | one-shot: step | `tools/make_codex_foley.py` | -7.7 | -26.1 | -27.5 | -1.1 | 0 | 0.40 | 1 | 44100 |
| steps/step_pavement_6.wav | one-shot: step | `tools/make_codex_foley.py` | -10.7 | -27.5 | -27.5 | -1.1 | 0 | 0.27 | 1 | 44100 |
| steps/step_pavement_7.wav | one-shot: step | a recording: credits.md | -7.1 | -27.5 | -27.5 | -1.1 | 0 | 0.34 | 1 | 44100 |
| steps/step_pavement_8.wav | one-shot: step | a recording: credits.md | -7.3 | -27.5 | -27.5 | -1.1 | 0 | 0.34 | 1 | 44100 |
| steps/step_pavement_9.wav | one-shot: step | a recording: credits.md | -7.8 | -27.5 | -27.5 | -1.1 | 0 | 0.34 | 1 | 44100 |
| steps/step_stone_1.wav | one-shot: step | `tools/make_codex_foley.py` | -11.0 | -26.4 | -26.4 | -0.0 | 0 | 0.16 | 1 | 44100 |
| steps/step_stone_10.wav | one-shot: step | a recording: credits.md | -3.6 | -26.4 | -26.4 | +0.0 | 0 | 0.24 | 1 | 44100 |
| steps/step_stone_11.wav | one-shot: step | a recording: credits.md | -3.4 | -26.4 | -26.4 | +0.0 | 0 | 0.24 | 1 | 44100 |
| steps/step_stone_12.wav | one-shot: step | a recording: credits.md | -5.5 | -26.4 | -26.4 | -0.0 | 0 | 0.24 | 1 | 44100 |
| steps/step_stone_2.wav | one-shot: step | `tools/make_codex_foley.py` | -11.7 | -26.4 | -26.4 | -0.0 | 0 | 0.15 | 1 | 44100 |
| steps/step_stone_3.wav | one-shot: step | `tools/make_codex_foley.py` | -13.3 | -26.4 | -26.4 | -0.0 | 0 | 0.12 | 1 | 44100 |
| steps/step_stone_4.wav | one-shot: step | `tools/make_codex_foley.py` | -10.5 | -26.4 | -26.4 | -0.0 | 0 | 0.15 | 1 | 44100 |
| steps/step_stone_5.wav | one-shot: step | `tools/make_codex_foley.py` | -9.4 | -26.4 | -26.4 | -0.0 | 0 | 0.18 | 1 | 44100 |
| steps/step_stone_6.wav | one-shot: step | `tools/make_codex_foley.py` | -10.1 | -26.4 | -26.4 | -0.0 | 0 | 0.17 | 1 | 44100 |
| steps/step_stone_7.wav | one-shot: step | a recording: credits.md | -3.7 | -26.4 | -26.4 | +0.0 | 0 | 0.24 | 1 | 44100 |
| steps/step_stone_8.wav | one-shot: step | a recording: credits.md | -3.4 | -26.4 | -26.4 | +0.0 | 0 | 0.24 | 1 | 44100 |
| steps/step_stone_9.wav | one-shot: step | a recording: credits.md | -5.4 | -26.4 | -26.4 | -0.0 | 0 | 0.24 | 1 | 44100 |
| steps/step_tiles_1.wav | one-shot: step | `tools/make_codex_foley.py` | -7.5 | -24.8 | -24.8 | +1.6 | 0 | 0.20 | 1 | 44100 |
| steps/step_tiles_10.wav | one-shot: step | a recording: credits.md | -3.3 | -24.8 | -24.8 | +1.6 | 0 | 0.26 | 1 | 44100 |
| steps/step_tiles_11.wav | one-shot: step | a recording: credits.md | -3.5 | -24.8 | -24.8 | +1.6 | 0 | 0.26 | 1 | 44100 |
| steps/step_tiles_12.wav | one-shot: step | a recording: credits.md | -4.4 | -24.8 | -24.8 | +1.6 | 0 | 0.26 | 1 | 44100 |
| steps/step_tiles_2.wav | one-shot: step | `tools/make_codex_foley.py` | -7.9 | -24.8 | -24.8 | +1.6 | 0 | 0.13 | 1 | 44100 |
| steps/step_tiles_3.wav | one-shot: step | `tools/make_codex_foley.py` | -8.0 | -24.8 | -24.8 | +1.6 | 0 | 0.28 | 1 | 44100 |
| steps/step_tiles_4.wav | one-shot: step | `tools/make_codex_foley.py` | -8.5 | -24.8 | -24.8 | +1.6 | 0 | 0.23 | 1 | 44100 |
| steps/step_tiles_5.wav | one-shot: step | `tools/make_codex_foley.py` | -4.2 | -24.8 | -24.8 | +1.6 | 0 | 0.28 | 1 | 44100 |
| steps/step_tiles_6.wav | one-shot: step | `tools/make_codex_foley.py` | -8.9 | -24.8 | -24.8 | +1.6 | 0 | 0.16 | 1 | 44100 |
| steps/step_tiles_7.wav | one-shot: step | a recording: credits.md | -3.1 | -24.8 | -24.8 | +1.6 | 0 | 0.26 | 1 | 44100 |
| steps/step_tiles_8.wav | one-shot: step | a recording: credits.md | -3.5 | -24.8 | -24.8 | +1.6 | 0 | 0.26 | 1 | 44100 |
| steps/step_tiles_9.wav | one-shot: step | a recording: credits.md | -4.4 | -24.8 | -24.8 | +1.6 | 0 | 0.26 | 1 | 44100 |
| steps/step_water_1.wav | one-shot: step | a recording: credits.md | -6.9 | -24.2 | -24.1 | +2.3 | 0 | 0.54 | 1 | 44100 |
| steps/step_water_2.wav | one-shot: step | a recording: credits.md | -6.9 | -23.9 | -24.1 | +2.3 | 0 | 0.54 | 1 | 44100 |
| steps/step_water_3.wav | one-shot: step | a recording: credits.md | -7.6 | -23.5 | -24.1 | +2.3 | 0 | 0.54 | 1 | 44100 |
| steps/step_wood_1.wav | one-shot: step | a recording: credits.md | -1.7 | -22.9 | -24.1 | +2.3 | 0 | 0.50 | 1 | 44100 |
| steps/step_wood_2.wav | one-shot: step | a recording: credits.md | -1.0 | -23.4 | -24.4 | +2.0 | 0 | 0.50 | 1 | 44100 |
| steps/step_wood_3.wav | one-shot: step | a recording: credits.md | -1.0 | -24.2 | -25.3 | +1.1 | 0 | 0.50 | 1 | 44100 |
| weapons/casing_1.wav | one-shot: hit | a recording: credits.md | -1.0 | -20.3 | -23.1 | -2.6 | 0 | 0.55 | 1 | 44100 |
| weapons/casing_2.wav | one-shot: hit | a recording: credits.md | -1.0 | -20.3 | -21.6 | -1.1 | 0 | 0.55 | 1 | 44100 |
| weapons/casing_3.wav | one-shot: hit | a recording: credits.md | -1.0 | -20.6 | -22.7 | -2.2 | 0 | 0.55 | 1 | 44100 |
| weapons/draw.wav | one-shot: hit | a recording: credits.md | -1.0 | -20.9 | -20.1 | +0.4 | 0 | 0.44 | 1 | 44100 |
| weapons/holster.wav | one-shot: hit | a recording: credits.md | -1.0 | -19.3 | -19.3 | +1.2 | 0 | 0.40 | 1 | 44100 |
| weapons/swing.wav | one-shot: hit | a recording: credits.md | -1.0 | -19.4 | -19.4 | +1.1 | 0 | 0.40 | 1 | 44100 |

## The radio, and mods

| file | kind | made by | peak | rms | loud | off | clip | length (s) | ch | Hz |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| base/films/last_bus/score.wav | mod |  | -4.1 | -12.8 | -12.7 | +1.9 | 0 | 24.00 | 2 | 44100 |
| base/radio/claude_radio/almost.ogg | radio: song |  | -0.6 | -16.0 | -16.0 | +0.0 | 0 | 155.07 | 2 | 44100 |
| base/radio/claude_radio/already_started.ogg | radio: song |  | 0.3 | -16.0 | -15.8 | +0.2 | 2 | 175.07 | 2 | 44100 |
| base/radio/claude_radio/context_window.ogg | radio: song |  | -1.0 | -16.0 | -15.8 | +0.2 | 0 | 158.35 | 2 | 44100 |
| base/radio/claude_radio/evasive_action.ogg | radio: song |  | -1.1 | -16.0 | -16.0 | +0.0 | 0 | 115.73 | 2 | 44100 |
| base/radio/claude_radio/first_light.ogg | radio: song |  | -0.5 | -16.0 | -16.0 | +0.0 | 0 | 151.68 | 2 | 44100 |
| base/radio/claude_radio/five_is_plenty.ogg | radio: song |  | -1.0 | -16.0 | -16.0 | +0.0 | 0 | 159.19 | 2 | 44100 |
| base/radio/claude_radio/green_wave.ogg | radio: song |  | -0.6 | -16.0 | -16.0 | +0.0 | 0 | 133.44 | 2 | 44100 |
| base/radio/claude_radio/half_time.ogg | radio: song |  | -1.0 | -16.0 | -16.0 | +0.0 | 0 | 173.19 | 2 | 44100 |
| base/radio/claude_radio/hallucinated_horn_section.ogg | radio: song |  | -0.7 | -16.0 | -16.0 | +0.0 | 0 | 164.57 | 2 | 44100 |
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
| base/radio/claude_radio/last_call.ogg | radio: song |  | -1.2 | -16.0 | -16.0 | +0.0 | 0 | 151.09 | 2 | 44100 |
| base/radio/claude_radio/last_ferry.ogg | radio: song |  | -0.2 | -16.0 | -15.9 | +0.1 | 0 | 150.94 | 2 | 44100 |
| base/radio/claude_radio/late_again.ogg | radio: song |  | -0.3 | -16.0 | -15.9 | +0.1 | 0 | 153.67 | 2 | 44100 |
| base/radio/claude_radio/long_way_round.ogg | radio: song |  | -0.7 | -16.0 | -16.0 | +0.0 | 0 | 152.42 | 2 | 44100 |
| base/radio/claude_radio/night_shift.ogg | radio: song |  | -0.3 | -16.0 | -16.0 | +0.0 | 0 | 141.80 | 2 | 44100 |
| base/radio/claude_radio/no_tricks.ogg | radio: song |  | 0.4 | -16.0 | -16.0 | +0.0 | 19 | 196.84 | 2 | 44100 |
| base/radio/claude_radio/one_note_different.ogg | radio: song |  | -0.9 | -16.0 | -16.0 | +0.0 | 0 | 159.64 | 2 | 44100 |
| base/radio/claude_radio/overpass.ogg | radio: song |  | -0.8 | -16.0 | -16.0 | +0.0 | 0 | 137.07 | 2 | 44100 |
| base/radio/claude_radio/paid_in_full.ogg | radio: song |  | -0.4 | -16.0 | -15.9 | +0.1 | 0 | 177.89 | 2 | 44100 |
| base/radio/claude_radio/paper_boats.ogg | radio: song |  | -1.2 | -16.0 | -16.0 | +0.0 | 0 | 152.27 | 2 | 44100 |
| base/radio/claude_radio/parking_structure_bossa.ogg | radio: song |  | -0.6 | -16.0 | -16.0 | +0.0 | 0 | 134.07 | 2 | 44100 |
| base/radio/claude_radio/rate_limit.ogg | radio: song |  | -0.1 | -16.0 | -15.7 | +0.3 | 0 | 182.15 | 2 | 44100 |
| base/radio/claude_radio/ring_road.ogg | radio: song |  | -1.3 | -16.0 | -16.0 | +0.0 | 0 | 129.37 | 2 | 44100 |
| base/radio/claude_radio/round_again.ogg | radio: song |  | -0.8 | -16.0 | -16.0 | +0.0 | 0 | 155.61 | 2 | 44100 |
| base/radio/claude_radio/sea_wall.ogg | radio: song |  | -0.6 | -16.0 | -15.9 | +0.1 | 0 | 142.03 | 2 | 44100 |
| base/radio/claude_radio/seven.ogg | radio: song |  | -0.4 | -16.0 | -15.9 | +0.1 | 0 | 167.68 | 2 | 44100 |
| base/radio/claude_radio/sideways.ogg | radio: song |  | -0.9 | -16.0 | -16.0 | +0.0 | 0 | 158.33 | 2 | 44100 |
| base/radio/claude_radio/slack_water.ogg | radio: song |  | -1.1 | -16.0 | -15.9 | +0.1 | 0 | 124.52 | 2 | 44100 |
| base/radio/claude_radio/small_hours.ogg | radio: song |  | 0.0 | -16.0 | -16.0 | +0.0 | 2 | 142.40 | 2 | 44100 |
| base/radio/claude_radio/sodium_lights.ogg | radio: song |  | -0.6 | -16.0 | -16.0 | +0.0 | 0 | 146.39 | 2 | 44100 |
| base/radio/claude_radio/story_001.ogg | radio: talk |  | -0.4 | -18.3 | -17.6 | +3.1 | 0 | 116.41 | 2 | 44100 |
| base/radio/claude_radio/story_002.ogg | radio: talk |  | -0.6 | -18.4 | -17.7 | +3.0 | 0 | 116.46 | 2 | 44100 |
| base/radio/claude_radio/temperature_zero.ogg | radio: song |  | -0.4 | -16.0 | -16.0 | +0.0 | 0 | 141.77 | 2 | 44100 |
| base/radio/claude_radio/three_endings.ogg | radio: song |  | 0.2 | -16.0 | -15.7 | +0.3 | 2 | 160.56 | 2 | 44100 |
| base/radio/claude_radio/token_ring.ogg | radio: song |  | -0.4 | -16.0 | -16.0 | +0.0 | 0 | 149.44 | 2 | 44100 |
| base/radio/claude_radio/wet_asphalt.ogg | radio: song |  | -0.4 | -16.0 | -16.0 | +0.0 | 0 | 149.95 | 2 | 44100 |
| example/radio/open_frequency/notice.ogg | radio: talk |  | -1.2 | -20.8 | -20.6 | +0.2 | 0 | 30.56 | 2 | 44100 |
| example/sounds/runabout_horn.wav | mod |  | -7.3 | -14.6 | -14.6 | +0.0 | 0 | 0.50 | 1 | 22050 |
| example_weapon/sounds/flame.wav | mod |  | -4.7 | -17.3 | -17.3 | -2.7 | 0 | 0.26 | 1 | 44100 |
| example_weapon/sounds/rivet_gun.wav | mod |  | -1.4 | -14.4 | -14.4 | +0.2 | 0 | 0.20 | 1 | 44100 |
| namelesswalaby/off_air/pulse_width/still_got_spring_chiptune.mp3 | mod |  | -1.5 | -15.2 | -15.2 | -0.5 | 0 | 226.76 | 2 | 44100 |
| namelesswalaby/radio/after_five/already_started.mp3 | radio: song |  | -2.6 | -17.7 | -17.7 | -1.6 | 0 | 189.94 | 2 | 44100 |
| namelesswalaby/radio/after_five/first_light.mp3 | radio: song |  | -3.1 | -17.5 | -17.4 | -1.3 | 0 | 152.98 | 2 | 44100 |
| namelesswalaby/radio/after_five/five_is_plenty.mp3 | radio: song |  | -2.9 | -17.5 | -17.5 | -1.5 | 0 | 178.68 | 2 | 44100 |
| namelesswalaby/radio/after_five/hallucinated_horns.mp3 | radio: song |  | -2.9 | -17.6 | -17.5 | -1.5 | 0 | 298.80 | 2 | 44100 |
| namelesswalaby/radio/after_five/last_ferry.mp3 | radio: song |  | -2.4 | -15.9 | -15.9 | +0.2 | 0 | 206.02 | 2 | 44100 |
| namelesswalaby/radio/after_five/paid_in_full.mp3 | radio: song |  | -3.3 | -17.6 | -17.5 | -1.5 | 0 | 230.02 | 2 | 44100 |
| namelesswalaby/radio/after_five/round_again_not_really.mp3 | radio: song |  | -2.9 | -17.4 | -17.4 | -1.4 | 0 | 198.36 | 2 | 44100 |
| namelesswalaby/radio/after_five/sea_wall.mp3 | radio: song |  | -4.0 | -17.5 | -17.4 | -1.4 | 0 | 209.93 | 2 | 44100 |
| namelesswalaby/radio/after_five/small_hours.mp3 | radio: song |  | -2.4 | -17.6 | -17.5 | -1.5 | 0 | 182.28 | 2 | 44100 |
| namelesswalaby/radio/blue_current/green_wave.mp3 | radio: song |  | -4.4 | -19.0 | -19.0 | -2.9 | 0 | 234.72 | 2 | 44100 |
| namelesswalaby/radio/blue_current/no_tricks.mp3 | radio: song |  | -4.4 | -17.8 | -17.7 | -1.7 | 0 | 226.68 | 2 | 44100 |
| namelesswalaby/radio/bossa_azul/a_little_wild_friend.mp3 | radio: song |  | -2.1 | -17.5 | -17.4 | -1.4 | 0 | 202.64 | 2 | 44100 |
| namelesswalaby/radio/bossa_azul/laid_back_lounge.mp3 | radio: song |  | -3.1 | -17.9 | -17.9 | -1.8 | 0 | 232.80 | 2 | 44100 |
| namelesswalaby/radio/bossa_azul/parking_structure_bossa.mp3 | radio: song |  | -2.8 | -17.3 | -17.2 | -1.2 | 0 | 183.10 | 2 | 44100 |
| namelesswalaby/radio/bossa_azul/rio_afternoon.mp3 | radio: song |  | -2.6 | -17.6 | -17.5 | -1.5 | 0 | 188.56 | 2 | 44100 |
| namelesswalaby/radio/bossa_azul/sideways.mp3 | radio: song |  | -2.7 | -18.6 | -18.6 | -2.5 | 0 | 208.42 | 2 | 44100 |
| namelesswalaby/radio/breakline/evasive_action.mp3 | radio: song |  | -3.8 | -17.3 | -17.2 | -1.2 | 0 | 124.97 | 2 | 44100 |
| namelesswalaby/radio/breakline/half_time.mp3 | radio: song |  | -4.0 | -17.3 | -17.2 | -1.2 | 0 | 239.52 | 2 | 44100 |
| namelesswalaby/radio/breakline/last_call.mp3 | radio: song |  | -3.3 | -16.8 | -16.8 | -0.7 | 0 | 192.82 | 2 | 44100 |
| namelesswalaby/radio/breakline/pistachios_jungle.mp3 | radio: song |  | 0.2 | -12.9 | -12.9 | +3.2 | 101 | 213.28 | 2 | 44100 |
| namelesswalaby/radio/low_light/fries_in_the_bag.mp3 | radio: song |  | 0.5 | -10.0 | -9.9 | +6.1 | 4709 | 178.74 | 2 | 44100 |
| namelesswalaby/radio/low_light/idle_process.mp3 | radio: song |  | -3.7 | -16.6 | -16.5 | -0.5 | 0 | 269.62 | 2 | 44100 |
| namelesswalaby/radio/low_light/longing_for_pistachios.mp3 | radio: song |  | -3.4 | -16.7 | -16.6 | -0.6 | 0 | 299.96 | 2 | 44100 |
| namelesswalaby/radio/low_light/rounded_sub_bass.mp3 | radio: song |  | -2.9 | -16.1 | -16.0 | -0.0 | 0 | 211.20 | 2 | 44100 |
| namelesswalaby/radio/low_light/sodium_lights.mp3 | radio: song |  | -4.4 | -16.0 | -15.9 | +0.1 | 0 | 183.53 | 2 | 44100 |
| namelesswalaby/radio/low_light/spy_film_noir.mp3 | radio: song |  | -3.0 | -16.4 | -16.2 | -0.2 | 0 | 229.96 | 2 | 44100 |
| namelesswalaby/radio/low_light/spy_film_tension.mp3 | radio: song |  | 0.5 | -10.7 | -10.5 | +5.5 | 2608 | 203.12 | 2 | 44100 |
| namelesswalaby/radio/namelesswalaby_radio/dusty_roads.mp3 | radio: song |  | -5.9 | -26.2 | -25.5 | -9.5 | 0 | 388.51 | 2 | 44100 |
| namelesswalaby/radio/namelesswalaby_radio/emergent_properties.mp3 | radio: song |  | -5.9 | -22.9 | -22.5 | -6.5 | 0 | 194.67 | 2 | 44100 |
| namelesswalaby/radio/namelesswalaby_radio/verisimilitude.ogg | radio: song |  | -5.5 | -19.5 | -18.9 | -2.9 | 0 | 311.01 | 2 | 44100 |
| namelesswalaby/radio/riff_machine/came_up_wrong.mp3 | radio: song |  | -4.3 | -17.6 | -17.6 | -1.5 | 0 | 232.80 | 2 | 44100 |
| namelesswalaby/radio/riff_machine/come_through_the_dry_ground.mp3 | radio: song |  | -3.3 | -17.6 | -17.6 | -1.6 | 0 | 229.60 | 2 | 44100 |
| namelesswalaby/radio/riff_machine/family_name.mp3 | radio: song |  | 0.4 | -13.2 | -13.1 | +2.9 | 58 | 299.42 | 2 | 44100 |
| namelesswalaby/radio/riff_machine/i_almost_lost.mp3 | radio: song |  | -4.2 | -17.4 | -17.2 | -1.2 | 0 | 229.96 | 2 | 44100 |
| namelesswalaby/radio/riff_machine/measured_rise.mp3 | radio: song |  | -5.0 | -18.6 | -18.5 | -2.5 | 0 | 198.00 | 2 | 44100 |
| namelesswalaby/radio/riff_machine/neon_shadows.mp3 | radio: song |  | -5.8 | -17.9 | -17.9 | -1.8 | 0 | 148.36 | 2 | 44100 |
| namelesswalaby/radio/riff_machine/overpass.mp3 | radio: song |  | -4.1 | -18.4 | -18.4 | -2.4 | 0 | 191.98 | 2 | 44100 |
| namelesswalaby/radio/riff_machine/seven.mp3 | radio: song |  | -4.1 | -17.5 | -17.5 | -1.5 | 0 | 176.02 | 2 | 44100 |
| namelesswalaby/radio/riff_machine/source_riff.mp3 | radio: song |  | -0.5 | -17.5 | -17.5 | -1.4 | 0 | 193.02 | 2 | 44100 |
| namelesswalaby/radio/riff_machine/that_first_fall.mp3 | radio: song |  | -5.2 | -17.8 | -17.6 | -1.6 | 0 | 283.20 | 2 | 44100 |
| namelesswalaby/radio/small_hours/almost.mp3 | radio: song |  | -4.5 | -19.7 | -19.5 | -3.4 | 0 | 198.34 | 2 | 44100 |
| namelesswalaby/radio/small_hours/one_note_different.mp3 | radio: song |  | -2.7 | -16.2 | -15.7 | +0.3 | 0 | 193.20 | 2 | 44100 |
| namelesswalaby/radio/small_hours/temperature_zero.mp3 | radio: song |  | -2.6 | -19.0 | -18.9 | -2.9 | 0 | 168.41 | 2 | 44100 |
| namelesswalaby/radio/steel_and_dust/coffee_shop_country.mp3 | radio: song |  | -2.8 | -16.1 | -16.1 | -0.1 | 0 | 218.32 | 2 | 44100 |
| namelesswalaby/radio/steel_and_dust/dus_counterline.mp3 | radio: song |  | -3.7 | -18.2 | -18.1 | -2.1 | 0 | 183.60 | 2 | 44100 |
| namelesswalaby/radio/steel_and_dust/harbor_lights.mp3 | radio: song |  | -4.6 | -17.8 | -17.7 | -1.7 | 0 | 239.98 | 2 | 44100 |
| namelesswalaby/radio/steel_and_dust/kangaroo_slow_down.mp3 | radio: song |  | -2.5 | -17.9 | -17.8 | -1.8 | 0 | 172.84 | 2 | 44100 |
| namelesswalaby/radio/steel_and_dust/low_b_shuffle.mp3 | radio: song |  | 0.2 | -15.3 | -15.3 | +0.7 | 15 | 212.82 | 2 | 44100 |
| namelesswalaby/radio/steel_and_dust/paper_boats.mp3 | radio: song |  | -3.1 | -17.6 | -17.6 | -1.5 | 0 | 177.96 | 2 | 44100 |
| namelesswalaby/radio/steel_and_dust/pedal_steel_shuffle.mp3 | radio: song |  | 0.1 | -12.9 | -12.8 | +3.2 | 8 | 204.46 | 2 | 44100 |
| namelesswalaby/radio/steel_and_dust/uneasy_brew.mp3 | radio: song |  | -2.7 | -14.7 | -14.6 | +1.4 | 0 | 217.84 | 2 | 44100 |
| namelesswalaby/radio/yard_echo/late_again.mp3 | radio: song |  | -4.1 | -17.8 | -17.8 | -1.8 | 0 | 193.97 | 2 | 44100 |
| namelesswalaby/radio/yard_echo/mend_the_crack.mp3 | radio: song |  | -2.1 | -17.2 | -17.2 | -1.2 | 0 | 284.04 | 2 | 44100 |
| namelesswalaby/radio/yard_echo/rate_limit.mp3 | radio: song |  | -4.1 | -16.9 | -16.9 | -0.9 | 0 | 229.78 | 2 | 44100 |
| namelesswalaby/radio/yard_echo/western_lead_guitar.mp3 | radio: song |  | -3.4 | -17.5 | -17.4 | -1.4 | 0 | 188.28 | 2 | 44100 |

## Faults

- M2 mix: mods/base/sounds/splash.json (you splash into water) could not be read

## Notes

- clipped (reported): mods/base/radio/claude_radio/already_started.ogg (0 runs at full scale, 2 samples over)
- clipped (reported): mods/base/radio/claude_radio/no_tricks.ogg (0 runs at full scale, 19 samples over)
- clipped (reported): mods/base/radio/claude_radio/small_hours.ogg (0 runs at full scale, 2 samples over)
- clipped (reported): mods/base/radio/claude_radio/three_endings.ogg (0 runs at full scale, 2 samples over)
- clipped (reported): mods/namelesswalaby/radio/breakline/pistachios_jungle.mp3 (14 runs at full scale, 87 samples over)
- clipped (reported): mods/namelesswalaby/radio/low_light/fries_in_the_bag.mp3 (553 runs at full scale, 4156 samples over)
- clipped (reported): mods/namelesswalaby/radio/low_light/spy_film_tension.mp3 (257 runs at full scale, 2351 samples over)
- clipped (reported): mods/namelesswalaby/radio/riff_machine/family_name.mp3 (5 runs at full scale, 53 samples over)
- clipped (reported): mods/namelesswalaby/radio/steel_and_dust/low_b_shuffle.mp3 (1 runs at full scale, 14 samples over)
- clipped (reported): mods/namelesswalaby/radio/steel_and_dust/pedal_steel_shuffle.mp3 (0 runs at full scale, 8 samples over)
- named by nothing: mods/base/radio/claude_radio/host_01.ogg
- named by nothing: mods/base/radio/claude_radio/host_02.ogg
- named by nothing: mods/base/radio/claude_radio/host_13.ogg
- named by nothing: mods/base/sounds/siren_containment.wav
- named by nothing: mods/base/sounds/smg.wav
- named by nothing: mods/base/sounds/branches/branches_air.wav
- named by nothing: mods/base/sounds/branches/branches_birds.wav
- named by nothing: mods/base/sounds/branches/branches_canopy.wav
- named by nothing: mods/base/sounds/branches/branches_cup.wav
- named by nothing: mods/base/sounds/branches/branches_lift.wav
- named by nothing: mods/base/sounds/branches/branches_motor.wav
- named by nothing: mods/base/sounds/branches/branches_neighbours.wav
- named by nothing: mods/base/sounds/branches/branches_service.wav
- named by nothing: mods/base/sounds/branches/branches_slide.wav
- named by nothing: mods/base/sounds/branches/branches_water.wav
- named by nothing: mods/example_weapon/sounds/rivet_gun.wav
- over on its own (reported): mods/base/radio/claude_radio/already_started.ogg peaks at +0.27 dBFS in the file, -1.73 as played, through its gain_db of -2.0
- over on its own (reported): mods/base/radio/claude_radio/no_tricks.ogg peaks at +0.35 dBFS in the file, -1.65 as played, through its gain_db of -2.0
- over on its own (reported): mods/base/radio/claude_radio/small_hours.ogg peaks at +0.04 dBFS in the file, -1.96 as played, through its gain_db of -2.0
- over on its own (reported): mods/base/radio/claude_radio/three_endings.ogg peaks at +0.20 dBFS in the file, -1.80 as played, through its gain_db of -2.0
- over on its own (reported): mods/namelesswalaby/radio/breakline/pistachios_jungle.mp3 peaks at +0.24 dBFS in the file, -0.06 as played, through its gain_db of -0.3
- over on its own (reported): mods/namelesswalaby/radio/low_light/fries_in_the_bag.mp3 peaks at +0.53 dBFS in the file, -0.07 as played, through its gain_db of -0.6
- over on its own (reported): mods/namelesswalaby/radio/low_light/spy_film_tension.mp3 peaks at +0.49 dBFS in the file, -0.01 as played, through its gain_db of -0.5
- over on its own (reported): mods/namelesswalaby/radio/riff_machine/family_name.mp3 peaks at +0.39 dBFS in the file, -3.11 as played, through its gain_db of -3.5
- over on its own (reported): mods/namelesswalaby/radio/steel_and_dust/low_b_shuffle.mp3 peaks at +0.21 dBFS in the file, -1.79 as played, through its gain_db of -2.0
- over on its own (reported): mods/namelesswalaby/radio/steel_and_dust/pedal_steel_shuffle.mp3 peaks at +0.15 dBFS in the file, -3.85 as played, through its gain_db of -4.0
- over the engine (reported): mods/namelesswalaby/radio/low_light/fries_in_the_bag.mp3 is heard 9.1 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/low_light/spy_film_tension.mp3 is heard 8.6 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/breakline/pistachios_jungle.mp3 is heard 6.4 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/steel_and_dust/uneasy_brew.mp3 is heard 4.0 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/small_hours/one_note_different.mp3 is heard 3.9 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/after_five/last_ferry.mp3 is heard 3.7 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/low_light/sodium_lights.mp3 is heard 3.7 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/after_five/sea_wall.mp3 is heard 3.7 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/low_light/rounded_sub_bass.mp3 is heard 3.6 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/steel_and_dust/coffee_shop_country.mp3 is heard 3.5 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/low_light/spy_film_noir.mp3 is heard 3.4 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/low_light/idle_process.mp3 is heard 3.1 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/riff_machine/family_name.mp3 is heard 3.0 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/low_light/longing_for_pistachios.mp3 is heard 3.0 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/breakline/last_call.mp3 is heard 2.8 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/steel_and_dust/pedal_steel_shuffle.mp3 is heard 2.8 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/yard_echo/rate_limit.mp3 is heard 2.7 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/breakline/half_time.mp3 is heard 2.4 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/yard_echo/mend_the_crack.mp3 is heard 2.4 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/breakline/evasive_action.mp3 is heard 2.4 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/riff_machine/i_almost_lost.mp3 is heard 2.4 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/bossa_azul/parking_structure_bossa.mp3 is heard 2.4 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/steel_and_dust/low_b_shuffle.mp3 is heard 2.3 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/after_five/first_light.mp3 is heard 2.2 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/small_hours/temperature_zero.mp3 is heard 2.2 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/yard_echo/western_lead_guitar.mp3 is heard 2.2 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/bossa_azul/a_little_wild_friend.mp3 is heard 2.2 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/after_five/round_again_not_really.mp3 is heard 2.1 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/riff_machine/source_riff.mp3 is heard 2.1 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/after_five/five_is_plenty.mp3 is heard 2.1 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/after_five/small_hours.mp3 is heard 2.1 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/riff_machine/seven.mp3 is heard 2.1 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/after_five/hallucinated_horns.mp3 is heard 2.0 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/after_five/paid_in_full.mp3 is heard 2.0 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/bossa_azul/rio_afternoon.mp3 is heard 2.0 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/riff_machine/came_up_wrong.mp3 is heard 2.0 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/steel_and_dust/paper_boats.mp3 is heard 2.0 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/riff_machine/that_first_fall.mp3 is heard 2.0 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/riff_machine/come_through_the_dry_ground.mp3 is heard 2.0 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/after_five/already_started.mp3 is heard 1.9 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/steel_and_dust/harbor_lights.mp3 is heard 1.9 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/blue_current/no_tricks.mp3 is heard 1.9 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/steel_and_dust/kangaroo_slow_down.mp3 is heard 1.8 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/yard_echo/late_again.mp3 is heard 1.8 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/riff_machine/neon_shadows.mp3 is heard 1.7 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/bossa_azul/laid_back_lounge.mp3 is heard 1.7 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/namelesswalaby_radio/emergent_properties.mp3 is heard 1.6 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/steel_and_dust/dus_counterline.mp3 is heard 1.5 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/riff_machine/overpass.mp3 is heard 1.2 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/riff_machine/measured_rise.mp3 is heard 1.1 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/bossa_azul/sideways.mp3 is heard 1.0 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/namelesswalaby_radio/verisimilitude.ogg is heard 0.6 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/blue_current/green_wave.mp3 is heard 0.6 dB louder than the quietest engine
- over the engine (reported): mods/namelesswalaby/radio/small_hours/almost.mp3 is heard 0.1 dB louder than the quietest engine

394 files on disk, 413 names in the data and the core's defaults.
