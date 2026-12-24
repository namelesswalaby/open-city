# NPC reference pictures

Stills of one person alone, standing on a plain grey floor with a grey backdrop, 1080x1920 PNG, whole body with a margin, no HUD.

- `town_woman_{front,side,threequarter,back}.png`, `town_woman_stride_side.png`: the painted woman (`base:town_woman`, pick 1)
  from commit `ef29bdb95` of `claude/one-person-de9760` (marked "WIP, unchecked"; it loaded and looked sound). Side views face the picture's right.
  The stride picture is stopped mid-step, side-on, legs apart. Not merged anywhere.
  Made with `tools/npc_refs.gd` (copied into that checkout, nothing committed there):
  `godot --path . --disable-vsync --audio-driver Dummy res://tools/npc_refs.tscn -- --solo --map=base:region --no-capture --refs=town_woman:1 --refs-kind=base:town_woman --refs-out=res://pictures/npc_refs`
  and the same with `--refs-stride=40` for the stride picture.

`tools/npc_refs.gd` builds its own grey room, light and camera 400 m above the city, so nothing of the city is in view; no change to `core/` was needed.

## Silhouettes: `town_woman_silhouette_{front,side,threequarter}.png`
The same painted woman (`ef29bdb95`) before any repaint: every surface one flat unlit dark grey (0.2), shadows off, so only the outline reads. Flat grey worked with no `core/` change (`--refs-flat` sets a material override on every mesh of her).
`godot --path . --disable-vsync --audio-driver Dummy res://tools/npc_refs.tscn -- --solo --map=base:region --no-capture --refs=town_woman_silhouette:1 --refs-kind=base:town_woman --refs-flat --refs-out=res://pictures/npc_refs`
Camera and pose, so an "after" can match exactly (all the stills here share them):
- Room floor top at y = 400 m; she stands at the origin, feet on it, facing +Z, identity rotation, stopped after 30 frames of standing (arms hang as at rest).
- Camera: vertical fov 30 degrees, 5.2 m from the point 0.95 m above her feet, looking at it, up = +Y, far 100 m. Front from +Z, side from -X (she faces the picture's right), three-quarter from (-1, 0, 1) normalised, back from -Z.
- 1080x1920 sub-viewport, MSAA 4x. Backdrop colour (0.49, 0.478, 0.459); sun energy 0.2 at rotation (-60, 20, 0) degrees; ambient white, energy 0.3; linear tonemap.

## Street designs: `woman_street_01`, `woman_street_15`, `man_street_02`, `man_street_38`
Today's street bodies, design numbers 1, 15, 2 and 38 of `human_rig` in `mods/base/figures/person.json` (first build pair), from main (`c5e94bdd8`). Each has `_front`, `_side`, `_threequarter`, `_back` and `_stride_side` (stopped mid-step, legs furthest apart).
`godot ... res://tools/npc_refs.tscn -- --solo --map=base:region --no-capture --refs=woman_street_01:1,woman_street_15:15,man_street_02:2,man_street_38:38 --refs-out=res://pictures/npc_refs` and again with `--refs-stride=40`.
