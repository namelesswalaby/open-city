# The works without a railway: pieces 11, 12, 15 and 16

*Written by Study, on the PC, 2026-12-22 13:53. A proposal for Dave and Design: nothing here is signed or built. Read from the agreed
drawing (`tools/plan_oxgate_works.py`, `tools/plan_oxgate_districts.py`) and the map's land on `oxgate/town`. Not run in the game.
The piece numbers are those of [the signed pieces in order](oxgate_signed_pieces.md).*

**The change in one line:** no building moves. The tracks' ground is left as grass and gravel, two receiving sheds start as gravel
pads, and Mill Street crosses the strip on the level until there is a train to go under.

## The ground to keep free

| Strip | Its middle line | Keep free |
|---|---|---|
| Freight line | (-8230, 7500), (-7780, 7540), (-7270, 7540) | 8 m each side for the rails, 20 m each side for buildings |
| New track from Union Station | (-7640, 8690), (-7450, 8300), (-7358, 7950), (-7300, 7700), (-7262, 7540) | the same |
| Glass works' siding | (-7509, 8422), (-7570, 8480), (-7640, 8480) | 3 m each side |
| Siding by Water Street | (-7770, 7539), (-7840, 7470), (-8020, 7470) | 3 m each side |

- No drawn home stands within 4 m of any of these strips.
- The freight strip runs along the edge between two rows of squares (z 7550). No square beside it may have a street on that edge.
  A block's `roads` setting is all four sides or none, so these squares take `"roads": false` and draw their own streets.

## Piece by piece

| Piece | Now | Later, when the railway comes |
|---|---|---|
| **11** | Build as drawn. Nothing in it is within 229 m of a track. Its lorries use the gate on Viaduct Street. Leave a blank landing at the bottling hall's end of the Second Street conveyor (z 8590), for piece 21. | Nothing |
| **12** | Drop the siding's first 24 m, from (-7492, 8405) to (-7509, 8422): it would cross the new track there anyway. The receiving shed's lot, x -7640 to -7602 and z 8468 to 8492, is a gravel pad. Trucks reach it from the works road at x -7650. | The shed's model, the rails, one switch at (-7509, 8422) |
| **15** | Build as drawn. The packaging hall is 22 m clear of the track. Mill Street crosses the strip level at (-7450, 7540), 22 m wide. | The crossing: see below |
| **16** | The siding stays where it is drawn. The shed's lot, x -8030 to -8000 and z 7458 to 7482, is a gravel pad. Grain trucks reach it from the truck court over the open ground at x -8039 to -7985, z 7392 to 7458. No new gate on Water Street. | The shed's model, the rails, one switch at (-7770, 7539) |

- The sheds wait because there is no model of either, and a receiving shed with no rails beside it has no work to do.
- Piece 12 still needs piece 2 or 3 for its street.
- **Piece 15 has to bring 100 m more of Mill Street**, from z 7550 to Depot Street at z 7650. That stretch is piece 14's. Without it
  the street stops in the air.
- The squares (-75, 84), (-75, 85), (-79, 75) and (-78, 75) lie on the strips and are in no piece. They stay grass.

## Mill Street and the train

Keep every door, dock and gate off Mill Street between z 7430 and z 7650. Then either answer can be built later without moving a building.

| | Level crossing with gates | The dip |
|---|---|---|
| What it takes | One record in the crossings list, at (-7450, 7540) | Mill Street laid again along six squares, two walls and a deck |
| Fits? | Yes | Just. It goes down about 5.5 m. South of the track there are 91 m before Depot Street, so the ramp is 1 in 16.5 at the gentlest. At 1 in 12 it is 66 m |
| Water | None | The land is 29.9 m there and the dip's floor about 24.4 m. The gorge's ground falls to 12.4 m on the freight line, so the river does not reach it |
| In play | A 148 m freight train standing for 75 s shuts one street. The crossings on Water Street, Market Road and Mill Street are 342 m and 258 m apart, so it cannot shut two | Never shuts |

**walaby signed the dip.** Building level now does not undo that. Making it level for good is his to say.

## Not checked

- The game's own kerbs where a street crosses a grass strip.
- The headroom a freight wagon needs: 4.3 m and a 1.2 m deck are taken here.
- Union Station's own end of the new track, at (-7640, 8690).
