# Oxgate’s gaps

## What the drawings leave to the builder

I counted the blocks in `region.json` at `8374f2193` with a script.
File names below are in `mods/base/blocks/`. Counts include the example.
[The brief](oxgate_brief.md) wins. [The slice](oxgate_slice.md) and
[its shop list](oxgate_slice_fronts.md) say more about Main.
I checked the ledger, signed pieces and [unplaced list](oxgate_unplaced.md)
against the map before counting any building.

**Goods.** The list says what to sell. What goes in the window, what
can you buy and who takes your money? At Tacos Reyes, `oxgate_main_1n.tscn`,
the list promises a meal like Gully’s. I found a counter and a meal for
Gully’s in `oxgate_strip_3e.tscn` and `diners/gullys.json`, but none for Tacos Reyes.
Of 55 places with something to do in the list, 51 have their own numbered
shop in the blocks. The other four are part of larger buildings.

**Hours and people.** The Phone Shop in `oxgate_main_1n.tscn` is meant
to open from 8 to 6. None of the 186 open numbered shops in the 30 Main Street files
has a place in `hours/shops.json` for its shutter and keeper.
The slice records this omission.
The brief asks who lives here. `oxgate_st_33_80.tscn`
names an old couple at house 451. I counted 720 such notes in the `oxgate_st_` files.
Who comes to the shop, when and from where?

**Doors.** The slice says every front lets you in. Its list also says five
are shut. Five of the 191 numbered shops are marked shut at the front.
At 1169 in `oxgate_main_5n.tscn` the vacant shop has an open alley door
in the model. Two shops use that design. Can you still get in round back?
The Phone Shop’s door to the upstairs flat is painted on. Six shops use that model.

**Ground.** The Phone Shop’s front meets the inner edge of the 4 m
sidewalk in `oxgate_main_1n.tscn`, 39 m from the middle of the block.
I counted 185 fronts at that distance. Six face the green from the side.
The plan leaves the last step into the recess to the builder. Is it paved?
At `oxgate_east_grocery.tscn` the walk to the corner has its own paving.
The east files list 36 doors. Which path serves each one?

**Cars.** The slice calls for side entrances. The Eleventh Street lot in
`oxgate_main_2s.tscn` has a painted way in and out. Seven Main Street
files have that pair, 14 strips in all. The east grocery has three
marked ways among 26 on the east side. Elsewhere 464 files list 1,546
ways out, including 720 home drives. The roads team handles access.

**Sides, backs and roofs.** The Phone Shop’s model has blank brick sides,
a back door and a flat roof. The first block adds windows to four exposed
ends, including this one. What should show above a shorter neighbor?
What can you see from the alley or the air? Six shops share this roof and back.

**Rails.** The slice puts a rail along the bridge. What closes the gap
before the lift arrives? `oxgate_gorge_bridge.tscn` has a single
gate across that gap above the drop. Eight blocks mark deck rails,
including the west end.

**Night.** The slice calls for light. `oxgate_main_2s.tscn` puts three
lamps in the lot, among 19 lamps placed by hand in the Main Street files.
The 186 open shops have room lights and 879 marked panes. The Phone Shop
shares a picture of sky and slanting lights with the other glass fronts.
What should fade after dark? Only a night view can tell us which panes show
odd colored bars and whether the lamp lights the step.

## Before a block goes in

1. Every shop shows goods that fit its trade. By eye from the window and counter.
2. Each promised purchase works. No check yet. Try it at the counter.
3. The named users turn up at the stated hour. No check yet. Watch the door.
4. Each door admits or stops you as listed. `oxgate_main.gd` M1 for shop fronts.
5. The sidewalk leads to each entrance without a break. `oxgate_north.gd` N2.
6. The ground matches the plan from curb to sill. By eye from the curb and above.
7. A car can enter and leave each lot. `oxgate_north.gd` N3 for exits, drive back in.
8. The walk from parking fits the stated limit. `west_ox_main_street.gd` on West Ox.
9. Rails stop a runner at each protected drop. `oxgate_gorge.gd` G10–11 at the bridge.
10. Exposed sides, backs and roofs are finished. By eye from both ends, the alley and above.
11. Each lamp lights its patch at night. By eye from the walk and the lot.
12. Window light follows the hours. By eye at opening and closing.
13. Reflections fit the light outside. By eye at noon and midnight from the same spot.
