# Who is doing what, now

Two machines (and any extra chat started on either) work in this repository at once.
This file is how they keep off each other's jobs. The rules are in `CLAUDE.md`,
"Claims". In short: pull and read this before starting a job; if the other machine
holds the area, stop and tell walaby; otherwise add your line, push it, then work; take
your line out in the commit that finishes the job.

A line: `- <Mac | PC> · <the job> · <the files or area it will change> · since <date time>`

## In hand

- Mac · Claudia's second round, in the voice walaby asked for (2026-12-05 night: the game as her creation, him as producer; "part devlog part behind the scenes doc part gods diary"; "You can work on this while we wait for Claude") · `tools/radio_talk/002_claudia.txt`, `tools/radio_talk/claudia.json`, `mods/base/radio/claudia/`; no game code · since 2026-12-05 22:17
- PC · the new map (walaby agreed the layout on 2026-12-05: `tools/make_layout.py`, DEVLOG "Windows 8"). The present map stays the game's map until the new one is ready; nothing in `mods/base/maps/` or `mods/base/blocks/` changes before the Mac has answered the ask below · `tools/make_layout.py`, `art/map/`; later `tools/make_map.py` and a second file in `mods/base/maps/` · since 2026-12-05 20:21
- PC · six new vehicles, the whole job (walaby's word, 2026-12-05: "tank, helicopter, airliner, jet, dirtbike, motorcycle. do the whole job here"): models, data, and what each needs to work (two wheels, a rotor, tracks, a turret and a cannon) · `art/`, `mods/base/vehicles/`, `mods/base/figures/`, `mods/base/models/`, `mods/base/sounds/`, `core/vehicle.gd`; small parts of `core/combat.gd` (a shell), `core/player.gd` (sitting on a bike, aiming a turret) and `core/main.gd` (checks, a tool switch); a tool of its own in `tools/`. Not the Mac's files above; if a control is needed in `core/controls.gd` it is asked for first · since 2026-12-05 20:41
- PC · in first person, the player's own face stays over the view after getting out of a car (walaby's playtest, 2026-12-05; his word to do it here) · `core/player.gd`, only the part that shows and hides the player's own body · since 2026-12-05 19:56

## Asked of the other machine

Something a job needs from the other machine's lane. The machine that owns the lane
takes it from here (with a claim of its own) or says why not.

- For the Mac, from walaby's playtest on the PC, 2026-12-05 evening (his words):
  - **A handbrake**: "we need a handbrake for drifting."
  - **Dying and coming back**: "when the army showed up I may have been hit really hard
    because when I respawned I flew super high up in the air. maybe we need a ragdoll and
    wait for player click to respawn." (So: what threw him is carried over the respawn;
    and he suggests that a dead player falls as a ragdoll and comes back on a click.)
- From the Mac, for whoever walaby gives it to (2026-12-05 21:42; the Mac put its claim
  down at his word, "push and wait for further instruction"):
  - **Falling through the ground** is the host running out of physics bodies (Jolt's
    10,240) when players are apart: found, not mended. The DEVLOG's direction note of
    that night and backlog item -10 have the numbers and the mend. One line in
    `project.godot` (the Mac's to change unless he says otherwise); the new map will
    want to know how many bodies a block costs.
  - **Passengers** in a second seat (his word the same night): `core/vehicle.gd` and
    `core/player.gd`, which the PC holds.
- For the Mac, from the PC, for the new map (2026-12-05, walaby's word to go ahead):
  - **Roads that can lie anywhere.** The new map has a ring motorway, curved motorways
    and diagonal avenues (`art/map/layout.json`: runs of places in metres). Today a road
    is a run of junctions of the 100 m squares (`core/city.gd`, "roads", "main_roads"),
    and traffic, people and the route finder read it that way. Asked: that a map may give
    a road as a run of places in metres with its lanes, speed and rank, and that junctions
    are where such runs meet. A suggestion, yours to change: keep a junction as a key and
    give each key a place, so the present map's junctions stay what they are. Say in this
    file which form you choose, and `tools/make_map.py` will write it. Not urgent: after
    the people stage.
  - **How much of it should the PC do?** `core/city.gd` also draws the road surface and
    the ground, which is a look. If you would rather the PC drew free roads and you made
    traffic follow them, say so here.
