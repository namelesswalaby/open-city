# Open City: joining a game

One page for someone who has never seen the game. Windows, 64-bit.

## Before the day

1. **Unzip the folder** you were sent (about 1 GB) anywhere you like, for example your Desktop. Keep everything in it together.
2. **Start `OpenCity.exe` once by yourself.** Windows may warn that it does not know the program: choose "More info", then "Run anyway". It is the Godot engine's own program, signed by its makers.
3. At the title screen choose **Host a game** and walk about for five minutes. This lets your computer prepare the city, so the real session starts quickly. Then close the game.

This copy is pinned to one version, so that everyone plays the same build. It does not update itself. If you are sent a new zip, use that one and delete the old folder.

## Joining

1. Ask the host for **their address**: a row of numbers such as `203.0.113.5`.
2. Start `OpenCity.exe`. In the address box, **replace `127.0.0.1` with the host's address**. Leave the port at **24565**.
3. Press **Join a game**.

The box goes back to `127.0.0.1` each time the game starts, so type the address again each time. To skip that, make a shortcut to `OpenCity.exe` and add this to the end of its Target: ` -- --join=ADDRESS` with the host's address in place of ADDRESS.

## If it says "Could not connect."

It says the same thing for every cause. In order of likelihood:

- **The address is wrong**, or still says `127.0.0.1` (that means "this computer").
- **The host has not pressed Host a game yet.**
- **The host's router is not letting you in.** The host must forward **UDP port 24565** to their computer and allow the game through Windows Firewall. This is the host's job, not yours.
- **You and the host have different zips.** Everyone needs the same one: the file `pinned.txt` in the folder names it.

## If it runs badly, or something breaks

Press **Esc**, then **Copy lag report**, and paste it into a message to the host. It holds the game's own timings and nothing about you or your computer's files. For anything else that goes wrong: **Esc**, options, **Report a bug**.

## For the host

- Start 30 minutes early and press **Host a game** before anyone joins.
- Forward UDP 24565 on your router to your computer, and give people your public address.
- If the city runs slowly with everyone in, lower Traffic, Pedestrians and View distance in the rules panel: a slow host slows the world for every guest.
- Afterwards, ask everyone for a lag report.
