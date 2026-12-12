# Title desktop

A mod can supply `ui/desktop_icons.json`. Later mods replace individual top-level
keys. Supply the whole array when changing `icons`, or the whole object when
changing `wallpaper_camera`.

- Each shortcut needs an `id` (game, servers, mods, court or radio), a `label`,
  an `icon` PNG path relative to the base mod, and a numeric `order` (lowest first).
  Keep game in the list for keyboard access to Single player and Options.
- `start_label` captions the taskbar button. `taskbar_title` names its window.
  With `single_click` false, a click selects and a double-click opens.
  Keyboard and controller users can activate the focused shortcut directly.
  Minimize preserves its task button. Close removes it.
- Camera mode `spawn_orbit` uses `radius_m`, `height_m` above the ground at
  spawn, `look_height_m` for the target, `period_s` per turn and `fov` in
  degrees. Mode `still` uses the base `ui/desktop_wallpaper.png` instead.
  The view never requests tiles. Normal headless runs skip the view.
- The benchmark settings are reserved for a later item.
