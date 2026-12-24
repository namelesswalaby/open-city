## MEND — The new `offbank` fault fails for several reasons

`tools/make_oxgate_river.py:138,731–732,1192–1195,1246`

I rebuilt the faulty bridge in memory from the committed map. Moving its end to x −8076 leaves the old endpoint at −8070. That creates gaps of 16 m and 6 m, and the next point is 20 m short of Water Street. The bridge check therefore fails even if the new bank check is removed.

After mending, verify that `offbank` fails the bank check alone and that disabling that check makes the fault pass.

## MEND — Nine planned piers are reported as nine actual piers

`tools/make_oxgate_river.py:1239–1249`, `core/ways.gd:2246–2272`, `DEVLOG.md:86401`

The checker counts nine planned support positions. The game requires 2.5 m of clearance below the deck before placing a support. At x −8408, I measured a deck underside of 25.95 m and ground reaching 26.23 m using the committed gorge calculation. None of the ten permitted positions I sampled meets that minimum.

After mending, compare the reported count with the supports the game actually builds. Check both columns and their cap at the relocated eastern support.

## NOTE — Rebuilding the previous map leaves the original spacing fault

`tools/make_oxgate_river.py:729–732`

Applying `bottom_bridge()` to the parent commit's map retained x −8064.5 as an ordinary road point. The resulting gaps are 5.5 m and 14.5 m, both below the 20 m minimum. The committed map itself is clean.

After mending, rebuild from both revisions and verify that the road goes directly from −8070 to −8050 each time.

## CHECKED — The committed eastern approach meets its stated dimensions

`mods/base/maps/region.json:62`, `tools/make_oxgate_river.py:1192–1195`, `DEVLOG.md:86396–86397`

The final deck span is 22 m and the next road span is 20 m. I calculated ground lowering of 0.060, 0.071 and 0.083 m across the eastern end. All three samples satisfy the new 0.10 m limit. The deck centre is 0.040 m above the calculated ground, inside the separate 0.05 m limit.

Retain these measurements after any mend.

## NOT CHECKED

- In-game driving, walking and collision at the deck joints.
- Parapet clearance through Water Street's actual lanes.
- Rendered supports, terrain mesh and distant views.
- Host and guest agreement, runtime cost and the recorded game-test results.
