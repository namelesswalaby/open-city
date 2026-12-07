@tool
extends Node3D
## In a station scene (the metro; DEVLOG, Iteration 228, Part 5 and M5): where a stair comes up
## through the ground. The rectangle `size` (x across, z along, in this node's own turn),
## centred on this node, is the hole the line opens in the land: every 2 m square of the
## ground whose middle is inside it is left out, drawn and solid. Its edge is therefore ragged
## by up to 1.5 m, so what stands in the hole (the stair's surround) must reach 1.5 m past it on
## every side. Put the node at the top of the stair, on the street's level; only its place across
## the ground and its turn about the upright are read. core/lines.gd reads it.

## Width across and length along, metres.
@export var size := Vector2(5.4, 13.7)


## What core/lines.gd reads: in the station's own space (origin on the rail's floor, +z along the line).
func marker(at: Transform3D) -> Dictionary:
	return {"kind": "mouth", "at": at, "size": size}
