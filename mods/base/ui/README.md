# Title desktop

A mod can supply `ui/desktop_icons.json`. Later mods replace individual top-level
keys. Supply the whole array when changing `icons`, or the whole object when
changing `wallpaper_camera`.

- Each shortcut needs an `id` (game, servers, mods, court or radio), a `label`,
  an `icon` PNG path relative to the base mod, and a numeric `order` (lowest first).
  The base game has no shortcuts. Start opens all five windows, including open-city.
- `start_label` captions the taskbar button. One click opens its menu, and
  `taskbar_title` is written up the menu's side. The `game` entry's label names the
  running window and the game window and replaces `{game}` on the menu's side.
- `start_menu` lists what the menu holds, from the top: `"-"` is a line between two
  groups, and an item has a `label`, an `icon` and an `id`: solo, options, help, quit,
  or a window's (game, servers, mods, court, radio). Supply the whole array.
  Start entries open with one click. For mod shortcuts, `single_click` false
  means a click selects and a double-click opens.
  Keyboard and controller users can activate the focused shortcut directly.
  Minimize preserves its task button. Close removes it.
- Camera mode `spawn_orbit` uses `radius_m`, `height_m` above the ground at
  spawn, `look_height_m` for the target, `period_s` per turn and `fov` in
  degrees. Mode `still` uses the base `ui/desktop_wallpaper.png` instead.
  The view never requests tiles. Normal headless runs skip the view.
- The benchmark settings are reserved for a later item.
