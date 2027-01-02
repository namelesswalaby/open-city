"""Run from survey folder with python3 tools/rural_symmetry.py. Coordinates in metres."""
import csv
import json
import math
import random
import re
import statistics as stats
from collections import Counter, defaultdict
from itertools import combinations, groupby
from pathlib import Path

src = Path('../src')
blocks = src / 'mods/base/blocks'
data = json.loads((src / 'region.json').read_text())
country = data['country']
looks = json.loads((src / 'mods/base/ways/ways_look.json').read_text())
ways = {w['name']: w for w in data['ways']}
west, north, east, south = data['extent']
height = data['heights']
ox, oz = height['origin']
water = {tuple(k): w['level'] for w in data['waters'] for k in w['cells']}
out = Path('out/rural_symmetry')
points, lines, rows = [], [], []
summary = {}
rng = random.Random(501)


def grid(g):
    x, z = g['origin']
    for j, row in enumerate(g['rows']):
        for i, label in enumerate(row):
            if label in g.get('legend', data['legend']):
                yield (i+x, j+z), label, int(g.get('turns', ['0'*len(row)]*len(g['rows']))[j][i])


districts = {k: c for k,c,t in grid(data['districts'])}
cells = {k: (data['legend'][c].split(':')[-1], t) for k,c,t in grid(data['grid'])}
cells.update({tuple(c['at']): (c['block'].split(':')[-1], c.get('turn',0)) for c in data['cells']})
core = {k for k,c in districts.items() if c in 'dcnoesimqftu'}
city = {k for k,c in districts.items() if c in 'dcnoesi'}
area = ((east-west+1)*(south-north+1)-len(core))*10000
summary['area_m2'] = area


def centre(k):
    return k[0]*100, k[1]*100


def corner(k):
    return k[0]*100-50, k[1]*100-50


def square(p):
    return tuple(math.floor((v+50)/100) for v in p)


def flight(p, name=''):
    x,z = p
    return (name.startswith(('west_ox','walabys','circle','omni_mart','Road Stop','West Ox','roundabout_east_end')) or
            any(ways.get(n,{}).get('kind')=='ramp' for n in name.split()) or
            (x < -8550 and 6100 < z < 9800) or math.dist(p,(327,4750)) < 150 or
            math.dist(p,(-250,-450)) < 165 or math.dist(p,(1050,-450)) < 220)


def emit(fid,p,detail='',q=None,severity=1,status='measured',name=''):
    scope = 'in_flight' if flight(p,name) else 'core_comparison' if square(p) in core else 'rural'
    if fid in ('straight','junction','junction_gap','parallel_gap','line_break','bend_copy','post_pair') and scope=='core_comparison':
        scope = 'rural'
    if fid=='group_copy' and 'walabys' in detail:
        scope = 'in_flight'
    if scope == 'in_flight':
        severity = 1
    if fid=='symmetry' and name=='Oxgate edge':
        severity = 2
    if fid=='field' and 'shape=2x2' in detail:
        severity = 3
    if fid=='copy' and name=='branches_w1_flank':
        severity = 4
    if fid.startswith(('proposal_', 'proposed_')):
        status = 'inferred'
    key = len(rows)+1
    rows.append((key,fid,status,scope,severity,*p,*(q or ('','')),name,detail))
    item = dict(row=key,id=fid,severity=severity,scope=scope,status=status)
    if q is None:
        points.append(dict(item,x=p[0],z=p[1]))
    else:
        lines.append(dict(item,a=p,b=q))


def dist(p,a,b):
    dx,dz = b[0]-a[0],b[1]-a[1]
    t = max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/(dx*dx+dz*dz)))
    return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dz)


def angle(a,b):
    return math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%360


def mid(a,b):
    return ((a[0]+b[0])/2,(a[1]+b[1])/2)


def rural(a,b):
    x,z = mid(a,b)
    # A shared boundary belongs to the countryside if either side is outside.
    return any(square((x+dx,z+dz)) not in core for dx in (-.001,.001) for dz in (-.001,.001))


def stats_of(values):
    return dict(n=len(values),min=min(values),median=stats.median(values),mean=round(stats.mean(values),3),
                max=max(values),bins=Counter(str(int(v//100)*100) for v in values))


def pairwise(seq):
    return zip(seq,seq[1:])


edges, graph, paths, definitions = {}, defaultdict(dict), {}, {}
buckets = defaultdict(list)


def join(a,b,name):
    if a != b:
        edges[tuple(sorted((a,b)))] = name
        graph[a][b] = graph[b][a] = name


def snapped(p):
    pos = tuple(p[:2])
    k = square(pos)
    c = corner(k)
    if math.dist(pos,c)<=1 and (len(p)==2 or abs(p[2]-height['rows'][k[1]-oz][k[0]-ox])<=.05):
        return c
    x,z = map(math.floor,pos)
    for i in range(x-1,x+2):
        for j in range(z-1,z+2):
            for pt in buckets[i,j]:
                if math.dist(pos,pt)<=1:
                    return pt
    buckets[x,z].append(pos)
    return pos


def roads():
    for name in sorted({n for n,t in cells.values()}):
        path = blocks / (name+'.tscn')
        if path.exists():
            scene = path.read_text()
            settings = re.search(r'^more = (.*)$',scene,re.M)
            definitions[name] = (not settings or not re.search(r'"roads"\s*:\s*false',settings[1]),scene)
        else:
            obj = json.loads((blocks / (name+'.json')).read_text())
            definitions[name] = (obj.get('roads',True),obj)
    for (i,j),(name,t) in cells.items():
        if definitions[name][0]:
            ring = [corner(k) for k in ((i,j),(i+1,j),(i+1,j+1),(i,j+1),(i,j))]
            for a,b in pairwise(ring):
                join(a,b,'street')
    for kind in ('roads','main_roads'):
        for run in data[kind]:
            if isinstance(run,dict):
                run = run['run']
            for a,b in pairwise(run):
                i,j = a
                dx,dz = [(v>u)-(v<u) for u,v in zip(a,b)]
                assert not dx*dz
                while (i,j)!=tuple(b):
                    join(corner((i,j)),corner((i+dx,j+dz)),kind)
                    i,j = i+dx,j+dz
    for name,w in ways.items():
        pts = [snapped(p) for p in w['run']]
        if w.get('closed'):
            pts.append(pts[0])
        paths[name] = pts
        for a,b in pairwise(pts):
            join(a,b,name)
    summary['edges'] = Counter(ways.get(n,{}).get('kind',n) for n in edges.values())
    lengths, runs, sections = Counter(), [], defaultdict(set)
    for name,w in ways.items():
        if w['kind']!='country':
            continue
        pts = paths[name]
        start = None
        for end,(a,b) in enumerate(pairwise(pts),1):
            if not rural(a,b):
                start = None
                continue
            heading = round(angle(a,b),7)
            length = math.dist(a,b)
            lengths['total'] += length
            if a[0]==b[0] or a[1]==b[1]:
                lengths['axis'] += length
                if name.startswith(('col_','row_')):
                    axis = int(a[0]==b[0])
                    sections[axis,a[1-axis]].update(range(int(min(a[axis],b[axis])),int(max(a[axis],b[axis]))))
            if start is None:
                start = a
            if end==len(pts)-1 or not rural(b,pts[end+1]) or round(angle(b,pts[end+1]),7)!=heading:
                length = math.dist(start,b)
                runs.append(length)
                emit('straight',start,f'm={length:.3f} heading={heading}',b,2 if length>=4800 else 1,name=name)
                start = None
    summary['country_m'] = lengths
    summary['axis_percent'] = 100*lengths['axis']/lengths['total']
    summary['long_runs'] = sum(v>=4800 for v in runs)
    summary['straight_m'] = stats_of(runs)
    gaps = Counter()
    for axis in (0,1):
        tracks = defaultdict(list)
        for (d,coord),spans in sections.items():
            if d==axis and (coord+50)%1600==0:
                for m in spans:
                    tracks[m].append(coord)
        strips = defaultdict(list)
        for m,coords in tracks.items():
            for a,b in pairwise(sorted(coords)):
                strips[a,b].append(m)
        for (a,b),along in strips.items():
            for _,group in groupby(enumerate(sorted(along)),lambda pair:pair[1]-pair[0]):
                strip = [v for i,v in group]
                m = (strip[0]+strip[-1]+1)/2
                p,q = ((a,m),(b,m)) if axis else ((m,a),(m,b))
                gaps[b-a] += len(strip)
                emit('parallel_gap',p,f'gap_m={b-a} overlap_m={len(strip)}',q)
    summary['spacing_overlap_m'] = gaps
    summary['spacing_histogram'] = Counter(r[10].split()[0] for r in rows if r[1]=='parallel_gap')
    summary['spacing_1600_fraction'] = gaps[1600]/sum(gaps.values())
    junctions()
    bends()


def junctions():
    nodes = {p for p,adj in graph.items() if len(adj)>=3}
    counts, gaps, angles, jogs = Counter(), [], [], []
    visited = set()
    for p in sorted(nodes):
        adjacent = graph[p]
        if not any(rural(p,q) for q in adjacent):
            continue
        bearings = sorted(angle(p,q) for q in adjacent)
        gaps_deg = [(b-a)%360 for a,b in zip(bearings,bearings[1:]+bearings[:1])]
        exact = gaps_deg==[90]*4
        counts[len(adjacent)] += 1
        counts['exact4'] += exact
        section = any(n.startswith(('row_','col_')) for n in adjacent.values())
        if section:
            counts['section4'] += len(adjacent)==4
            counts['section90'] += exact
        angles.extend(gaps_deg)
        names = sorted(set(adjacent.values()))
        emit('junction',p,f'degree={len(adjacent)} angles_deg={gaps_deg} exact4={exact}',name=' '.join(names))
        for q in adjacent:
            a,b = p,q
            length = math.dist(a,b)
            while len(graph[b])==2:
                c = next(v for v in graph[b] if v!=a)
                length += math.dist(b,c)
                a,b = b,c
            if b not in nodes or (b,p) in visited or p==b or not any(rural(b,v) for v in graph[b]):
                continue
            visited.add((p,b))
            gaps.append(length)
            emit('junction_gap',p,f'path_m={length:.3f}',b)
            if length>800 or len(adjacent)!=3 or len(graph[b])!=3:
                continue
            # Paired tees with opposite branches, a common straight carrier and an offset.
            axis = angle(p,q)
            if abs(length-math.dist(p,b))>0.001:
                continue
            def branch(u):
                directions = [(angle(u,v)-axis)%360 for v in graph[u]]
                if 0 in directions and 180 in directions:
                    return next(d for d in directions if d not in (0,180))
            d,e = branch(p),branch(b)
            if d is not None and e is not None and abs(d-e)==180:
                jogs.append(length)
                emit('offset_tees',p,f'offset_m={length:.2f} section={section}',b)
    summary['junctions'] = counts
    summary['exact_gap_1600'] = sum(abs(x-1600)<1e-6 for x in gaps)
    summary['right_angles'] = sum(a==90 for a in angles)
    summary['angles_total'] = len(angles)
    summary['four_way_rural'] = Counter('exact' if 'exact4=True' in row[-1] else 'other'
                                       for row in rows if row[1]=='junction' and row[3]=='rural' and 'degree=4 ' in row[-1])
    summary['junction_spacing'] = stats_of(gaps)
    summary['angles_deg_10'] = Counter(int(a//10)*10 for a in angles)
    summary['offset_tees'] = jogs
    for name,pts in paths.items():
        if name.startswith('roundabout'):
            x,z = map(stats.mean,zip(*pts[:-1]))
            mouths = [p for p in pts[:-1] if len(graph[p])>=3]
            directions = sorted(round(angle((x,z),p),1) for p in mouths)
            emit('roundabout',(x,z),f'mouths={directions} radius_m={stats.mean(math.dist((x,z),p) for p in pts[:-1]):.2f}',
                 name=name,status='measured')
            for p in mouths:
                emit('mouth',p,','.join(sorted(set(graph[p].values()))),name=name)
    emit('exit_pair',(9550,-436.9),'same 16 vertices translated 130 m',(9550,-306.9),name='roundabout_east_end_north')


def bends():
    # Signed chord-normal profiles over consecutive 400 m windows, sampled every 20 m.
    profiles = defaultdict(list)
    for name,pts in paths.items():
        if ways[name]['kind'] not in ('country','main_street','dirt_track'):
            continue
        track = [pts[0]]
        remainder = 20
        for a,b in pairwise(pts):
            while math.dist(a,b)>=remainder:
                t = remainder/math.dist(a,b)
                a = tuple(x+(y-x)*t for x,y in zip(a,b))
                track.append(a)
                remainder = 20
            remainder -= math.dist(a,b)
        for i in range(len(track)-20):
            profile = track[i:i+21]
            a,b = profile[0],profile[-1]
            if not rural(a,b) or math.dist(a,b)<100:
                continue
            dx,dz = b[0]-a[0],b[1]-a[1]
            h = [(dx*(z-a[1])-dz*(x-a[0]))/math.dist(a,b) for x,z in profile]
            if max(map(abs,h))<3:
                continue
            key = tuple(round(v) for v in h)
            options = [key,tuple(-v for v in key),key[::-1],tuple(-v for v in key[::-1])]
            profiles[min(options)].append((name,a,b,options.index(min(options)),h))
    count = Counter()
    for group in profiles.values():
        for (n,a,b,t,h),(m,c,d,u,g) in combinations(group,2):
            if math.dist(mid(a,b),mid(c,d))<400:
                continue
            form = t^u
            count[form] += 1
            emit('bend_copy',a,f'other={c} form={form} amplitude_m={max(map(abs,h)):.2f} profile_m={list(map(round,h))}',b,2,name=n+' '+m)
    summary['bend_matches'] = count
    summary['bend_windows'] = sum(map(len,profiles.values()))
    summary['bend_distinct'] = len(profiles)
    # Repeat the test on full 400 m profiles with at least two alternating
    # peaks. This separates wiggles from simple rounded corners.
    for group in profiles.values():
        for name,a,b,t,h in group:
            peaks = []
            for i in range(1,len(h)-1):
                if abs(h[i])>=3 and abs(h[i])>=max(abs(h[i-1]),abs(h[i+1])):
                    if not peaks or peaks[-1][1]*h[i]<0:
                        peaks.append((20*i,h[i]))
                    elif abs(h[i])>abs(peaks[-1][1]):
                        peaks[-1] = (20*i,h[i])
            if len(peaks)>=2:
                emit('wiggle',a,f'peaks_m={peaks} halfwaves_m={[v[0]-u[0] for u,v in pairwise(peaks)]}',b,name=name)


# The hash and the patch lobes follow core/land.gd. Cache the geometry, never the result
# of a height or water test. Square centres and corners use different origins.
def unit(i,j,c):
    v = (i*73856093 ^ j*19349663 ^ c*83492791) & 0xffffffff
    for _ in range(2):
        v = ((v>>16)^v)*0x45d9f3b & 0xffffffff
    return ((v>>16)^v)/4294967296


def inside(k,boxes):
    return any(a<=k[0]<=b and c<=k[1]<=d for a,c,b,d in boxes)


def band(v,b):
    if v<(b[0]+b[1])/2:
        return False
    return len(b)==2 or v<=(b[2]+b[3])/2


def terrain(k):
    i,j = k[0]-ox,k[1]-oz
    r,s = height['rows'][j:j+2]
    return math.floor((r[i]+r[i+1]+s[i]+s[i+1])*1000+.5)/4000


def bare_cells():
    result = set()
    for e in data['earthworks']:
        if not e.get('bare') or not e.get('levels'):
            continue
        poly = [tuple(p[:2]) for p in e['levels'][0]['line']]
        xs,zs = zip(*poly)
        for j in range(math.ceil(min(zs)/100),math.floor(max(zs)/100)+1):
            z = j*100
            cuts = sorted(a+(b-a)*(z-c)/(d-c) for (a,c),(b,d) in pairwise(poly+poly[:1])
                          if (c>z)!=(d>z))
            for a,b in zip(cuts[::2],cuts[1::2]):
                result.update((i,j) for i in range(math.ceil(a/100),math.ceil(b/100)))
    return result


def patch_lobes(name,rule):
    step = rule['every']
    channel = (country['seed']*1000+rule['seed'])*16
    left,right = rule['across']
    lobes = defaultdict(list)
    for i in range(west*100//step-1,east*100//step+2):
        for j in range(north*100//step-1,south*100//step+2):
            if unit(i,j,channel)>=rule['chance']:
                continue
            x,z = [(v+.25+.5*unit(i,j,channel+n))*step for n,v in enumerate((i,j),1)]
            radius = (left+(right-left)*unit(i,j,channel+3))/2
            for l in range(rule['lobes']):
                s = channel+3*l
                cx,cz,r = x,z,radius
                if l:
                    cx += .6*r*(2*unit(i,j,s+1)-1)
                    cz += .6*r*(2*unit(i,j,s+2)-1)
                    r *= .5+.3*unit(i,j,s+3)
                for u in range(i-1,i+2):
                    for v in range(j-1,j+2):
                        lobes[u,v].append((cx,cz,r-rule['edge']/2,(x,z)))
    return lobes


def field_id(k,e,c):
    i,j = k
    for w in e.get('fields_within',[]):
        if not inside(k,w['squares']):
            continue
        a,b = w['squares'][0][:2]
        size = w['every']
        u,v = (i-a)//size,(j-b)//size
        layout = int(unit(u,v,c+7)*len(w['layouts']))
        turn = int(unit(u,v,c+8)*8)
        for x,z,width,depth in w['layouts'][layout]:
            if turn&4:
                x,z,width,depth = z,x,depth,width
            x = a+u*size+(size-x-width if turn&1 else x)
            z = b+v*size+(size-z-depth if turn&2 else z)
            if x<=i<x+width and z<=j<z+depth:
                return ('laid',x,z,layout,turn)
        return None
    n = 2*e['plot']
    a,b = i//n,j//n
    if unit(a,b,c+1)<e['join']:
        return ('joined',a,b) if unit(a,b,c+2)<e['share'] else None
    a,b = i//e['plot'],j//e['plot']
    return ('plot',a,b) if unit(a,b,c+4)<e['share'] else None


def land():
    rules = country['lands_within']
    bare = bare_cells()
    lobes = {n:patch_lobes(n,r) for n,r in country['patches'].items()}
    mask = {(i,j) for i in range(west,east+1) for j in range(north,south+1) if (i,j) not in cells}
    land_at, fields, woods = {}, defaultdict(set), defaultdict(set)
    entries = [e for e in country['scatter'] if e['kind']=='land']
    for k in sorted(mask):
        p = centre(k)
        h = terrain(k)
        label,plot = 'rough',None
        if k in bare:
            label = 'earthwork'
        elif inside(k,rules['in']) and not inside(k,rules['out']):
            if h<water.get(k,0)+.3:
                label = 'water'
            else:
                for e in entries:
                    if not band(h,e['where']['height']):
                        continue
                    name = e['name']
                    if name in lobes:
                        step = country['patches'][name]['every']
                        candidates = lobes[name][p[0]//step,p[1]//step]
                        hits = [(r-math.hypot(p[0]-x,p[1]-z),origin) for x,z,r,origin in candidates]
                        if not hits or max(hits)[0]<0:
                            continue
                        woods[name,max(hits)[1]].add(k)
                    if name=='field':
                        plot = field_id(k,e,(country['seed']*1000+e['seed'])*16)
                        if not plot:
                            continue
                        fields[plot].add(k)
                    label = name
                    break
        land_at[k] = label,plot
        if label in ('wood','forest','field','meadow','moor'):
            emit('land_cell',p,f'height_m={h} plot={plot}',name=label)
    summary['land'] = Counter(v[0] for v in land_at.values())
    summary['open_cells'] = len(mask)
    summary['fields'] = Counter()
    summary['field_shapes'] = Counter()
    summary['field_hectares'] = Counter()
    summary['field_rural_shapes'] = Counter()
    summary['layouts'] = Counter()
    for key,group in fields.items():
        xs,zs = zip(*group)
        w,d = max(xs)-min(xs)+1,max(zs)-min(zs)+1
        p = (100*stats.mean(xs),100*stats.mean(zs))
        shape = f'{w}x{d}' if len(group)==w*d else 'clipped'
        summary['fields'][key[0]] += 1
        summary['field_shapes'][shape] += 1
        summary['field_hectares'][len(group)] += 1
        if square(p) not in core and not flight(p):
            summary['field_rural_shapes'][shape] += 1
        if key[0]=='laid':
            summary['layouts'][str(key[3:])] += 1
        add_object('field',p,str(key),None,f'ha={len(group)} box_m={w*100}x{d*100} shape={shape}')
    for (name,p),group in woods.items():
        add_object(name,p,name,None,f'winning_cells={len(group)}')
    hedges(land_at)
    support = {k for k in mask if inside(k,rules['in']) and not inside(k,rules['out']) and k not in core}
    for label in ('wood','forest','field'):
        occupied = {k for k,v in land_at.items() if v[0]==label}
        correlation(label,occupied,mask)
        correlation(label+'_active',occupied,support)
    summary['active_m2'] = len(support)*10000
    summary['field_cells_active'] = sum(land_at[k][0]=='field' for k in support)
    summary['land_enabled'] = sum(inside(k,rules['in']) and not inside(k,rules['out']) for k in mask)
    return land_at


def hedges(land_at):
    # A selected edge is an exact rule outcome. Individual slots are pre-hole,
    # pre-gate candidates. The final water, height and way tests run per piece.
    counts = Counter()
    for k,(here,plot) in land_at.items():
        if here not in ('field','meadow','rough','wood','forest','moor','earthwork'):
            continue
        for side,other in enumerate(((k[0]-1,k[1]),(k[0],k[1]-1))):
            if other not in land_at:
                continue
            there,other_plot = land_at[other]
            if there=='water' or (here==there and plot and plot==other_plot):
                continue
            if not {'field','meadow'} & {here,there}:
                continue
            a = corner(k)
            b = (a[0]+100*side,a[1]+100*(1-side))
            if here=='field' or there=='field':
                emit('field_edge',a,f'{here}/{there} {plot}/{other_plot}',b)
                counts['field_edge'] += 1
            for rule in country['scatter']:
                if rule['kind']!='hedge':
                    continue
                s = rule
                for w in rule.get('within',[]):
                    if inside(k,w['squares']):
                        s = dict(rule,**w)
                if unit(*k,(country['seed']*1000+s['seed'])*16+side)>=s['share']:
                    continue
                name = s['thing'].split(':')[-1]
                counts[name] += 1
                p = mid(a,b)
                h = terrain(k)
                eligible = band(h,s['where'].get('height',[-1000,-1000]))
                pitch = s['every']
                first = (a[0]+side*pitch/2,a[1]+(1-side)*pitch/2)
                last = (b[0]-side*pitch/2,b[1]-(1-side)*pitch/2)
                emit('hedge_edge',a,f'pitch_m={pitch} centre_height_band={eligible} first={first} last={last} slots={int(100/pitch)}',b,name=name)
                if eligible:
                    add_object(name+'_edge',p,name,90*(1-side),'height screen at cell centre only')
    summary['edges_selected'] = counts


def correlation(label,occupied,mask):
    # Binary Pearson r, with both cells in the same support, not a count of pairs.
    table = {}
    for lag in (1,2,3,4,5,6,8,10,16,32):
        for dx,dz in ((lag,0),(0,lag)):
            n=a=b=both=0
            for i,j in mask:
                target = i+dx,j+dz
                if target not in mask:
                    continue
                n+=1
                hit,other = (i,j) in occupied,target in occupied
                a+=hit
                b+=other
                both+=hit and other
            den = math.sqrt(a*b*(n-a)*(n-b))
            table[f'{dx*100},{dz*100}'] = round((both*n-a*b)/den,4) if den else None
    summary['r_'+label] = table


county_mask = {(x,z) for x in range(west,east+1) for z in range(north,south+1) if (x,z) not in core}
objects = defaultdict(list)
road_bins = defaultdict(list)


def add_object(name,p,source,turn,details=''):
    objects[name].append((p,source,turn,details))


def road_distance(p):
    # Search complete 1 km bins until the unsearched area cannot beat the nearest edge.
    x,z = math.floor(p[0]/1000),math.floor(p[1]/1000)
    nearest = (math.inf,'')
    for r in range(25):
        for i in range(x-r,x+r+1):
            for j in range(z-r,z+r+1):
                if max(abs(i-x),abs(j-z))!=r:
                    continue
                for a,b,name in road_bins[i,j]:
                    nearest = min(nearest,(dist(p,a,b),name))
        if nearest[0]<=1000*r:
            break
    return nearest


def nearest_distances(pts):
    order = sorted(range(len(pts)),key=pts.__getitem__)
    distances = [math.inf]*len(pts)
    for i,idx in enumerate(order):
        p = pts[idx]
        for direction in (-1,1):
            j = i+direction
            while 0<=j<len(order):
                q = pts[order[j]]
                if abs(q[0]-p[0])>distances[idx]:
                    break
                distances[idx] = min(distances[idx],math.dist(p,q))
                j+=direction
    return distances


def measures():
    for (a,b),name in edges.items():
        for i in range(math.floor(a[0]/1000),math.floor(b[0]/1000)+1):
            for j in range(math.floor(min(a[1],b[1])/1000),math.floor(max(a[1],b[1])/1000)+1):
                road_bins[i,j].append((a,b,name))
    for name,items in objects.items():
        pts = [p for p,_,_,_ in items]
        # An x-sorted sweep stops once the horizontal distance alone beats the best.
        distances = nearest_distances(pts)
        setbacks,offsets,turns = [],Counter(),Counter()
        rural_indices = []
        for index,(p,source,turn,detail) in enumerate(items):
            setback,road = road_distance(p)
            if square(p) not in core and not flight(p,source):
                rural_indices.append(index)
            setbacks.append(setback)
            offset = tuple(round((v+50)%100-50,3) for v in p)
            offsets[str(offset)]+=1
            turns[str(turn)]+=1
            nn = distances[index]
            emit(name,p,f'nn_m={nn:.3f} road_m={setback:.3f} road={road} offset={offset} yaw={turn} {detail}',
                 name=source,severity=3 if name=='barn' else 1)
        result = dict(setback=stats_of(setbacks),turns=turns,offsets=offsets.most_common(5))
        if len(pts)>1:
            result['nn'] = stats_of(distances)
            result['CE_county'] = round(2*stats.mean(distances)*math.sqrt(len(pts)/area),4)
        summary['objects_'+name] = result
        rural_pts = [pts[i] for i in rural_indices]
        if rural_pts:
            result['rural_n'] = len(rural_pts)
            result['rural_setback'] = stats_of([setbacks[i] for i in rural_indices])
            if len(rural_pts)>1:
                nn = nearest_distances(rural_pts)
                result['rural_nn'] = stats_of(nn)
                result['rural_CE'] = round(2*stats.mean(nn)*math.sqrt(len(nn)/area),4)
                if name in ('field','wood','forest','hedge_edge','dry_wall_edge','fencerow_edge'):
                    result['active_CE'] = round(2*stats.mean(nn)*math.sqrt(len(nn)/summary['active_m2']),4)
            if name not in ('field','wood','forest'):
                correlation(name,{square(p) for p in rural_pts},county_mask)


def rotate(p,t):
    x,z = p
    for _ in range(t):
        x,z = -z,x
    return x,z


def buildings():
    copies = defaultdict(list)
    neighbours = defaultdict(list)
    for k,(name,t) in sorted(cells.items()):
        if k in city:
            continue
        p = centre(k)
        local = [cells.get((k[0]+dx,k[1]+dz),('-',0)) for dx,dz in ((0,-1),(1,0),(0,1),(-1,0))]
        copies[name,t].append(p)
        neighbours[name,t,tuple(local)].append(p)
        emit('block',p,f'turn={t} neighbours_NESW={local}',name=name)
        scene = definitions[name][1]
        if isinstance(scene,dict):
            for item in scene.get('buildings',[]):
                x,y,z = item['pos']
                x,z = rotate((x,z),t)
                add_object('json_building',(p[0]+x,p[1]+z),name,90*t,item.get('id',''))
            continue
        for node in re.split(r'(?=^\[node )',scene,flags=re.M):
            tag = re.search(r'^\[node name="([^"]+)"[^\n]*? parent="([^"]+)"',node)
            tr = re.search(r'transform = Transform3D\(([^)]*)\)',node)
            if not tag or not tr:
                continue
            label,parent = tag.groups()
            if parent not in ('Buildings','Paint','Lamps','Walls','Fences'):
                continue
            vals = list(map(float,tr[1].split(',')))
            x,z = rotate((vals[9],vals[11]),t)
            pt = round(p[0]+x,3),round(p[1]+z,3)
            yaw = round((math.degrees(math.atan2(vals[2],vals[0]))+90*t)%360,2)
            model = re.search(r'instance=ExtResource\("([^"]+)"\)',node)
            model = model[1] if model else ''
            if label.startswith('Drive') and parent=='Paint':
                kind = 'drive'
            elif 'mailbox' in model:
                kind = 'mail'
            elif 'farmhouse' in model or label=='Farmhouse':
                kind = 'farmhouse' if label in ('House','Farmhouse') else 'farmhouse_model'
            elif 'barn' in model or label in ('Barn','FieldBarn'):
                kind = 'elevator' if 'elevator' in model else 'barn'
            elif 'silo' in model:
                kind = 'silo'
            elif 'farm_stand' in model:
                kind = 'farm_stand'
            elif label.startswith('Cottage') and name=='stone_row':
                kind = 'cottage'
            elif label=='LampStreet':
                kind = 'front_lamp'
            elif name.startswith('oxgate_row_') and parent=='Buildings' and label.startswith('House'):
                kind = 'market_house'
            elif parent in ('Walls','Fences') and name in ('stone_farm','walled_field','oxgate_paddock','stone_row'):
                kind = 'wall_piece'
            else:
                continue
            add_object(kind,pt,name,yaw,f'{label} asset={model}')
            if kind=='farmhouse':
                add_object('farm',p,name,t*90,'farmstead square')
            if kind=='drive':
                size = re.search(r'size = Vector2\(([^)]*)\)',node)
                if size:
                    w,d = map(float,size[1].split(','))
                    axis = (yaw+90*int(d>w))%180
                    objects[kind][-1] = (pt,name,axis,f'{label} axis of painted rectangle')
                    offset = (w/2,0) if w>d else (0,d/2)
                    rad = math.radians(yaw)
                    dx = math.cos(rad)*offset[0]-math.sin(rad)*offset[1]
                    dz = math.sin(rad)*offset[0]+math.cos(rad)*offset[1]
                    emit('drive_axis',(round(pt[0]-dx,3),round(pt[1]-dz,3)),f'width_m={min(w,d)}',
                         (round(pt[0]+dx,3),round(pt[1]+dz,3)),name=name)
        for raw in re.findall(r'"kind"\s*:\s*"tree"[^{}]*?"area"\s*:\s*(\[[^\]]+\])',scene):
            l,n,r,s = json.loads(raw)
            u,v = rotate(((l+r)/2,(n+s)/2),t)
            pt = p[0]+u,p[1]+v
            kind = 'tree_row' if max(r-l,s-n)>=4*min(r-l,s-n) else 'tree_patch'
            add_object(kind,pt,name,(90*int(s-n>r-l)+90*t)%180,f'area_m={r-l:.2f}x{s-n:.2f}')
    for group,kind in ((copies,'copy'),(neighbours,'copy_neighbours')):
        for key,pts in group.items():
            if len(pts)>1:
                for p in pts:
                    emit(kind,p,f'turn={key[1]} count={len(pts)}',severity=3,name=key[0])
    summary['copies'] = {str(k):len(v) for k,v in copies.items() if len(v)>1}
    summary['same_neighbours'] = {str(k):len(v) for k,v in neighbours.items() if len(v)>1}
    # Identical oriented 2x2 groups and adjacent pairs, including empty corners.
    groups = defaultdict(list)
    for i,j in cells:
        if (i,j) in city:
            continue
        for dx,dz in ((1,0),(0,1),(1,1)):
            keys = [(i+x,j+z) for x in range(dx+1) for z in range(dz+1)]
            if all(k in cells for k in keys):
                groups[dx,dz,tuple(cells[k] for k in keys)].append(centre((i,j)))
    for (dx,dz,key),pts in groups.items():
        for p,q in combinations(pts,2):
            emit('group_copy',p,f'shape={dx+1}x{dz+1} offset={q[0]-p[0]},{q[1]-p[1]} {key}',q,3)


def form(name,p,blocks,road_points=(),severity=1):
    """Test the same fixed transformations against a permutation of labels and gaps."""
    if not blocks and not road_points:
        emit('place',p,'no installed blocks',name=name)
        return
    coords = list(blocks)
    road_points = set(road_points)
    if not coords:
        coords = list(road_points)
    xs,zs = zip(*coords)
    base = (round((min(xs)+max(xs))/2),round((min(zs)+max(zs))/2))
    cx,cz = p
    # Reflections about the crossing and the footprint axes. Score off-axis matches
    # against all off-axis occupied cells, including those opposite a vacancy.
    transforms = [('cross_x',-1,1,2*cx,0),('cross_z',1,-1,0,2*cz),
                  ('halfturn',-1,-1,2*cx,2*cz),('box_x',-1,1,2*base[0],0),
                  ('box_z',1,-1,0,2*base[1]),('east',1,1,100,0),('south',1,1,0,100),
                  ('east2',1,1,200,0),('south2',1,1,0,200)]
    results = {}
    for test,sx,sz,tx,tz in transforms:
        def image(k):
            return sx*k[0]+tx,sz*k[1]+tz
        def hits(mapping):
            pairs = [(k,v) for k,v in mapping.items() if v and image(k)!=k]
            n = len(pairs)
            if not n:
                return 0,0,0
            return (sum(bool(mapping.get(image(k))) for k,v in pairs)/n,
                    sum(mapping.get(image(k))==v for k,v in pairs)/n,
                    sum((mapping.get(image(k)) or ('-',None))[0]==v[0] for k,v in pairs)/n)
        mapping = blocks or {v:('street',0) for v in road_points}
        if not mapping:
            continue
        values = list(mapping.values())
        # Shuffle within the bounding rectangle on the original phase of the lattice.
        slots = [(x,z) for x in range(int(min(xs)),int(max(xs))+1,100)
                 for z in range(int(min(zs)),int(max(zs))+1,100)]
        if len(slots)>1400:
            slots = list(mapping)
        values += [None]*(len(slots)-len(values))
        actual = hits(mapping)
        trials = []
        for _ in range(99):
            rng.shuffle(values)
            trials.append(hits(dict(zip(slots,values))))
        baseline = tuple(round(stats.mean(col),3) for col in zip(*trials))
        score = tuple(round(v,3) for v in actual)
        results[test] = [score,baseline]
        emit('symmetry',p,f'{test} n={len(mapping)} occupancy,block_turn,block={score} shuffled={baseline}',
             severity=severity,name=name)
    summary.setdefault('plans',{})[name] = dict(blocks=len(blocks),centre=p,tests=results)
    emit('place',p,f'blocks={len(blocks)} bounds={min(xs),min(zs),max(xs),max(zs)}',severity=severity,name=name)


def places():
    for code,name,p in [('m','Mill Town / Tolvermill',(-6250,-6850)),
                        ('q','Quarry Town / Stanehollow',(7150,5450)),
                        ('f','Farm Town / Oxgate',(-6850,6750)),
                        ('x','Oxgate edge',(-6450,7950))]:
        local = {centre(k):cells[k] for k,d in districts.items() if d==code and k in cells}
        form(name,p,local,severity=4 if code=='q' else 1)
        summary[name+'_district'] = sum(d==code for d in districts.values())
    for tag in ('quarry_town','farm_town','mill_town'):
        cross = paths[tag+'_street_ew']
        p = cross[len(cross)//2]
        arms = []
        for q in graph[p]:
            a,b = p,q
            while graph[b][a] in (tag+'_street_ew',tag+'_street_ns'):
                other = next((v for v in graph[b] if v!=a and graph[b][v]==graph[b][a]),None)
                if other is None:
                    break
                a,b = b,other
            arms.append((angle(p,q),math.dist(p,b),len(graph[b])))
            emit('town_arm',p,f'deg={angle(p,q)} end_degree={len(graph[b])}',b,3,name=tag)
        summary[tag+'_arms'] = sorted(arms)
    # Compare whole layouts under the translation between their street crosses.
    a,b = (7150,5450),(-6850,6750)
    plan = {centre(k):cells[k] for k,d in districts.items() if d=='q' and k in cells}
    other = {centre(k):cells[k] for k,d in districts.items() if d=='f' and k in cells}
    dx,dz = b[0]-a[0],b[1]-a[1]
    same = sum(other.get((x+dx,z+dz))==v for (x,z),v in plan.items())
    hits = sum((x+dx,z+dz) in other for x,z in plan)
    emit('town_copy',a,f'delta={dx},{dz} same_footprint={hits}/16 same_id_turn={same}/16 same_arm_lengths=4/4',b,4)
    for tag,p,match,sev in [
        ('Damhead / Branches',(6450,-5050),('branches','damhead'),4),
        ('Lake Town',(7950,-4850),('lake_town',),1),
        ('Road Stop',(800,5400),('walabys',),1),
        ('Wendwater',(-650,-8250),('wendwater',),1),
        ('Robot works',(-6950,150),('mrmc',),1),
        ('Old Wyrlstone',(-7950,-50),('sw_r_7','sw_r_80'),1),
        ('Park Road Crossing',(-4850,1550),('sw_r_48','sw_r_49'),1),
        ('Co-op Corner',(-3250,5550),('sw_r_32','sw_r_33'),3),
        ('Quarry rim',(7550,5350),('quarry_',),1),
        ('West Ox',(-9150,7950),('west_ox',),1),
        ('Oxgate rows',(-6850,6750),('oxgate_row_',),1),
        ('Oxgate south',(-6650,9450),('oxgate_south_',),1),
        ('Oxgate west',(-7650,7950),('oxgate_st_7','oxgate_st_8'),1)]:
        local = {centre(k):v for k,v in cells.items() if v[0].startswith(match)}
        road_points = ()
        if tag=='West Ox':
            road_points = [pt for pt in graph if -9650<=pt[0]<=-8850 and 7550<=pt[1]<=8450
                           and all((v+50)%100==0 for v in pt)]
        if tag=='Lake Town':
            road_points = [pt for pt in graph if math.dist(pt,p)<=600 and all((v+50)%100==0 for v in pt)]
        form(tag,p,local,road_points,sev)
    # Every other connected occupied cluster, plus each junction's immediate 4x4 window.
    remaining = set(cells)-city
    while remaining:
        seed = min(remaining)
        stack = [seed]
        local = {}
        while stack:
            k = stack.pop()
            if k not in remaining:
                continue
            remaining.remove(k)
            local[centre(k)] = cells[k]
            stack.extend((k[0]+dx,k[1]+dz) for dx,dz in ((0,1),(0,-1),(1,0),(-1,0)))
        if len(local)<2:
            emit('isolated',centre(seed),name=cells[seed][0])
        else:
            form('cluster '+str(centre(seed)),centre(seed),local)
    for p,adj in sorted(graph.items()):
        if len(adj)<3 or any((v+50)%100 for v in p) or square(p) in city:
            continue
        i,j = square(p)
        local = {centre(k):cells[k] for k in ((x,z) for x in range(i-2,i+2) for z in range(j-2,j+2)) if k in cells}
        if len(local)>=2:
            form('junction '+str(p),p,local)
    # Empty block windows still have a street pattern. Compare the four rays around
    # each junction, including oblique arms, and the next-junction distances.
    for p,adj in sorted(graph.items()):
        if len(adj)<3 or square(p) in city:
            continue
        arms = []
        for q in adj:
            a,b = p,q
            length = math.dist(a,b)
            while len(graph[b])==2:
                c = next(v for v in graph[b] if v!=a)
                length += math.dist(b,c)
                a,b = b,c
            arms.append((round(angle(p,q),2),round(length,1)))
        for axis in (0,90):
            mapped = [((2*axis-d)%360,l) for d,l in arms]
            score = sum((d,l) in arms for d,l in mapped)/len(arms)
            baseline = sum(sum((d,l) in arms for d,l in zip([x for x,y in mapped],rng.sample([y for x,y in arms],len(arms))))/len(arms) for _ in range(19))/19
            emit('arm_mirror',p,f'axis={axis} arms={sorted(arms)} match={score:.3f} shuffle_lengths={baseline:.3f}')


def export():
    summary['status'] = {'metrics':'measured', 'corner_probability':'inferred under a uniform permutation', 'severity':'inferred', 'proposal_* and proposed_*':'inferred',
                         'post_pairs_inferred':'inferred', 'units':'metres except where labelled'}
    with out.with_suffix('.csv').open('w',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['row','finding','status','scope','severity_inferred','x','z','x2','z2','source','measurement'])
        writer.writerows(rows)
    with out.with_suffix('.json').open('w') as f:
        json.dump(dict(units='metres, east and south',severity='inferred 1 to 5',metrics='measured unless marked',
                       points=points,lines=lines,summary=summary),f,separators=(',',':'))


if __name__=='__main__':
    roads()
    import rural_detail
    import sys
    survey = sys.modules[__name__]
    land_at = land()
    buildings()
    rural_detail.trees(survey,land_at)
    rural_detail.road_checks(survey)
    measures()
    places()
    rural_detail.furniture(survey)
    rural_detail.local_checks(survey)
    export()








