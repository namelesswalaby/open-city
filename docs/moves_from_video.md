# A move from a video

How a picture of somebody in the game becomes something everybody in the game can do. No drawing and no animation program.

1. **Picture.** Take one of the game's people, whole body, arms a little away from the sides, on a plain background
   (`tools/move_show.tscn -- --draw-bodies --moves=stand:12 --out=DIR --turn=25`). The one used first: `docs/moves_from_video_picture.jpg`.
2. **Video.** Give Gemini the picture and ask for one action, for example:
   "Animate this character. Fixed camera, whole body in the picture from head to shoes the whole time, plain background, no cuts.
   Standing in place, they raise the left arm, look at their watch for two seconds, and lower it again. Nothing else moves much.
   They end exactly as they began." Turn them about a quarter away from the camera, never half or more.
3. **Move.** `python tools/move_from_video.py clip.mp4 --model pose_landmarker_heavy.task --out mods/base/animations
   --name check_watch --source "Gemini video made for this game" --license MIT --once`.
   `--from` and `--to` cut it, in seconds; leave out `--once` for something done over and over. It needs
   `pip install mediapipe opencv-python-headless` and Google's `pose_landmarker_heavy.task`.
4. **Look.** `tools/move_show.tscn -- --moves=mods/base/animations/check_watch.json:02,... --out=DIR` films it on anybody.
5. **Use.** Name it in `"moves"` in `mods/base/figures/person.json` and in the table of `mods/base/animations/README.md`, then run
   `tools/check_npc_anim_clips.tscn`.

## What it does well and badly

Tried on films of the game's own people doing three known moves, and compared with the moves themselves. A person was found in all
69 frames of each. Mean error in the direction of each arm's two halves, in degrees:

| Move | upper arms (left, right) | forearms (left, right) |
| --- | --- | --- |
| talking with the hands | 6, 14 | 31, 17 |
| a phone at the ear | 14, 25 | 26, 43 |
| arms folded | 54, 47 | 42, 31 |

All three can be told for what they are. Arms in front of the body are the weak place, since a flat picture hides how near the camera
they are. Good for waving, pointing, stretching, looking at a watch, a shrug. Not for folded arms, or for walking: the feet are
not mended as `tools/move_from_glb.py` mends a walk's. Fingers are not read. **Not tried yet on a video made by Gemini.**

A video of a real person stays out of the repository, and is used only with their yes.
