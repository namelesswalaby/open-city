import json,csv,sys
d=json.load(open(sys.argv[1]));R=[r for r in csv.DictReader(open(sys.argv[2])) if r['in_flight']=='False']
W,H=2400,1560;o=[];A=o.append
A(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{W}" viewBox="0 -420 {W} {W}" font-family="Helvetica"><rect y="-420" width="{W}" height="{W}" fill="#f6f3ec"/>')
s=1400/20800;X=lambda x:60+(x+10050)*s;Y=lambda z:90+(z+10450)*s
def txt(x,y,t,z=26,w='normal',c='#222',a='start'):A(f'<text x="{x}" y="{y}" font-size="{z}" font-weight="{w}" fill="{c}" text-anchor="{a}">{t}</text>')
txt(60,58,'Road audit: the worst spots',38,'bold')
A(f'<rect x="{X(-10050)}" y="{Y(-10450)}" width="{20000*s}" height="{20800*s}" fill="#dfe3cf"/>')
pl=lambda r,c,w:A('<polyline points="'+' '.join(f'{X(p[0]):.1f},{Y(p[1]):.1f}' for p in r)+f'" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>')
gx,gz=d['grid']['origin']
C=[(gx+i,gz+j) for j,row in enumerate(d['grid']['rows']) for i,c in enumerate(row) if c!='.']+[tuple(q['at']) for q in d['cells']]
for i,j in C:A(f'<rect x="{X(i*100-50):.1f}" y="{Y(j*100-50):.1f}" width="{100*s:.1f}" height="{100*s:.1f}" fill="#b9b3a6"/>')
for r in d['rivers']:pl(r['run'],'#6fa3c7',7)
for w in d['ways']:
    r=w['run']+([w['run'][0]] if w.get('closed') else [])
    if w['kind']!='ramp':pl(r,'#777',5 if w['kind']=='motorway' else 2)
F=lambda r,*k:[float(r[q]) for q in k]
for r in R:
    if r['check']=='speed' and r['severity']=='4':
        x,z,a,b=F(r,'x','z','x2','z2');pl([(x,z),(a,b)],'#7a3fa0',9)
for r in R:
    if r['check']=='roadside drop':x,z=F(r,'x','z');A(f'<rect x="{X(x)-6}" y="{Y(z)-6}" width="12" height="12" fill="#1f7a6b" stroke="#fff"/>')
n3=n4=0
for r in R:
    if r['check']=='uncontrolled':
        x,z=F(r,'x','z');four='3 arms' not in r['measured'];n4+=four;n3+=not four
        A(f'<circle cx="{X(x)}" cy="{Y(z)}" r="{11 if four else 7}" fill="{"#c0271b" if four else "#e8862e"}" stroke="#fff" stroke-width="2"/>')
print(n4,n3)
def pin(x,z,n,dx=0,dy=0):
    if dx or dy:A(f'<path d="M{X(x)} {Y(z)}L{X(x)+dx} {Y(z)+dy}" stroke="#14284b" stroke-width="4"/>')
    A(f'<circle cx="{X(x)+dx}" cy="{Y(z)+dy}" r="23" fill="#14284b" stroke="#fff" stroke-width="4"/>');txt(X(x)+dx,Y(z)+dy+10,n,28,'bold','#fff','middle')
pin(-4850,7950,1,46,46);pin(6350,4750,3,46,-40);pin(-750,-950,3,-50,-40);pin(8150,-7300,4,52,0)
for p in[(-3250,3150),(-9740,-9920),(-6150,-6850)]:pin(*p,6,46,-40 if p[1]>-9000 else 34)
x0=1500
def leg(y,n,t,ls,c='#14284b'):
    A(f'<circle cx="{x0+22}" cy="{y-10}" r="23" fill="{c}"/>');txt(x0+22,y,n,28,'bold','#fff','middle');txt(x0+60,y,t,30,'bold')
    for k,l in enumerate(ls):txt(x0+60,y+34+k*31,l,25)
leg(130,1,'A traffic light that turns green for everyone',['Oxgate, Main and the mile road. All four sides go at once.'])
leg(260,2,f'{n4+n3} fast country junctions with no rule',[f'No stop, no yield, no light, at 45 mph. Red: {n4} with four','or more roads. Orange: the '+str(n3)+' where three roads meet.'],'#c0271b')
leg(420,3,'Five roads into one point',['Where the Stanehollow road starts, and by the city centre,','where four lanes also become two with no taper.'])
leg(580,4,'Reservoir road turns in sharp steps',['Long straight pieces with a 15 degree kink at each joint.'])
leg(710,5,'45 mph past built streets (purple)',['Mostly through and around Oxgate.'],'#7a3fa0')
leg(840,6,'Roads that stop at nothing',['Four ends with no turning place, two in Mill Town.'])
leg(970,7,'Steep banks with no rail (green squares)',['Worked out from heights. Needs a look in the game.'],'#1f7a6b')
txt(x0,1100,'Not marked',30,'bold')
for k,l in enumerate(['Sharp crests and dips: the sums include the small random','bumps in the ground, so they must be seen first.','West Ox, the ramps and the Road Stop: being mended now.','The 90 degree corners: on their own list already.']):txt(x0,1138+k*32,l,25)
txt(60,1525,'Drawn from the map data. Tan squares: built places. Blue: rivers. Grey lines: roads.',24,c='#555')
A('</svg>');open(sys.argv[3],'w').write('\n'.join(o))
