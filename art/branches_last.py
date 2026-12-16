"""Two evening suits in the last east garden."""
from branches_daywear import panel

DUSK = (23,"31384b","596377","eee9da","303549","262330","b2bbc8")
SAND = (6,"dbc697","735234","bb8447","453534","503727","e1b975")


def cut_for_dusk(source,far):
    # Body 23 has separate swatches for the curls. Keep the face, brows
    # and ears. Re-index just their vertices for a shorter swept-back cut.
    head,faces = source["parts"]["head"]
    max_face = 2 if far else 12
    assert source["colors"][max_face+1][1]==5
    points,skin,index = [],[],{}
    for i in range(0,len(faces),4):
        if faces[i]>max_face:
            continue
        skin.append(faces[i])
        for at in faces[i+1:i+4]:
            if at not in index:
                index[at] = len(index)
                points.extend(head[at*3:at*3+3])
            skin.append(index[at])
    source["parts"]["head"] = [points,skin]


def dusk(s):
    dark,mid,glint = "45302b","5c4035","78564a"
    s.part("head")
    # Hair at the nape and temples, with a wave sweeping away from the part.
    s.rings([(.034,.064,.05,-.062),(.099,.095,.083,-.053),
             (.175,.099,.089,-.038),(.214,.089,.083,-.032)],dark,12)
    s.rings([(.146,.095,.102,.001),(.179,.106,.115,.003),
             (.226,.102,.102,-.009),(.239,.072,.069,-.026)],[dark,mid,mid],14)
    s.rings([(.18,.061,.071,.026),(.215,.083,.102,.025),
             (.251,.072,.093,.024),(.262,.041,.062,.026)],[mid,mid,glint],10,.027)
    s.rings([(.165,.029,.07,.018),(.205,.035,.09,.022),
             (.224,.027,.077,.003),(.234,.018,.045,-.021)],dark,8,-.069)
    for k in (-1,1):
        s.rings([(.079,.007,.016,.038),(.155,.019,.051,.028),
                 (.19,.014,.042,.034)],[dark,mid],8,k*.085)
        panel(s,k,mid,(.004,.075,.124),(.036,.074,.112),(.05,.058,.098),
              (.023,.062,.111),(.005,.066,.122))
    if not s.far:
        s.cut(glint,(-.045,.213,.113),(-.031,.243,.105),(.046,.253,.12),(.063,.246,.118))
        s.cut(glint,(-.097,.198,.077),(-.072,.224,.093),(-.059,.224,.097),(-.08,.197,.106))


def sand(s):
    for swatch in s.data["colors"]:
        if swatch[1]==5:
            swatch[0] = {"1e1717":"4e413b","261d1d":"8b8072","3a312e":"bdb3a4"}.get(swatch[0],"584a43")
    s.part("head")
    # Rimless reading glasses with a thin gold bridge.
    gold = "ebc776"
    for k in (-1,1):
        panel(s,k,gold,(.005,.133,.127),(.078,.137,.106),
              (.074,.129,.108),(.005,.127,.128))
        panel(s,k,gold,(.078,.137,.106),(.096,.125,.01),(.096,.12,.008),(.075,.131,.107))
        panel(s,k,gold,(.008,.103,.127),(.071,.101,.102),
              (.075,.106,.103),(.011,.108,.127))
        if not s.far:
            panel(s,k,"eee6d4",(.05,.126,.114),(.064,.126,.113),
                  (.048,.112,.117),(.044,.112,.118))
    s.cut(gold,(-.015,.12,.131),(-.015,.126,.131),(.015,.126,.131),(.015,.12,.131))
