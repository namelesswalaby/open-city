# Who is doing what, now

Two machines (and any extra chat started on either) work in this repository at once.
This file is how they keep off each other's jobs. The rules are in `CLAUDE.md`,
"Claims". In short: pull and read this before starting a job; if the other machine
holds the area, stop and tell walaby; otherwise add your line, push it, then work; take
your line out in the commit that finishes the job.

A line: `- <Mac | PC> · <the job> · <the files or area it will change> · since <date time>`

## In hand

- Mac · falling through the ground: walaby, driving, fell through the road and found people and cars down there too ("collision is failing for everything", 2026-12-05 night). Find why a place has things in it and no ground, mend it, and a check that fails without the mend · `core/city.gd`, `core/map_builder.gd`, perhaps `mods/base/scripts/ambient.gd` and the safety net in `core/main.gd`; a tool in `tools/`. Not `core/vehicle.gd`, not `core/player.gd` · since 2026-12-05 21:34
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
