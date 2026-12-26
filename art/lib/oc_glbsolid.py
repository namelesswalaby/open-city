"""The solid shape of a model already shipped, for a painted copy of one whose script builds many models at import.

    oc_trade.build(__file__, "glb of it", ...)  after  sys.modules["glb of it"] = oc_glbsolid.solid("oxgate_sale_ring")
"""
import os
import types

import oc_build as oc


def solid(name):
    def build():
        import bpy
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mods", "base", "models", name + ".glb")
        bpy.ops.import_scene.gltf(filepath=os.path.normpath(path))
        kept = None
        for o in list(bpy.context.selected_objects):
            if "colonly" in o.name and o.type == "MESH":
                kept = o
            else:
                bpy.data.objects.remove(o)
        nothing = types.SimpleNamespace(bm=types.SimpleNamespace(free=lambda: None), obj=bpy.data.objects.new("none", None))
        oc.export(name, [nothing, types.SimpleNamespace(finish=lambda: None, obj=kept)])
    return types.SimpleNamespace(build=build)
