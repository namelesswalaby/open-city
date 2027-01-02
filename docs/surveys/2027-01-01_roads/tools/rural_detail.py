
"""Supplementary geometry for the rural survey. All positions use x east, z south."""
import math
import json
import re
import struct
from collections import Counter, defaultdict
from itertools import combinations


def pcg(seed):
    # Assumed Godot PCG32 initialisation, unverified in this extract.
    mask = (1<<64)-1
    inc = 1442695040888963407*2+1
    state = ((inc+seed)*6364136223846793005+inc)&mask
    while True:
        x = ((state>>18)^state)>>27 & 0xffffffff
        rot = state>>59
        state = (state*6364136223846793005+inc)&mask
        yield ((x>>rot)|(x<<((-rot)&31)))&0xffffffff


def single(v):
    return struct.unpack('f',struct.pack('f',v))[0]


def draw(stream):
    exponent = next(stream)
    if not exponent:
        return 0
    mantissa = next(stream)|0x80000001
    return single(math.ldexp(single(mantissa),exponent.bit_length()-64))


def trees(s,land):
    # Model the first proposal in every applicable country square. For local
    # tree belts use the entire proposal sequence, with the within-entry gap.
    # No runtime ground, random engine, collision or clipping claims.
    active = s.country['lands_within']
    counts = Counter()
    for k,(label,plot) in land.items():
        if not s.inside(k,active['in']) or s.inside(k,active['out']):
            continue
        for rule in s.country['scatter']:
            if rule['kind']!='tree' or label not in rule.get('lands',[label]):
                continue
            where = rule.get('where',{})
            if 'height' in where and not s.band(s.terrain(k),where['height']):
                continue
            if 'patch' in where and where['patch']!=label:
                continue
            name = 'proposal_'+str(rule['seed'])
            counts[name] += 1
            sample(s,k,rule,name,1)
    for k,(name,t) in s.cells.items():
        if k in s.city:
            continue
        scene = s.definitions[name][1]
        if not isinstance(scene,str):
            continue
        more = re.search(r'^more = (.*)$',scene,re.M)
        if not more or '"scatter"' not in more[1]:
            continue
        try:
            rules = json.loads(more[1])['scatter']
        except (ValueError,KeyError):
            counts['skipped_scene']+=1
            continue
        for rule in rules:
            if rule.get('kind')!='tree':
                continue
            if name in ('sw_r_80_0','oxgate_edge_n1','oxgate_edge_s4','oxgate_edge_n4'):
                sample(s,k,rule,'proposed_row_tree',rule['count'],t)
    s.summary['tree_sample'] = counts


def sample(s,k,rule,name,count,turn=0):
    x,z = s.centre(k)
    seed = rule['seed']
    stream = pcg(k[0]*73856093 ^ k[1]*19349663 ^ seed*83492791)
    left,top,right,bottom = rule['area']
    chosen = []
    by_rule = 'where' in rule or 'lands' in rule
    for _ in range(count*6 if not by_rule else count):
        if len(chosen)>=count:
            break
        u = single(left+(right-left)*draw(stream))
        v = single(top+(bottom-top)*draw(stream))
        if by_rule:
            keep,high,yaw = [draw(stream) for _ in range(3)]
        if any(math.dist((u,v),pt)<rule['gap'] for pt in chosen):
            continue
        if not by_rule:
            high,yaw = draw(stream),draw(stream)
        chosen.append((u,v))
        dx,dz = s.rotate((u,v),turn)
        p = round(x+dx,3),round(z+dz,3)
        s.add_object(name,p,'seed '+str(seed),round(360*yaw,2),'PCG model before site tests')


def furniture(s):
    # Exact pair opportunities on straight, 100 m, open-land country segments.
    # _along starts on a 50 m multiple, with a later clearance check.
    marker = s.looks['country']['pieces'][0]
    count = 0
    for n,w in s.ways.items():
        if w['kind']!='country' or not n.startswith(('col_','row_')):
            continue
        for index,(a,b) in enumerate(s.pairwise(s.paths[n])):
            if math.dist(a,b)!=100 or not s.rural(a,b):
                continue
            if min(len(p) for p in w['run'][index:index+2])==3:
                continue
            p = s.mid(a,b)
            if any(len(s.graph[v])!=2 for v in (a,b)):
                continue
            reach = w['lanes']*1.75+s.looks['country']['shoulder']+marker['back']
            dx,dz = (b[1]-a[1])*reach/100,(a[0]-b[0])*reach/100
            u,v = (p[0]-dx,p[1]-dz),(p[0]+dx,p[1]+dz)
            s.emit('post_pair',u,'50 m station before clearance',v,name=n,status='inferred')
            count+=1
    s.summary['post_pairs_inferred'] = count
    for name in ('farm_town','quarry_town'):
        arms = s.summary[name+'_arms']
        p = s.paths[name+'_street_ew'][2]
        for heading,reach,degree in arms:
            # The matching approaches use the same street look and rank.
            s.emit('cross_approach',p,f'heading={heading} same look, rank, lanes',name=name)
    rings = [name for name in s.paths if name.startswith('roundabout')]
    for n,m in combinations(rings,2):
        a,b = s.paths[n][:-1],s.paths[m][:-1]
        if len(a)!=len(b):
            continue
        dx,dz = b[0][0]-a[0][0],b[0][1]-a[0][1]
        hits = sum(math.dist((p[0]+dx,p[1]+dz),q)<.01 for p,q in zip(a,b))
        s.emit('ring_copy',a[0],f'translation={dx},{dz} matches={hits}/{len(a)}',b[0],name=n+' '+m)


def road_checks(s):
    # Grid line chains, with separate treatment of the non-grid approach bends.
    sections = defaultdict(list)
    for name,pts in s.paths.items():
        if not name.startswith(('col_','row_')) or s.ways[name]['kind']!='country':
            continue
        axis = int(name.startswith('col_'))
        for a,b in s.pairwise(pts):
            if a[1-axis]==b[1-axis] and (a[1-axis]+50)%1600==0 and s.rural(a,b):
                sections[axis,a[1-axis]].append(sorted((a[axis],b[axis])))
    breaks = Counter()
    for (axis,coord),parts in sections.items():
        starts = sorted(parts)
        start,end = starts[0]
        for a,b in starts[1:]:
            if a>end:
                p,q = ((coord,end),(coord,a)) if axis else ((end,coord),(a,coord))
                breaks[round(a-end)] += 1
                s.emit('line_break',p,f'gap_m={a-end}',q,name='col' if axis else 'row')
            end = max(end,b)
    s.summary['grid_breaks_m'] = breaks
    # Short, displaced tees: exclude pairs where the transverse arms belong
    # to a landscape entrance instead of a section line. Check the whole graph.
    tees = []
    for p,adj in s.graph.items():
        if len(adj)!=3:
            continue
        for a,b in combinations(adj,2):
            if (s.angle(p,a)-s.angle(p,b))%360!=180:
                continue
            other = next(q for q in adj if q not in (a,b))
            if (s.angle(p,other)-s.angle(p,a))%180==90:
                tees.append((p,other,adj[other]))
    for (p,a,n),(q,b,m) in combinations(tees,2):
        if math.dist(p,q)>800 or s.angle(p,a)!=(s.angle(q,b)+180)%360:
            continue
        if (s.angle(p,q)-s.angle(p,a))%180!=90:
            continue
        if n.startswith(('row_','col_')) and m.startswith(('row_','col_')):
            s.emit('section_jog',p,f'offset_m={math.dist(p,q)}',q,name=n+' '+m)
    # For each 400 m window match, report signed lobes. A full wiggle has
    # at least two opposite lobes of 3 m each, unlike a single arc.
    profiles = []
    for row in s.rows:
        if row[1]!='bend_copy':
            continue
        h = json.loads(row[-1].split('profile_m=')[-1])
        if min(h)<=-3 and max(h)>=3:
            profiles.append(row[0])
    s.summary['matched_wiggles'] = profiles
    # Junction copies of the 100 m raster, centred on actual road intersections.
    raster = defaultdict(set)
    for (a,b),name in s.edges.items():
        if math.dist(a,b)==100 and all((v+50)%100==0 for v in a+b):
            for u,v in ((a,b),(b,a)):
                raster[u].add((v[0]-u[0],v[1]-u[1]))
    for p,arms in raster.items():
        if len(arms)<3 or s.square(p) in s.city:
            continue
        tiles = {(i,j):raster.get((p[0]+100*i,p[1]+100*j),set())
                 for i in range(-2,3) for j in range(-2,3)}
        occupied = {k for k,v in tiles.items() if v}
        if len(occupied)<2:
            continue
        slots = list(tiles)
        for axis in (0,1):
            for shift in (0,1):
                pairs = []
                for k in slots:
                    target = list(k)
                    target[axis] = k[axis]+1 if shift else -k[axis]
                    target = tuple(target)
                    if target!=k and target in tiles:
                        pairs.append((k,target))
                def score(subset):
                    n = sum(a in subset for a,b in pairs)
                    return sum(a in subset and b in subset for a,b in pairs)/n if n else 0
                value = score(occupied)
                baseline = sum(score(set(s.rng.sample(slots,len(occupied)))) for _ in range(39))/39
                s.emit('street_pattern',p,f'axis={axis} shift_cells={shift} occupied={len(occupied)} match={value:.3f} shuffle={baseline:.3f}')


def local_checks(s):
    road = [p for p in s.paths['col_5_1'] if -7750<=p[1]<=-6050]
    axis = (road[0][1]+road[-1][1])/2
    pairs = list(zip(road[:len(road)//2],reversed(road)))
    matched = sum(a[0]==b[0] and a[1]+b[1]==2*axis for a,b in pairs)
    for a,b in pairs:
        s.emit('shore_mirror',a,f'axis_z={axis} offset_m={a[0]-road[0][0]:.1f} match={a[0]==b[0]}',
               b,3,name='col_5_1')
    s.summary['shore_mirror'] = dict(matched=matched,pairs=len(pairs),
        offset=max(p[0] for p in road)-road[0][0],axis_z=axis)
    # A half turn through the centre of the Lake Fields ring exchanges
    # the two row approaches. Include the incoming straight section.
    centre = (4051,-3250)
    a,b = s.paths['row_-2_2'][-6:],s.paths['row_-2_2_east'][:6][::-1]
    for p,q in zip(a,b):
        error = math.dist(s.mid(p,q),centre)
        s.emit('exit_mirror',p,f'halfturn_error_m={2*error:.2f}',q,2,name='lake_fields')
    # Explicit group geometry in the co-op: two facing racks of greenhouses.
    for x in (-3300,-3200):
        for z in (5578,5600,5622):
            s.emit('greenhouse',(x,z),'48.2 x 10.2 m roof frame, pitch 22 m',name='make_sw_rural')
    for x in (-3326,-3318,-3310):
        s.emit('charger',(x,5531.5),'8 m pitch',name='make_sw_rural')
    # The original 4x4 villages are deliberately fully occupied. Compare
    # component classes, using a shuffle that preserves the four corner lots.
    for code,name,p in [('q','Stanehollow',(7150,5450)),('f','Oxgate',(-6850,6750))]:
        items = [(s.centre(k),s.cells[k]) for k,d in s.districts.items() if d==code and k in s.cells]
        corners = [(a,v) for a,v in items if abs(a[0]-p[0])==abs(a[1]-p[1])==150]
        for a,v in corners:
            s.emit('corner_lot',a,f'{v[0]} turn={v[1]}',severity=4,name=name)
        # Random placement of four identical lots in 16 gives 1/C(16,4).
        s.summary[name+'_corner_probability'] = 1/math.comb(len(items),len(corners))
    # Compare the layer of marked land to the location of the map seam.
    for x in (550,3050,5050,9050):
        s.emit('land_switch',(x,-50),'north active, south disabled by lands_within',name='country')
    # Segments over the 100 m map sides are captured separately from named ways.
    # Preserve the source tags for audits of the composite network.
    for (a,b),name in s.edges.items():
        if s.rural(a,b):
            s.emit('road_edge',a,f'length_m={math.dist(a,b):.3f}',b,name=name)

