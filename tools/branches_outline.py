"""Read surveyed contours from study 33 in the same frame as the garden bays."""
from pathlib import Path
import xml.etree.ElementTree as ET

STUDY = Path(__file__).resolve().parents[1]/"staging/chatgpt/branches_setbacks.svg"
DRAWING = ET.parse(STUDY).getroot()


def outline(bank,index):
    wing = "west-wing" if bank=="W" else "east-wing"
    group = DRAWING.find(".//*[@id='"+wing+"']")
    assert group[index].tag.endswith("polygon")
    result = []
    for pair in group[index].get("points").split():
        x,y = (float(n) for n in pair.split(","))
        v = (x-308.255)/2.0405
        u = ((480-y) if bank=="W" else (y-1039))/2.0405
        if abs(v-round(v))<.02:
            v = round(v)
        if not result or abs(result[-1][0]-u)+abs(result[-1][1]-v)>.02:
            result.append((u,v))
    if abs(result[-1][0]-result[0][0])+abs(result[-1][1]-result[0][1])<.02:
        result.pop()
    return result


def width(points,v):
    """Interpolate the perimeter on the specified transverse cut."""
    us = []
    for (a,s),(b,t) in zip(points,points[1:]+points[:1]):
        if min(s,t)<=v<max(s,t):
            us.append(a+(b-a)*(v-s)/(t-s))
    return min(us),max(us)


def cuts(points,start,end,breaks=()):
    stations = [start,end,*breaks]+[v for u,v in points if start<v<end]
    packed = []
    for v in sorted(set(stations)):
        if packed and v-packed[-1]<.03:
            continue
        packed.append(v)
    for a,b in zip(packed,packed[1:]):
        # The same station can occur twice where an end room projects.
        # Measure inside the strip so the corner stays square.
        l,r = width(points,a+.0001)
        p,q = width(points,b-.0001)
        yield a,b,l,r,p,q
