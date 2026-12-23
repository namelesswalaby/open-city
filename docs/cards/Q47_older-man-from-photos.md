# Q47: an older man in everyday clothes, shaped after how real people stand

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Q38 is on main (it brings the smooth-skinned method).
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** a new `art/town_man.py` and its model, one new person file, `tools/person_shape.py` from Q38.
**Must not touch:** the new woman, the street's crowd, the shared fall. No photo goes into the repository, a picture, a prompt to an outside service or the DEVLOG.

**What is true today** (each fact with where it was read)
- No man has been made with the smooth skin. Q38's branch has what he needs: `oc_body.py` for the skin, `oc_person_out.py` for the files, `painted_rig.gd` for the movement, and `town_woman.py` as the pattern (from the manager's notes).
- Older people come first in the order of new people (from the manager's notes).
- Which photos to learn from: NOT KNOWN. The default below lets the job start.

**Do**
1. Look at photos with an open licence or in the public domain. Keep each one's page and licence in a list in the DEVLOG.
2. From several people together, never one, note what makes them look real: how weight sits, the shoulders, how a coat hangs, how trousers break on a shoe, how people stand. No names and no faces.
3. Make one man from those notes. His face is invented.
4. Build him with `python art/build.py town_man`, import again, and add him as `base:town_man`, kept out of the crowd (`no_ambient`).
5. Look at him standing, walking, sitting and knocked over, front and side. Mend any part that goes through another.

**Done when**
- He reads as an older man at 3, 10 and 30 m. He has no more triangles than the new woman, and one image.
- **Check:** `python tools/person_shape.py` given his model prints `PERSON_SHAPE: PASS`, having failed on his first rough shape.
- **Shown to fail:** `--break=box` prints FAIL.
- **Guest:** a guest sees the same man.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: him beside today's man and the new woman: standing, walking, sitting, knocked over, at 3, 10 and 30 m.

**If a choice comes up:** photos with an open licence, and nothing else. If he comes to look like a real person anybody knows, he is changed (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett for the next person.
