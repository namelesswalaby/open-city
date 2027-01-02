import json,csv,re,math,sys
d=json.load(open('region.json'))
F=[]
for r in csv.DictReader(open('../work/out/rural_symmetry.csv')):
    if r['finding']=='field':
        w,h=map(int,re.search(r'box_m=(\d+)x(\d+)',r['measurement']).groups());F.append((float(r['x']),float(r['z']),w,h))
W,H=2400,1560;o=[];A=o.append
A(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{W}" viewBox="0 -420 {W} {W}" font-family="Helvetica"><rect y="-420" width="{W}" height="{W}" fill="#f6f3ec"/>')
s=1400/20800;X=lambda x:60+(x+10050)*s;Y=lambda z:90+(z+10450)*s
def txt(x,y,t,z=26,w='normal',c='#222',a='start'):A(f'<text x="{x}" y="{y}" font-size="{z}" font-weight="{w}" fill="{c}" text-anchor="{a}">{t}</text>')
txt(60,58,'Where the countryside looks made by a ruler',38,'bold')
A(f'<rect x="{X(-10050)}" y="{Y(-10450)}" width="{20000*s}" height="{20800*s}" fill="#dfe3cf"/>')
for x,z,w,h in F:A(f'<rect x="{X(x-w/2):.1f}" y="{Y(z-h/2):.1f}" width="{w*s-.8:.1f}" height="{h*s-.8:.1f}" fill="{"#e2a33b" if (w,h)==(200,200) else "#a9b77f"}"/>')
pl=lambda r,c,w:A('<polyline points="'+' '.join(f'{X(p[0]):.1f},{Y(p[1]):.1f}' for p in r)+f'" fill="none" stroke="{c}" stroke-width="{w}"/>')
for r in d['rivers']:pl(r['run'],'#6fa3c7',7)
for w in d['ways']:
    r=w['run']+([w['run'][0]] if w.get('closed') else [])
    if w['kind']=='motorway':pl(r,'#777',5)
    elif w['name'].startswith(('row_','col_')):pl(r,'#c0271b',3.5)
    elif w['kind']!='ramp':pl(r,'#555',2)
def cells():
    gx,gz=d['grid']['origin']
    for j,row in enumerate(d['grid']['rows']):
        for i,c in enumerate(row):
            if c!='.':yield gx+i,gz+j
    for q in d['cells']:yield q['at']
B={}
gx,gz=d['grid']['origin']
for i,j in cells():A(f'<rect x="{X(i*100-50):.1f}" y="{Y(j*100-50):.1f}" width="{100*s:.1f}" height="{100*s:.1f}" fill="#4a4a4a"/>')
for q in d['cells']:B[tuple(q['at'])]=q['block'].split(':')[-1]
def pin(x,z,n):A(f'<circle cx="{X(x)}" cy="{Y(z)}" r="23" fill="#14284b" stroke="#fff" stroke-width="4"/>');txt(X(x),Y(z)+10,n,28,'bold','#fff','middle')
pin(-4850,-6450,1);pin(4300,4150,1);pin(-2300,2400,2);pin(6000,-3900,2);pin(-6350,6200,3);pin(7650,5900,3);pin(4200,8700,4)
x0=1500
def leg(y,n,t,ls):
    A(f'<circle cx="{x0+22}" cy="{y-10}" r="23" fill="#14284b"/>');txt(x0+22,y,n,28,'bold','#fff','middle');txt(x0+60,y,t,30,'bold')
    for k,l in enumerate(ls):txt(x0+60,y+36+k*32,l,25)
leg(130,1,'The road grid is exact (red)',['13 lines each way, every one on the same 1,600 m','ruler. All 52 four-way crossings are perfect squares.','No survey jog anywhere. Real mile grids have them.'])
leg(300,2,'Most fields are one size (orange)',['Three fields in four are 200 m squares, in even rows.','The box around Oxgate was already changed.'])
leg(440,3,'Two towns share one plan',['Same 16 squares, same cross of streets, same four','corner fields. Only the buildings differ.'])
leg(580,4,'The south-east has no fields',['The field rule is switched off there.'])
# town plans
def plan(cx,cz,px,py,t,sz=62):
    txt(px,py-16,t,26,'bold')
    for j in range(4):
        for i in range(4):
            b=B.get((cx+i,cz+j),'');c='#a9b77f' if ('field' in b or 'paddock' in b) else '#4a4a4a'
            A(f'<rect x="{px+i*sz}" y="{py+j*sz}" width="{sz-5}" height="{sz-5}" fill="{c}"/>')
    m=2*sz-2.5
    A(f'<path d="M{px-14} {py+m}H{px+4*sz+9}M{px+m} {py-10}V{py+4*sz+9}" stroke="#c0271b" stroke-width="6"/>')
plan(70,53,1560,740,'Stanehollow');plan(-70,66,1960,740,'Oxgate Market')
txt(1560,1030,'Green: corner field. Dark: buildings.',23)
# fields side by side
def zoom(cx,cz,px,py,t,span=3200,size=360):
    k=size/span;txt(px,py-14,t,26,'bold');A(f'<svg x="{px}" y="{py}" width="{size}" height="{size}" viewBox="0 0 {size} {size}"><rect width="{size}" height="{size}" fill="#dfe3cf"/>')
    for x,z,w,h in F:
        if abs(x-cx)<span and abs(z-cz)<span:A(f'<rect x="{(x-w/2-cx+span/2)*k:.1f}" y="{(z-h/2-cz+span/2)*k:.1f}" width="{w*k-2:.1f}" height="{h*k-2:.1f}" fill="{"#e2a33b" if (w,h)==(200,200) else "#a9b77f"}"/>')
    A('</svg>')
zoom(-8100,2350,1560,1110,'Most of the county')
zoom(-6450,7550,1960,1110,'Around Oxgate')
txt(60,1525,'Drawn from the map data. Grey squares: built places. Blue: rivers. Grey lines: highways and other roads.',24,c='#555')
A('</svg>');open('rural.svg','w').write('\n'.join(o))
