import json,struct,hashlib
from pathlib import Path
def read(path):
    b=path.read_bytes()
    j=struct.unpack_from('<I',b,12)[0]
    gl=json.loads(b[20:j+20])
    bin=b[j+28:]
    def acc(i):
        a=gl['accessors'][i]
        view=gl['bufferViews'][a['bufferView']]
        p=view.get('byteOffset',0)+a.get('byteOffset',0)
        tp='<'+dict(SCALAR=1,VEC3=3,VEC2=2,VEC4=4)[a['type']]*{5123:'H',5125:'I',5126:'f',5121:'B'}[a['componentType']]
        return [struct.unpack_from(tp,bin,p+n*view.get('byteStride',struct.calcsize(tp))) for n in range(a['count'])]
    print(path,len(b), [(n.get('name'),n.get('translation'),n.get('rotation'),n.get('scale')) for n in gl['nodes']])
    for m in gl['meshes']:
        tri=[]
        mats=[]
        for p in m['primitives']:
            pts=acc(p['attributes']['POSITION'])
            order=acc(p['indices'])
            tri.extend(tuple(pts[i[0]] for i in order[a:a+3]) for a in range(0,len(order),3))
            mats.append(gl['materials'][p['material']]['name'])
        print(m['name'],len(tri),len(mats),hashlib.sha256(repr(tri).encode()).hexdigest()[:16],','.join(mats))
        if m['name'].startswith('solid'):
            node = next(n for n in gl["nodes"] if n.get("mesh") == gl["meshes"].index(m))
            return tri, [node.get(k) for k in ("matrix","translation","rotation","scale")]
    raise ValueError(f"No solid mesh in {path}")
p=Path('mods/base/models/kit_showroom.glb')
assert read(p)==read(Path('.test/dec17/trial')/p)
