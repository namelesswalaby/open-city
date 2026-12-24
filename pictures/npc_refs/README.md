# NPC reference pictures

Stills of one person alone, standing on a plain grey floor with a grey backdrop, 1080x1920 PNG, whole body with a margin, no HUD.

- `town_woman_{front,side,threequarter,back}.png`, `town_woman_stride_side.png`: the painted woman (`base:town_woman`, pick 1)
  from commit `ef29bdb95` of `claude/one-person-de9760` (marked "WIP, unchecked"; it loaded and looked sound). Side views face the picture's right.
  The stride picture is stopped mid-step, side-on, legs apart. Not merged anywhere.
  Made with `tools/npc_refs.gd` (copied into that checkout, nothing committed there):
  `godot --path . --disable-vsync --audio-driver Dummy res://tools/npc_refs.tscn -- --solo --map=base:region --no-capture --refs=town_woman:1 --refs-kind=base:town_woman --refs-out=res://pictures/npc_refs`
  and the same with `--refs-stride=40` for the stride picture.

`tools/npc_refs.gd` builds its own grey room, light and camera 400 m above the city, so nothing of the city is in view; no change to `core/` was needed.
The streets' own designs (`--refs=name:design`, 1 to 45) are not pictured here yet.
