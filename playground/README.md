# Oxgate | The unopened park

Open yard.tscn as a scene. To play in an unimported checkout with only the plain shapes, run from the project root.

```
godot playground/yard.tscn -- --skip-mod=base --skip-mod=example_car
```

Add `--serve` to host or `--visit=ADDRESS` to join a trusted host on UDP 32671. The default is offline.

Fly with WASD, Space and Ctrl. Click the teal beam and look up, then right click to park it overhead. Click the timber to move it nearby and drop it. Press J under the beam and J near the top of the timber. The second point snaps onto the first. Face across the swing and press F to push. X cuts the joints on a piece.

For a repeatable demonstration append `--swing`. A guest lifts both pieces, requests a pin and sees the host shove and cut. Add `--host-lift` to put the host on pickup duty. Two worlds share one process and connect over loopback. The check measures both arcs, joint drift and release. Add `--fault` to pull the pin too soon or `--photos` to refresh the two pictures.

![Host swing](swing25.png)
![Guest on return](swing108.png)
