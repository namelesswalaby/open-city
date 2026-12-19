# Reply 36: the start screen and a Start menu (NOW item 635), pictures only, checked

*Gemini's two mockups for `USE_6_start_screen.md`, as walaby pasted them on 2026-12-18, night: `concepts/start_screen_1_desktop.webp` and `concepts/start_screen_2_start_menu.webp`. No words came with them: the brief's first part, the table of what each of the five icons is for and where it belongs, was not pasted. If Gemini wrote it, it is still in that chat. Checked by Claude on the PC.*

## What the two pictures show

1. **The desktop, cleaner**: no icons at all. A street as the wallpaper, and a taskbar: Start (a green road-shield button), "91.7 FM", "Open City 0.720", the clock.
2. **The Start menu open**, a side band reading OPEN CITY OS, in this order: Play Solo, Multiplayer, Worlds..., (line) Options, How to Play, Mods, Radio Guide, Ledger Offenses, Report a Bug, Credits, (line) Quit.

## Against the game today (`core/title_desktop.gd`, `mods/base/ui/desktop_icons.json`)

- **Starting stays one click away?** Not quite: Play Solo is two clicks (Start, then Play Solo). Today it is a double-click on Open City.exe, then a button. Either way the brief's rule is not met by the mockup alone; a Play button on the desktop or the taskbar would meet it.
- **Already in the game**: Multiplayer and the server browser, Options and Quit (inside the Open City.exe window; the Start menu also has "Shut down Open City"), the Mod Folder, the Radio Guide, the court's sentencing table ("AI Court Records"; the mockup renames it "Ledger Offenses"), and How to Play exists in play as the F1 help (`core/help_view.gd`), not on the desktop.
- **New in the mockup**: Worlds... (no saved worlds exist to load), Report a Bug, Credits. **Not checked**: whether a credits list exists anywhere in the game.
- **The wallpaper** today is the game itself, a slow camera moving through six places (`wallpaper_camera`), not a still picture. The mockup's street would be one of those views.
- **"91.7 FM" in the tray is wrong**: the title song is from Low Light, which is 100.7 (`mods/namelesswalaby/radio/low_light/station.json`); 91.7 is namelesswalaby Radio. The desktop's own "Claude Radio 91.7" label is wrong the same way (Claude Radio is 103.5).

## For walaby (item 635)

Which entries stay, their names ("Ledger Offenses" or keep "AI Court Records"), and whether Play gets its own button on the desktop. The missing words table is worth asking Gemini for in the same chat: "Give me the table from the brief's first part."
