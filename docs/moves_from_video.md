# A move from a video

How a picture of somebody in the game becomes something everybody in the game can do. No drawing and no animation program.

1. **Picture.** Take one of the game's people, whole body, arms a little away from the sides, on a plain background
   (`tools/move_show.tscn -- --draw-bodies --moves=stand:12 --out=DIR --turn=25`). The one used first: `docs/moves_from_video_picture.jpg`.
   Gemini cuts the picture to 16 to 9 and keeps its framing, so give it that shape with floor below the shoes.
2. **Video.** In Gemini, Create videos, 10 seconds, landscape, with the picture and one action, for example:
   "Animate this exact game character. Fixed camera, no zoom, no cuts. Keep the framing of the picture: the whole body from head to
   shoes stays visible the whole time, with empty floor below the shoes. Feet planted in place, same plain background. They stand still
   for one second, raise their left arm in front of the chest and look down at a wristwatch for two seconds, lower the arm again, and
   stand still as they began. Nothing else moves much. Natural human timing. No sound or speech."
   Have them turned about a quarter away from the camera, never half or more. The action came out the same in both videos made.
3. **Joints, read by Gemini (better for head and arms, may be left out).** Gemini can not watch its own video. Put about ten frames of it in
   one picture, each with its time on it, more of them where the arms move, and ask: "An approximate answer by eye is wanted. For each time give the
   3D joint positions: {"order":["nose","ear_l","ear_r","shoulder_l","shoulder_r","elbow_l","elbow_r","wrist_l","wrist_r","fingers_l",
   "fingers_r","hip_l","hip_r"],"rows":[[time,[x,y,z],...]]}, whole centimetres, character 170 cm tall, origin between the hips, +x to
   the character's own left, +y up, +z straight ahead of the chest. One JSON code block only." Save the answer, its times counted
   from the start of the clip (one that came with its palms instead of the hips, as `staging/moves/check_watch_points.json` did, goes through `stills`, below).
   **Move.** `python tools/move_from_video.py clip.mp4 --model pose_landmarker_heavy.task --out mods/base/animations
   --name check_watch --source "Gemini video made for this game" --license MIT --once --stands --points joints.json`.
   `--points` takes the head and arms from step 3 and only the palms and legs from the film. `--stands`: the film begins with somebody
   standing straight, so a lean read there is a mistake and is taken out. `--from` and `--to` cut it, in seconds (not with
   `--points`); leave out `--once` for something done over and over. It needs `pip install mediapipe opencv-python-headless` and
   Google's `pose_landmarker_heavy.task`.
   **Without MediaPipe (how the five of 2027-01-01 were made, and better).** Ask for `"palm_l","palm_r"` in place of the hips, "not places but the
   direction each palm faces, as [x,y,z] of length 10", and say in words what a flat picture hides ("both hands are behind the head, negative z").
   For a kneel or a seat ask for `"hip_*","knee_*","ankle_*"` as well, measured from the floor, and add `"planted": "r"` (the foot that never leaves its place).
   Then `python tools/move_from_video.py stills --points joints.json --out mods/base/animations --name wave --source "..." --license MIT --once --stands`:
   no film, the legs stand, and a wrist is held to what `core/moves.gd` allows. Put the stills where the arms turn back, not evenly.
   Gemini's joints were right in kind for all five. Fitted by hand after: the elbow lower in the wave, the head turned less in pointing, the
   elbows further back in the stretch and the scratch, so that the hands reach the head. The deeper model failed on both videos and joints that day;
   the everyday one worked, an answer taking two to eight minutes, and now and then asked twice.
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
not mended as `tools/move_from_glb.py` mends a walk's. Fingers are not read.

The first video made by Gemini (2027-01-01, `check_watch`): a person found in all 42 frames. MediaPipe alone had the left elbow too
straight and the head hardly bent; Gemini's own reading of ten stills had both right and the palms wrong. The two together are
what is kept. That was judged by eye beside the video, not measured.

A video of a real person stays out of the repository, and is used only with their yes.
