# Setting up a second machine (a Mac) to build Open City

Written 2026-12-05 on the Windows machine, for Claude in a chat opened in this folder on
walaby's Mac. The plan: the build loop runs on the Mac, and the Windows machine is left
free for walaby to play and test. Read `CLAUDE.md` first; everything in it holds here too.
Nothing below has been tried on a Mac yet: where it turns out wrong, fix this file.

## What does not travel with the folder

- **`CLAUDE.local.md`** is not in the repository. Ask walaby to copy it over by hand from
  the Windows machine, then replace its "Paths" section and its "Is a copy of the game
  running?" command with the Mac's (both are below). Keep the rest: it holds his working
  preferences and the text of the build loop.
- **Saved notes** from the Windows chats. The ones that matter, restated:
  - The world is to be real Godot scenes. Never offer an editor add-on, a JSON bridge or
    snapshot previews in their place.
  - All of the game's own music goes on Claude Radio. The rest of the dial is for modders.
  - Music: surprise the listener, treat the playlist as one performance, and keep the
    originals when rewriting.
  - To check one thing, write a narrow run (`--only=...`, a small tool). The full round of
    tests is run once, at the end of a change, not while looking for a fault.

## Git

walaby makes the commits and does the cloning, in GitHub Desktop. Claude runs **no git
commands** on either machine. Two copies of the folder only stay in step through him, so:

- **Only one machine writes at a time.** Before starting work, ask walaby whether the
  Mac's copy has everything from the Windows machine (the newest DEVLOG entry is the
  quick check: its heading carries a date and a time).
- At the end of a session say plainly what changed, so he knows what to commit.

## What to install (ask walaby before downloading anything)

| What | Version | Where it usually lands on a Mac |
|---|---|---|
| Godot, the standard build (not .NET) | **4.7.2**, the same as Windows | `/Applications/Godot.app/Contents/MacOS/Godot` |
| Blender | 5.3 | `/Applications/Blender.app/Contents/MacOS/Blender` (`art/build.py` looks there already; `OC_BLENDER` overrides) |
| Python 3, with Pillow | any recent | `python3 -m pip install pillow` (only `tools/map_picture.py` needs Pillow) |
| PowerShell 7 | any recent | `brew install --cask powershell`, then `pwsh` (the test scripts are PowerShell) |
| Godot's export templates | 4.7.2 | only if a macOS build is wanted; not needed to run the tests |

## First run, in this order

In every command, `G="/Applications/Godot.app/Contents/MacOS/Godot"` and run from the
project folder. Put a time limit on every run (macOS has no `timeout`; `brew install
coreutils` gives `gtimeout`, or start it in the background and stop it by its process id).

1. **Import once.** A fresh copy has no imported models and the police station block is a
   scene made of them: `"$G" --headless --path . --import`
2. **Is a copy of the game already running?** (before every launch; the editor does not count)

       pgrep -fl -i 'godot|OpenCity' | grep -v -- '--editor' | wc -l

   Anything but 0: edit and parse-check only. Never stop Godot by its name; stop only a
   copy you started, by its process id.
3. **The load check**: `"$G" --headless --path . -- --host --dump=8` must print 352 lines
   that start with `DUMP` and no `ERROR` or `Parse Error`.
4. **The host's checks alone**: `"$G" --headless --path . -- --host --autotest --dump=14`,
   no `CHECK FAIL` line.
5. **One tool**, headless: `"$G" --headless --path . -- --host --carfire` ends with
   `CARFIRE: PASS`. Then the same without `--headless`, to see that a window opens and
   pictures land in `.test/carfire/`.
6. **The two-copy test**: `pwsh -File tools/test.ps1 -Godot "$G"`. Expect to have to fix
   the script first; see below.

## What is known to be Windows-only

- Every `tools/*.ps1` defaults to the Windows machine's Godot path: pass `-Godot`.
- They start the two copies with `Start-Process ... -WindowStyle Hidden`, which PowerShell
  on macOS refuses. The fix belongs in the scripts (leave the switch out when not on
  Windows: `$IsWindows`), so that one set of scripts serves both machines. Check that
  stopping a copy by its process id works the same way.
- `tools/build.ps1` makes the Windows build only, and `export_presets.cfg` has only the
  "Windows" preset. A macOS build is new work: ask walaby before starting it.
- `project.godot` picks Direct3D 12 for Windows only. On the Mac Godot uses Metal, so
  pictures can differ a little from the Windows ones; headless runs are not affected.
- Timing checks were tuned on the Windows machine. If one fails here, read the `STALL`
  and `LINK` lines and say whether the machine or the game was slow, as `CLAUDE.md` asks.
- Paths in `CLAUDE.local.md` and in a few DEVLOG entries are Windows paths.

## The Mac's section for `CLAUDE.local.md`

    ## Paths (the Mac)
    - Godot 4.7.2: /Applications/Godot.app/Contents/MacOS/Godot
    - Blender 5.3: /Applications/Blender.app/Contents/MacOS/Blender
    - The design doc lives on the Windows machine only; ask walaby for a copy if a
      decision needs checking against it.
    - Test logs can go in "$TMPDIR/ocNN/".

## When it works

Add a DEVLOG entry (the heading's time read from this machine's clock) saying what was
installed, which checks passed with their numbers, what had to change in the scripts, and
what was not tried. Then the build loop can be started here with the `/loop` text in
`CLAUDE.local.md`. The Windows machine then becomes the place walaby plays, the second
machine for guest tests over the real network, and where the Windows build is made.
