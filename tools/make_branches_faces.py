"""Place The Branches' outlined SVG faces. Keep trim and collision on the
models. Replacing a face with revised artwork needs no geometry rebuild."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SETS = ROOT / "mods/base/sets"


def save(name, faces):
    art = sorted(set(f[0] for f in faces))
    lines = [f'[gd_scene load_steps={2+len(art)*2+len(faces)} format=3]\n']
    for key in art:
        lines.append(f'[ext_resource type="Texture2D" path="res://mods/base/sets/branches_signs/{key}.svg" id="{key}"]')
    lines.append('\n[sub_resource type="Shader" id="type"]')
    lines.append('code = "shader_type spatial; render_mode unshaded; uniform sampler2D ink : source_color, filter_linear_mipmap_anisotropic; void fragment(){vec3 c=texture(ink,UV).rgb; ALBEDO=c*(0.72+0.53*smoothstep(0.24,0.85,c.r));}"')
    for key in art:
        lines.extend([f'\n[sub_resource type="ShaderMaterial" id="paint_{key}"]',
                      'shader = SubResource("type")', f'shader_parameter/ink = ExtResource("{key}")'])
    for i,(key,w,h,*_) in enumerate(faces):
        lines.extend([f'\n[sub_resource type="QuadMesh" id="face{i}"]',
                      f'size = Vector2({w}, {h})'])
    lines.append('\n[node name="Signs" type="Node3D"]')
    for i,(key,w,h,x,y,z,nx,nz) in enumerate(faces):
        matrix = (nz,0,nx, 0,1,0, -nx,0,nz, x,y,z)
        values = ', '.join(f'{v:.6g}' for v in matrix)
        # The block loader replaces mesh surface materials with a flat colour.
        # An instance override keeps the drawing after Look.convert().
        lines.extend([f'\n[node name="{key}{i}" type="MeshInstance3D" parent="." groups=["branches_trail_signs"]]',
                      f'material_override = SubResource("paint_{key}")',
                      f'transform = Transform3D({values})', 'cast_shadow = 0',
                      'visibility_range_end = 110.0', f'mesh = SubResource("face{i}")'])
    with open((SETS/(name+".tscn")), "w", encoding="utf-8", newline="\n") as _f:      # (not Path.write_text(newline=): that is Python 3.10+, and a Mac's python3 is 3.9)
        _f.write("\n".join(lines)+"\n")
def portal():
    faces = []
    for d,station,head,floor,key in ((-1,160,8,5.30,"parking"),(1,172,8.85,6.12,"riverwalk")):
        faces.append((key,4.78,.92,station-19*.173+d*.058,head+.46-49.59,-19,d,-d*.173))
        for side in (-1,1):
            blade = ("public_blade_" if d<0 else "blade_") + ("r" if side>0 else "l")
            faces.append((blade,.86,.44,
                          station-21.25*.173+d*.67,floor+2.84-49.59,-21.25+.032*side,0,side))
        faces.append(("cairn",.376,.44,142.57+d*.34,4.09+.575-49.59,-23.59,d,0))
    save("branches_portal_faces",faces)


def landings():
    faces = []
    def face(key,x,z,y,d,w):
        faces.append((key,round(w-.054,3),.445,x+.045*d,y,z,d,0))
    for y,label in zip((10.5,17.5,21,34.35),("river","public","residents","tower")):
        face(label,-.99,108.25,y+2.44,1,1.72)
        if y>10.5:
            face("access",2.05,110.625,y+2.69,1,2.52)
            face(label+"_wide",1.79,110.625,y+2.50,-1,2.52)
    face("elevator",-7.953,110.625,13.5,-1,2.7)
    face("p1",-7.953,110.625,14.03,-1,2.7)
    face("directory",1.77,110.625,12.1,-1,2.15)
    # On both approaches to the P1 footway, on the green collar of
    # the pier between the public stair and the lift, clear of the tread.
    for d in (-1,1):
        faces.append(("p1_lantern",.32,.32,4,17.5+1.47,99+d*.318,0,d))
    save("branches_access_faces",faces)


if __name__=="__main__":
    portal()
    landings()
