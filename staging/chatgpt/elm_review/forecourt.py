"""Oxgate, strip 3w. Redraw an access proposal without writing any map files."""
import json
from pathlib import Path
import re

here = Path(__file__).resolve().parent
repo = here.parents[2]
base = repo / 'mods/base'
region = json.loads((base / 'maps/region.json').read_text())
assert region['cell_size'] == 100
assert {'at': [-65, 78], 'block': 'base:oxgate_strip_3w'} in region['cells']
scene = (base / 'blocks/oxgate_strip_3w.tscn').read_text()
moves = {1: -13.5, 5: -8.1, 8: -13.5, 11: 5.4}
cars, stripes = {}, []
for node in scene.split('[node name="')[1:]:
    name = node.split('"')[0]
    if not re.fullmatch('(?:Car|Bay)[0-9]+', name):
        continue
    x, y, z = map(float, node.split('Transform3D(')[1].split(')')[0].split(',')[-3:])
    if name.startswith('Car'):
        kind = node.split('thing = "base:')[1].split('"')[0]
        w, _, length = json.loads((base / 'vehicles' / (kind+'.json')).read_text())['body']
        cars[int(name[3:])] = (x,z,length,w)
    else:
        stripes.append((x,z))

assert len(cars) == 12 and len(stripes) == 24
assert {n for n, (_,z,l,w) in cars.items() if abs(z-11.5)<(2.73+w)/2 or abs(z)<(2.4+w)/2} == moves.keys()
ink,muted,red,teal,cream = '#142c41','#526877','#af402b','#006757','#fcfaf3'
out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1460" height="855" viewBox="0 0 1460 855">',
       '<title>Elm Street Center · a clear path to each door</title>',
       '<rect width="1460" height="855" fill="'+cream+'"/>',
       '<g font-family="Helvetica Neue, Arial, sans-serif" fill="'+ink+'">']
def text(x,y,s,size=18,c=ink,bold=False,anchor='start'):
    out.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{s}</text>')
def box(x,y,w,h,c,r=0):
    out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{c}" rx="{r}"/>')
text(42,43,'OPEN CITY     /     OXGATE      3W      (−65, 78)                                     SITE STUDY     /     17 DEC 2026',17,teal,True)
text(42,98,'Two entrances, twelve cars',44,ink,True)
text(42,135,'From Elm Street, a customer can walk straight to reception while a Borg backs out of the south bay.',22,muted)
for i,x0 in enumerate([42,752]):
    text(x0,193,('Today   /   Four parked cars in the way','Proposed   /   Move four, keep all twelve')[i],24,(red,teal)[i],True)
    # 12 pixels per metre. Coordinates below are relative to the block centre.
    X=lambda m:x0+12*(m+18)
    Z=lambda m:447+12*m
    def rect(x,z,w,h,c,r=0):
        box(X(x),Z(z),w*12,h*12,c,r)
    rect(-18,-19,55,38,'#e1e3df')
    rect(-16,-17,20,34,ink)
    rect(-15.7,-16.7,19.4,33.4,'#deebef')
    for z in (-11.5,-6.2,-.9,4.4):
        rect(-13.05,-z-.95,.9,1.9,muted)
        rect(-11.73,-z-.30,.56,.6,muted)
    rect(-2.18,-4.5,.76,2.6,muted)
    for z,w in [(0,2.4),(11.5,4.2)]:
        rect(3.65,z-w/2,.5,w,'#deebef')
    rect(9.9,-19,7,38,'#cfd6d5')
    for x,z in stripes:
        rect(x-2.7,z-.06,5.4,.12,'#ffffff')
    for z,w in [(0,1.4),(11.5,2.73)]:
        rect(-5,z-.5*w,42,w,'#9ed8c7' if i else '#f2c6ad')
        rect(-4.1,z-.075,40,.15,teal if i else red)
        for x,t in [(-4,1),(36,-1)]:
            out.append(f'<path d="M{X(x+t)},{Z(z)-5} L{X(x)},{Z(z)} L{X(x+t)},{Z(z)+5}" stroke="{teal if i else red}" fill="none" stroke-width="2"/>')
    text(X(-14),Z(-12),'SHOWROOM',16,ink,True)
    text(X(-14),Z(-10),'34 × 20 m',16,muted)
    text(X(-4),Z(-5.5),'Desk',15)
    text(X(-8),Z(-1.2),'Walk',16,ink,True)
    text(X(-8),Z(9),'Borg 220',16,ink,True)
    text(X(13.4),Z(-16),'7 m',15,muted,True,'middle')
    text(X(28),Z(-15.7),'Elm St →',16,muted,True)
    used=set()
    for n,(x,z,l,w) in cars.items():
        z=moves.get(n,z) if i else z
        assert (x,z) not in used
        used.add((x,z))
        if i:
            assert abs(z-11.5)>(2.73+w)/2 and abs(z)>(2.4+w)/2
            assert any(a==x and abs(b-z-1.35)<.01 for a,b in stripes)
        color=(teal if i else red) if n in moves else '#516475'
        rect(x-l/2,z-w/2,l,w,color,4)
        text(X(x),Z(z)+5,str(n),15,'white',True,'middle')
    text(x0,712,('1, 5 and 8 cross the truck path. 11 faces the front door.','Reserve the open stalls on both paths. Keep the aisle clear.')[i],18,ink,True)
box(42,742,1370,1,'#a4b5b9')
text(42,781,'N ↑',19,ink,True)
box(112,769,60,6,ink)
box(172,769,60,6,'#98aab1')
text(245,780,'10 m',17)
text(380,780,'Bodies shown to scale. The green truck path includes the mirrors (2.73 m).',18)
text(42,817,'Study only. Existing stripes shown for registration. Omit the divider across the bay and confirm the turn from Elm in play.',18,muted)
out.append('</g></svg>')
(here/'forecourt.svg').write_text('\n'.join(out)+'\n')
