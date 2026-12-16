"""Dress local residents on the city's 19-bone person. Run with plain Python.

The human mesh files are the game's geometry source. Keep the original
head and hands. Cut the clothes in the joints' local metres, +Z forward.
"""
import json
from branches_daywear import PLUM, MINT, wrap, knit, handbag
from branches_evening import JADE, LINEN, POPPY, PORT, jade, linen, poppy, port
from branches_leisure import PEARL, COURT, resort, club
from branches_market import CLOUD, HONEY, cloud, honey
from branches_garden import GUAVA, IRIS, guava, iris
from branches_sport import TRACK, SPRINT, warmup
from branches_arcade import MOSS, CLARET, moss
from branches_last import DUSK, SAND, cut_for_dusk, dusk, sand
from math import sin, cos, tau
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]/"mods/base"
PEOPLE = BASE/"models/people"
OUT = BASE/"models/branches_people"

# Head, coat, lapels, blouse, trousers, shoes, metal.
IVORY = (8,"e6d9be","d2ba93","105450","153737","352929","c79648")
MIDNIGHT = (2,"202d46","39485f","e6ded2","253147","391f1c","d8b775")
LOOKS = [IVORY,MIDNIGHT,PLUM,MINT,JADE,LINEN,POPPY,PORT,PEARL,COURT,CLOUD,HONEY,
         GUAVA,IRIS,TRACK,SPRINT,MOSS,CLARET,DUSK,SAND]


def tint(colour,k):
    return "".join("%02x"%min(255,round(k*int(colour[i:i+2],16))) for i in (0,2,4))


class Cloth:
    def __init__(self,source,far):
        self.far = far
        self.data = {"colors":[],"parts":{}}
        for key in ["head","neck","hand_l","hand_r"]:
            pts,faces = source["parts"][key]
            table = []
            for i in range(0,len(faces),4):
                colour = source["colors"][faces[i]]
                table.extend([self.slot(colour),*faces[i+1:i+4]])
            self.data["parts"][key] = [pts[:],table]

    def slot(self,entry):
        colors = self.data["colors"]
        if entry not in colors:
            colors.append(entry)
        return colors.index(entry)

    def part(self,name):
        self.points,self.faces = self.data["parts"].setdefault(name,[[],[]])
        return self

    def point(self,x,y,z):
        idx = len(self.points)//3
        self.points.extend(round(10000*v) for v in (x,y,z))
        return idx

    def face(self,c,*ids):
        index = self.slot([c,0,1])
        for i in range(1,len(ids)-1):
            self.faces.extend((index,ids[0],ids[i],ids[i+1]))

    def cut(self,colour,*points):
        self.face(colour,*(self.point(*p) for p in points))

    def rings(self,profiles,cloth,n=10,x=0,z=0):
        """Hem to collar. A profile is height, half width, half depth, forward offset."""
        if self.far:
            n = max(5,n//2)
        for j,(y,w,d,f) in enumerate(profiles):
            row = [self.point(x+w*sin(i*tau/n),y,z+f+d*cos(i*tau/n)) for i in range(n)]
            colour = cloth if isinstance(cloth,str) else cloth[max(0,j-1)]
            if j:
                for i in range(n):
                    self.face(colour,last[i-1],row[i-1],row[i],last[i])
            else:
                self.face(colour,*row)
            last = row
        self.face(colour,*last[::-1])

    def band(self,y,half,w,d,c,x=0,z=0):
        self.rings([(y-half,w,d,0),(y+half,w,d,0)],c,8,x,z)

    def disc(self,x,y,z,r,c,n=8):
        self.cut(c,*[(x+sin(i*tau/n)*r,y+cos(i*tau/n)*r,z) for i in range(n)])


def blazer(s,body,outfit):
    _,coat,lapel,top,pants,shoe,metal = outfit
    hip,span = body["hips"],body["span"]
    s.part("hips").rings([(-.052,.167*hip,.11,-.01),(.027,.18*hip,.12,-.01),
                          (.13,.168*hip,.106,0)],pants,12)
    hem = .016 if outfit==CLARET else 0
    s.part("waist").rings([(-.085,.197*hip,.143+hem,-.007),(-.044,.192*hip,.139+hem,-.006),
                           (.09,.163*span,.111,0),(.21,.176*span,.134,0)],coat,14)
    if not s.far:
        for k in (-1,1):
            for y,d in ((.012,.123),(.083,.112),(.144,.127)):
                s.disc(.041*k,y,d,.011,metal)
            a,b = .077*k*span,.157*k*span
            s.cut(lapel,(a,.008,.123),(a,.031,.12),(b,.059,.079),(b,.039,.087))
    s.part("chest").rings([(-.034,.169*span,.126,.003),(.071,.188*span,.152,.017),
                           (.155,.198*span,.158,.018),(.252,.21*span,.126,0),
                           (.294,.166*span,.095,0),(.31,.075,.078,0)],coat,14)
    # Fitted V and satin revers. Break at the bust so the silk lies on the shell.
    for k in (-1,1):
        def panel(c,*points):
            p = [(x*k*span,y,z) for x,y,z in points]
            s.cut(c,*(p if k>0 else p[::-1]))
        panel(top,(0,.017,.165),(0,.082,.18),(.03,.082,.18))
        panel(top,(0,.082,.18),(0,.154,.184),(.06,.154,.177),(.03,.082,.18))
        panel(top,(0,.154,.184),(0,.258,.137),(.078,.258,.133),(.06,.154,.177))
        panel(top,(0,.258,.137),(0,.305,.095),(.063,.298,.091),(.078,.258,.133))
        panel(lapel,(0,.017,.165),(.03,.082,.18),(.078,.082,.167))
        panel(lapel,(.03,.082,.18),(.06,.154,.177),(.144,.154,.136),(.078,.082,.167))
        panel(lapel,(.06,.154,.177),(.078,.258,.133),(.133,.231,.122),
              (.108,.22,.148),(.151,.212,.134),(.144,.154,.136))
        panel(lapel,(.078,.258,.133),(.063,.298,.091),(.074,.312,.086),
              (.135,.264,.096),(.116,.254,.119),(.133,.231,.122))
        if not s.far:
            panel(metal,(0,.169,.188),(0,.178,.188),(.063,.273,.127),(.059,.26,.134))
    if not s.far:
        s.disc(0,.159,.19,.017,metal)
        s.disc(0,.159,.191,.010,"fff3cd")
    for side,k in (("_l",1),("_r",-1)):
        s.part("collar"+side).rings([(-.061,.094,.071,0),(.031,.087,.077,0),
                                    (.054,.063,.055,0)],coat,10,k*.056*span)
        s.part("upper"+side).rings([(-.349,.052,.061,0),(-.215,.059,.070,0),
                                    (-.031,.073,.085,0),(.034,.067,.064,0),
                                    (.054,.05,.045,0)],coat)
        s.part("fore"+side).rings([(-.246,.048,.05,0),(-.217,.055,.057,0),
                                  (-.051,.062,.066,0),(.035,.056,.056,0)],
                                 [top,coat,coat])
        if not s.far:
            s.band(-.209,.005,.057,.062,lapel)
            if k>0:
                s.band(-.251,.011,.047,.048,metal)
                s.disc(0,-.251,.05,.019,metal)
                s.disc(0,-.251,.051,.013,top)


# Evening suit. Peak lapels, cutaway collar and a copper tie.
def evening(s,body,outfit):
    head,coat,lapel,top,pants,shoe,metal = outfit
    hip,span = body["hips"],body["span"]
    silk = "4578a4" if outfit==DUSK else "b95534"
    s.part("hips").rings([(-.055,.16*hip,.112,-.01),(.03,.181*hip,.125,-.01),
                          (.127,.172*hip,.121,0)],pants,12)
    s.part("waist").rings([(-.113,.199*hip,.154,-.006),(-.08,.201*hip,.15,0),
                           (.12,.169*span,.138,0),(.21,.173*span,.135,.004)],coat,14)
    if not s.far:
        for y,d in ((.003,.156),(.094,.151)):
            s.disc(.018,y,d,.011,metal)
        for k in (-1,1):
            s.cut(lapel,(.071*k,.003,.147),(.071*k,.03,.144),
                  (.174*k,.044,.079),(.174*k,.018,.081))
        s.cut(lapel,(.004,-.099,.15),(.001,.175,.144),(.007,.175,.144),(.010,-.099,.15))
    s.part("chest").rings([(-.04,.167*span,.135,.001),(.11,.186*span,.16,.008),
                           (.22,.199*span,.15,0),(.265,.202*span,.132,0),
                           (.296,.152*span,.113,0),(.31,.09,.08,0)],coat,14)
    def insert(k,color,*pts):
        v = [(k*x*span,y,z) for x,y,z in pts]
        s.cut(color,*(v if k>0 else v[::-1]))
    for k in (-1,1):
        insert(k,top,(0,.018,.157),(0,.11,.177),(.043,.11,.172))
        insert(k,top,(0,.11,.177),(0,.22,.159),(.074,.22,.148),(.043,.11,.172))
        insert(k,top,(0,.22,.159),(0,.306,.103),(.061,.313,.083),(.074,.22,.148))
        insert(k,lapel,(0,.018,.157),(.043,.11,.172),(.109,.119,.155))
        insert(k,lapel,(.043,.11,.172),(.074,.22,.148),(.133,.231,.124),
               (.151,.24,.105),(.109,.119,.155))
        insert(k,lapel,(.074,.22,.148),(.061,.313,.083),(.089,.300,.108),(.134,.238,.111))
        insert(k,silk,(0,.029,.164),(0,.112,.18),(.023,.112,.181),(.014,.069,.175))
        insert(k,silk,(0,.112,.18),(0,.22,.163),(.014,.22,.163),(.023,.112,.181))
        insert(k,silk,(0,.22,.163),(0,.265,.147),(.026,.265,.145),(.015,.22,.163))
        insert(k,silk,(0,.265,.147),(0,.305,.112),(.036,.302,.11),(.026,.265,.145))
        if not s.far:
            insert(k,"fff4d9",(.011,.271,.149),(.045,.322,.088),(.084,.289,.105),(.047,.224,.167))
    s.cut(silk,(.136,.181,.143),(.158,.215,.137),(.17,.20,.132),(.191,.213,.113),(.18,.18,.11))
    s.cut(lapel,(.132,.166,.141),(.132,.183,.141),(.19,.194,.092),(.19,.179,.092))
    if not s.far:
        s.cut(metal,(-.03,.142,.18),(-.03,.151,.18),(.02,.151,.18),(.02,.142,.18))
    for side,k in (("_l",1),("_r",-1)):
        s.part("collar"+side).rings([(-.072,.114,.075,0),(.028,.113,.097,0),
                                    (.058,.083,.065,0)],coat,10,k*.072*span)
        s.part("upper"+side).rings([(-.349,.063,.072,0),(-.191,.077,.083,.002),
                                    (-.034,.086,.093,0),(.041,.081,.079,0),
                                    (.059,.063,.068,0)],coat)
        s.part("fore"+side).rings([(-.252,.048,.052,0),(-.225,.053,.055,0),
                                  (-.224,.064,.063,0),(-.105,.071,.073,0),
                                  (.036,.06,.065,0)],[top,top,coat,coat])
        if not s.far:
            for y in (-.201,-.179,-.157):
                s.disc(.026*k,y,.064,.007,metal)
            s.disc(0,-.237,.053,.009,metal)


def shades(s,trim):
    s.part("head")
    for k in (-1,1):
        def panel(c,*points):
            p = [(x*k,y,z) for x,y,z in points]
            s.cut(c,*(p if k>0 else p[::-1]))
        panel(trim,(.009,.13,.132),(.083,.134,.103),(.076,.093,.106),
              (.049,.084,.119),(.018,.091,.131))
        panel("20232c",(.012,.126,.133),(.08,.13,.106),(.073,.096,.109),
              (.049,.087,.121),(.02,.094,.132))
        panel(trim,(.078,.12,.108),(.081,.132,.105),(.098,.12,.009),(.096,.113,.006))
        if not s.far:
            panel("4c5157",(.012,.126,.134),(.08,.13,.107),(.075,.118,.11),(.017,.111,.134))
    s.cut(trim,(-.017,.12,.133),(-.017,.126,.133),(.017,.126,.133),(.017,.12,.133))


def trousers(s,body,outfit):
    _,_,_,_,pants,shoe,metal = outfit
    leg = body["leg"]
    width = {JADE:1.19,LINEN:1.25,POPPY:1.133,PEARL:1.18,CLOUD:1.24,HONEY:1.09,
             GUAVA:1.14,IRIS:1.21,MOSS:1.25,CLARET:1.09}.get(outfit,1)
    ankle = {JADE:.108,LINEN:.09,CLOUD:.113}.get(outfit,.081)
    for side in ("_l","_r"):
        s.part("thigh"+side).rings([(-.471*leg,.074*width,.09*width,0),
                                   (-.255*leg,.083*width,.094*width,0),
                                   (-.064,.092*width,.107*width,0),(.053,.087*width,.093*width,0)],pants)
        s.part("shin"+side).rings([(-.389*leg,ankle,.096*width,.006),(-.354*leg,ankle-.001,.09*width,0),
                                   (-.116*leg,.077*width,.091*width,0),(.047,.07*width,.075*width,0)],
                                  [tint(pants,.88),pants,pants])
        s.part("shoe"+side).rings([(-.080,.064,.132,.051),(-.057,.066,.135,.052),
                                  (-.014,.065,.124,.049),(.021,.061,.086,.013),
                                  (.068,.052,.065,0)],["241d1c",shoe,shoe,shoe])
        if not s.far:
            s.band(-.008,.006,.043,.017,metal,z=.141)


def tailor(number,outfit):
    head = outfit[0]
    body = json.loads((PEOPLE/f"{head:02}.json").read_text(encoding="utf-8"))
    body["clearance"] = max(.018,body["clearance"])
    if outfit==MIDNIGHT:
        body.update(hips=1.01,span=1.14,leg=1.045,lean=1,clearance=.028)
    elif outfit==PLUM:
        body.update(hips=1.06,span=.96,leg=.963,lean=2,clearance=.043)
    elif outfit==MINT:
        body.update(hips=.961,span=1.126,leg=1.071,lean=2,clearance=.035)
    elif outfit==JADE:
        body.update(hips=1.136,span=.958,leg=1.054,lean=0,clearance=.03)
    elif outfit==LINEN:
        body.update(hips=1.278,span=1.292,leg=.965,lean=2,clearance=.056)
    elif outfit==POPPY:
        body.update(hips=1.13,span=1.004,leg=.989,lean=0,clearance=.043)
    elif outfit==PORT:
        body.update(hips=1.04,span=1.114,leg=.988,lean=4,clearance=.031)
    elif outfit==PEARL:
        body.update(hips=1.166,span=1.035,leg=.972,lean=-1,clearance=.042)
    elif outfit==COURT:
        body.update(hips=1.025,span=1.145,leg=1.05,lean=2,clearance=.024)
    elif outfit==CLOUD:
        body.update(hips=1.17,span=.965,leg=1.06,lean=0,clearance=.048)
    elif outfit==HONEY:
        body.update(hips=1.102,span=1.037,leg=.987,lean=1,clearance=.05)
    elif outfit==GUAVA:
        body.update(hips=1.137,span=1.197,leg=.972,lean=4,clearance=.04)
    elif outfit==IRIS:
        body.update(hips=1.156,span=.974,leg=1.025,lean=0,clearance=.046)
    elif outfit==TRACK:
        body.update(hips=1.205,span=.99,leg=1.017,lean=2,clearance=.048)
    elif outfit==SPRINT:
        body.update(hips=1.092,span=1.186,leg=1.064,lean=3,clearance=.037)
    elif outfit==MOSS:
        body.update(hips=1.24,span=1.249,leg=.941,lean=3,clearance=.065)
    elif outfit==CLARET:
        body.update(hips=1.119,span=.989,leg=1.079,lean=1,clearance=.038)
    elif outfit==DUSK:
        body.update(hips=1.031,span=1.17,leg=1.075,lean=1,clearance=.03)
    elif outfit==SAND:
        body.update(hips=1.036,span=1.106,leg=.979,lean=2,clearance=.037)
    for level in ("near","far"):
        if outfit==DUSK:
            cut_for_dusk(body[level],level=="far")
        s = Cloth(body[level],level=="far")
        if outfit==MIDNIGHT:
            for colour in s.data["colors"]:
                if colour[1]==5:
                    colour[0] = {"68432d":"494344","825438":"716761","8d6347":"99928c",
                                 "7a4f35":"555152"}.get(colour[0],"393433")
            evening(s,body,outfit)
            shades(s,outfit[-1])
        elif outfit==PLUM:
            wrap(s,body,outfit)
        elif outfit==MINT:
            knit(s,body,outfit)
        elif outfit==JADE:
            jade(s,body,outfit)
        elif outfit==LINEN:
            linen(s,body,outfit)
        elif outfit==POPPY:
            poppy(s,body,outfit)
        elif outfit==PORT:
            port(s,body,outfit)
        elif outfit==PEARL:
            resort(s,body,outfit)
        elif outfit==COURT:
            club(s,body,outfit)
        elif outfit==CLOUD:
            cloud(s,body,outfit)
        elif outfit==HONEY:
            honey(s,body,outfit)
        elif outfit==GUAVA:
            guava(s,body,outfit)
        elif outfit==IRIS:
            iris(s,body,outfit)
        elif outfit in (TRACK,SPRINT):
            warmup(s,body,outfit)
        elif outfit==MOSS:
            moss(s,body,outfit)
        elif outfit==CLARET:
            blazer(s,body,outfit)
            handbag(s,outfit[5],outfit[6])
            shades(s,outfit[6])
        elif outfit==DUSK:
            evening(s,body,outfit)
            dusk(s)
        elif outfit==SAND:
            port(s,body,outfit)
            sand(s)
        else:
            blazer(s,body,outfit)
        if outfit not in (COURT,TRACK,SPRINT):
            trousers(s,body,outfit)
        assert set(s.data["parts"])==set(body[level]["parts"])
        tris = sum(len(t)//4 for p,t in s.data["parts"].values())
        print(number,level,tris)
        body[level] = s.data
    (OUT/f"{number:02}.json").write_text(json.dumps(body,separators=(",",":"))+"\n",encoding="utf-8",newline="\n")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for number,outfit in enumerate(LOOKS,1):
        tailor(number,outfit)
    folder = BASE/"figures"
    rig = json.loads((folder/"person.json").read_text(encoding="utf-8"))
    rig["name"] = "The Branches"
    rig["human_rig"].update(folder="models/branches_people",count=len(LOOKS),shoulder_fit={})
    (folder/"branches_resident.json").write_text(json.dumps(rig,indent=2)+"\n",encoding="utf-8",newline="\n")
