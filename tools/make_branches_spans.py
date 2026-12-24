"""Assemble the six levels of a Branches crossing on its surveyed map centre."""
from pathlib import Path
import json
from branches_far import far_boxes
from branches_walks import WALKS, walkers

ROOT = Path(__file__).resolve().parents[1]


def write(south):
    key = "south" if south else "north"
    label = key.title()
    cx,cz = (6501.69,-4890) if south else (6446.47,-5210)
    dx,dz = cx-round(cx/100)*100,cz-round(cz/100)*100
    end = "s_end" if south else "n_end"
    models = ["arch","walk","lounge","c","c_east","b","stair","estate_shaft","leaf","car",end]
    crown = "crown_"+key[0]
    models.extend([crown,"arrival"])
    if not south:
        models.extend(["path_w","path_e"])
    lines = ['[gd_scene load_steps=%d format=3]\n'%(9+len(models)+(key in WALKS)+2*(not south))]
    if not south:
        lines.append('[ext_resource type="PackedScene" path="res://mods/base/sets/branches_portal_faces.tscn" id="portal_faces"]')
        lines.append('[ext_resource type="Script" path="res://mods/base/sets/branches_paving.gd" id="paving"]')
    add = lines.append
    if key in WALKS:
        add('[ext_resource type="Script" path="res://mods/base/sets/branches_resident.gd" id="resident"]')
    for k in ("block","stand_at","glow"):
        add(f'[ext_resource type="Script" path="res://core/blocks/{k}.gd" id="{k}"]')
    add('[ext_resource type="Script" path="res://mods/base/sets/branches_lift.gd" id="lift"]')
    add('[ext_resource type="PackedScene" path="res://mods/base/sets/branches_reading.tscn" id="reading"]')
    add('[ext_resource type="PackedScene" path="res://mods/base/sets/branches_private.tscn" id="private"]')
    add('[ext_resource type="PackedScene" path="res://mods/base/sets/branches_private_east.tscn" id="private_east"]')
    add('[ext_resource type="PackedScene" path="res://mods/base/sets/branches_inside_b.tscn" id="inside_b"]')
    for m in models:
        model = "arch_n" if m=="arch" and not south else m
        add(f'[ext_resource type="PackedScene" path="res://mods/base/models/branches_{model}.glb" id="{m}"]')
    add(f'\n[node name="branches_{key}" type="Node3D"]')
    add('script = ExtResource("block")')
    add(f'title = "The Branches, {key} crossing"')
    metadata = dict(pavement_ring=False,roads=False,roadside=False,street_mix=False,
                    fog_cull=False,buildings=far_boxes(key,cx,cz))
    add("more = "+json.dumps(metadata,separators=(",",":")).replace("},{","},\n{"))
    add(f'\n[node name="{label}" type="Node3D" parent="."]')
    add(f'position = Vector3({dx:.3f},0,{dz:.3f})')
    add('script = ExtResource("stand_at")\nheight = 49.59\nmetadata/pad = false')
    walkers(key,label,add)
    add(f'\n[node name="Bridge" type="Node3D" parent="{label}"]')
    add('script = ExtResource("glow")\nroles = {"lamp":Color(1,0.91,0.74,1)}\npower = 1.4')
    def put(model,name,x,y,z,c=1,spin=0):
        attr = 'type="Node3D"' if not model else f'instance=ExtResource("{model}")'
        add(f'\n[node name="{name}" parent="{label}/Bridge" {attr}]')
        add(f'transform = Transform3D({c},0,{spin},0,1,0,{-spin},0,{c},{x},{y:.3f},{z})')
    def lift(name,x,z,side,through):
        put(None,name,x,0,z,0,-side)
        add('script = ExtResource("lift")')
        add('car_size = Vector3(2.1,2.4,1.6)')
        add('door_x = -1.22\ndoor_height = 2.1\nspeed = 1.27\ndwell = 6.0')
        add('car_model = ExtResource("car")\ndoor_model = ExtResource("leaf")')
        if through:
            add('through_car = true')
    put("arch","Arch",0,0,0)
    put(crown,"Roof",0,0,0)
    put("arrival","Landings",0,0,0)
    if not south:
        put("portal_faces","Signs",0,0,0)
        put("path_w","WestRiverWalk",-142,-49.59,0)
        add('metadata/step = "branches_stone"')
        put("path_e","EastRiverWalk",142,-49.59,0)
        add('script = ExtResource("paving")')
        add('metadata/step = "branches_stone"')
        # Share the artist's fixture positions. Shadows stay off and the
        # short-range spill fades before the next streamed section.
        import sys
        sys.path.insert(0,str(ROOT/"art"))
        from branches_portal import VERGE, CAIRN, BASE, at
        def light(name,x,y,z,reach,power):
            add(f'\n[node name="{name}" type="OmniLight3D" parent="{label}/Bridge"]')
            add(f'position = Vector3({x:.4f}, {y:.4f}, {z:.4f})')
            add('light_color = Color(1, 0.675, 0.338, 1)')
            add(f'light_energy = {power}\nomni_range = {reach}')
            add('shadow_enabled = false\ndistance_fade_enabled = true\ndistance_fade_begin = 42.0\ndistance_fade_length = 14.0')
        for i,(x,z,h) in enumerate(VERGE):
            light(f"Verge{i+1}",x,h-BASE+.22,z,1.8,1.6)
        x,z,h = CAIRN
        light("Cairn",x,h-BASE+1.85,z,5.4,2.6)
        light("Entry",*at(158.5,-19,7.88),6.3,1.5)
        for i,d in enumerate((1.5,6,10.5)):
            light(f"Passage{i+1}",*at(160+d,-19,7.67+.071*d),5.2,4.5)
    for i in range(6):
        y = i*5.08
        put(end,f'Ends{i+1}',0,y,0)
        put("walk",f'Walk{i+1}',0,y,0)
        for out in (-1,1):
            prefix = ("Up" if out<0 else "Down")+str(i+1)
            put("lounge",prefix+"Lounge",0,y,out*7,out)
            put("reading",prefix+"Reading",0,y,out*7,out)
            for side in (-1,1):
                suffix = prefix+("West" if side<0 else "East")
                model = "c_east" if side==out else "c"
                put(model,suffix+"Estate",side*58-24*out,y,out*6,out)
                rooms = "private_east" if side==out else "private"
                put(rooms,suffix+"Furniture",side*58-24*out,y,out*6,out)
                for k in range(2):
                    name = suffix+"Family"+str(k+1)
                    x = side*(99+k*30)-15*out
                    put("b",name,x,y,11*out,out)
                    put("inside_b",name+"Rooms",x,y,11*out,out)
                if i:
                    continue
                put("estate_shaft",suffix+"Shaft",side*58,0,out*4.5,out)
                lift(suffix+"Private",side*58,out*4.5,out,True)
                put("stair",suffix+"Stair",side*151-out*4,0,out*6,out)
                lift(suffix+"Shared",side*151+out*2.5,out*11.19,out,False)
    path = ROOT/f"mods/base/blocks/branches_{key}.tscn"
    with open(path, "w", encoding="utf-8", newline="\n") as _f:      # (not Path.write_text(newline=): that is Python 3.10+, and a Mac's python3 is 3.9)
        _f.write("\n".join(lines)+"\n")
if __name__=="__main__":
    write(False)
    write(True)
