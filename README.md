# Open City

An open-source, open-world city sandbox: a living low-poly city to drive, fly, fight and mod.
About 20 km of country, with a city inside a ring road, motorways, rivers and bridges, and four
small towns, alone or with friends, built so that everything in it can be changed. Made with
Godot 4.7.

![A covered bridge over a weir, a red mill beside it, in Open City's low-poly country](docs/pictures/windows90/bridge_and_falls_from_downstream.png)

| | |
|---|---|
| <img src="docs/pictures/windows191/b09_bank_from_the_air_at_night.png" alt="The city at night from the air, Open City Bank in the middle" width="400"> | <img src="docs/pictures/windows191/b08_bank_from_the_avenue_at_night.png" alt="Open City Bank from the avenue at night" width="400"> |
| <img src="docs/pictures/windows122/shops_rain.png" alt="People of the town on a crossing in the rain" width="400"> | <img src="docs/pictures/windows191/b10_the_banking_hall_at_night.png" alt="Inside the bank's hall, walked into from the street with no loading screen" width="400"> |
| <img src="docs/pictures/windows163/07_tower_at_night.png" alt="A tower at night under the moon" width="400"> | <img src="docs/pictures/windows123/big_2_city.png" alt="The map: the city inside its ring road, rivers and the metro" width="400"> |

**Play it** (Windows): download
[OpenCity-launcher.zip](https://github.com/namelesswalaby/open-city/raw/main/launcher/OpenCity-launcher.zip),
extract it into a folder of its own and double-click `OpenCity.bat`. It fetches the game
and keeps it up to date; the read-me inside says what Windows may ask the first time.

**What the team is doing now:** https://namelesswalaby.github.io/open-city/status.html

It is a sandbox you play inside, not a city builder, and not a remake of any existing game. Every model,
sound and piece of music in it was made for it, most of them by scripts that are in this
repository; nothing comes from an asset pack or from another game.

**State: early and unfinished.** There is the country and its city, rooms you walk into
without a loading screen, cars, vans, motorbikes, a police car, an ambulance, a fire engine,
an army truck, a tank, a light aircraft, a jet, a helicopter and an airliner, a skateboard,
buses, trains, a metro and a ferry, weather, people with their own nerve and temper who keep
the town's hours, traffic, police, fighting, weapons, bodies and vehicles that come apart, a car
radio (one station of the game's own music, with short stories of how the game was made
between the songs), menus for options, spawning things and the rules of the world, and
host-and-join network play, money that sits in purses, tills and a bank, work to earn it, and
player homes the world keeps between games. There are no missions: those are for modders to make.
What is missing is listed plainly near the end of `DEVLOG.md`, under the heading "The bar, and what is missing against it".

## Run it

1. Install [Godot 4.7](https://godotengine.org/) (the standard build, not .NET).
2. Get the source: `git clone https://github.com/namelesswalaby/open-city.git` (about 430 MB
   with its history; about 370 MB with `--depth 1`, the newest version alone), or GitHub's
   "Code > Download ZIP".
3. In Godot's Project Manager choose "Import" and pick `project.godot` in that folder. The
   first time, Godot imports the models (under a minute on a recent machine; it does it once).
   Then press F5.
4. On the title screen, "Single player" plays alone. "Host a game" plays on the network, and
   a second copy can "Join a game" at the host's address (port 24565; 127.0.0.1 on the same
   computer). The very first start on a machine takes longer: the game keeps a copy of the
   town it builds in its own user folder, and makes the part round the start while the
   title shows (a count under the buttons). On the Mac the game is made on, that work
   and the start take about 16 s the first time and 8 s after (measured with no window).

**On Windows, with nothing installed:** use the zip under "Play it" above. The
[launcher/OpenCity.bat](launcher/OpenCity.bat) in it is plain text you can read first: it
fetches the game and the Godot engine into `OpenCityFiles` beside itself, and each time it
is started it fetches the newest version before starting the game. It is not signed, so
Windows may warn the first time; the read-me in the zip says what to press.
[launcher/OpenCityLauncher.exe](launcher/OpenCityLauncher.exe) does the same as a program,
and `launcher/OpenCity.command` is the Mac's.

There is no other download yet. `powershell -File tools/build.ps1` makes a Windows build that
runs without Godot (see [CONTRIBUTING.md](CONTRIBUTING.md)); it has only been run on the
machine that made it.

Controls are taught a few at a time as you play, and F1 (or the options menu) lists them
all. Keyboard and mouse, or a pad (left stick move, right stick look, triggers fire and
guard on foot, drive and brake in a car): the hints draw the buttons of the pad in your
hands, an Xbox pad's letters or a PlayStation pad's shapes. Q (or the pad's d-pad up)
opens a menu that spawns anything; R changes the rules of the world (traffic, police,
time of day). Every binding, and what each kind of pad calls its buttons, is in
`mods/base/controls/default.json`.

## The editor's viewport is empty. That is on purpose.

The city is not stored in a scene. It is built from data files in `mods/` when the game
starts. To look at it in the editor, open `preview/city.scn` or any scene in
`preview/blocks/`. [CONTRIBUTING.md](CONTRIBUTING.md) explains this and everything else
you need to change something.

## Change it

The base game is itself a mod: `mods/base/` is loaded the same way yours would be. A new
prop is one small JSON file. `mods/example/` is a complete mod in three files.

- [mods/README.md](mods/README.md): start here to make a mod. What a mod is, where it goes, and the files it may hold.
- [CONTRIBUTING.md](CONTRIBUTING.md): where things are, the rules the code keeps, how to test.
- [art/README.md](art/README.md) and [art/MODELLING.md](art/MODELLING.md): how the models are built.
- [DEVLOG.md](DEVLOG.md): the build log. Long. Each entry says what was changed, what was
  checked and what was not.

## Licence

MIT: see [LICENSE](LICENSE). Copyright (c) 2026 namelesswalaby.

The radio's two voices are made by Piper, a speech program, in voices trained on
public-domain recordings; [tools/radio_talk/](tools/radio_talk/) says which, and where
their licences were read (`README.md` for Claudia's, `claude.json` for Claude's).
[docs/credits.md](docs/credits.md) lists who and what made every model, sound, piece of music
and voice in the game.

There is no release yet. [docs/release_readiness.md](docs/release_readiness.md) is an honest
list of what is still missing or rough before there is one.
