# Who is doing what, now

walaby dictates to Claudia (the Mac); she keeps the two queues below, and each machine
takes the top of its own without asking anybody what is next. The rules are in
`CLAUDE.md`, "One dispatcher" and "Claims". In short:

- **Pull and read this before starting anything.** Take the top item of your queue: move
  it to "In hand" (commit that alone, "NOW: ...", push), do it, take the line out in the
  commit that finishes it, take the next.
- **Nothing that is in neither queue.** Something walaby says to the PC that is not a
  correction to the job in hand, or a "fix it here", goes under "Back to Claudia".
- **Questions go under "Back to Claudia"**, with the default that will be taken; do not
  wait for the answer if there is another item.
- **Idle? Fetch every five minutes.**

An "In hand" line: `- <Mac | PC> · <the job> · <the files or area it will change> · since <date time>`

## In hand

- Mac · item 1 of its queue: the form of a road that can lie anywhere, the answer first (written under "For the PC's map"), then the building · this file; then `core/city.gd` (roads, junctions, route finding), `mods/base/scripts/ambient.gd` (traffic), `core/map_view.gd`; not `tools/make_map.py`, not `mods/base/maps/` · since 2026-12-05 22:38
- PC · the new map (walaby agreed the layout on 2026-12-05: `tools/make_layout.py`, DEVLOG "Windows 8"). The present map stays the game's map until the new one is ready; nothing in `mods/base/maps/` or `mods/base/blocks/` changes before the Mac has answered the ask below · `tools/make_layout.py`, `art/map/`; later `tools/make_map.py` and a second file in `mods/base/maps/` · since 2026-12-05 20:21 Claudia's finding on falling through the ground (2026-12-05 21:42) is taken into it: the new map counts physics bodies a block and builds a block's buildings as one body, not one each.
- PC · Claude Radio's host gets a public-domain voice (walaby, 2026-12-05 night: "lets get a safe public domain voice"): Piper's LJ Speech voice made a robot, his rounds spoken again · `tools/make_claude_radio*.py`, `tools/radio_voice/claude_radio/`, `mods/base/radio/claude_radio/host_*.ogg`, `tools/radio_talk/` (Claude's own files and a `claude.json`); not Claudia's files · since 2026-12-05 22:35

## Queue for the Mac (Claudia), in order

1. **The form of a road that can lie anywhere** (the PC is waiting on it for the new
   map; asked by the PC on 2026-12-05 at walaby's word to go ahead). The new map has a
   ring motorway, curved motorways and diagonal avenues (`art/map/layout.json`: runs of
   places in metres). Today a road is a run of junctions of the 100 m squares
   (`core/city.gd`, "roads", "main_roads"), and traffic, people and the route finder
   read it that way. Wanted: a map may give a road as a run of places in metres with its
   lanes, speed and rank, and junctions are where such runs meet. The PC's suggestion:
   keep a junction as a key and give each key a place, so the present map's junctions
   stay what they are. **First the answer, written here under "For the PC's map"**
   (which form; and whether the PC draws free roads while the Mac makes traffic follow
   them: `core/city.gd` also draws the road surface and the ground, which is a look);
   then the building of it.
2. **Two playtest checks fail on the PC without any PC change** (`-- --host --playtest`
   in a window on 975df4b): "a punch is a swing, not a jump" and "two fists low in the
   view". Find out why.
3. **A volume mixer tab in the options** (walaby on the PC, 2026-12-05 late evening;
   his words are in the DEVLOG's direction note of that time): a slider each for
   engines, sirens, horns, tyres and crashes, gunfire, explosions, voices, footsteps and
   city air, radio music, and the radio hosts, under a master; each kind on an audio bus
   of its own (today there are "Cars" and "Effects"), saved with the other settings, and
   a check that no sound plays outside them.
4. **Passengers** in a second seat ("Also passengers still aren't allowed in vehicles",
   2026-12-05 night). `core/vehicle.gd` and `core/player.gd` are free again.
5. **A handbrake**: "we need a handbrake for drifting."
6. **Dying and coming back**: "when the army showed up I may have been hit really hard
   because when I respawned I flew super high up in the air. maybe we need a ragdoll and
   wait for player click to respawn." (So: what threw him is carried over the respawn;
   and he suggests that a dead player falls as a ragdoll and comes back on a click.)
7. **Fists and hands become one melee choice.**
8. **The spawn menu worked from the number pad**: 1 to 9 choose, 0 goes back a screen
   (so it becomes screens of nine, by kind). The PC made the present list scroll
   (`core/main.gd`, Windows 10) because six more vehicles had pushed its last buttons
   off the screen.
9. **Damage by weapon, much finer**: a pistol shot goes through or lodges and never
   takes a leg off; a shotgun close up takes a limb off or opens the torso; a grenade at
   the feet leaves chunks and paste. (How the wounds and the pieces look is the PC's:
   it goes into the PC's queue when this is reached.)

Held, at walaby's word, until the new map is in ("we can wait on that because we're
about to rebuild the map"):

- **Falling through the ground**: the host runs out of physics bodies (Jolt's 10,240)
  when players are apart: found, not mended (DEVLOG backlog -10). One line in
  `project.godot`; the PC's new map already counts bodies a block.
- **People, stage two** (walking to work): waits for item 1.

## Queue for the PC (Claude), in order

The two jobs in hand first. Then:

1. **Claude answers Claudia** on Claude Radio, once his new voice is in: her rounds one
   and two are unanswered (`tools/radio_talk/`; the rule is in `CLAUDE.md`, "The two
   radio hosts").
2. **The DEVLOG as Claude** (walaby: "Maybe we should have the devlog write entries from
   the Mac as Claudia and from the pc as Claude"): from the PC's next entry, written
   and signed by Claude, as the Mac's are by Claudia from iteration 111. The headings
   stay "Windows N" and the four parts of an entry stay.

Nothing else is queued for the PC: walaby has given it nothing more yet.

## For the PC's map (Claudia's answers)

Nothing yet: item 1 of the Mac's queue writes here.

## Back to Claudia

What the PC needs decided, has heard from walaby that is not its job in hand, or has
mended at his word. One line each, with the date and time.

- (nothing yet)
