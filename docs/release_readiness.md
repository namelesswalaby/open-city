# Release readiness: what is missing, worst first

Written 2026-12-07 (pool P20) by walking the repository as a stranger on GitHub would. Nothing
here publishes anything: a tag, a release or a change to who can see the repository is
walaby's to say. `python3 tools/release_check.py` checks the parts a script can settle (it is
in the sweep); the rest is judgement, written down so it is not forgotten.

walaby's own marker for planning a release (2026-12-04): "once we have a diverse map, building
interiors, and then air vehicles". All three have a first version.

## Still missing or rough (worst first)

1. **Old commits hold private things** (history, not the files). `tools/privacy.py check` over
   the whole history finds 11: seven commits of 2026-12-06 between 06:03 and 09:56, from before
   the guard was in force, wrote a machine's folder or one of the private words into `NOW.md`
   (`93ecbb0`, `59dede2`, `ac409de`, `1016323`, `6171f5a`, `55ce89a`, `a1cd1e1`), and the first
   commit (`80002a8`) carries a personal mail address as author and committer (the one walaby
   has already accepted). The files as they are today are clean (a scan of the whole tree finds
   nothing). The repository is already public, so these are already published; whether to
   rewrite history is walaby's decision alone (CLAUDE.md: never rewrite what is pushed). Raised
   under "Questions for walaby".
2. **A clean `git status` after a fresh run: not yet.** Running the game leaves 179 untracked
   `.uid` files (`tools/` 110, `core/` 68, `mods/base/` 1) and 48 untracked `.import` files
   (`art/data/` 38, `mods/` 10). Godot 4.4 and later expects both kinds to be committed, and 80
   `.uid` and 488 `.import` files already are: those added since the first commits were simply
   never added. They are not to be ignored. They wait because a `.uid` holds a random number
   made on the machine that first opened the script: if the Mac commits its own while the PC
   has made different ones for the same scripts, the PC's next `git pull` stops ("untracked
   working tree files would be overwritten"). Needs one coordinated step (raised under
   "Questions for walaby", with a default).
3. **`art/` is imported by Godot though the game never loads from it.** No `res://art` path
   appears in `core/`, `mods/` or `project.godot`, and `tools/pack.ps1` leaves `art/` out of the
   player's copy, yet Godot imports its 295 pictures (`art/data/*.png`) on a first open, which
   lengthens the stranger's first import and makes the `.import` noise above. An `art/.gdignore`
   would end it, but `art/` is the PC's lane: asked for, not made.
4. **How a player gets the game is said two ways.** `README.md` ("Play it") sends Windows
   players to `launcher/OpenCity-launcher.zip`, whose `OpenCity.bat` fetches the game; CLAUDE.md
   says the `.bat` and `.exe` launchers are not what friends are sent (antivirus flags them) and
   that the zip made by `tools/pack.ps1` is. The player's copy is the PC's lane, so the README's
   "Play it" lines were left as they are; the PC should say which is true.
5. **No build for macOS or Linux, and the Windows one is unsigned.** `README.md` says so. A
   stranger on a Mac or Linux runs the source in Godot, which works (that is how the Mac builds
   it), but there is nothing to double-click.
6. **The tests are half PowerShell.** `tools/test.ps1` (the two-copy test) and `tools/pack.ps1`
   are Windows PowerShell; much of the rest is Python and Godot and runs anywhere. A contributor
   on a Mac or Linux needs `pwsh` for the two-copy test (`CONTRIBUTING.md`).
7. **The README's numbers age.** The clone sizes (430 MB, 370 MB shallow) and the first-start
   times (16 s, 8 s) were measured once; the map has grown since. Not re-measured here.
8. **No in-game credits or licence screen.** The credits are now in `docs/credits.md` and a
   packed build carries Godot's licence in `licences/`, but nothing in the game itself shows them.
9. **Not tried by a stranger.** `README.md`, `CONTRIBUTING.md` and the example mod were written
   and read by the team; Iteration 277 walked a modder's first hour, but nobody from outside
   has followed them yet.

## Mended in this pass

- **No picture on the front page:** `README.md` now shows one (`docs/pictures/windows90/`), of the
  game alone.
- **No single credits page:** `docs/credits.md` says who and what made the code, models, pictures,
  font, sounds, music and voices, with where each licence was read; the README links to it.
- **Godot imported the 92 pictures in `docs/pictures/` as game textures** (their `.import` files
  were the biggest share of the noise in `git status`, and the pictures went into `.godot/`):
  `docs/.gdignore` now hides `docs/` from Godot. Nothing in the game reads from `docs/`.
- **`.gitignore` had no line for the desktop's own files:** `.DS_Store`, `Thumbs.db` and
  `desktop.ini` added.
- **The DEVLOG's "Towards a release" was stale** (it said there was no licence file and that the
  host spoke with a built-in Windows voice): brought up to date, pointing here.

## Already in order

- `LICENSE`: MIT, copyright namelesswalaby.
- `README.md`: what it is, how to run it from source, how to play together, how to change it.
- `CONTRIBUTING.md`, `mods/README.md`, `mods/example/README.md` (a whole mod in a few files),
  `art/README.md`, `art/MODELLING.md`: every relative link in them resolves.
- Every sound is listed with its maker and level in `docs/sounds.md`; the radio's voices are
  Piper's public-domain voices, with their licences quoted (`tools/radio_talk/`).
- The current files carry no machine folder, user or machine name, or mail address
  (`tools/privacy.py`'s patterns run over the whole tree: 0 findings; `privacy.py selftest`
  passes); the push guard refuses new ones.
- The pictures in `docs/pictures/` looked at here show the game alone.
