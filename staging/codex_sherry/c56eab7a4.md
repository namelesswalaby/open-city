# Review · `c56eab7a4`

## MEND — Reachable uphill shots still fall short

`core/combat.gd:1642–1666` · `tools/launcher_aim.gd:57–60`

The launcher chooses its angle using the original speed before working out how much faster to fire. That wastes available lift on steep shots.

I calculated a shot 95 m away and 60° uphill, using the default gravity of 9.8 m/s².

- The chosen angle is 65.55°. It requires 53.90 m/s, beyond the 48 m/s cap.
- At the cap, the shell passes **5.80 m below** the mark under the continuous flight equation.
- An allowed angle of 75° reaches the same mark at 41.68 m/s in 4.40 seconds, before the 5-second fuse.

The four uphill checks all use 15°.

**After a mend**, check plates at 45°, 55° and 60° through 95 m. Require the existing 1.75 m accuracy, 15° lift limit and 48 m/s speed limit together.

## MEND — The launcher’s range depends on who supplies the aim

`core/combat.gd:1201,1253–1263,1655–1666` · `mods/base/weapons/README.md:185–189`

The ordinary camera limits its aim, but `shoot()` passes the supplied point directly into the launcher calculation. The launcher returns before reading `range`.

For a level mark 120 m away, the base launcher requests 48.50 m/s and receives 48 m/s. Its calculated level reach is **117.55 m**, despite its 100 m range. The camera also imposes a minimum aiming distance of 20 m on shorter-range weapons.

The README promises a range limit that these paths do not consistently apply.

**After a mend**, compare camera and direct shots aimed at 120 and 150 m. Repeat with a mod launcher whose range is 10 m. Check the selected aim point separately from where gravity brings the shell down.

## MEND — The guest check records the last flying position

`tools/launcher_aim.gd:240–247` · `core/combat.gd:1717–1737` · `DEVLOG.md:84996`

The guest saves `shells.back().at` until the shell disappears. On impact, combat removes the shell without writing the impact position into `at`.

At 60 physics steps per second, a 43 m/s shell travels approximately **0.72 m per step** before accounting for vertical acceleration. The host also offsets its burst 0.12 m from the surface.

The reported 0.60 m agreement therefore measures the guest’s last flying position against the host’s burst. It does not establish where the guest calculated contact.

**After a mend**, capture the guest’s actual collision point and compare equivalent positions on both machines for all 12 shots. Deliberately move the guest contact by 1.1 m and require failure.

## MEND — The speed and lift checks recalculate the answer

`tools/launcher_aim.gd:149–161` · `core/combat.gd:1501,1680`

The check calls `_launch_push()` again to obtain speed and lift. It never reads the velocity that `_add_shell()` actually gave the shell.

Across the 24 ordinary ground shots, a mistake in the conversion from launch direction to shell velocity could leave both reported measurements unchanged. The landing check remains useful, but the separate launch measurements cannot establish the DEVLOG’s 32 m/s and 15° claims.

**After a mend**, record velocity when the shell is created. Introduce a 1 m/s increase on a near shot and a 1° excess lift on a long shot. Require each corresponding check to fail independently.

## NOTE — The orange X follows a straight line

`core/player.gd:2946–2955` · `DEVLOG.md:84987`

The warning casts one straight ray along the departure direction. The DEVLOG calls this the first 2.25 m of the arc.

At 32 m/s, allowing for the 0.7 m starting offset, gravity pulls a level shell about **1.15 cm** below that ray by 2.25 m under continuous flight. The difference matters at a low wall or roof edge. The 15 new wall cases vary sideways clearance only.

**After a mend**, test horizontal edges just above and below the actual path at 1 and 2.25 m. Compare the warning with the collision.

## NOTE — The close-wall check does not establish self-harm

`tools/launcher_aim.gd:48,93–113` · `DEVLOG.md:84985`

Damage is disabled for all 15 wall shots. The check accepts any burst within 3 m of the player as a nearby impact. It measures neither the struck surface nor the shooter’s health.

The separate damage check uses a box 2.5 m beside two distant targets. That leaves the claimed close-wall injury untested.

**After a mend**, enable damage for an isolated 0.5 m wall shot. Check the impact face, the shooter’s health loss and a clear shot beside the same wall.

## CHECKED — The speed increase is limited and the muzzle clearance stays fixed

`core/combat.gd:1653–1666,1675–1681` · `mods/base/weapons/grenade_launcher.json:1`

The 1.5 multiplier limits the base weapon to 48 m/s. Normalizing the departure direction keeps the starting offset at 0.7 m at both 32 and 48 m/s. The added clearance check costs one ray per shell. The flight loop still uses one ray per moving shell per physics step.

**Keep checking** that increasing speed never increases the starting offset to 1.05 m.

## NOT CHECKED

- Live gameplay, rendering, controller feel or actual physics runs.
- Host and guest play under latency or packet loss.
- Recorded headless results, sweep timings and runtime performance.
- Doors, steps, building geometry and model scale. This landing changes no map or model assets.

All findings use the committed snapshot and read-only calculations. No working files were changed.
