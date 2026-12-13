"""Damhead reservoir. Model zero at (6400, 0, -5450), +Z downstream.
The deck clears the 34 m rim and the outlet meets the east branch.
The lake scene supplies moving water and the aperture above the strainer.
"""
import math, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'lib'))
import oc_build as oc
from oc_game import Build, bl

oc.reset()
d=Build('damhead_outlet')
con, cap, wet, iron, amber, tar, glass, stripe, shadow = [
    oc.mat(k,'#'+c) for k,c in zip(
    'concrete coping concrete_wet iron safety asphalt glazing marking recess'.split(),
    '9d9b8e cdc8b6 636b66 34474b e49e32 555962 47737d ece2bf 202d32'.split())]
box=d.box
# Batter the downstream face above the existing valley slope. Leave the end
# aprons low enough for the access road to meet the crest from either bank.
d.extrude([(-80,0),(80,0)],[(10,19),(10,34.15),(-6,34.15),(-92,1),(-92,-3),(-4,15)],con,solid=True,faces={2:wet})
for x in range(-80,81,16):
    d.extrude([(x-.68,0),(x+.68,0)],[(-5,34),(-7,34),(-94,1),(-94,-1)],con)
box((0,34.25,0),(160,.2,9),tar,True)
for sign in (-1,1):
    box((0,34.37,3.7*sign),(160,.04,.18),stripe)
    for a,b in ([(-80,-27),(-24,80)] if sign<0 else [(-80,80)]):
        box(((a+b)/2,34.73,5*sign),(b-a,1.16,.62),cap,True)
    for x in range(-78,79,12):
        box((x,35.38,5*sign),(.48,.26,.7),amber)
# Feather the deck into the graded service tracks. The last metre is flush.
for side in (-1, 1):
    d.slab([(80*side,-4.5),(88*side,-4.5),(88*side,4.5),(80*side,4.5)],
           33,0,tar,True,top_y=[34.35,34.0,34.0,34.35])
for x in range(-76,79,8):
    box((x,34.37,0),(3,.04,.14),stripe)
# A maintenance truck can turn on the west bank rather than reverse across.
d.slab([(-88,-4.5),(-94,-11),(-108,-11),(-114,-5),(-114,5),(-108,11),(-94,11),(-88,4.5)],
       33.65,34.035,tar,True)
for z in (-6,0,6):
    box((-113.3,34.38,z),(0.45,.7,4),cap,True)
# Gauge house on the upstream side and a recessed working platform.
box((-33,32,-11),(18,4.7,13),con,True)
box((-34,36.5,-12),(10,4.3,7),con,True)
box((-34,38,-12),(10.12,1.4,7.12),glass)
box((-34,39,-12),(11,.55,8),iron,True)
box((-31,35.57,-8.43),(1.6,2.44,.17),iron)
for x in [-38,-35,-32,-30]:
    for z in [-15.6,-8.4]:
        box((x,38,z),(.16,1.6,.17),iron)
# Bell-mouth overflow. Revolve a closed section with continuous rings.
def bell(part,n,section,materials):
    rings=[[part._v(*bl((r*math.cos(i*math.tau/n),y,-70+r*math.sin(i*math.tau/n)))) for i in range(n)] for r,y in section]
    for j,ring in enumerate(rings):
        nxt=rings[(j+1)%len(rings)]
        slot=part._slot(materials[j])
        for i in range(n):
            part.bm.faces.new((ring[i-1],ring[i],nxt[i],nxt[i-1])).material_index=slot
bell(d.seen,40,[(7,16),(7,24),(11,28),(16,29.8),(16,30.45),(15.5,30.65),(14,30.65),(11,30.05),(8.4,28),(6.5,25),(5,21),(5,16)],
    [wet,wet,wet,con,cap,cap,cap,con,wet,wet,shadow,wet])
bell(d.solid,20,[(7,16),(16,30.65),(14,30.65),(6.5,25),(5,16)],[con]*5)
# A recessed trash rack across the intake keeps a swimmer out of the shaft.
d.seen.disc(bl((0,25,-70)),6.65,.35,shadow,axis="z",sides=32)
d.solid.disc(bl((0,25.2,-70)),7.2,.45,con,axis="z",sides=20)
for x in range(-6,7):
    reach = math.sqrt(6.8**2-x*x)
    box((x,25.4,-70),(.18,.28,2*reach),iron)
for i in range(12):
    a=i*math.tau/12
    def lip(r,y):return (r*math.cos(a),y,-70+r*math.sin(a))
    d.beam(lip(12,30.5),lip(15.9,31.1),.48,1.3,cap,True)
# Outlet aligned with outflow centre around x=6420. Flared apron into river.
box((20,9.5,83),(20,3,13),con,True)
box((20,11.3,83),(21,.6,14),cap,True)
box((20,5.4,83.2),(14,5.2,.3),shadow,True)
for sign in (-1,1):
    box((20+sign*8.5,4.5,83),(3,10,13),con,True)
    x=20+sign*7
    outline=[(x,85),(x+sign*1.6,85),(x+sign*4.6,123),(x+sign*3,123)]
    d.slab(outline,-3,0,con,True,top_y=[8,8,1,1])
d.slab([(13,81),(27,81),(30,123),(10,123)],-3,0,wet,True,top_y=[4.5,4.5,-1,-1])
# East turbine hall, deep-set clerestory and service shutter.
box((45,6,84),(25,14,22),con,True)
box((45,13.4,84),(26,.8,23),iron,True)
box((45,10.2,95.1),(23,3,.28),glass)
for x in range(34,57,4):
    box((x,7,95.32),(.55,12,.66),cap)
box((44,4.3,95.1),(6,6,.32),iron)
box((44,7.65,95.66),(7,.4,1.6),amber)
for x in [37,53]:
    box((x,14.4,84),(4,1.2,6),wet)
d.done(__doc__, shots=(("front", 15, 34), ("back", 195, 42)), middle=(0,-8,19))
