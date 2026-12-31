"""West 1. Original mono stand-ins, no samples. Run python -B tools/make_branches_sounds.py.
Replace any file under sounds/branches with a WAV of the same name.
The canopy, water, motors and air supply loop. Other takes play once.
"""
import array
import math
from pathlib import Path
import random
import wave

import make_place_sounds
make_place_sounds.set_rate(44100)
from make_place_sounds import (RATE, M, TAU, add, band_noise, burst,
                               loop, lowpass, norm, periodic, ring, tone)

OUT = Path(__file__).resolve().parents[1]/"mods/base/sounds/branches"


def canopy(rng):
    # Two different wind speeds. Fine leaf sounds ride on the slower wash.
    lower = norm(band_noise(rng,M,95,790))
    higher = norm(band_noise(rng,M,1400,5100))
    return loop([a*(.65+.22*math.sin(periodic(i,2))) +
                 b*(.3+.14*math.sin(periodic(i,3))+.1*math.sin(periodic(i,5)))
                 for i,(a,b) in enumerate(zip(lower,higher))])


def water(rng):
    buf = norm(band_noise(rng,M,250,3100),.28)
    # Uneven groups of bubbles at the intake, with a very short rising
    # resonant tail. Sparse larger ones on top of the fine surface noise.
    for i in range(1280):
        at = rng.uniform(0,8.25)
        hz = rng.uniform(450,2700)
        span = rng.uniform(.01,.058)
        amp = (.05+.23*rng.random()**5)*(.68+.28*math.sin(4.7*at))
        add(buf,at,tone(lambda u:hz*(1+.24*u),span,amp,
                        lambda u:min(1,20*u)*math.exp(-5*u)))
    return loop(buf)


def motor(rng):
    fan = loop(norm(band_noise(rng,M,210,1350)))
    return [.38*x + .16*math.sin(periodic(i,760)) +
            .085*math.sin(periodic(i,1520)+.3*math.sin(periodic(i,9))) +
            .032*math.sin(periodic(i,4560)) for i,x in enumerate(fan)]


def ventilation(rng):
    # Two duct resonances and the upper edge of air moving through slats.
    bass = norm(band_noise(rng,M,68,320,3))
    air = norm(band_noise(rng,M,410,2600))
    return [x+.12*math.sin(periodic(i,784))+.035*math.sin(periodic(i,1580))
            for i,x in enumerate(loop([a+.88*b for a,b in zip(bass,air)]))]


def lift(rng):
    guide = loop(norm(band_noise(rng,M,85,410,3)))
    return [x*.6+.17*math.sin(periodic(i,624))+.09*math.sin(periodic(i,1248))+
            .03*math.sin(periodic(i,3120)+.5*math.sin(periodic(i,7)))
            for i,x in enumerate(guide)]


def cup(rng):
    buf = [0.0]*int(4.3*RATE)
    # Lift a cup, pour, stir and set it down. The cavity note rises as
    # the liquid displaces the air. The saucer damps the final strike.
    for at,gain in ((.12,.57),(.205,.26),(2.55,.29),(2.74,.34),(3.06,.21),(3.53,.64),(3.59,.2)):
        for hz,decay,weight in ((822,.035,.2),(1743,.059,.39),(3060,.05,.31),(4261,.021,.13)):
            add(buf,at,ring(hz*(1 if at<2 else .91)*rng.uniform(.99,1.01),decay,weight*gain))
        add(buf,at,burst(rng,.079,.49*gain,400,5500))
        add(buf,at+.018,burst(rng,.13,.17*gain,2000,4900))
    for _ in range(290):
        t = rng.random()
        hz = (920+120*t)*rng.uniform(.52,2.6)
        add(buf,.56+t*1.54,tone(lambda u:hz*(1+.19*u),.027,.04*math.sin(math.pi*t)**.5,
                                lambda u:math.sin(math.pi*u)*math.exp(-3*u)))
    pour = norm(band_noise(rng,int(1.58*RATE),450,5700),.16)
    add(buf,.56,[x*math.sin(math.pi*i/len(pour))**.43 for i,x in enumerate(pour)])
    add(buf,3.51,ring(149,.045,.18))
    return buf


def service(rng):
    # Short wrist actuator, then the two parts of a catch sliding home.
    buf = [0.0]*int(1.45*RATE)
    add(buf,.03,tone(lambda u:290+102*math.sin(u*math.pi)**.6,.46,.042,
                     lambda u:math.sin(math.pi*u)**.75,.24,rng))
    add(buf,.09,burst(rng,.42,.27,730,3300,1.3))
    for t,g in ((.44,.6),(.58,1),(.61,.32)):
        add(buf,t,burst(rng,.085,.56*g,800,5200))
        add(buf,t,ring(219,.021,.18*g))
        add(buf,t,ring(1630,.019,.052*g))
    return buf


def slide(rng):
    buf = [0.0]*int(1.34*RATE)
    for lo,hi,g in ((72,355,.42),(580,2900,.15),(1800,5900,.074)):
        noise = norm(band_noise(rng,int(.92*RATE),lo,hi),g)
        add(buf,.04,[x*math.sin(math.pi*i/len(noise))**.55 for i,x in enumerate(noise)])
    add(buf,.045,tone(lambda u:147+45*math.sin(math.pi*u),.9,.024,
                      lambda u:math.sin(math.pi*u)**.36,.36,rng))
    for t,g in ((.014,.46),(.067,.24),(.94,1),(.982,.52)):
        add(buf,t,burst(rng,.09,.64*g,160,1400))
        add(buf,t,ring(105,.039,.24*g))
        add(buf,t,burst(rng,.057,.25*g,1000,4900))
    return buf


def birds(rng):
    # A short phrase from one crown. Separate calls are spaced in game.
    buf = [0.0]*int(1.6*RATE)
    for start,f0,f1,span in ((.04,2850,3690,.11),(.24,3370,2520,.21),(.68,2860,3300,.09),
                              (.8,2990,3600,.076),(.907,3170,2460,.18)):
        add(buf,start,tone(lambda u:f0+(f1-f0)*u+112*math.sin(9*u),span,.52,
                           lambda u:math.sin(math.pi*u)**1.4,.04,rng))
    return buf


def neighbours(rng):
    # No words or recorded voices. Several distant conversations, each
    # with a changing fundamental and two broad vowel formants. Filter as
    # heard from the next room so no individual voice dominates.
    buf = [0.0]*int(7.6*RATE)
    for base in (114,183,141,202,98,164,135,156,125,175,193,108):
        t = rng.uniform(.03,.55)
        while t<6.6:
            for _ in range(rng.randint(3,9)):
                dur = rng.uniform(.112,.256)
                hz = base*rng.uniform(.88,1.16)
                f1,f2 = rng.choice(((401,1600),(590,1150),(295,2050),(660,1370),(420,920)))
                noise = band_noise(rng,int(dur*RATE),300,1650,1)
                phase = 0.0
                bend = rng.uniform(-.18,.11)
                level = rng.uniform(.3,1)
                for j,x in enumerate(noise):
                    u = j/len(noise)
                    phase += TAU*hz*(1+bend*u+.035*math.sin(4*u))/RATE
                    vowel = .055*math.sin(phase)+.08*math.sin(phase*2)
                    for f,amp in ((f1,.18),(f2,.125)):
                        vowel += amp*math.sin(phase*round(f/hz))
                    buf[int(t*RATE)+j] += level*(vowel+1.28*x)*math.sin(math.pi*u)**1.35
                t += dur*rng.uniform(.8,1.16)
                if t>7.1:
                    break
            t += rng.uniform(.56,2.2)
    return lowpass(buf,1760,2)


def shoe(rng, timber):
    # A padded heel falls onto a board. Stone has a shorter, harder edge.
    # Keep the sole in contact through the roll. No tuned board modes.
    buf = [0.0]*int(.34*RATE)
    def contact(at, seconds, lo, hi, gain, rise):
        band = norm(band_noise(rng,int(seconds*RATE),lo,hi,2),gain)
        add(buf,at,[x*min(1,j/(rise*RATE))*math.exp(-4.5*j/len(band))
                    for j,x in enumerate(band)])
    contact(.015,.12,65,460 if timber else 670,.95,.004)
    contact(.018,.09 if timber else .045,450,2700 if timber else 4700,.30 if timber else .54,.002)
    contact(.036,.162,180,1300,.30,.012)
    roll = rng.uniform(.065,.098)
    contact(roll,.094,130,840,rng.uniform(.26,.44),.009)
    contact(roll-.02,.159,900,5100,rng.uniform(.12,.25),.024)
    return buf


def save(name, samples, bed):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import sounds as S      # (a recording is left alone: mods/base/sounds/recordings.json)
    rel = (OUT/name).resolve().relative_to(Path(__file__).resolve().parents[1]).as_posix()
    if rel in S.recordings():
        print("kept %s: a recording (mods/base/sounds/recordings.json)" % rel)
        return
    foot = name.startswith(("branches_stone_","branches_wood_"))
    if not bed and not foot:
        # A handful of filtered early reflections in the stone gallery.
        direct = lowpass(samples,2600)
        for delay,g in ((.027,.19),(.044,.12),(.078,.09),(.105,.06),(.17,.03)):
            add(samples,delay,[x*g for x in direct])
        for i in range(int(.02*RATE)):
            samples[-1-i] *= i/(.02*RATE)
    rms = math.sqrt(sum(x*x for x in samples)/len(samples))
    gain = min((.044 if foot else .0631)/rms,.67/max(map(abs,samples)))
    data = array.array("h",(round(x*32767*gain) for x in samples))
    with wave.open(str(OUT/name),"wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(data.tobytes())


if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    for i,(name,make) in enumerate((("branches_canopy.wav",canopy),("branches_water.wav",water),
            ("branches_motor.wav",motor),("branches_cup.wav",cup),("branches_service.wav",service),
            ("branches_birds.wav",birds),("branches_neighbours.wav",neighbours),("branches_slide.wav",slide))):
        save(name,make(random.Random(5440+i)),make in (canopy,water,motor))
    save("branches_air.wav",ventilation(random.Random(5448)),True)
    save("branches_lift.wav",lift(random.Random(5449)),True)
    for surface in ("stone","wood"):
        for i in (1,2,3):
            save(f"branches_{surface}_{i}.wav",shoe(random.Random(5450+i),surface=="wood"),False)
