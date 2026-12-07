"""For the tools/make_*.py that write block scenes: a building's window glass lit at night.

core/blocks/night_glass.gd, put inside a building's instance (its target ".."), so that it
travels with the building when the city takes the block scene apart into pieces
(core/block_scene.gd). Its panes are picked by where they stand in the world ("by_world"), so
the same cottage model used twelve times does not light the same windows twelve times.
Windows 112 (P38): Stanehollow was black at dusk, not one window lit.
"""

EXT = '[ext_resource type="Script" path="res://core/blocks/night_glass.gd" id="night_glass"]'


def child(w, parent, share=0.45, role="glass"):
    """Writes the NightGlass node inside the instance at `parent` (e.g. "Buildings/Cottage1")."""
    w('[node name="NightGlass" type="Node3D" parent="%s"]' % parent)
    w('script = ExtResource("night_glass")')
    w('target = NodePath("..")')
    if role != "glass":
        w('role = "%s"' % role)
    w('share = %s' % share)
    w('by_world = true\n')
