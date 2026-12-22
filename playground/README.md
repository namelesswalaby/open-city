# Oxgate | The unopened park

Open yard.tscn as a scene. To play with the modeled stock in a fresh checkout, run from the project root.

```
godot --rendering-method gl_compatibility playground/yard.tscn -- --skip-mod=base --skip-mod=example_car
```

Add `--serve` to host or `--visit=ADDRESS` to join a trusted host on UDP 32671. The default is offline.

Fly with WASD, Space and Ctrl. Click the teal beam and look up, then right click to park it overhead. Click the timber to move it nearby and drop it. Press J under the beam and J near the top of the timber. The second point snaps onto the first. Face across the swing and press F to push. X cuts the joints on a piece.

For a repeatable demonstration append `--swing`. A guest lifts both pieces, requests a pin and sees the host shove and cut. Add `--host-lift` to put the host on pickup duty. Two worlds share one process and connect over loopback. The check measures both arcs, joint drift and release. Add `--fault` to pull the pin too soon or `--photos` to refresh the two pictures.

![Host swing](swing25.png)
![Guest on return](swing108.png)

The playable yard uses the twelve pile counts from the town drawing, compressed around a flat test apron. Dimensions and masses are provisional. The two-piece demonstration remains separate. B blasts a pile. R returns a piece, or takes you home when aimed at open ground. Shift R restores the yard for everyone from the host. Drop a ring on a plank and look for two independently moving halves.

Use `--stock` to check initial sleep, a rolling drum, a tyre rebound, a ring crushing a plank, guest fragments, a blast and restoration. Add `--fault` to suspend the ring before impact.

Park a piece, then rotate it in 15° steps with Q, T or Z. Shift reverses the turn. Mark two surfaces as for the swing, finishing with K to weld. For two track sections, click near their ends and the second section aligns with the first. Extend from the free end. A pinned plank makes a throwing arm. Shove or blast it under a loose load.

Drop a seat between the rails. E boards the piece in your sights. W and S apply force down its long axis, A and D steer, F kicks it up and forward. E exits to the saved view, even upside down. Try the same on a drum. The gold block marks a rider.

`--ride` joins a straight to a curve and puts the guest at the controls. The check requires crossing the seam on both views, a launch, exit and cut. Add `--fault` to withhold drive.

G on the host launches the entire loose yard. Shift R restores it. For frame times, add `--burst` in a window with VSync off. It requires all 161 sleeping before launch and moving on both peers after launch. The budget applies to every frame, including the first one, over three seconds per view.

One process runs two ENet peers in separate worlds. Each pass renders one view, first host and then guest, with the same camera at the window resolution. Both passes include both peers' CPU work. Timings use wall time between consecutive frame draws, including stalls. They do not isolate the cost of a separate computer. Running headless cannot pass. The zero-budget fault is `--fault`.

The original plain-shape measurements below predate the park models and stricter reset checks. For the current model run see the final table. The early test used Godot 4.7.2 Forward+, one window and two loopback peers.

```
godot --resolution 960x540 --disable-vsync --audio-driver Dummy playground/yard.tscn -- --skip-mod=base --skip-mod=example_car --burst
```

| Drawn view | Frames | Mean ms | P95 ms | Worst ms | Over 16.7 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Host | 489 | 6.151 | 11.132 | 15.173 | 0 |
| Guest | 489 | 6.147 | 10.952 | 12.761 | 0 |

Both runs started asleep and moved all 161 on both peers. This is one passing sample after optimization. Earlier builds had intermittent overruns. The measurement excludes city streaming, finished models and off-machine networking.

The two-peer proofs now check settled position and rotation, the fall on the guest after cutting, the seat between the rails at deck height, and rise on both peers. Fault switches are `--stock --offset`, `--stock --rotate`, `--ride --derail`, `--ride --below`, and `--ride --ground`. Each must fail. The burst compares against separate starting transforms and checks settled layouts first. Use `--burst --stale` to displace a guest crate or `--burst --frames` for per-frame CSVs in the ignored test directory.

Use `--motion` for the two launches without timing. The `--frozen` and `--stale` controls must fail even when 161 pieces are present.

### Counterweight throw

Fly out to the clear south apron beyond the seats. Aim down at empty ground and press **1** for a crate, **Shift 1** for a tyre or **Alt 1** for a rider seat. The tool fetches a timber, tube, concrete counterweight and load from undisturbed piles. Watch them leave the piles. E boards the seat. L drops the weight. The catch opens on the upswing and lets the load keep its velocity. E exits, P packs your build. A missing ingredient has to be returned first.

Use `--throw` for all three loads on both peers. Add `--fault` to leave the catch armed.

### Cable swing

Aim at clear ground and press **2**. Two timbers carry the crossbar and a cable drum supplies twin lines. E sits, L pumps along the tangent, E gets off. Another player can cut the crossbar with X while you ride. P returns the parts after dismount. The taut lines share a rigid hinge and rotate with the seat. They do not simulate slack.

`--sling` measures both sides of the arc, radius error, occupied cut and dismount. `--fault` withholds the push.

The throw check also requires the load joint to disappear and both views to travel past the original swing radius. `--attached` keeps the load welded and `--fixed` holds the guest load still.

### Build your own coaster

Fly north beyond the track piles and aim at bare ground. **3** places the first straight running north. Press 3 again for each straight or use Shift 3 and Alt 3 for the two bends. L sets a seat on the first length. E boards. Feather W, steer with A/D, or hit F for a jump. C cuts the first splice, even with a rider aboard. E bails out and P packs it. These are ordinary joints. X can take them apart too.

`--coast` has the guest request three separate lengths, ride onto a curve and cut the splice. With `--fault` the track stays up and the check must fail.

### Three piles

On clear ground, **4** lays three groups of timber. L pushes one beam at its top. Try moving the middle group out of line, or drive a seat into the other end. P packs up. `--chain` measures arrival order, the fall of every beam and both restored layouts. `--fault` locks the middle group.

### Stock models

The twelve park GLBs are original bytes from oxgate/models at f7f587a63. They live with this test scene for a standalone checkout. The runtime loader shares meshes, keeps embedded materials, and fits the art to the tuned collision proxies using skins.json. This deliberately preserves the ride physics. It approximates the banked steel rail and scales split debris to half length.

`--models` counts visible modeled parts on both peers. Add `--fault` to hide the guest ring mesh or `--hide-parent` to hide its parent. Add `--photos` in a window to show one of each.

![Twelve loose parts](stock.png)

Additional fault controls include `--sling --slide` (level guest seat), `--coast --straight` (substitute a straight for the requested right) and `--chain --together` (all leaders fall simultaneously).

### Concrete bowling

Head north past the piles. Give yourself a clear lane running north, look down and press **5**. A seat hangs on an axle inside a concrete ring. Ten upright timbers stand at the far end. Aim through the side opening and press E on the seat. L rolls the ring. Try steering with A and D or kicking the whole thing into the air with F. E bails out. P clears the lane.

`--bowl` checks rotation, travel and pins on both views, then verifies recovery. `--fault` withholds the launch.

![The seated ring hitting the timber rack](bowling.png)

### Frame check with the park models

At arm’s length the original park meshes use one surface per model. At 18 m, with a 2 m switching margin, a lighter silhouette uses the same bounds and a shared original 256 px paint atlas. Bands, seams, fasteners and stains are printed into the texture. The holes in the rings, gaps in the track and flanges on drums are geometry. The yard uses a 2048 shadow map, 2× MSAA and on-change groups of up to 12 NetBodies. All impacts, breakage and guest interpolation remain active.

![Distant shapes from the same direction](distance.png)

Use this Compatibility profile for the isolated yard. The project renderer is unchanged. Earlier Forward+ runs exceeded the budget, as did some Compatibility trials before these settings. The table reports two consecutive runs at 960 × 540 with VSync off and no frame cap. Each includes both live peers and every interval starting with the launch. This measures the yard on one shared computer, including the cost of running both simulations.

```
godot --rendering-method gl_compatibility --resolution 960x540 --disable-vsync --audio-driver Dummy playground/yard.tscn -- --skip-mod=base --skip-mod=example_car --burst --frames
```

| Raw intervals | View | Frames | Mean ms | P95 ms | Worst ms | Over 16.7 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [First](frames.csv) | HOST | 1116 | 2.689 | 5.846 | 11.475 | 0 |
| [First](frames.csv) | GUEST | 1095 | 2.740 | 5.745 | 16.076 | 0 |
| [Repeat](frames-repeat.csv) | HOST | 1112 | 2.698 | 5.765 | 11.799 | 0 |
| [Repeat](frames-repeat.csv) | GUEST | 1067 | 2.812 | 5.999 | 9.855 | 0 |

Bowling requires the same peak pin count on both views over 215 ticks, with a minimum of three. The `--bowl --missing-pin` fault keeps one guest timber upright.

### The Whole Lot

Press **6** on an untouched yard. The builder gets a view of the north apron. Anyone can fly down and use **E** to board the coaster, cable swing, bowling seat or one of the five bells. The builder presses **L** once.

A tyre clears the counterweight arm and trips the swing. Its arc starts the coaster. When the car reaches the bend, the first splice comes apart under it. The falling deck trips three groups of timbers. The last timber sends a concrete ring down a lane with ten steel pins. Three fallen pins pull the first bell. When the fifth swings wide, all twelve piles go up together, including the rides and anyone still aboard.

The orange flashes mark host motion triggers. Each handoff requires real movement. You can interrupt it by cutting a cable or derailing the car. **E** exits, **P** packs the rides after everyone gets off and host **Shift R** restores all loose stock.

`--relay` asks a guest to assemble and start the lot, ride through the collapse, record eight first sightings in order on each peer, check that all 161 pieces move after the last impact, then check both restored layouts. `--fault` locks the swing. Before lift-off both peers must see the tyre, swing, bend, falling deck, last timber, rolling ring, at least three fallen pins and the last bell moving out. `--no-pins` and `--two-pins` hold guest pins upright until lift-off. `--reverse` reverses the first five guest observations. Each must fail. `--photos` captures the deck dropping and the final launch.

![The deck drops and the timbers start](relay.png)
![Twelve piles in flight](air.png)

### Five Bells

Look down at open ground with a clear run to either side. **7** hangs five 540 kg concrete rings, with a loose tyre welded to the rim between each pair. Board the far right ring with **E**. **L** pulls the left ring out and lets gravity bring it back. Each moving ring plays the next note. Only when the last ring moves does a powered kick swing its rider out. **L** reverses the direction. **X** cuts hangers, **E** bails out, **P** packs the rig.

`--cradle` verifies the order of arrival on both sides, all five note events, end travel with a guest aboard, exit and recovery. `--fault` clamps the middle ring. The tones are synthesized locally from the frequencies in stock.json.

![A guest on the far end of Five Bells](bells.png)

### Sky Steps

Board any loose seat with **E**. The host can now press **G** from the seat. Once the pile leaves the ground, press **Space** to jump to the nearest unoccupied flying part within 8 m. Each new foothold scores one hop. You kick off the old part and give the next one a lift. Orange rings mark both ends. Try switching rides just as The Whole Lot comes apart.

The host chooses the target from the actual moving pieces. No repeats during a streak. Landing ends it and **E** exits at any time. The best score lasts for the yard session.

`--steps` boards both peers, refuses grounded jumps, requires three different transfers each in the same launch and checks the rider markers, landing and reset. `--fault` leaves the guest camera following the original seat.

![Three hops into the launch](steps.png)

A [fresh uncapped launch with Sky Steps](frames-steps.csv) had two late frames per view. The worst was 17.671 ms on the host and 20.591 ms on the guest. The earlier two passes did not repeat reliably.

### Latest rendering profile

The yard now defaults to a 1024 directional shadow map with multisampling off. The two controls live in stock.json. Set shadow_size to 2048 and msaa to 1 to reproduce the earlier 2× MSAA setting. The project defaults are untouched. Use the same uncapped Compatibility command above. Both peers must start settled, and all 161 pieces must move on each. Each row includes every frame in its three-second pass.

| Raw intervals | View | Frames | Mean ms | P95 ms | Worst ms | Over 16.7 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [Run 1](frames-yard-1.csv) | HOST | 1273 | 2.358 | 5.318 | 16.402 | 0 |
| [Run 1](frames-yard-1.csv) | GUEST | 1276 | 2.351 | 5.675 | 17.994 | 1 |
| [Run 2](frames-yard-2.csv) | HOST | 1215 | 2.473 | 6.272 | 11.140 | 0 |
| [Run 2](frames-yard-2.csv) | GUEST | 1218 | 2.464 | 5.898 | 10.121 | 0 |

One guest frame in the first run exceeded 16.7 ms. The repeat stayed inside the budget. The guest glides to the replicated pose in one transform write while unloaded. Carry, handback and simulated lag use the ordinary NetBody path. `--stock --wake` forces the bodies awake on insertion and requires 161 asleep before the first interaction.

### Negative controls for the models and the jumps

The model check requires matching switch distances and margins on the two representations. Each distant mesh must have one textured surface and 1–120 triangles. Try `--models` with `--gap`, `--no-paint` or `--empty` to break only the guest ring.

The hop check records both host positions before each impulse, tests clearance and distance, then watches the actual replica travel for six ticks. Use `--steps --frozen` to keep the guest poses still while the rider IDs and badges change. `--steps --far-hop` displaces the recorded destination by 80 m. Both should fail.

### Pooled impact flashes

Blasts, broken parts, transfers and ride triggers share one reusable batch on each peer. The oldest flash gives way if more than 32 arrive together. Once the last ring fades the batch stops processing. Run `--pulses` in the Compatibility window to check both batches after 33 signals. Add `--fault` to hide the guest copy.

Two further uncapped 960 × 540 launches used this batch, the 1024 shadow map and no multisampling. Counts include every interval starting at launch.

| Raw intervals | View | Frames | Mean ms | P95 ms | Worst ms | Over 16.7 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [Run 1](frames-pulses-1.csv) | HOST | 1302 | 2.304 | 4.822 | 9.133 | 0 |
| [Run 1](frames-pulses-1.csv) | GUEST | 1257 | 2.388 | 5.460 | 9.840 | 0 |
| [Run 2](frames-pulses-2.csv) | HOST | 1215 | 2.471 | 5.366 | 10.433 | 0 |
| [Run 2](frames-pulses-2.csv) | GUEST | 1219 | 2.461 | 5.197 | 9.361 | 0 |

All 4,993 intervals were within 16.7 ms in this pair. The previous guest outlier was frame 1,222, from 2850.422 to 2868.416 ms after launch. It fell between 1.652 ms and 4.612 ms frames, with 18 fragments active. The sampled physics monitor read 3.23 ms. That monitor does not isolate the work on the specific late frame. These samples cannot identify its cause or guarantee future frame times under different loads.
