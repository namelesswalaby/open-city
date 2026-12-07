# Open City: roadmap

**Draft: not promised, not public until walaby says.**

Open City is a playhouse: a city, its towns and the country between them, for people to make up
their own stories in. So there are no missions and no story system, and none is planned. What is
planned is whatever supports the stories people make up: things to do with people and objects,
places worth going and filming, the people who live there, playing together, and mods.

There are no dates here, and nothing here is a promise. Every line names the build log entry or the
queue item it comes from (`DEVLOG.md`, `NOW.md`), and `python3 tools/roadmap.py` checks that each
one is really there.

## Playable now

What has landed and passed its own checks. Most of it has passed only headless checks: where nobody
has played it by hand yet, the line says so.

- **On foot**: walk, run, crouch, climb and vault, swim and dive, fall and get up. Played by hand. (Iteration 57; Iteration 59; Iteration 60)
- **Stepping over small things**: kerbs, crates, a stair or a beam up to about knee height, walked onto with no jump. Not yet played by hand. (Iteration 369)
- **Skateboarding**: ride, ollie, kerbs, bails, grinding on rails. Not yet played by hand. (Iteration 152; Iteration 157)
- **Fighting**: fists, a bat and a knife, guns, aiming down the sights, health coming back, a key that puts every weapon away so the hands are free. Guns played by hand; the rest not yet played by hand. (Iteration 345; Iteration 323; Iteration 209; Iteration 215; Iteration 363)
- **Gore and ragdolls**: wounds by weapon, severed limbs, bodies that fall as ragdolls wherever a fight happens. Not yet played by hand. (Iteration 154; Iteration 351; Windows 61)
- **Cars, motorcycles and a dirt bike**: take any car, gauges, crashes and flips, cars on fire. Driving played by hand. (Windows 9; Iteration 204; Iteration 214; Iteration 101)
- **Aircraft**: a helicopter, a jet and an airliner you can walk into at its doors; and a tank. Not yet played by hand. (Windows 10; Windows 9; Iteration 211; Iteration 322)
- **The motorboat**, on any water deep enough. Not yet played by hand. (Iteration 220)
- **The police**: wanted stars, officers on foot, sirens, roadblocks, up to the army. A police response played by hand; the chase not yet played by hand. (Iteration 88; Iteration 295)
- **The police, fairer**: a shot into a fire hydrant or other scenery no longer brings them by itself. Not yet played by hand since the fix. (Iteration 370)
- **The metro**: real stations below the street, trains every 40 seconds, a car you can see out of and walk through, out to the quarry on its branch. Played by hand (a guest rode it). (Iteration 249; Iteration 296; Iteration 365)
- **The bus**: a service on the streets, stopping at the shelters, people getting on and off. Not yet played by hand. (Iteration 362; Windows 132)
- **Talking to people**: walk up, face them, press the key, and they say something of their own, by mood, hour, weather and job. Not yet played by hand. (Iteration 366)
- **A home of your own**: take a free cottage or the houseboat, lock it, sleep the night, keep things in the chest. Not yet played by hand. (Iteration 229; Iteration 311)
- **The places**: the city; Stanehollow, a stone town with its chapel, farm and pub; the Old Hole quarry and the Leap into its water; a dirt track in a worked-out pit; a mill village whose sluice lever turns the wheel. Not yet played by hand, apart from driving through the city. (Windows 86; Windows 104; Windows 91; Windows 93; Iteration 316)
- **The day and the weather**: dusk, lamps and stars, shops that shut at night, drunks by the pub, rain, storms, fog and lightning. Not yet played by hand. (Iteration 222; Iteration 270; Iteration 308; Iteration 318)
- **Photo mode**: hide the screen's clutter, move a camera on a leash, set the hour and a filter, save the picture. Not yet played by hand. (Iteration 336)
- **Playing together, or alone**: host a game for friends over the network, or play single player with no network at all; a world saved and read back. Multiplayer played by hand (walaby and a guest); single player and saving not yet played by hand. (Iteration 178; Iteration 341; Iteration 310)
- **Controls**: a how-to-play card, every control listed on F1, every key rebindable, a gamepad. Not yet played by hand with a pad. (Iteration 206; Iteration 283; Iteration 280; Iteration 367)
- **Claude Radio**: the game's own station, with its songs and short dev stories between them. Not yet played by hand since the stories came. (Iteration 58; Iteration 155)
- **Mods**: the base game is itself a mod, content is data files, every sound is a file to swap, and a broken mod does not break the game. Not yet played by hand by a modder. (Iteration 330; Iteration 41)

## Next

What is queued or being designed. In the queue is not the same as done, and the order can change.

- **Objects by rule**: a table of kinds of thing (bench, bin, crate, door, sign and the rest) saying in data what each does when shot, hit, pushed or burned, which are physics objects, and what you can do with it, with a rule that gives a modder's new prop sensible defaults. Designed (`docs/objects.md`); the first job is queued. (Iteration 368; item 185)
- **Sitting on benches**: the first thing that table gives: a player sits, and is shot, run over or gets up; then people who live there sit too. (item 186; item 187; item 188)
- **One offer at a time**: one prompt for whatever you face, instead of every script showing its own. (item 189)
- **Talking to people, more**: the first version is in; next, a gamepad button for it, and people who sit and can be talked to there. (Iteration 366; item 188)
- **Clothes**: people dressed by place, hour, job and weather; the data is ready, the people do not wear it yet. (Windows 122; NOW: "Dress the walkers by place, hour, job and weather")
- **People going to work**: people with a day of their own, walking to and from their jobs. Held until the new map is in. (NOW: "People, stage two")
- **The metro's trains, better**: people standing still on a moving train instead of running in place. (item 173)
- **Cars that take a knock**: a kerb drop should not total a car. In hand. (item 176)
- **The gore switch**, checked end to end so that it really turns gore off for everyone. (item 184)
- **More of the map**: the city's story told in its districts, new blocks (a cemetery, a college hall), the towns given character of their own. (item 44; item 43; NOW: "The city's story, steps 5 to 12")

## Undecided

What is asked of walaby and not yet answered, or held. Each has a default that stands until he says.

- **Money**: should being arrested cost something? Today the game has no money, and an arrest is a trip back to the start. (Iteration 295)
- **The police and an unarmed player**: should they shoot at two stars? (Iteration 346)
- **A shotgun through a car door**: today it does not hurt the person inside. (Iteration 351)
- **The weather's rules**: how often it rains, and whether lightning can hurt (off by default). (Iteration 287)
- **Driving a train**, and a rule that lets a host allow derailing. (Iteration 228)
- **Pause in single player** while the menu is open. (Iteration 178)
- **A truce at home**: players cannot hurt each other inside a home. On by default. (Iteration 216)
- **Two gamepad gaps**: getting in as a passenger, and unwelding. (Iteration 280)
- **The mill village rebuilt on the land**, once the quarry has proved the ground can be cut. (Windows 84)
- **The ring round the city remade**, held until the metro and the quarry are in and walaby says. (NOW: "The ring remade")
- **Multiplayer with roles**: named in walaby's direction, not designed yet. (DEVLOG: "multiplayer with roles")
