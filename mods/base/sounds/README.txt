Sounds used by the base game.

These files are synthetic placeholders made by tools/make_sounds.py (weapons) and
tools/make_car_sounds.py (cars). To change a sound, replace the file with your own
recording (.wav, .ogg or .mp3). Keep the file name, or point the game at a new file:

  Weapons   each file in ../weapons/ has a "sound" line, for example
            "sound": "sounds/pistol.wav".
  Cars      ../car_sounds/car.json lists the files and levels for every car that
            says  "sounds": "base:car"  in its file in ../vehicles/. Add another .json
            there for a different set (a truck, a V8) and point a vehicle at it.
            All the settings are explained at the top of core/car_sound.gd.

  Being hurt  ../hud/hurt.json has a "sound" line (sounds/hurt.wav): what a player hears
            when they are hurt themselves. Played flat, not placed in the world.
            The settings are explained at the top of core/hurt_view.gd.

  Fire      fire.wav is a vehicle alight: a loop, played from the car for as long as it
            burns (about six seconds, then explosion.wav). It must loop without a click.
            A vehicle's file can name another: "burn": {"sound": "sounds/my_fire.wav",
            "gain_db": -3, "reach": 9}. On the bus "Effects". The placeholder peaks at
            -6 dBFS: a roar between about 60 and 450 Hz with a crackle on top.

Mono files are placed in the world (louder when closer). 44.1 kHz or 48 kHz, 16-bit is fine.

The car files, and what a replacement needs to be:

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
