"""Place each Branches bay on the surveyed C5 point. Run after building the models."""
from pathlib import Path
import csv
import json
from branches_far import far_boxes
from branches_walks import WALKS, walkers
from check_earth import Land
from branches_layout import OMIT, PITCH, row as setbacks

ROOT = Path(__file__).resolve().parents[1]
BLOCKS = ROOT/"mods/base/blocks"
C,S = .985528318,.169510871


# West 1 at night: (u, v, height, range, energy) of each warm light.
W1_LIGHTS = [(-30, 8.5, 39.4, 13.0, 1.6), (-30, 21.5, 39.4, 13.0, 1.6), (-10, 8.5, 39.4, 13.0, 1.6), (-10, 21.5, 39.4, 13.0, 1.6), (10, 8.5, 39.4, 13.0, 1.6), (10, 21.5, 39.4, 13.0, 1.6), (38, 8.5, 39.4, 13.0, 1.6), (38, 21.5, 39.4, 13.0, 1.6), (6.5, 28.0, 36.9, 7.0, 2.0), (24, 3, 39.8, 9.0, 1.6), (24, 27, 39.8, 9.0, 1.6), (30, 15, 37.9, 11.0, 1.4), (35, -6, 38.0, 11.0, 1.6)]


def write(site,x,z):
    key = site.lower()
    east = site[0]=="E"
    label = ("East" if east else "West")+site[1]
    cell_x,cell_z = round(x/100),round(z/100)
    x,z = x-cell_x*100,z-cell_z*100
    link = {"W2":"school","E2":"shops","W4":"w_shops","E4":"s_shops"}.get(site,"")
    approach = "approach" if site in OMIT else ""
    gallery = "school_gallery" if site=="W2" else "gallery"
    extra = ["cores","r1","r2","r3","r4"]
    if site=="W1":
        extra += ["waiting","reservoir","roots","lift_vines"]
    if site[1]=="2":
        extra += ["roof_"+key[0],"edge_"+key[0]]
    if approach:
        extra.append("joint_"+key)
    if site=="W2":
        extra += ["school_r1","canopy"]
    gallery += "_base"
    if site=="W1":
        gallery = "station_gallery_base"   # Option C: the trains pass its walls
    lines = []
    def add(line=""):
        lines.append(line)

    sets = ["classroom","care"] if site=="W2" else []
    shops = ["market","cafe"] if link else []
    count = 14+bool(link)+bool(approach)+len(extra)+len(sets)+len(shops)+7*(site=="W1")
    add('[gd_scene load_steps=%d format=3]\n'%(count+(site in WALKS)+(site=="W4")))
    if site=="W4":
        add('[ext_resource type="Script" path="res://mods/base/sets/branches_watch.gd" id="watch"]')
    if site in WALKS:
        add('[ext_resource type="Script" path="res://mods/base/sets/branches_resident.gd" id="resident"]')
    if site=="W1":
        add('[ext_resource type="Script" path="res://core/blocks/spawn.gd" id="spawn"]')
        add('[ext_resource type="Script" path="res://mods/base/sets/branches_carts.gd" id="carts"]')
        add('[ext_resource type="Script" path="res://core/blocks/night_light.gd" id="night"]')
        add('[ext_resource type="Script" path="res://core/blocks/lift.gd" id="crossing"]')
        add('[ext_resource type="PackedScene" path="res://mods/base/models/station_lift_car.glb" id="lift_car"]')
        add('[ext_resource type="PackedScene" path="res://mods/base/models/station_lift_door.glb" id="lift_door"]')
        add('[ext_resource type="PackedScene" path="res://mods/base/models/kit_branches_cafe_counter.glb" id="counter"]')
    for script in ("block","stand_at","glow"):
        add(f'[ext_resource type="Script" path="res://core/blocks/{script}.gd" id="{script}"]')
    for model in [key,gallery,"a","b",link,approach]+extra:
        if model:
            add(f'[ext_resource type="PackedScene" path="res://mods/base/models/branches_{model}.glb" id="{model}"]')
    add('[ext_resource type="PackedScene" path="res://mods/base/sets/branches_tower_lifts.tscn" id="pair"]')
    for inside in ["inside_a","inside_b"]+sets+shops:
        add(f'[ext_resource type="PackedScene" path="res://mods/base/sets/branches_{inside}.tscn" id="{inside}"]')
    add('[ext_resource type="Shader" path="res://mods/base/sets/branches_pond.gdshader" id="water"]')
    add('\n[sub_resource type="ShaderMaterial" id="pool"]')
    add('resource_local_to_scene = true\nshader = ExtResource("water")')
    add('\n[sub_resource type="PlaneMesh" id="sheet"]\nsize = Vector2(13.68, 35.68)')
    add(f'\n[node name="branches_{key}" type="Node3D"]')
    add('script = ExtResource("block")')
    add(f'title = "The Branches, {label[:-1]} {site[1]}"')
    add('ground_color = Color(0.37, 0.43, 0.28, 1)')
    metadata = dict(pavement_ring=False,roads=False,fog_cull=False)
    metadata["buildings"] = far_boxes(site,x+100*cell_x,z+100*cell_z)
    add("more = "+json.dumps(metadata,separators=(",",":")).replace("},{","},\n{"))
    if site=="W1":
        # Block spawns sit on local terrain. Set the three centres relative
        # to the elevated platform, just north of the 4 m cart lane.
        land = Land(json.loads((ROOT/"mods/base/maps/region.json").read_text(encoding="utf-8")))
        add('\n[node name="Carts" type="Node3D" parent="."]')
        add(f'transform = Transform3D({C}, 0, {S}, 0, 1, 0, {-S}, 0, {C}, {x:.6f}, 0, {z:.6f})')
        for number,u in enumerate((45.5,46.7,47.9),1):
            v = -29.08
            terrain = land.at((x+100*cell_x+C*u+S*v,z+100*cell_z-S*u+C*v))
            add(f'\n[node name="Cart{number}" type="Node3D" parent="Carts"]')
            add(f'position = Vector3({u},{34.35+.505-terrain:.5f},{v})')
            add('script = ExtResource("spawn")\nthing = "base:shopping_trolley"')
    add(f'\n[node name="{label}" type="Node3D" parent="."]')
    add(f'transform = Transform3D({C}, 0, {S}, 0, 1, 0, {-S}, 0, {C}, {x:.6f}, 0, {z:.6f})')
    add('script = ExtResource("stand_at")\nheight = 0.0\nmetadata/pad = false')
    walkers(site,label,add)
    # D2. HeldWater and Dry use the real garden transform, including the
    # bank angle. Keep water out of the platform and the footing bays.
    add(f'\n[node name="Pond" type="MeshInstance3D" parent="{label}" groups=["branches_ponds"]]')
    add('position = Vector3(0,49.5,0)\nmesh = SubResource("sheet")')
    add('material_override = SubResource("pool")\nmetadata/water_level = 49.5')
    add('cast_shadow = 0')
    add(f'\n[node name="BelowLiner" type="Node3D" parent="{label}"]')
    add('position = Vector3(0,22.34,0)\nmetadata/dry = Vector3(13.71,52.68,35.71)')
    add(f'\n[node name="Soffit" type="Node3D" parent="{label}"]')
    add('script = ExtResource("glow")\nroles = {"lamp": Color(1, 0.91, 0.74, 1)' + (', "ivory": Color(1, 0.93, 0.76, 1)' if site=="W1" else "") + '}\npower = 1.4')

    def put(model,name,u,v,h=49.59,cos=1,sin=0):
        add(f'\n[node name="{name}" parent="{label}/Soffit" instance=ExtResource("{model}")]')
        add(f'transform = Transform3D({cos}, 0, {sin}, 0, 1, 0, {-sin}, 0, {cos}, {u}, {h}, {v})')
        if model in ("a","b"):
            put("inside_"+model,name+"Rooms",u,v,h,cos,sin)

    if site=="W4":
        add('\n[node name="SouthHide" type="Node3D" parent="West4/Soffit"]\ntransform = Transform3D(0.985528318, 0, -0.169510871, 0, 1, 0, 0.169510871, 0, 0.985528318, -3.5305, 49.59, 104.4151)\nscript = ExtResource("watch")')
    put(key,"StationBay" if site=="W1" else "Deck",18,10,0)
    if site=="W1":
        add('metadata/step = "branches_stone"')
        # Station ramp lands at world (6205,-5464), square to the reservoir.
        dx,dz = 6205-cell_x*100-x,-5464-cell_z*100-z
        put("reservoir","LakeWalk",dx*C-dz*S,dx*S+dz*C,0,C,-S)
        add('metadata/step = "branches_stone"')
        put("roots","FootingScreen",0,0,0)
        put("lift_vines","LivingPiers",0,0)
        put("waiting","Waiting",0,0,34.35)
        add('script = ExtResource("carts")')
        # Option C: Overlook Coffee's counter faces the south platform, and an
        # elevator on each platform serves the crossing over the trains.
        add('\n[node name="NightLights" type="Node3D" parent="%s"]\nscript = ExtResource("night")' % label)
        for i,(u,v,h,reach,energy) in enumerate(W1_LIGHTS,1):
            add(f'\n[node name="Light{i}" type="OmniLight3D" parent="{label}/NightLights"]\nposition = Vector3({u}, {h}, {v})\nlight_color = Color(1, 0.8, 0.55, 1)\nlight_energy = {energy}\nomni_range = {reach}\ndistance_fade_enabled = true\ndistance_fade_begin = 90.0')
        add(f'\n[node name="Counter" parent="{label}/Soffit" instance=ExtResource("counter")]')
        add('transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, 6.5, 34.35, 28.65)')
        for name,v in (("CrossingLiftNorth",3),("CrossingLiftSouth",27)):
            add(f'\n[node name="{name}" type="Node3D" parent="{label}"]')
            add(f'position = Vector3(33.75, 34.35, {v})')
            add('script = ExtResource("crossing")\ntravel = 5.0\nspeed = 1.2\non_call = true')
            add('car_model = ExtResource("lift_car")\ndoor_model = ExtResource("lift_door")')
    put(gallery,"Galleries",0,0)
    if site[1]=="2":
        put("roof_"+key[0],"Skylights",0,-180)
        put("edge_"+key[0],"Perimeter",0,-180)
    put("cores","WestCores",0,0)
    put("cores","EastCores",0,0,49.59,-1)
    for n in range(1,12):
        ring = "school_r1" if site=="W2" and n==1 else "r"+str(n//3+1)
        put(ring,f"Gallery{n+1}",0,0,round(49.59+n*PITCH,2),-1 if east else 1)
    if approach:
        put("joint_"+key,"Approaches",0,0)
    if site=="W2":
        put("canopy","WestHallTrees",0,-90,59.75)
    if link:
        put(link,"Services",0,-90)
        for inside in sets:
            put(inside,inside.capitalize(),0,-90)
        for shop in shops:
            put(shop,shop.capitalize()+"West",-28.5,-90)
            if site!="W2":
                put(shop,shop.capitalize()+"East",28.5,-90)
    for side in (-1,1):
        row = "West" if side<0 else "East"
        for end in (-1,1):
            name = row+("North" if end<0 else "South")
            if site=="W1":
                name = "Lifts"+("N" if end<0 else "S")+row[0]
            put("pair",name,side*50.65,end*49,34.35,-side)
        river = side==(-1 if east else 1)
        for n in range(1,12):
            y = round(49.59+n*PITCH,2)
            _,a,b,last = setbacks(n//3,river)
            for i in range(4):
                prefix = f"{row}L{n+1}_"
                put("a",prefix+"Garden"+str(i+1),side*a,20*i-30-side*10,y,0,-side)
                if river and i in OMIT.get(site,()):
                    continue
                x = b if i in (1,2) else last
                put("b",prefix+"Family"+str(i+1),side*x,30*i-45+side*15,y,0,side)
        for i in range(4):
            put("a",row+"Garden"+str(i+1),side*55,20*i-30-side*10,49.59,0,-side)
            if side==(-1 if east else 1) and i in OMIT.get(site,()):
                put("approach",row+"Landing"+str(i+1),side*74.8,30*i-45)
                continue
            put("b",row+"Family"+str(i+1),side*65,30*i-45+side*15,49.59,0,side)
    with open((BLOCKS/f"branches_{key}.tscn"), "w", encoding="utf-8", newline="\n") as _f:      # (not Path.write_text(newline=): that is Python 3.10+, and a Mac's python3 is 3.9)
        _f.write("\n".join(lines)+"\n")
    print(site,cell_x,cell_z)


if __name__ == "__main__":
    with (ROOT/"staging/chatgpt/branches_foundation_pads.csv").open(encoding="utf-8") as f:
        for p in csv.DictReader(f):
            if p["pad"].endswith("-C5"):
                write(p["garden"],float(p["map_x_m"]),float(p["map_z_m"]))
