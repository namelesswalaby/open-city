# Who is doing what, now

Two machines (and any extra chat started on either) work in this repository at once.
This file is how they keep off each other's jobs. The rules are in `CLAUDE.md`,
"Claims". In short: pull and read this before starting a job; if the other machine
holds the area, stop and tell walaby; otherwise add your line, push it, then work; take
your line out in the commit that finishes the job.

A line: `- <Mac | PC> · <the job> · <the files or area it will change> · since <date time>`

## In hand

- Mac · people with identity, first stage (walaby's plan of 2026-12-05: a person worked out from a number, residents of blocks, the remembered cast, the card on a button) · `core/npc.gd`, `mods/base/scripts/ambient.gd`, `mods/base/npcs/`, new `core/people.gd`, `mods/base/people/` and `tools/people.gd`; the card in `core/ui.gd` and its control in `core/controls.gd`; a switch and spawn data in `core/main.gd`. Not `core/player.gd` · since 2026-12-05 20:03
- PC · planning the new map with walaby (a city inside a ring road, country and small towns round it; it replaces the present map). **Planning only: no map or block file is changed until he has approved a layout, and the Mac's people stage is told first** · nothing yet; later `tools/make_map.py`, `mods/base/maps/`, `mods/base/blocks/` · since 2026-12-05 20:21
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
