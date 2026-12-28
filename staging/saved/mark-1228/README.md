# Saved from Mark, 2026-12-28: not for main

Game code that was on Mark and nowhere on GitHub. It is **untested as it stands here**, some of it is unfinished, and none of it is
wired into the game. Nothing in this folder runs: `staging/` is hidden from Godot. It is kept so that it can be picked up later.

A `change.patch` is the change alone. Apply it to the commit named beside it: `git apply <patch>`.

| Folder | What it is | Made against |
|---|---|---|
| `841-bodies-on-a-worker` | Item 841, first run, stopped at its turn limit. A street person's body shape is built on a worker thread and put on when ready, so that the first person of a shape does not hold up the game | `913b6dabb` |
| `bodysame-check` | A check for item 841: a host and a guest see the same bodies on the same people. Its switches are not wired into `core/main.gd` | with item 841 |
| `797-tall-lift-first-try` | Item 797, first run, unfinished: the lift makes its own shaft, and its door does not shut on anyone. Main has a later tall lift (Iterations 837 and 872). One comment in `lift.gd` has a stray quotation mark, as it was left | `46f0716a8` |
| `788-lot-lamps` | Item 788, unfinished: a lamp on the lots of Oxgate Motors and Gully's, and the bus shelter moved clear of the way out. Main has since lit those fronts another way | `30b42ddda` |
| `807-bridge-footways` | Item 807, first run: people walk over the south bridge. Main has a later version | `a4cd8c880` |
| `stash4-flybys-check`, `stash5-flybys-check` | Two versions of one mend to `tools/flybys.gd`: the timer's check stands in open country, not in a no-fly zone | `51f3ec4a1` |
| `stash6-walkers-step-round` | Item 533: a walker keeps stepping round a thing in the way, and the check says what holds one up. Main has a later version | `bcbc37b14` |
| `edge-far-land` | The far land past the map's edge goes down under the lake, and the map shows water or country off each edge | it fits main at `9ba1b92be` |
| `slow-spot-measuring` | Two measuring tools: `piece_walk.gd`, and a patch that prints what each piece of a square costs to build | `5bd3f6b21`, on the branch `pc/slow-spot-bisect` |
| `oc256-bumper-fade` | Codex's OC-256: the sedan's and pickup's bumpers fade out rather than vanish. Saved only | `64f5fd618` |
| `oc266-revived-guest-body` | Codex's OC-266: the host moves a revived guest's body at once, so that nobody hits it at the old spot. Saved only | `38becb0bb` |
