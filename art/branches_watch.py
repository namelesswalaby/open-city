"""Field glasses and a survey desk on the south loggia, West 4. Zero at its rail."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build
import strokes

oc.reset()
b = Build("branches_watch")
green = oc.mat("canvas", "#42553a")
strap = oc.mat("strap", "#242921")
oak = oc.mat("oak", "#ae7547")
gold = oc.mat("metal", "#bd9a5a")
cream = oc.mat("paper", "#fff0ce")
blue = oc.mat("lake", "#457690")
glass = oc.mat("lens", "#6bafac")
steel = oc.mat("stand", "#393737")
lamp = oc.mat("lamp", "#f7c887")
# The bench is already part of the building. Leave the aisle in front of it open.
for x in (-1.76, 1.76):
    for dx in (-.37,.37):
        for z in (-1.25,-.83):
            b.box((x+dx,.5,z),(.045,1,.045),steel)
    b.box((x,.992,-1.04),(.98,.082,.6),oak)
    b.box((x,.894,-1.32),(.94,.15,.028),green)
    b.box((x,.814,-1.32),(.87,.013,.022),lamp)
# Open field guide and fold-out watercourse map.
for i in range(3):
    b.box((-1.96+.185*i,1.039,-1.01),(.18,.009,.415),cream)
    for j in range(3):
        b.box((-2.01+.185*i+.045*j,1.046,-1.048+.044*((i*3+j)%5)),(.052,.004,.055),blue)
for x in (-1.43,-1.37):
    b.box((x,1.11,-1.17),(.025,.164,.025),gold)
b.box((-1.4,1.087,-1.17),(.119,.103,.1),steel)
# Twin fixed viewing glasses with a central swivel and rubber eyecups.
b.box((1.76,1.214,-1.014),(.076,.37,.076),gold)
b.box((1.76,1.406,-1.015),(.28,.09,.10),steel)
for x in (1.679,1.841):
    for z,w,l,m in [(-.778,.128,.063,green),(-.744,.099,.014,glass),(-.95,.11,.285,green),
                    (-1.105,.078,.064,gold),(-1.18,.085,.092,strap)]:
        b.box((x,1.475,z),(w,w,l),m)
# Green canvas field box and the name-board above the bench.
b.box((2.24,.25,-3.65),(.68,.46,.48),green)
b.box((2.24,.496,-3.65),(.695,.068,.5),oak)
for x in (2.014,2.466):
    b.box((x,.28,-3.65),(.043,.53,.51),strap)
    b.box((x,.408,-3.385),(.082,.094,.02),gold)
b.box((0,2.93,-3.218),(2.78,.47,.076),green)
for x in (-1.2,1.2):
    b.box((x,3.31,-3.218),(.032,.37,.032),gold)
strokes.paint(b,cream,"SOUTH HIDE",(0,2.93,-3.166),(1,0),.044,.032)
oc.export("branches_watch",[b.seen],notes="Survey station. South loggia West 4, on the existing four-seat bench bay.")
