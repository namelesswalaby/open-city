"""A05, landscape study only. Run with Python 3 from any directory to redraw the sheet."""
from pathlib import Path
import json
from math import sin, hypot
from xml.sax.saxutils import escape

here = Path(__file__).resolve().parent
root = here.parents[2]
region = json.loads((root/'mods/base/maps/region.json').read_text())
sections = json.loads((root/'tools/map_sections.json').read_text())
cfg = json.loads((root/'mods/base/rules/perimeter.json').read_text())
roads = {w['name']: w for w in region['ways']}
cut = cfg['west_cut']
assert region['extent'] == [-100, -104, 99, 103] and region['cell_size'] == 100
left, top, right, bottom = [100*n+q for n,q in zip(region['extent'],[-50,-50,50,50])]
W, N, E, S = -10050, -50, -9450, 1550
squares = {(x,z) for x in range(-100,-94) for z in range(16)}
def overlaps(box):
    a,b,c,d = box
    return any(a<=x<=c and b<=z<=d for x,z in squares)
def intersects(route):
    return any(max(a[0],b[0])>=W and min(a[0],b[0])<=E and max(a[1],b[1])>=N
               and min(a[1],b[1])<=S for a,b in zip(route,route[1:]))
def check():
    assert {s['name'] for s in sections['sections'] if any(map(overlaps,s.get('squares',[])))} == {'country_south_west'}
    assert not any(overlaps(box) for name,town in sections['town_extents'].items()
                   if not name.startswith('_') for box in town['squares'])
    assert not any(tuple(c['at']) in squares for c in region['cells'])
    assert not any(tuple(p) in squares for lake in region['waters'] for p in lake['cells'])
    grid = region['grid']
    assert not any((i+grid['origin'][0],j+grid['origin'][1]) in squares for j,row in enumerate(grid['rows'])
                   for i,char in enumerate(row) if char in region['legend'])
    assert not any(intersects(w['run']) for key in ('lines','rivers','canals') for w in region[key])
    assert not any(intersects(level['line']) for w in region['earthworks'] for level in w['levels'])
    assert {k for k,v in roads.items() if intersects(v['run'])} == {'east_west','col_-6_1','row_0_1','row_1_1'}
    assert not any(map(overlaps,region['country']['lands_within']['out']))
    assert region['heights']['origin']==region['extent'][:2]
    heights = [h for row in region['heights']['rows'][104:121] for h in row[:7]]
    assert roads['east_west']['run'][0][:2]==cut['start']==[-10000,560]
    assert [-9650,553,28.4] in roads['col_-6_1']['run'] and cut['deck_width']==12
    assert cut['lower']['path'][0]==[-9930,696] and cut['gap']==[128,168]
    assert cfg['roads']['barrier_in']==88 and roads['east_west']['median']==4
    assert region['spawn']==[-200,1,-559]
    print(f'Boundary {2*(right-left+bottom-top)/1000:g} km. West study {len(squares)} squares. Corner heights {min(heights)} to {max(heights)} m.')
    ring = [(x,z) for x in range(-100,100) for z in range(-104,104) if x in (-100,99) or z in (-104,103)]
    assert len(ring)==812
    assert all(inside(x*100,z*100)>0 for x,z in ring)
    print('Envelope includes all 812 unique outer square centres before water, access and site clearances.')
    print('A05 PLAN PASS. No runtime or coverage claim.')

# Sketch contours in world metres. A sightline study, not a scatter or gameplay rule.
def reach(t, side):
    q = t + (0, 2701, -2917, 4072)[side]
    d = 585 + 222*sin(q/731) + 128*sin(q/238) + 91*sin(q/97) + 51*sin(q/41) + 30*sin(q/16)
    # Draw long tongues into the gaps between fields, and along the river approaches.
    bays = (((-9200,1350,975),(-3300,810,610),(5500,1170,880)),
            ((-5240,890,985),(4210,1090,955)),
            ((-3400,1170,620),(2480,850,690),(8040,980,1450)),
            ((-2000,1480,735),(4940,1140,770)))
    for centre,extra,radius in bays[side]:
        d += extra * max(0,1-((t-centre)/radius)**2)**2
    corner = min(t-left,right-t) if side%2 else min(t-top,bottom-t)
    d += 1650 * max(0,1-corner/2400)**2
    if side==0 and -750<t<2250:
        local = 358 + 92*sin(t/189) + 39*sin(t/64) + 22*sin(t/19)
        d += (local-d)*min(1,(t+750)/700,(2250-t)/700)
    return max(200, d)
def inside(x,z):
    return max(left+reach(z,0)-x,top+reach(x,1)-z,x-right+reach(z,2),z-bottom+reach(x,3))

def perimeter():
    """Exact candidate squares for the four jobs, before individual tree clearances."""
    boxes = {sec['name']: sec['squares'][0] for sec in sections['sections']
             if sec['name'] in ('country_south_west', 'country_north_west',
                                'country_north_east', 'country_south_east')}
    taken = set()
    listed = {tuple(cell['at']) for cell in region['cells']}
    plots = [box for rule in region['country']['scatter']
             for area in rule.get('fields_within',[]) for box in area['squares']]
    profiles = [[reach(start + t*25, side) for t in range(1+(stop-start)//25)]
                for side, (start,stop) in enumerate([(top,bottom),(left,right)]*2)]
    def depth(x,z):
        # A sample at a 100 m centre falls exactly on the runtime 25 m profile.
        i, j = (100*x-left)//25, (100*z-top)//25
        return max(left+profiles[0][j]-100*x, top+profiles[1][i]-100*z,
                   100*x-right+profiles[2][j], 100*z-bottom+profiles[3][i])
    assert len(boxes) == 4
    for name,(a,b,c,d) in boxes.items():
        cells = {(x,z) for z in range(b,d+1) for x in range(a,c+1)
                 if (x,z) not in squares and depth(x,z) >= -340 and
                 not any(l <= x <= r and u <= z <= v for l,u,r,v in plots)}
        assert not (cells & taken)
        taken.update(cells)
        print(name, len(cells), 'candidates,', len(cells & listed), 'listed squares reserved')
    edge = {(x,z) for x in range(-100,100) for z in range(-104,104)
            if x in (-100,99) or z in (-104,103)}
    assert edge <= taken | squares
    assert not taken & squares
    print('A05 RING PASS. All 812 edge squares assigned once.')

def sheet():
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 850" width="1280" height="850" role="img">',
         '<title>Forest around The Cutting, looking west</title>',
         '<desc>Scaled proposal with the motorway, bridge and foot of the lower deck kept clear inside a continuous forest.</desc>']
    add=out.append
    ink,cream,sea,orange,grass='#173632','#faf9f0','#266258','#b44924','#e0e7ce'
    def txt(x,y,s,size=17,col=ink,bold=False,align='start'):
        add(f'<text x="{x}" y="{y}" fill="{col}" font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{align}" font-family="Helvetica, Arial, sans-serif">{escape(s)}</text>')
    def line(points,color,width,dash='',fill='none'):
        d=' '.join(f'{a:.1f},{b:.1f}' for a,b in points)
        dot=f' stroke-dasharray="{dash}"' if dash else ''
        shape='polygon' if fill!='none' else 'polyline'
        add(f'<{shape} points="{d}" stroke="{color}" stroke-width="{width}" fill="{fill}" stroke-linejoin="round"{dot}/>')
    # A04 plan convention, rotated so the whole western reach can be read in one strip.
    def p(x,z,*a): return (40+.75*(S-z),214+.75*(x-W))
    def way(points,col,w,dash=''): line([p(*a) for a in points],col,.75*w,dash)
    add(f'<rect width="1280" height="850" fill="{cream}"/>')
    txt(40,41,'PORT ACCORD    /    LANDSCAPE    +    THE CUTTING',16,sea,True)
    txt(1240,41,'A05    /    STUDY    /    16 DEC 2026',16,sea,True,'end')
    txt(40,90,'The woods keep going',42,ink,True)
    txt(40,123,'Facing west from the country road. The lower deck looks over the trees and the road ends inside them.',20)
    txt(1140,105,'N',18,ink,True)
    line([(1163,99),(1234,99),(1221,92),(1234,99),(1221,106)],ink,2)
    add('<defs><clipPath id="crop"><rect x="40" y="150" width="1200" height="514"/></clipPath></defs>')
    add('<g clip-path="url(#crop)">')
    add(f'<rect x="40" y="150" width="1200" height="514" fill="{grass}"/>')
    for depth,col in [(0,'#a9c391'),(65,'#72a074'),(165,'#3d765e'),(290,'#285646')]:
        edge=[p(W+max(-35,reach(z,0)-depth),z) for z in range(S,N-1,-5)]
        line([(40,150)]+edge+[(1240,150)],col,1,fill=col)
    line([(40,214),(1240,214)],cream,1.4,'7 7')
    txt(53,186,'DISTANT CANOPY   /   SCENERY ONLY',15,cream,True)
    txt(1226,202,'WEST LIMIT',14,cream,True,'end')
    # A04 regrowth along the former lanes. Do not draw new asphalt across the barricade.
    way([(-10041,561),(-9918,558)],'#84ad75',36)
    way([(-10041,561),(-9918,558)],'#b1c881',12,'4 3')
    start,second=roads['east_west']['run'][:2]
    ux,uz=second[0]-start[0],second[1]-start[1]
    length=hypot(ux,uz)
    def road(d,y=0): return start[0]+(d*ux-y*uz)/length,start[1]+(d*uz+y*ux)/length
    pts=[road(88)]+roads['east_west']['run'][1:7]
    way(pts,cream,46)
    way(pts,'#455556',31)
    way(pts,grass,4)
    way([road(128),road(168)],'#455556',6)
    way([road(88,-18),road(88,18)],orange,6)
    way([road(450,-8),road(151,-8),road(145,-5),road(142,0),road(145,5),road(151,8),road(298,8)],'#efbf4e',2.8)
    way([(-9650,N),(-9650,S)],cream,19)
    way([(-9650,N),(-9650,S)],'#5e6560',10)
    for z in [N,S]: way([(-9650,z),(E,z)],'#5e6560',10)
    for name in ['lower','upper']:
        a,b,c,d,e,f,g=[p(*v) for v in cut[name]['path']]
        path='M%.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f'%(*a,*b,*c,*d,*e,*f,*g)
        for w,col in [(13,ink),(9,'#f5dec2' if name=='lower' else cream)]:
            add(f'<path d="{path}" fill="none" stroke="{col}" stroke-width="{w}"/>')
    way([(-9935,696),(-9930,696)],cream,7)
    for i,x,z in [(1,-9930,696),(2,-9852,558),(3,-9650,1080)]:
        a,b=p(x,z)
        add(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="13" fill="{orange}" stroke="{cream}" stroke-width="2"/>')
        txt(round(a),round(b)+5,str(i),15,cream,True,'middle')
    txt(564,265,'Walk up',16,cream,True)
    txt(364,571,'Country road',17,ink,True)
    txt(1062,621,'The Cutting',17,ink,True)
    line([(1045,616),(1008,616),(959,636),(785,636)],ink,1.3)
    line([(84,615),(84,623),(234,623),(234,615)],ink,2)
    txt(159,608,'200 m',16,ink,True,'middle')
    add('</g>')
    add(f'<rect y="664" width="1280" height="186" fill="{cream}"/>')
    for x,i,title,sub in [(40,1,'Lower deck','Keep the foot and both spans clear.'),(448,2,'Median crossing','Keep the sign and return lane visible.'),(856,3,'South approach','Carry the wood past the next field.')]:
        txt(x,710,str(i).zfill(2),18,orange,True)
        txt(x+38,710,title,21,ink,True)
        txt(x,742,sub,17)
    line([(40,778),(1240,778)],sea,1)
    txt(40,810,'1,600 × 600 m    /    country_south_west    /    X −100 to −95    ·    Z 0 to 15    /    Inclusive 100 m squares',17,sea,True)
    txt(40,834,'Proposed canopy depth and clearances. Roads and deck paths follow the region and item 557. No new paths or roads.',15)
    add('</svg>')
    (here/'west_forest.svg').write_text('\n'.join(out)+'\n')

def overview():
    """Scaled overview, showing the forest proposal only. Place names use the section register."""
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="1180" viewBox="0 0 1060 1180">',
           '<title>Port Accord and the forest beyond it</title>']
    add = out.append
    ink,paper,land,water = '#163832','#faf9f0','#e7ebd8','#4386a6'
    def label(x,y,text,n=16,align='middle',col=ink):
        add(f'<text x="{x}" y="{y}" font-size="{n}" text-anchor="{align}" fill="{col}" font-family="Helvetica, Arial, sans-serif" font-weight="bold">{escape(text)}</text>')
    def project(x,z,*_): return (530+(x+50)*.043,601+(z+50)*.043)
    def line(points,col,width,fill='none',dash=''):
        pairs = ' '.join('%.1f,%.1f'%project(*v) for v in points)
        style = f' stroke-dasharray="{dash}"' if dash else ''
        shape = 'polyline' if fill=='none' else 'polygon'
        add(f'<{shape} points="{pairs}" fill="{fill}" stroke="{col}" stroke-linejoin="round" stroke-width="{width}"{style}/>')
    add(f'<rect width="1060" height="1180" fill="{paper}"/>')
    label(40,53,'Port Accord    /    The forest perimeter',32,'start')
    label(1020,51,'A05    ·    PROPOSAL',17,'end')
    add(f'<rect x="40" y="91" width="980" height="1020" fill="{land}"/>')
    for depth,shade in [(0,'#a8c28e'),(110,'#739e73'),(240,'#3e765d'),(450,'#285646')]:
        for side in range(4):
            west_east = side%2==0
            a,b=(top-1400,bottom+1400) if west_east else (left-1300,right+1300)
            limit=[left,top,right,bottom][side]
            sign=1 if side<2 else -1
            def xy(t,d):
                across = limit+sign*d
                return (across,t) if west_east else (t,across)
            ps = [xy(t,reach(t,side)-depth) for t in range(a,b+1,65)]
            line([xy(a,-1300 if west_east else -1400)]+ps+[xy(b,-1300 if west_east else -1400)],shade,1,shade)
    for w in region['ways']:
        if w['kind']=='country': line(w['run'],'#909e88',1)
    for lake in region['waters']:
        for a,b in lake['cells']:
            x,y=project(a*100-50,b*100-50)
            add(f'<rect x="{x:.1f}" y="{y:.1f}" width="4.8" height="4.8" fill="{water}"/>')
    for stream in region['rivers']:
        path = list(stream['run'])
        if stream['name']=='main':
            path = [(-11350,-9700),(-10590,-9475)]+path+[(-2180,10900),(-2250,11750)]
        if stream['name']=='east': path = [(11250,-3360),(10550,-3510)]+path
        line(path,water,max(1.3,stream['width']*.073))
    for name in ('ring','east_west','north_south'):
        run = roads[name]['run']
        if name=='ring': run = run+run[:1]
        line(run,paper,6)
        line(run,ink,3)
    line([(left,top),(right,top),(right,bottom),(left,bottom),(left,top)],paper,1.8,dash='6 6')
    for town in ('Damhead','Oxgate','Stanehollow','Tolvermill'):
        boxes = sections['town_extents'][town.lower()]['squares']
        x,y = project(*(sum((q[i]+q[i+2])*50 for q in boxes)/len(boxes) for i in (0,1)))
        add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{ink}"/>')
        label(round(x),round(y)+22,town,16,'end' if town=='Stanehollow' else 'middle')
    for x,y,title,sz in [(483,556,'Port Accord',18),(458,188,'North arrivals',16),(203,664,'West stack',16),
                         (875,546,'East cut',16),(625,1016,'South cut',16)]:
        half=len(title)*sz*.29+6
        add(f'<rect x="{x-half}" y="{y-19}" width="{2*half}" height="26" rx="3" fill="{paper}"/>')
        label(x,y,title,sz)
    line([(W,N),(E,N),(E,S),(W,S),(W,N)],'#ecab48',3)
    label(41,1148,'NORTH UP    /    White dashes mark the map limit. Gold marks the west study.',16,'start')
    add(f'<path d="M898 1135v9h86v-9" stroke="{ink}" stroke-width="2" fill="none"/>')
    label(941,1131,'2 km',14)
    add('</svg>')
    (here/'region.svg').write_text('\n'.join(out)+'\n')

if __name__ == '__main__':
    check()
    perimeter()
    sheet()
    overview()
