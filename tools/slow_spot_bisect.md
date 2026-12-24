# The bisect at (-6343, 7800): written 2026-12-23 before any of its numbers exist

One game copy, main as it then stands, 13:00, clear, kept-squares copy, PC to itself. The player stands as before
(45 s settle), then each stand below is 120 s. The thing switched off is put back before the next.
Switched off means: that script's nodes have their physics step turned off (set again every second, for new
ones). They stay in the world and are still drawn. Test only; nothing is landed.

The measure is **script ms a physics step** (tools/step_systems.gd, every step of the 120 s), not fps: the frame
catches up with up to 4 steps, so fps moves much more than the cost does. Starting figure from the day run: 11.3 ms.

| stand | what |
|---|---|
| S0 | spot, nothing off: the table of what each script costs a step |
| S1 | open ground (-6900, 7350), nothing off: the same table |
| S6 | Main and Sixth (-7262, 7962), traffic on, nothing off: the same table, with cars and people near (run third) |
| S2 | spot, vehicle.gd off (63 nodes in the day run's sample, 2.9 ms) |
| S3 | spot, trains.gd off (2.0 ms) |
| S4 | spot, ambient.gd off (1.9 ms) |
| S5 | spot, npc.gd off (21 nodes, 1.9 ms) |

Beside each stand: the mean frame, physics steps a frame, the process-time scripts, cars and people near.
A frame at one step = frame - (steps a frame - 1) x (script + engine ms a step): arithmetic, not a measurement.

What each result would mean:
- S6 with about as many cars and people as S0 (15 and 13) and also near 11 ms: the cost goes with that much
  company anywhere, and the spot is not special. S6 under 8 ms with as many: something at the spot costs more.
  S6 with far fewer cars (under 8): it settles nothing about this; say so.
- S0 against S1: the scripts whose ms differ by 1 ms or more are what that place costs. If S1 is also near 11 ms,
  the step cost is not the place: the open stand's 60 fps would then need another explanation, and the bisect
  says so instead of going on to blame a thing at the spot.
- S0 total under 7 ms: the day run's 11.3 did not reproduce. Stop and report that.
- A switch-off that lowers ms a step by 2.5 or more: that script is a large part of the cost at the spot.
  By 1 to 2.5: a part. Under 1: not it, whatever its table line said.
- The four switch-offs together lower it by less than half: most of the cost is in scripts outside these four
  (S0's table names them) or spread thin.
- Frames a second are reported beside each, as what a player would feel, and are not used to decide.

What this does not tell: why a script costs what it does there; anything about the night; anything about drawing
(the day run's long frames had 5 ms of drawing in 67 ms, so no run is spent on hiding models).
The open stand also faced another way (trees), so S1 is a comparison of places and views together.

Known before any of it: the day run's long frames on the open ground show about 4.4 ms of scripts a step (7 frames only), against 9.7 to 12.9 at the spot.

Headless on another machine: the ms differ in size from this PC's; only which script is dearest and how it grows
with cars carry over. No window means no drawing, and steps a frame and frame times do not carry over at all.
