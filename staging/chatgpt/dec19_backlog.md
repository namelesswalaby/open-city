# Mac backlog evidence · December 19

Use the current shared list for ownership and order. Only take the one item claimed. Keep the primary checkout and 648 untouched. No parallel sessions. Preserve local work. Check the isolated status and current history before editing. If there is an unpushed change from another job, keep it out of this push. Never publish a scratch commit. Each published change includes its own DEVLOG entry.

## Driving reports

- 658. At b7889403d the car and board paths in core/player.gd still start recentering after 1.2 seconds at three times delta. Releasing the view briefly should hold the chosen heading. Compare the old and proposed timing on the same input. Keep the tank and held-trigger exclusions. Keep the newly remappable filming keys intact. The timing is for walaby to judge.
- 682. At that revision core/vehicle.gd passes a side impulse or the largest contact into _trip. Its threshold is based on the car's lateral velocity change. A mass ratio alone does not prove what caused the roll. Measure the Borg into a Kestrel and the reverse, at the same speed and impact angle, and include a barrier. Retain legitimate flips.

## Checks

- 666 and 665. See mac_checks_665_666.md. Check land vehicle identifiers against definitions, and the timer against an outdoor, flyable location. The standard flybys break switches cover spawn and nokeep. The specific timer control in tools/flybys.gd is --flybys-break=timer. A different failure cannot stand in for it.
- 693. The H3 failure at eaea97c names flight/driving at both 16:9 sizes. At every size g was 12, which is inside the accepted range in tools/hudfocus.gd. Inspect visibility and the rectangles before changing layout. Preserve the visible flight readout.
- 668. tools/make_branches_sounds.py imports RATE and helpers from make_place_sounds.py, which sets RATE to 22050. The sweep reported 16 mismatches. Inspect other users of the helpers and leave unrelated audio and radio alone.
- 674. An earlier 1598 us first-write observation and the later 1045 us line 15 observation are distinct. Keep separate measurements. The guest failure was a missing verdict and needs its own reproduction.

## Evidence to return

Use the normal named project checks and their negative controls. If the linked checkout has missing imports, the supported one-check runner in an independent local test clone inside the isolated ignored test folder worked for 662. See mac_checks_662_664.md. Use only the relevant check names and controls. Do not run a shared sweep or replace its output. Keep the test files local. Report any unexpected engine errors and outstanding checks. Never lower a limit to clear the list. If blocked, end with a single public-safe STOP line naming the failed step.
