# The Art Department: how Codex takes, builds and hands in a job

walaby's order, 2026-12-27. The jobs are issues in Linear, team `NAM`, project `Art Department (Codex)`. This page holds the rules every one of them shares; the issue holds the rest. Where they differ, stop and ask in the issue. `CLAUDE.md` stands over both.

## 1. Intake

- Take only an issue in that project that is `Approved` and labelled `post:codex`, or the exact `NAM-XX` walaby names. Only walaby approves.
- Read `NAM-5` (`POST: Codex`) first. Never more than three Codex runs at once on Sherry.
- Never take an issue whose `Owned paths` overlap those of any issue that is `In Progress`.
- An issue with no `Owned paths`, check command or "done means" is not ready. Say so in it and take another.

## 2. Claim

Move the issue to `In Progress`, comment which of the three slots you are in, and update `NAM-5`.

## 3. A fixed slot, used again

- There are three, and never a fourth: `.test/codex_art/slot1`, `slot2` and `slot3` inside the project. Make no other copy. A slot that is missing is made once, one at a time, for the drive is a spinning disk. Never `/private/tmp`: it is lost on a restart and fills the main drive. Never work in the project's own folder.
- Start each job with `python3 tools/wall_guard.py switch nam-<id>/<slug>`, the issue's own number and a short name in small letters, for example `nam-27/car-wagon-2`. It refuses while the slot holds anything that is not on GitHub, or a job not yet handed off (section 8). A branch already on GitHub keeps its name, `codex/` and all.
- Once in a new slot: `git config core.hooksPath tools/hooks`, `git config opencity.post codex`, set the name and address below, and copy the project's `.git/info/private_words` to the slot's `.git/info/`. Without that list the push guard checks less than it should.

## 4. Track rules

One label, one set of rules. They are never mixed.

**`art:kit`** (buildings and props)
- One painted sheet (`oc_painter`) and one material, with a night texture where something glows.
- A far copy, `<name>_far.glb`, of 100 triangles or fewer.
- Solids shaped to the thing, named `-colonly`.
- 600 triangles or fewer for the outside of a building, 300 or fewer for a prop.
- A building you can walk into has a doorway at least 1.0 m wide and 2.0 m high, and an `inside` node.

**`art:vehicle`** (anything a player drives)
- Follow `art/sedan_painted.py` (`oc_painter`). Do not follow `art/borg220.py` or any car in flat colours.
- Every sheet is the car's own, `art/data/<car>_*`. Never write `car_shared_sheet.png`, though `art/sedan_painted.py` does.
- The tint mask is the corner colour's alpha: `BODY` 1.0, `ROOF` 0.5, `PLAIN` 0.0.
- `headlight`, `taillight` and `glass` are surfaces of their own.
- A far copy, `<car>_far.glb`.
- Every part the figure can break or lose is there, under the name the figure uses.
- Its check drives it, damages it, and does both again with a guest.

**`art:people`** (outfits, pieces and animations)
- Outfits and pieces follow `staging/chatgpt/human_figures.md`.
- Animations follow `mods/base/animations/README.md`. That page arrives with `NAM-14`; no animation job starts before it is on main.

## 5. Building

- Write the check first and see it say FAIL.
- Set `HOME` to `$PWD/.test/home` for every run, so nothing is written to the main drive.
- Before any check in Godot, import once, with a time limit: `HOME="$PWD/.test/home" gtimeout 1800 godot --headless --path . --import`
- A run of the real game takes `--map=base:region`, so no player's save is touched.
- One Blender or one Godot at a time in a run, each with a time limit. Stop only a copy you started, by its process id.

## 6. The fence

- Change only files under the issue's `Owned paths`.
- Never touch `core/`, `mods/base/maps/`, `mods/base/blocks/`, `mods/base/scripts/`, `art/lib/`, `DEVLOG.md`, `NOW.md`, `project.godot`, a gate file, or `main`.
- Stage files by name. A new script goes in with the `.gd.uid` Godot writes beside it: left out, it holds up the handoff. No `__pycache__`.
- Commit as `namelesswalaby <namelesswalaby@users.noreply.github.com>`.

## 7. Checks and hand-in

All of these pass before the push:
- the issue's own check, and each of its made faults seen to FAIL
- `python3 tools/check_models_built.py --range=origin/main..HEAD`
- `python3 tools/privacy.py check origin/main..HEAD`, ending `PRIVACY: clean`

Then push `nam-<id>/<slug>`. The push guard refuses a new branch with any other form of name. Never `--no-verify`. If the sandbox blocks the push, save a bundle and say so in the issue:

`git bundle create handin.bundle origin/main..HEAD`, kept as `.test/codex_art/<NAM-XX>/handin.bundle`

## 8. Closing

Comment on the issue:
- the commit
- pushed, or where the bundle is
- the full list of files
- the last line of each check
- the folder of preview pictures
- what was not checked, Windows and play among them

Move the issue to `Ready for Verify`, or to `Blocked` after it stalls twice, with the reason. Free the slot with `python3 tools/wall_guard.py --handoff NAM-<id>` and put the six lines it prints in `NAM-5`; if it refuses, mend what it names, or say in `NAM-5` that the slot is still held and why. Then stop: the next job is a new run. Whoever checks the work is not the one who built it, and nothing lands before the Gate 1 zip is approved.
