"""Package the actual Open City models into one local diagnostic. Standard library only."""
from pathlib import Path
from itertools import product
from collections import defaultdict
import json, struct, base64, zlib, math, re

here = Path(__file__).resolve().parent
root = here.parents[2]
base = root / 'mods/base'
blocks = base / 'blocks'
read = lambda p: json.loads(p.read_bytes())
data = {'meshes': {}, 'solids': {}, 'wheels': {}, 'sites': [], 'paint': []}


def model(key, file):
    raw = (base / 'models' / (file + '.glb')).read_bytes()
    end = 20 + struct.unpack_from('<I', raw, 12)[0]
    doc = json.loads(raw[20:end])
    bins = defaultdict(bytearray)
    parts = []
    limits = []
    joints = data.setdefault('joints', {})

    def values(i):
        a = doc['accessors'][i]
        view = doc['bufferViews'][a['bufferView']]
        code = {5123: 'H', 5125: 'I', 5126: 'f'}[a['componentType']]
        assert 'byteStride' not in view
        offset = end + 8 + view.get('byteOffset', 0) + a.get('byteOffset', 0)
        n = a['count'] * {'SCALAR': 1, 'VEC3': 3}[a['type']]
        return struct.unpack_from('<%d%s' % (n, code), raw, offset)

    def visit(i, origin):
        node = doc['nodes'][i]
        name = node['name']
        if key == 'person' and name in ('beard','hair_bun','hair_long','hair_top','hat'):
            return
        if 'mesh' not in node:
            return
        assert 'matrix' not in node and 'scale' not in node
        t = [a+b for a, b in zip(origin, node.get('translation', [0, 0, 0]))]
        qx, qy, qz, qw = node.get('rotation', [0, 0, 0, 1])
        assert qy == qz == 0
        co, si = 1-2*qx*qx, 2*qx*qw

        def rotated(ary, j):
            x, y, z = ary[3*j:3*j+3]
            return x, y*co-z*si, z*co+y*si

        wheel = name.startswith('wheel_')
        if key == 'person':
            joints[name] = [round(c, 4) for c in t]
        if wheel:
            data['wheels'][name] = [round(c, 4) for c in t]
        for p in doc['meshes'][node['mesh']]['primitives']:
            pos = values(p['attributes']['POSITION'])
            idx = values(p['indices'])
            pts = [tuple(a+b for a, b in zip(t, rotated(pos, j))) for j in range(len(pos)//3)]
            if name == 'solid-colonly':
                assert len(idx) % 36 == 0
                # The exporter writes one triangle of each quad, then the other half.
                half = len(idx)//2
                for j in range(0, half, 18):
                    v = [pts[k] for k in idx[j:j+18]+idx[j+half:j+half+18]]
                    lo = list(map(min, zip(*v)))
                    hi = list(map(max, zip(*v)))
                    # Sloped roof pieces are entirely overhead. Every driving-height box must be axis aligned.
                    assert lo[1] > 5 or all(min(abs(a-b), abs(a-c)) < .001 for pt in v for a,b,c in zip(pt,lo,hi))
                    parts.append([round(x, 4) for x in lo+hi])
                continue
            normals = values(p['attributes']['NORMAL'])
            mat = doc['materials'][p['material']]
            rgb = [int(255*min(1,v**(1/2.2))+.5) for v in mat['pbrMetallicRoughness']['baseColorFactor'][:3]]
            role = {'paint':1,'glass':2,'lamp':3,'headlight':3,'taillight':4,'chrome':5,'silver':5}.get(mat['name'],0)
            out = bins[name if wheel or key == 'person' else key]
            for j in idx:
                pt = pts[j]
                if key == 'truck':
                    limits.append(pt)
                out.extend(struct.pack('<6f4B', *pt, *rotated(normals,j), *rgb, role))
        for child in node.get('children', []):
            visit(child, t)

    for i in doc['scenes'][0]['nodes']:
        visit(i,[0,0,0])
    for name, buf in bins.items():
        data['meshes'][name] = base64.b64encode(zlib.compress(buf, 7)).decode('ascii')
    if parts:
        data['solids'][key] = parts
    if limits:
        data['bounds'] = [[round(min(x),4),round(max(x),4)] for x in zip(*limits)]


for key, file in [('truck','borg_220'), ('roof','walabys_canopy'), ('pump','walabys_pump'), ('store','walabys_store')]:
    model(key, file)
model('person', 'person')
car = read(base / 'vehicles/borg_220.json')
data['car'] = {k:car[k] for k in ['body','max_steer','wheel_base','wheel_radius','track']}
region = read(base / 'maps/region.json')
for cell in region['cells']:
    if not cell['block'].startswith('base:walabys_'):
        continue
    name = cell['block'][5:]
    x, z = [a*100 for a in cell['at']]
    if name.startswith('walabys_fuel'):
        scene = (blocks / (name+'.tscn')).read_text()
        bays = re.findall(r'\[node name="Bay\d+"[^\n]+\]\s+position = Vector3\(([^)]+)\)',scene)
        for bay in bays:
            a, _, b = map(float, bay.split(','))
            data['sites'].append([x+a,z+b])
        pumps = re.findall(r'\[node name="Pump\d+"[^\n]+parent="Bay0"[^\n]*\]\s+position = Vector3\(([^)]+)\)',scene)
        data['pumps'] = [list(map(float, p.split(','))) for p in pumps]
    if name == 'walabys_store':
        assert (x,z)==(800,5500)
    if name in ('walabys_parking','walabys_crossing'):
        for stripe in read(blocks / (name+'.json'))['paint']:
            px,_,pz = stripe['pos']
            w,_,d = stripe['size']
            data['paint'].append([x+px,z+pz,w,d])
assert len(data['sites']) == 10 and len(data['pumps']) == 8 and len(data['wheels'])==4
assert len(data['solids']['roof']) == 25 and len(data['solids']['store']) == 119
print(data['bounds'], data['sites'], len(data['paint']), data['wheels'])
html = (here/'panel.html').read_text(encoding='utf8')
html = html.replace('/*BUNDLE*/',json.dumps(data,separators=(',',':')))
for s in ('motion.js','view.js','panel.js'):
    html = html.replace('/*'+s+'*/',(here/s).read_text(encoding='utf8'))
out = root / '.test' / 'road-stop-drive' / 'Walabys.html'
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(html,encoding='utf8')
print('Packed',out.name,out.stat().st_size,'bytes')
