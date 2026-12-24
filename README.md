# Open City

Drive across the city, catch a train or fly out over the river to Tolvermill. Open City is an
open-source, low-poly sandbox built with Godot 4.7. Play solo, host a game with friends or
build a mod of your own.

**[Download the Windows launcher](https://github.com/namelesswalaby/open-city/raw/main/launcher/OpenCity-launcher.zip)** · [Play together](#play-together) · [Run from source](#run-from-source) · [Make a mod](mods/README.md) · [Build status](https://namelesswalaby.github.io/open-city/status.html)

**Early development.** The launcher follows the latest changes on `main`. Expect bugs and
changes between sessions. See [release readiness](docs/release_readiness.md) for known gaps.

**Built with AI agents.** One person directs the game and a team of AI agents builds it, in
the open, in this repository: see [how it's made](#how-its-made).

![Tolvermill's covered bridge, weir and red mill](docs/pictures/windows90/bridge_and_falls_from_downstream.png)

## What's being worked on

*Updated 23 December 2026. The full list is [NOW.md](NOW.md); every change is in the [build log](DEVLOG.md).*

- **Oxgate's gorge**: west of Water Street a river now runs between high banks, with a riverside
  park and a stair and a one-way road down to it. Main Street and Bottom Road cross it on bridges,
  and the lamps on Main Street's bridge are lit at night.
- **The strip after dark**: the showroom at Oxgate Motors, the emergency department's windows and
  the sign boards over the mall's entrances light up.
- **Guns and wounds**: an arm or a leg that comes off keeps that person's skin, sleeve and shoe,
  and the pistol's crosshair turns into an X when a wall or a post is in the way of the shot.
- **Going up in town**: a second college at the east end of Main Street, a glass works by the
  gorge, thirteen places along the highway from a truck stop to a bowling alley, and more streets
  of homes on the east side.
- **Going up on the water**: a lake to the south, the first stretch of a big river north of the
  park, and a smaller arm between concrete walls, with stairs for climbing out.
- **Going up on the roofs**: more roofs are being made solid where they are drawn, so that you can
  stand on them and set a helicopter down.

![The river in Oxgate's gorge, seen from Main Street's bridge](docs/pictures/windows748/gorge_bridge_down_river.png)

*The gorge from Main Street's bridge.*

![Oxgate's emergency department at night with its windows lit](docs/pictures/windows757/night_emergency_front.png)

*The emergency department at night.*

Oxgate, the Midwest river town in the map's south-west, is still going up district by district:
read [the town's plan](docs/towns/oxgate.md).

## How it's made

Open City is directed by one person, namelesswalaby, and built by AI agents. He decides what
the game is, plays it and says what is wrong; the agents write the code, lay out the map,
build the models and run the checks.

- **Claude** (Anthropic) writes most of the code, the map and the tests.
- **ChatGPT** (OpenAI) researches, reviews plans and diagnoses failing checks.
- **Gemini** (Google) builds the 3D models, each one a Blender script in [art/](art/README.md), and reviews
  the code and the plans, every claim checked before anything is acted on.

Nothing is hidden. The [build log](DEVLOG.md) records every change, with what was checked
and what was not. [CLAUDE.md](CLAUDE.md) holds the rules the agents work to, and
[who is who](docs/org/who.md) lists each agent and what it does. The radio's music is the
creator's own, with its terms in the [music mod's notes](mods/namelesswalaby/README.md).

## Play on Windows

1. Extract the [launcher ZIP](https://github.com/namelesswalaby/open-city/raw/main/launcher/OpenCity-launcher.zip) into its own folder.
2. Double-click `OpenCity.bat`. The first run downloads the game and Godot into
   `OpenCityFiles` beside the launcher. It is a large download, so give it a few minutes.
   Later runs only check for updates, and with no network it starts what you already have.
3. When the **in-game desktop** appears over the city, double-click **Open City.exe** and
   choose **Single player**. You can also select a shortcut and press Enter.

**If Windows warns you.** The launcher is a plain script and is not signed by a company, so
Windows is careful with it:

- "Windows protected your PC": click **More info**, then **Run anyway**.
- "The publisher could not be verified": click **Run**.
- To avoid both, before extracting: right-click the ZIP, choose **Properties**, tick
  **Unblock** and click **OK**.

It downloads only from github.com and runs nothing but Godot. You can
[read the script](launcher/OpenCity.bat) and [the first-run instructions](launcher/zip-readme.txt)
before running it. Nothing is installed: to remove the game, delete the folder.

### Play together

Everyone should start the launcher to pick up the same build. Double-click **Server Browser**
on the in-game desktop, or choose **Multiplayer** inside **Open City.exe**.

- **Host** — Choose **Host a game** and tell your friends your address and port. The default port is `24565`.
- **Guests** — Enter the host's address, match the port and choose **Join a game**.
  On the same home network, use the host's local IP address. The default `127.0.0.1` is for two copies on one computer.

## Explore the world

| Downtown after dark | Tolvermill's Main Street |
|---|---|
| ![Open City Bank and the city lights from above](docs/pictures/windows191/b09_bank_from_the_air_at_night.png) | ![The café beside the covered bridge](pictures/windows252/shift_cafe.png) |
| ![Inside the banking hall at night](docs/pictures/windows191/b10_the_banking_hall_at_night.png) | ![Washers, dryers and the folding table inside the laundromat](pictures/windows256/laundry_inside.png) |

- **Take the long way home.** Follow the ring road, ride a bus, board the metro or take a ferry.
  Try a skateboard, motorbike, helicopter or airliner.
- **Walk straight inside.** Step off the street into the bank, explore the old mill or walk
  through the café. Interiors share the world outside, with no loading screen at the door.
- **Make your own plans.** Earn money, keep a home, change the weather or see how the police
  respond to trouble. The base game leaves missions to modders.

### On the radio

**namelesswalaby Radio** (91.7) plays the creator's own recordings. The rest of the dial goes
by genre and mood.

- **Bossa Azul** (89.9) plays bossa nova and Latin jazz on the dial, in the pub and on metro platforms.
- **Small Hours** (90.7) plays piano, chamber music and film scores.
- **Yard Echo** (92.9) plays reggae, dub and rocksteady.
- **Steel & Dust** (94.5) plays country, folk and Americana.
- **Blue Current** (95.7) plays blues and roots.
- **Riff Machine** (98.3) plays rock, metal and new wave. Listen for Polyester's *Seven*.
- **Low Light** (100.7) plays trip hop, ambient and downtempo music, including STATIC.
- **Breakline** (101.9) plays jungle, drum and bass and house.
- **After Five** (105.9) plays jazz, funk, soul and Afrobeat. Listen for Onomatopoeia.

## Controls

Press **F1** for the full controls list, **Q** for the spawn menu or **R** for world rules
such as traffic and time of day. On a controller, press **D-pad up** to spawn things or
open **Start → Every control** for the full list. See the [default bindings](mods/base/controls/default.json).

## Run from source

1. Install the standard build of [Godot 4.7](https://godotengine.org/).
2. [Download the source ZIP](https://github.com/namelesswalaby/open-city/archive/refs/heads/main.zip)
   and extract it, or clone the latest revision with Git.

   ```sh
   git clone --depth 1 https://github.com/namelesswalaby/open-city.git
   ```

3. In Godot's Project Manager, choose **Import** and select `project.godot`. Wait for the
   first asset import to finish, then press **F5**.

## The editor's viewport is empty. That is on purpose.

The city is not stored in a scene. It is built from data files in `mods/` when the game
starts. To look at it in the editor, open `preview/city.scn` or any scene in
`preview/blocks/`. [CONTRIBUTING.md](CONTRIBUTING.md) explains this and everything else
you need to change something.

## Change it

The base game is itself a mod: `mods/base/` is loaded the same way yours would be. See
[the example mod](mods/example/README.md) for a small map, a car and a radio station.

- [mods/README.md](mods/README.md): start here to make a mod. What a mod is, where it goes, and the files it may hold.
- [CONTRIBUTING.md](CONTRIBUTING.md): where things are, the rules the code keeps, how to test.
- [art/README.md](art/README.md) and [art/MODELLING.md](art/MODELLING.md): how the models are built.
- [DEVLOG.md](DEVLOG.md): the build log. Long. Each entry says what was changed, what was
  checked and what was not.

## Licence

The code is available under the [MIT licence](LICENSE). Copyright (c) 2026 namelesswalaby.

The [music mod](mods/namelesswalaby/README.md) has separate reuse terms. Its notes cover
the original recordings, Suno arrangements and STATIC's chiptune demo.

The metro's announcements and the example station's notice are spoken by Piper, a speech
program, in voices trained on
public-domain recordings; [tools/radio_talk/](tools/radio_talk/) says which, and where
their licences were read (`README.md` for Claudia's, `claude.json` for Claude's).
See [the credits](docs/credits.md) for contributors and asset sources.
