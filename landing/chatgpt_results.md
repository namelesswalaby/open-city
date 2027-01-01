# What ChatGPT finished, in its own words

## Title screen without icons, the name open-city (2027-01-01 13:20)

Branch `nam-147/no-desktop-icons-ready` at `7a0b0c733`. Pushed, pictures taken on base:region and looked at.

**VERDICT — Ready for windowed review.** All six requested title checks passed on `base:region`. All 14 title faults and both PADMAP faults failed as expected.

Branch `nam-147/no-desktop-icons-ready`  
Commit `7a0b0c7336b7689fb81f0542a05f189c0be3a635`

Start now gives **open-city** its own 32×32 skyline. The game entry’s label supplies the name on the menu strip, taskbar, game heading, version bar, and running window.  
The full save paths before and after matched exactly, both ending in `app_userdata/Open City`. One click ran every Start action. Escape closed Multiplayer, and a quick second click left one player in the game.

**Files changed**  
`core/title_desktop.gd`, `mods/base/ui/desktop_icons.json`, `mods/base/ui/icons/open_city.png`, `tools/make_open_city_icon.py`, `tools/title.gd`, `mods/base/ui/README.md`, `docs/testing_catalog.md`

**Checks**  
[Every check command, exact last line, and individual FAIL line](.test/nam147/checks.txt)

| Command or mode | Result |
|---|---|
| `--import` | `GAME.PY: exit code 0` |
| `--host --dump=8` on `base:city`, three runs | `LOAD fixed=311 roaming=77 (walkers 61, cars 16, other 0) players=1` · `GAME.PY: exit code 0` |
| `--title=desktop` | `TITLE: PASS` · 26 verdicts |
| `--title=pad` | `TITLE: PASS` · 9 verdicts |
| `--title=orbit` | `TITLE: PASS` · 6 verdicts |
| `--title=refused` | `TITLE: PASS` · 8 verdicts |
| `--title=kept` | `TITLE: PASS` · 4 verdicts |
| `--title=padjoin --title-external-host --port=24716` | `TITLE: PASS` · host and guest both `GAME.PY: exit code 0` |
| `python3 tools/check_contributing.py` | `CONTRIBUTING: PASS` |
| `python3 tools/privacy.py check ac5ebc7c4..HEAD` | Before commit `PRIVACY: clean (3 commits)` · after `PRIVACY: clean (4 commits)` |

**Before the change**

```text
TITLE FAIL: each Start entry has its own picture (shared: Single player and Open City)
TITLE FAIL: open-city on Start, the task, the game heading, the version bar and the window (Start: Open City)
TITLE: FAIL (2)
```

**Made faults** — Each title fault ended with `GAME.PY: exit code 1`. The linked report includes every diagnostic.

| Mode | Fault and exact verdict |
|---|---|
| Desktop | `shared` → `TITLE: FAIL (1)` · `name` → `TITLE: FAIL (5)` · `click` → `TITLE: FAIL (1)` · `repeat` → `TITLE: FAIL (1)` |
| Desktop | `start` → `TITLE: FAIL (2)` · `icons` → `TITLE: FAIL (1)` · `--title-break` → `TITLE: FAIL (2)` · `dial` → `TITLE: FAIL (1)` |
| Pad | `focus` → `TITLE: FAIL (2)` |
| Orbit | `orbit` → `TITLE: FAIL (1)` · `reach` → `TITLE: FAIL (1)` |
| Saves | `refused` → `TITLE: FAIL (6)` · `kept` → `TITLE: FAIL (3)` |
| Guest | `address` → `TITLE: FAIL (1)` · host `GAME.PY: exit code 0` |
| PADMAP | `--break=raw` → 19 broken rules · `--break=unmarked` → 41 broken rules |

The forced reloads logged missing resources and stale callbacks. The `kept` fault bypasses `Hooks.restart()`, leaving the region perimeter script calling `follow` on a freed object. The empty address caused ENet resolution errors. Normal runs had no `ERROR`, `Parse Error`, or `STALL` lines.

**Unchecked** — Windowed rendering, the native title bar, Windows D3D12, the full sweep, and `tools/check_models_built.py`. The separate `solo`, `tour`, `host`, `guest`, and `hosted` title modes were outside the six requested rows. The in-game HUD, updater, base mod name, map names, bank, posters, and reports still use `Open City`. Mod shortcuts retain their configurable double-click behavior.

**Pictures** — [Nine icons at 4×](.test/nam147/icons.png) · [Views](.test/nam147/views.txt) · [Windowed command](.test/nam147/pictures.sh)  
The command will write `desktop.png`, `start_menu.png`, and `game.png` under `.test/desktop/`.

```sh
python3 game.py 600 --path . --window --resolution 1920x1080 -- --title=desktop --map=base:region
```

**Proposed replacement for the existing `desktop` sweep row**

```json
{"name":"desktop","args":["--title=desktop","--map=base:region"],"pass":"^TITLE: PASS","exit0":true,"secs":600,"break":["--title-break=shared"]}
```

**Draft DEVLOG**

> Start opens every entry with one click. The desktop starts clear, and open-city has its own skyline. The window takes its name from the Start menu while saves stay in the original folder. Escape closes Multiplayer. The stricter desktop check now has 26 verdicts, including distinct pictures, the spelling on screen, and the save path. Desktop, pad, camera, both save checks, and a guest joining by pad passed on the region. Windowed pictures are still due.