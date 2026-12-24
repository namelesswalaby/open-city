Sounds used by the base game.

These files are synthetic placeholders made by tools/make_sounds.py (weapons) and
tools/make_car_sounds.py (cars). To change a sound, replace the file with your own
recording (.wav, .ogg or .mp3). Keep the file name, or point the game at a new file.

From a mod, without touching this folder: put your file at the same place in your own
mod, mods/<your mod>/sounds/horn.wav, and it is played wherever this horn.wav is (the last
mod loaded wins; mods/example/README.md). A mod's car sound set may name only the files it
changes: one it does not have is taken from here.

Where each sound is named:

  Weapons   each file in ../weapons/ has a "sound" line, for example
            "sound": "sounds/pistol.wav".
  Cars      ../car_sounds/car.json lists the files and levels for every car that
            says  "sounds": "base:car"  in its file in ../vehicles/. Add another .json
            there for a different set (a truck, a V8) and point a vehicle at it.
            All the settings are explained at the top of core/car_sound.gd.

  Being hurt  ../hud/hurt.json has a "sound" line (sounds/hurt.wav): what a player hears
            when they are hurt themselves. Played flat, not placed in the world.
            The settings are explained at the top of core/hurt_view.gd.

  Heartbeat  heartbeat.wav (hud/hurt.json "low_sound"): one lub-dub, played flat over and
            over while your health is low, quicker and louder the lower it is. There is
            no health bar in the base game, so this and the red edges say how hurt you are.
            A recording now (recordings.json); tools/make_sounds.py makes the stand-in.

  Fire      fire.wav is a vehicle alight: a loop, played from the car for as long as it
            burns (about six seconds, then explosion.wav). It must loop without a click.
            A vehicle's file can name another: "burn": {"sound": "sounds/my_fire.wav",
            "gain_db": -3, "reach": 9}. On the bus "Effects". The placeholder peaks at
            -6 dBFS: a roar between about 60 and 450 Hz with a crackle on top.

Every file's peak, loudness and length, and the level its kind sits at, are in docs/sounds.md
(written by tools/sounds.py, which also checks that none is missing, silent or clipped). A
recording put in place of a stand-in is best near its kind's level there.

A new file here needs a use (a data file or script that names it) and a line in docs/credits.md
(python3 tools/sound_files.py --write); tools/sound_files.py fails on one without either.

Some files here are recordings, not made by a script: recordings.json lists each one, where it
came from and its licence (not the project's own: see docs/credits.md, "Sound"). The scripts
that make the stand-ins leave a file named there alone. If you put your own recording in a
file's place, give it a line there, or take the old line out.

Mono files are placed in the world (louder when closer). 44.1 kHz or 48 kHz, 16-bit is fine.

The car files, and what a replacement needs to be:

  borg_v8.wav   The Borg 220 alone. Three seconds at 1800 rpm, eight pulses in two
                turns. Run python tools/make_borg_v8.py to rebuild this loop.
                Its idle, red line and shifts live in ../car_sounds/v8_borg.json.

  engine.wav    A loop of an engine held at one steady speed, under light load. The
                placeholder is 3000 rpm (a four-cylinder firing 100 times a second);
                say what yours is with "engine_rpm" in car.json. The game plays the
                loop slower and faster to make every other engine speed, from about a
                quarter of the recorded pitch at idle to nearly double at the red line,
                so record somewhere in the middle of the range. One second is plenty.
                It must loop without a click: either put loop points in the .wav, or
                make the end meet the start (the whole file is looped).
  skid.wav      A loop of tyres sliding on tarmac. Level follows how hard the car slides.
  horn.wav      A loop of a held horn note, played for as long as the horn is held.
  crash_1.wav   A light knock: bumper on bumper.
  crash_2.wav   A solid hit.
  crash_3.wav   A heavy smash. One-shots; any number of them, listed lightest first.

Levels: each sound has a gain in car.json (engine_gain_db, skid_gain_db, horn_gain_db,
crash_gain_db), and all of them play on the audio bus "Cars" (--car-volume=DB sets it;
the radio is on "Radio"). The placeholders peak at -6 dBFS (loops) and -1 dBFS (crashes).

jet_engine.wav  a loop, two seconds: a jet held at about 80% power, heard from behind (roar, exhaust hiss, a turbine whine at 2.6 kHz). The game plays it slower at idle and faster at full power. Used by car_sounds/jet.json.

The skateboard's files (made by tools/make_skateboard_sounds.py, named in ../props/skateboard.json):

  skateboard_roll.ogg  A seamless loop, 2.000 s, mono: urethane wheels rolling on asphalt at
                a steady 4.0 m/s ("roll_speed" in the data file says what yours is). A
                rumble centred near 210 Hz, stones in the road ringing at 1-3 kHz, a faint
                bearing whir, and a beat at the wheels' turning rate (23.5 Hz). The game
                raises its level and pitch with speed. Every partial is a whole number of
                cycles in the loop, so the whole file loops with no crossfade and no click.
                Peak -6 dBFS, RMS about -17 dBFS.
  skateboard_land.ogg  A one-shot, 0.6 s: the board landing flat after a jump (the deck's
                slap, the wheels' thump, the trucks' tick 18 ms later). Peak -1 dBFS.
  skateboard_grind.ogg A seamless loop, 2.000 s, mono: the trucks sliding along a rail or a
                kerb's edge (a bright metal scrape, its partials ringing, a chatter at
                25 and 37 Hz). Played while the rider grinds; named, with its level, in
                the board's "ride" > "grind". Peak -6 dBFS, RMS about -21 dBFS.

The metro train's files (made by tools/make_train_sounds.py, named in ../trains/metro_car.json
"sounds", played from each train's middle car by core/metro_sound.gd on the bus "Engines"):

  train_roar.wav    A seamless loop, 4.000 s, mono: steel wheels on jointed rail at a steady
                18 m/s ("roar_speed" says what yours is). Rumble under 300 Hz, rail hiss
                500 Hz to 2.5 kHz, a motor whine at 420 and 840 Hz, and a bogie's two axles
                over a rail joint once a second. The game raises its level (6 dB each
                doubling of speed) and its pitch with speed, and stops it at a stand. Peak -6.
  train_squeal.wav  A seamless loop, 3.000 s: flange squeal (partials near 3.1, 4.6 and
                6.2 kHz wavering). Faded in on bends tighter than "squeal_radius" (300 m),
                over "squeal_speed". Peak -6 dBFS.
  train_brake.wav   One-shot, 1.6 s: the brakes' air let out as the train comes to a stand.
                Peak -3 dBFS.
  train_chime.wav   One-shot, 1.4 s: the doors-closing chime, two notes (E5, B4), played as
                the doors begin to shut. Peak -3 dBFS.

shop_bell.wav  a loop, one second: an electric alarm bell, its hammer at 18 strikes a second on a
                1180 Hz gong, with the coil's buzz. Rung at a shut shop's door while its broken
                lock's bell rings (the people's day T8b; "bell" seconds in ../hours/shops.json's
                "lock"), on every machine. Written by tools/make_shop_bell_sound.py. Peak -6 dBFS.

Under the land: while the listener is in a metro tunnel or a station's hall, the buses "Cars"
and "Effects" (every sound in the world) go through the bus "Tunnel": a reverb (about 1.8 s of
tail, 20 ms pre-delay, its top damped) and a low-pass at 5 kHz. Its numbers are in
../rules/tunnel_echo.json; the rule "Tunnel echo" switches it off.

  Weather   rain_light.wav, rain_heavy.wav, rain_roof.wav, rain_tin.wav, wind.wav and
            tyres_wet.wav (loops), thunder_near.wav, thunder_mid.wav, thunder_far.wav (once):
            ../weather/sound.json names each and sets its level. The beds play flat on the
            Ambience bus ("Ambience"); thunder from the strike's side, d / 343 s after
            its flash. Made by tools/make_weather_sounds.py; a recording of the same name
            replaces each (the game loops the beds itself). core/weather_sound.gd says how.

  Places    place_mill.wav, place_quarry.wav, place_metro.wav, place_pub.wav, place_chapel.wav,
            place_farm.wav (loops, 8 s, mono): the sound of each place, every layer of it in one
            file (the mill's race, belt and creak; the quarry's crusher, wind and bird; a metro
            platform's hum, far train and footsteps in the hall; talk and glasses through the
            pub's walls; the chapel's stillness, bell and pigeons; the farm's grass, hens, cow
            and songbird). Each is named, with its level and its range, by its file in
            ../ambience/ (README.md there). Played flat on the Ambience bus ("Ambience"), at full near the place and silent past its reach. Made by
            tools/make_place_sounds.py (RMS -24 dBFS); a recording of the same name replaces
            each (the game loops it itself). core/place_sound.gd says how.
