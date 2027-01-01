import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('check_corners.py').read())
kinds={w['name']:w['kind'] for w in d['ways']}
four=sq=0;tee=0;jog=0;gr=0
for p,n in adj.items():
    if all(kinds.get(v)=='country' for v in n.values()) and any(v.startswith(('row_','col_')) for v in n.values()):
        b=sorted(math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))%360 for q in n)
        if len(n)==4:
            four+=1; g=[(b[(i+1)%4]-b[i])%360 for i in range(4)]; sq+=all(abs(x-90)<1 for x in g); gr+=(p[0]+50)%1600==0 and (p[1]+50)%1600==0
        if len(n)==3: tee+=1
print('four-way',four,'exactly square',sq,'on the 1600 grid',gr,'tees',tee)
