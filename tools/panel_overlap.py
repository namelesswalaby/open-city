"""Find possible z-fighting on building panels in Open City GLBs.

python -B tools/panel_overlap.py branches_gallery_base branches_school_gallery_base
python -B tools/panel_overlap.py branches_gallery_base --at 0 .1 40 39 --limit 10
python -B tools/panel_overlap.py --placed branches_w1 West1/Soffit --at -55 49.8 -40 1

Report actual overlap area between different finishes facing the same way,
in model metres. Ignore collisions, back-to-back walls and edge contacts.
Checks axis-aligned panels inside each model, including separate mesh nodes.
For a generated block, --placed checks between direct GLB children with
Transform3D placements. Give --at in their common parent's coordinates.
Nested scenes and models placed by scripts are outside that check.
Occluded faces can appear here. Inspect the reported points before editing.
"""
import argparse
import re
from collections import defaultdict
from pathlib import Path
from model_holes import read_glb, accessor, node_matrix, mat_mul, det3

ROOT = Path(__file__).resolve().parents[1]


def orient(a, b, p):
    return (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0])


def overlap(poly, clip):
    """Clip a triangle against three half planes. Both inputs are CCW."""
    for a, b in zip(clip, clip[1:]+clip[:1]):
        result = []
        last = poly[-1]
        prev = orient(a,b,last)
        for p in poly:
            d = orient(a,b,p)
            if (d < 0) != (prev < 0):
                t = prev/(prev-d)
                result.append(tuple(x+(y-x)*t for x,y in zip(last,p)))
            if d >= 0:
                result.append(p)
            last,prev = p,d
        if len(result)<3:
            return 0
        poly = result
    return sum(orient(poly[0],a,b) for a,b in zip(poly[1:],poly[2:]))*.5


def panels(doc, binary, at, placement=None):
    def visit(index, parent):
        node = doc["nodes"][index]
        m = mat_mul(parent,node_matrix(node))
        for child in node.get("children",[]):
            yield from visit(child,m)
        if "mesh" not in node or "colonly" in node.get("name","").lower():
            return
        sign = -1 if det3(m)<0 else 1
        for prim in doc["meshes"][node["mesh"]]["primitives"]:
            if prim.get("mode",4)!=4 or "material" not in prim:
                continue
            role = doc["materials"][prim["material"]].get("name",str(prim["material"]))
            pos = prim["attributes"]["POSITION"]
            bounds = doc["accessors"][pos]
            if at and "min" in bounds and "max" in bounds:
                # Skip whole floors before unpacking their vertices.
                lo,hi = bounds["min"],bounds["max"]
                def outside(j,row):
                    mid = row[3]+sum(row[i]*(hi[i]+lo[i])/2 for i in range(3))
                    size = sum(abs(row[i])*(hi[i]-lo[i])/2 for i in range(3))
                    return abs(mid-at[j])>size+at[3]+.0001
                if any(outside(j,row) for j,row in enumerate(m[:3])):
                    continue
            coords = accessor(doc,binary,pos)
            pts = [tuple(round(x*a+y*b+z*c+d,4) for a,b,c,d in m[:3]) for x,y,z in coords]
            ids = accessor(doc,binary,prim["indices"]) if "indices" in prim else range(len(pts))
            for i in range(0,len(ids),3):
                tri = [pts[j] for j in ids[i:i+3]]
                for k in range(3):
                    height = tri[0][k]
                    if height!=tri[1][k] or height!=tri[2][k]:
                        continue
                    uv = [(p[(k+1)%3],p[(k+2)%3]) for p in tri]
                    area = orient(*uv)
                    if not area:
                        break
                    if at and any(min(p[j] for p in tri)>at[j]+at[3] or
                                  max(p[j] for p in tri)<at[j]-at[3] for j in range(3)):
                        break
                    u,v = zip(*uv)
                    plane = (k,height,sign if area>0 else -sign)
                    yield plane,(min(u),max(u),min(v),max(v),role,uv if area>0 else uv[::-1])
                    break

    for root in doc["scenes"][doc.get("scene",0)]["nodes"]:
        yield from visit(root,placement or node_matrix({}))


def placed(scene, parent, at):
    # The block writer puts the basis in row order followed by the origin.
    text = scene.read_text(encoding="utf-8")
    files = {key:ROOT/path for path,key in re.findall(r'path="res://([^"]+\.glb)" id="([^"]+)"',text)}
    children = r'\[node name="([^"]+)" parent="([^"]+)" instance=ExtResource\("([^"]+)"\)\]\ntransform = Transform3D\(([^)]+)\)'
    models = {}
    seen = set()
    for name,group,key,values in re.findall(children,text):
        if group!=parent or key not in files:
            continue
        v = list(map(float,values.split(",")))
        matrix = [v[i*3:i*3+3]+[v[i+9]] for i in range(3)]+[[0,0,0,1]]
        if key not in models:
            models[key] = read_glb(files[key])
        for plane,face in panels(*models[key],at,matrix):
            seen.add(name)
            yield plane,(*face[:4],(name,face[4]),face[5])
    if len(seen)<2:
        raise ValueError(f"Found {len(seen)} GLB instances with panels in range under {parent}. "
                         "Check the parent and --at or scan the individual model.")


def scan(source, across=False):
    groups = defaultdict(list)
    for plane,face in source:
        groups[plane].append(face)
    hits = defaultdict(float)
    for (axis,h,sign),faces in groups.items():
        active = []
        for left,right,low,high,role,tri in sorted(faces):
            active = [f for f in active if f[0]>left]
            for r,lo,hi,name,other in active:
                if name==role or hi<=low or high<=lo:
                    continue
                if across and (name[0]==role[0] or name[1]==role[1]):
                    continue
                area = overlap(tri,other)
                if area>1e-7:
                    a,b = sorted((name,role))
                    xyz = [0]*3
                    xyz[axis] = h
                    xyz[(axis+1)%3] = round((left+min(right,r))/2,3)
                    xyz[(axis+2)%3] = round((max(low,lo)+min(high,hi))/2,3)
                    hits[(a,b,axis,sign,tuple(xyz))] += area
            active.append((right,low,high,role,tri))
    return sorted(((area,key) for key,area in hits.items()),reverse=True)


def report(label,hits,limit):
    print(f"{label}: {len(hits)} possible overlaps")
    for area,(a,b,k,d,p) in hits[:limit]:
        if isinstance(a,tuple):
            a,b = "/".join(a),"/".join(b)
        print(f"  {area:8.4f} m2 {a} / {b} near {p} on {'+' if d>0 else '-'}{'XYZ'[k]}")


def self_test():
    t = [(0,0),(2,0),(0,2)]
    assert overlap(t,t)==2 and overlap(t,[(2,2),(0,2),(2,0)])==0
    assert overlap(t,[(1,0),(3,0),(1,2)])==.5
    def face(h,sign,role):
        return (2,h,sign),(0,2,0,2,role,t)
    pair = [face(40,1,"stone"),face(40,1,"green")]
    assert scan(pair)[0][0]==2
    for other in (face(40,-1,"brass"),face(40.01,1,"brass"),pair[0]):
        assert not scan([pair[0],other])
    wall = face(40,1,("Hall","brass"))
    assert scan([wall,face(40,1,("Home","stone"))],True)[0][0]==2
    assert not scan([wall,face(40,1,("Hall","stone"))],True)
    assert not scan([wall,face(40,1,("Home","brass"))],True)
    print("Panel overlap checks passed")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models",nargs="*")
    parser.add_argument("--limit",type=int,default=8)
    parser.add_argument("--at",type=float,nargs=4,metavar=("X","Y","Z","RADIUS"))
    parser.add_argument("--self-test",action="store_true")
    parser.add_argument("--placed",nargs=2,metavar=("BLOCK","PARENT"))
    args = parser.parse_args()
    if args.self_test:
        self_test()
    if args.placed:
        if not args.at:
            parser.error("Give --at X Y Z RADIUS in the selected parent's frame")
        block,parent = args.placed
        scene = Path(block) if block.endswith(".tscn") else ROOT/"mods/base/blocks"/(block+".tscn")
        try:
            hits = scan(placed(scene,parent,args.at),across=True)
        except (ValueError,OSError) as error:
            parser.error(str(error))
        report(f"{scene.stem} {parent} between models",hits,args.limit)
    elif not args.models and not args.self_test:
        parser.error("Give a model name or path, or --placed BLOCK PARENT")
    for model in args.models:
        path = Path(model) if model.endswith(".glb") else ROOT/"mods/base/models"/(model+".glb")
        hits = scan(panels(*read_glb(path),args.at))
        report(path.stem,hits,args.limit)
