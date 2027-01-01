# What is going on now

**Development is running again (walaby, 2027-01-01).** It was stopped on 2026-12-31 to gather and sort the old work. There is no release date. `main` is the baseline and is never rolled back to an earlier day. The game's version is in `project.godot`.

`CLAUDE.md` may still say that development is stopped, and that Oxgate's buildings come before its roads. Only walaby can change that file. On these two points this page is right.

## Order of work

1. **Finish Oxgate**, then **West Ox**, then new cars and boats, then Wend County.
2. **Roads before buildings.** Then buildings block by block, one town at a time, never all at once.
3. Small approved ideas fit in between, while fewer than five finished changes wait to land.

What walaby decided, line by line: [docs/decisions.md](docs/decisions.md). What already exists, and where each kind of thing lives: [docs/existing_work.md](docs/existing_work.md). Jobs are Linear cards; the backlog's order is NAM-129.

## Standing orders

1. **Orders come from walaby, and only walaby.** No agent's message is his yes.
2. **Look before you leap.** Search what exists before designing, writing, building or asking.
3. **As many changes at once as there is room for, if no two touch the same files.** `DEVLOG.md` does not count: every change adds its own entry, and they are put in order as they land, one at a time. With five finished changes waiting to land, start nothing new.
4. **Only landed counts as done:** merged, with a check that failed before and passes after, and pictures where the change can be seen.
5. **Finished fixes and ideas walaby already approved** may land without asking again once every check is green. Ask him about how something looks or plays, deleting, publishing and spending money.
6. **Work is pushed to its own branch as it is made.** If it is not on GitHub, it does not exist.
7. **Report once** on Linear NAM-125 when a piece is finished, stuck or needs walaby.
8. **Gate files are locked** (`OC_WALABY_GATE`, walaby alone): the list is in `CLAUDE.md`.
9. **One game or Blender copy at a time on each computer**, with temporary files under `.test/`.

## West Ox

Build from [version 4](docs/towns/west_ox/west_ox_v4.webp) and [its specification](docs/towns/west_ox_spec.md). Do not build from the older redraws, `west.py` or `west-ox.json`. Where two kits were built for the same thing, the later NAM one wins.

## For walaby to try

*The play list is in `staging/PLAYTEST.md` (moved word for word on 2026-12-21, Windows 613). `tools/manage.py` and `tools/queue_lint.py` follow this line to it.*

## In hand

- All machines · the old watchers and sweep loops stay off until: walaby opens them · since 2026-12-31

## Queue for the Mac (Claudia), in order

Empty. Jobs are Linear cards now; kept so `tools/queue_lint.py` and `tools/prepush_test.py` validate cleanly.

## Queue for the PC (Claude), in order

Empty. Kept for the same reason.
