#!/usr/bin/env python3
"""Turn a video of one person into a move for the game's people (core/moves.gd; the steps: docs/moves_from_video.md).

    python tools/move_from_video.py clip.mp4 --model pose_landmarker_heavy.task --out mods/base/animations --name check_watch
        --source "Gemini video, made for this game" --license MIT [--from 1.0] [--to 4.5] [--once] [--stands]

MediaPipe (Apache 2.0; `pip install mediapipe opencv-python-headless`) finds 33 points of the body in every frame, with depth. This
makes them turns of the game's joints, evens out the trembling, and joins the end to the beginning unless --once. MediaPipe and
its model are tools here: nothing of theirs goes in the game. Film one person, whole body, turned no more than half away.
"""
import argparse, json, math, os, sys

FPS = 15
NOSE, EAR, SHOULDER, ELBOW, WRIST, PINKY, INDEX, HIP, KNEE, ANKLE, HEEL, TOE = 0, 7, 11, 13, 15, 17, 19, 23, 25, 27, 29, 31


def sub(a, b): return [x - y for x, y in zip(a, b)]
def add(a, b): return [x + y for x, y in zip(a, b)]
def mid(a, b): return [(x + y) / 2 for x, y in zip(a, b)]
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def cross(a, b): return [a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0]]
def unit(a):
    n = math.sqrt(dot(a, a)) or 1.0
    return [x / n for x in a]


def mul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return [aw*bx + ax*bw + ay*bz - az*by, aw*by - ax*bz + ay*bw + az*bx, aw*bz + ax*by - ay*bx + az*bw, aw*bw - ax*bx - ay*by - az*bz]


def inv(q): return [-q[0], -q[1], -q[2], q[3]]
def rot(q, v): return mul(mul(q, [*v, 0.0]), inv(q))[:3]


def slerp(a, b, t):
    d = dot(a, b)
    if d < 0:
        b, d = [-c for c in b], -d
    if d > 0.9995:
        return unit([x + (y - x) * t for x, y in zip(a, b)])
    w = math.acos(d)
    return [(math.sin((1 - t) * w) * x + math.sin(t * w) * y) / math.sin(w) for x, y in zip(a, b)]


def basis(left, up):
    """The turn whose +Y is `up` and whose +X is as near `left` as can be."""
    y = unit(up); z = unit(cross(left, y)); x = cross(y, z)
    m = [[x[0], y[0], z[0]], [x[1], y[1], z[1]], [x[2], y[2], z[2]]]
    t = m[0][0] + m[1][1] + m[2][2]
    if t > 0:
        s = math.sqrt(t + 1) * 2
        return [(m[2][1] - m[1][2]) / s, (m[0][2] - m[2][0]) / s, (m[1][0] - m[0][1]) / s, s / 4]
    i = max(range(3), key=lambda k: m[k][k]); j, k = (i + 1) % 3, (i + 2) % 3
    s = math.sqrt(1 + m[i][i] - m[j][j] - m[k][k]) * 2
    q = [0.0] * 4
    q[i], q[j], q[k], q[3] = s / 4, (m[j][i] + m[i][j]) / s, (m[k][i] + m[i][k]) / s, (m[k][j] - m[j][k]) / s
    return q


def hang(on, v):
    """The turn of a limb that lies along v and hangs from a part turned `on`, with no twist of its own."""
    x, y, z = unit(rot(inv(on), v))
    return mul(on, unit([-z, 0.0, x, 1.0 - y]) if y < 0.9999 else [1.0, 0.0, 0.0, 0.0])


def points(video, model, start, end):
    """The 33 points of every frame, in metres from between the hips: +X the camera's right, +Y up, +Z to the camera."""
    import cv2, mediapipe as mp
    from mediapipe.tasks import python as tasks
    from mediapipe.tasks.python import vision
    film = cv2.VideoCapture(video)
    rate = film.get(cv2.CAP_PROP_FPS) or 24.0
    finder = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
        base_options=tasks.BaseOptions(model_asset_path=model), running_mode=vision.RunningMode.VIDEO))
    out, times, missed, n = [], [], 0, 0
    while True:
        ok, frame = film.read()
        if not ok:
            break
        t = n / rate; n += 1
        if t < start or (end and t > end):
            continue
        got = finder.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)), int(t * 1000))
        if not got.pose_world_landmarks:
            missed += 1
            continue
        out.append([[p.x, -p.y, -p.z] for p in got.pose_world_landmarks[0]]); times.append(t)
    finder.close()
    print("%d frames read, nobody found in %d" % (len(out) + missed, missed))
    if len(out) < 8 or missed > len(out) / 10:
        sys.exit("too few frames with a person in them")
    return out, times


def evened(track, times, width):
    """Each point averaged with its neighbours in time, the near ones most."""
    out = []
    for t in times:
        w = [math.exp(-((u - t) / width) ** 2 / 2) for u in times]
        s = sum(w); near = [i for i, x in enumerate(w) if x > 0.01]
        out.append([[sum(w[i] * track[i][p][c] for i in near) / s for c in range(3)] for p in range(33)])
    return out


def turned_front(track):
    """The whole film turned so that the hips face +Z on the average."""
    l = [sum(c) for c in zip(*(sub(f[HIP], f[HIP + 1]) for f in track))]
    a = math.atan2(l[2], l[0]); c, s = math.cos(a), math.sin(a)
    return [[[c * p[0] + s * p[2], p[1], -s * p[0] + c * p[2]] for p in f] for f in track]


def joints(f, tips=False, rolls=None):
    """One picture's turns. `rolls`: each wrist's roll in the picture before, kept here from one to the next: a wrist at the far end of its roll
    goes on from there, and does not spring to the other end."""
    rolls = {} if rolls is None else rolls
    hip, neck = mid(f[HIP], f[HIP + 1]), mid(f[SHOULDER], f[SHOULDER + 1])
    back = sub(neck, hip)
    q = {"chest": basis(sub(f[SHOULDER], f[SHOULDER + 1]), back)}
    # The hips stay near upright: the film shows the back's lean, not where in the back it bends.
    q["hips"] = basis(sub(f[HIP], f[HIP + 1]), [back[0] * 0.3, back[1], back[2] * 0.3])
    q["waist"] = slerp(q["hips"], q["chest"], 0.5)
    ears = mid(f[EAR], f[EAR + 1]); bow = sub(ears, neck); left = sub(f[EAR], f[EAR + 1])
    nose = sub(f[NOSE], ears)                    # a level head's nose is a little under its ears
    up = cross(unit(nose), unit(left)); tip = 0.2
    q["head"] = basis(left, [u * math.cos(tip) + n * math.sin(tip) for u, n in zip(unit(up), unit(nose))])
    for i, side in enumerate(("_l", "_r")):
        q["upper" + side] = hang(q["chest"], sub(f[ELBOW + i], f[SHOULDER + i]))
        q["fore" + side] = hang(q["upper" + side], sub(f[WRIST + i], f[ELBOW + i]))
        fore = q["fore" + side]
        hand = slerp(fore, hang(fore, sub(mid(f[PINKY + i], f[INDEX + i]), f[WRIST + i])), 0.5)
        # How the wrist is rolled: the first finger's side of a hand that hangs is ahead (+Z). The forearm takes half of it.
        over = rot(inv(hand), sub(f[INDEX + i], f[PINKY + i]))
        roll = math.atan2(over[0], over[2])
        if side in rolls:
            roll += math.tau * round((rolls[side] - roll) / math.tau)
        rolls[side] = roll
        roll = max(-2.4, min(2.4, roll))
        q["fore" + side] = mul(fore, [0.0, math.sin(roll / 4), 0.0, math.cos(roll / 4)])
        q["hand" + side] = mul(hand, [0.0, math.sin(roll / 2), 0.0, math.cos(roll / 2)])
        q["thigh" + side] = hang(q["hips"], sub(f[KNEE + i], f[HIP + i]))
        q["shin" + side] = hang(q["thigh" + side], sub(f[ANKLE + i], f[KNEE + i]))
        ahead = sub(f[TOE + i], f[HEEL + i])
        across = cross([0, 1, 0], ahead)
        q["shoe" + side] = basis(across, cross(ahead, across) if tips else [0, 1, 0])
    return q, math.atan2(bow[2], bow[1])


def read_points(path, film, times):
    """Joints that somebody else read from the same film (Gemini does it from ten labelled stills: docs/moves_from_video.md), put at
    the film's own times, as the 33 points. In centimetres, +X the person's left, +Z ahead. Which way the palms face is the film's."""
    with open(path) as f:
        given = json.load(f)
    at = {name: i + 1 for i, name in enumerate(given["order"])}
    rows, film = given["rows"], turned_front(film)
    def where(name, t):
        k = max(i for i in range(len(rows) - 1) if rows[i][0] <= t or i == 0)
        u = min(1.0, max(0.0, (t - rows[k][0]) / (rows[k + 1][0] - rows[k][0])))
        return [(a + (b - a) * u) / 100 for a, b in zip(rows[k][at[name]], rows[k + 1][at[name]])]
    out = []
    for f, t in zip(film, times):
        new = [list(p) for p in f]                  # (the legs stay the film's)
        new[NOSE] = where("nose", t)
        for i, side in enumerate(("_l", "_r")):
            for point, name in ((EAR, "ear"), (SHOULDER, "shoulder"), (ELBOW, "elbow"), (WRIST, "wrist"), (HIP, "hip")):
                new[point + i] = where(name + side, t)
            tips, across = where("fingers" + side, t), sub(f[INDEX + i], f[PINKY + i])
            new[INDEX + i] = [a + b / 2 for a, b in zip(tips, across)]
            new[PINKY + i] = [a - b / 2 for a, b in zip(tips, across)]
            for point in (KNEE, ANKLE, HEEL, TOE):
                new[point + i] = [a + b - c for a, b, c in zip(f[point + i], new[HIP + i], f[HIP + i])]
        out.append(new)
    return out


def read_stills(path):
    """The same, where the joints came with the way each palm faces ("palm_l", "palm_r"): no film is needed then. The legs stand, unless
    hips, knees and ankles came too (a kneel, a seat): then "planted" ("l" or "r") names the foot that never leaves its place, and "free" one that is off the ground."""
    with open(path) as f:
        given = json.load(f)
    at = {name: i + 1 for i, name in enumerate(given["order"])}
    rows = given["rows"]
    times = [rows[0][0] + i / 20 for i in range(math.ceil((rows[-1][0] - rows[0][0]) * 20 - 1e-6) + 1)]      # (the last still is always reached)
    def where(name, t):
        k = max(i for i in range(len(rows) - 1) if rows[i][0] <= t + 1e-6)
        u = min(1.0, (t - rows[k][0]) / (rows[k + 1][0] - rows[k][0])); u = u * u * (3 - 2 * u)
        return [(a + (b - a) * u) / 100 for a, b in zip(rows[k][at[name]], rows[k + 1][at[name]])]
    out = []
    for t in times:
        f = [[0.0, 0.0, 0.0]] * 33
        f[NOSE] = where("nose", t)
        for i, side in enumerate(("_l", "_r")):
            for point, name in ((EAR, "ear"), (SHOULDER, "shoulder"), (ELBOW, "elbow"), (WRIST, "wrist")):
                f[point + i] = where(name + side, t)
            tips = where("fingers" + side, t); along = unit(sub(tips, f[WRIST + i])); palm = where("palm" + side, t)
            palm = unit(sub(palm, [c * dot(palm, along) for c in along]))
            thumb = cross(palm, along) if i == 0 else cross(along, palm)      # from the little finger to the first
            f[INDEX + i] = [a + 0.04 * b for a, b in zip(tips, thumb)]
            f[PINKY + i] = [a - 0.04 * b for a, b in zip(tips, thumb)]
            x = 0.1 if i == 0 else -0.1
            f[HIP + i] = [x, 0.0, 0.0]; f[KNEE + i] = [x, -0.42, 0.01]; f[ANKLE + i] = [x, -0.83, 0.0]
            f[HEEL + i] = [x, -0.85, -0.05]; f[TOE + i] = [x, -0.85, 0.15]
            if "knee" + side in at:
                f[HIP + i], f[KNEE + i], f[ANKLE + i] = [where(n + side, t) for n in ("hip", "knee", "ankle")]
                # A heel that lifts tips the shoe onto its toes: 8 cm up is flat, 14 cm more is on the toes.
                tip = math.radians(70) * max(0.0, min(1.0, (f[ANKLE + i][1] - 0.08) / 0.14))
                f[HEEL + i] = f[ANKLE + i]; f[TOE + i] = add(f[ANKLE + i], [0.0, -0.2 * math.sin(tip), 0.2 * math.cos(tip)])
                if side[1:] in given.get("free", ""):        # a foot off the ground goes on square from its shin
                    shin = unit(sub(f[ANKLE + i], f[KNEE + i])); toes = unit(sub([0.0, 0.0, 1.0], [c * shin[2] for c in shin]))
                    f[TOE + i] = [a + 0.2 * b for a, b in zip(f[ANKLE + i], toes)]
        out.append(f)
    return out, times, given.get("planted", "")


def within(move):
    """No hand or forearm turned further on the one before it than the game allows (LIMITS in core/moves.gd)."""
    turns = move["turns"]
    for side in ("_l", "_r"):
        for bone, on, most in (("fore", "upper", 168.0), ("hand", "fore", 113.0)):
            worst = 0.0
            for k, q in enumerate(turns[bone + side]):
                own = mul(inv(turns[on + side][k]), q)
                own = own if own[3] >= 0 else [-c for c in own]
                bend = 2 * math.degrees(math.acos(min(1.0, own[3]))); worst = max(worst, bend)
                if bend > most:
                    turns[bone + side][k] = [round(c, 4) for c in mul(turns[on + side][k], slerp([0.0, 0.0, 0.0, 1.0], own, most / bend))]
            if worst > most:
                print("%s is turned %.0f degrees: held to %.0f" % (bone + side, worst, most))
    return move


def upright(frames, bows, sinks):
    """A film that begins with somebody standing straight and looking ahead: whatever lean or turn is read there is the
    reading's own mistake, so it is taken out of the whole film (the arms go with the chest). A head bent to look down is read much too level, but
    the ears are seen to sink towards the shoulders: that sinking is added to its bend."""
    wrong = {b: inv(frames[0][b]) for b in ("hips", "waist", "chest", "head")}
    for q, bow in zip(frames, bows):
        was = q["chest"]
        for b in wrong:
            q[b] = unit(mul(q[b], wrong[b]))
        sink = (bow - bows[0]) / 2 if sinks else 0.0
        q["head"] = unit(mul(q["head"], [math.sin(sink), 0.0, 0.0, math.cos(sink)]))
        mend = mul(q["chest"], inv(was))
        for b in q:
            if b[:-2] in ("upper", "fore", "hand"):
                q[b] = unit(mul(mend, q[b]))
    return frames


def convert(track, times, loop, stands=False, sinks=True, planted=""):
    rolls = {}
    frames, bows = zip(*[joints(f, bool(planted), rolls) for f in turned_front(evened(track, times, 0.07))])
    if stands:
        upright(frames, bows, sinks)
    for a, b in zip(frames, frames[1:]):
        for bone in b:
            if dot(a[bone], b[bone]) < 0:
                b[bone] = [-c for c in b[bone]]
    length = times[-1] - times[0]
    def at(t):
        t += times[0]
        i = max(0, min(len(times) - 2, next((k for k in range(1, len(times)) if times[k] >= t), len(times) - 1) - 1))
        u = min(1.0, max(0.0, (t - times[i]) / (times[i + 1] - times[i])))
        return {b: slerp(frames[i][b], frames[i + 1][b], u) for b in frames[0]}
    join = min(0.5, length / 4) if loop else 0.0      # the last half second runs over into the first
    length -= join
    count = max(2, round(length * FPS) + 1)
    turns = {b: [] for b in frames[0]}
    for k in range(count):
        t = length * k / (count - 1)
        q = at(t)
        if t < join:
            over, u = at(length + t), t / join
            q = {b: slerp(over[b], q[b], u * u * (3 - 2 * u)) for b in q}
        for b in q:
            if turns[b] and dot(q[b], turns[b][-1]) < 0:
                q[b] = [-c for c in q[b]]
            turns[b].append(q[b])
    # Where the hips are, if both legs are as long as the game's and the lower foot is on the ground.
    hips = []
    for k in range(count):
        drop = [rot(turns["thigh" + s][k], [0, -0.42, 0])[1] + rot(turns["shin" + s][k], [0, -0.41, 0])[1] for s in ("_l", "_r")]
        hips.append([0.0, round(-min(drop) / 0.83, 4), 0.0])
    if planted:          # the hips go where that foot lets them
        foot = [add(rot(turns["thigh_" + planted][k], [0, -0.42, 0]), rot(turns["shin_" + planted][k], [0, -0.41, 0])) for k in range(count)]
        for at_hips, here in zip(hips, foot):
            at_hips[0] = round((foot[0][0] - here[0]) / 0.83, 4); at_hips[2] = round((foot[0][2] - here[2]) / 0.83, 4)
    return {"length": round(length, 4), "loop": loop, "hips": hips, "turns": {b: [[round(c, 4) for c in q] for q in turns[b]] for b in turns}}


def faces(rows, times):
    """The face's four numbers at each of these times, from rows that begin with their time."""
    out = []
    for t in times:
        n = min(max(1, sum(row[0] <= t for row in rows)), len(rows) - 1)
        a, b = rows[n - 1], rows[n]
        by = min(1.0, max(0.0, (t - a[0]) / max(0.0001, b[0] - a[0])))
        out.append([round(x + (y - x) * by, 3) for x, y in zip(a[1:], b[1:])])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", help="the film, or \"stills\": all of it is in --points, palms too"); ap.add_argument("--model", default=""); ap.add_argument("--out", required=True); ap.add_argument("--name", required=True)
    ap.add_argument("--source", required=True); ap.add_argument("--license", required=True)
    ap.add_argument("--from", dest="start", type=float, default=0.0); ap.add_argument("--to", type=float, default=0.0)
    ap.add_argument("--once", action="store_true", help="done once, not over and over")
    ap.add_argument("--stands", action="store_true", help="it begins with the person standing straight, looking ahead")
    ap.add_argument("--points", default="", help="a .json of joints read from the same film by Gemini, used in place of MediaPipe's")
    args = ap.parse_args()
    planted = ""
    if args.video == "stills":
        track, times, planted = read_stills(args.points)
    else:
        track, times = points(args.video, args.model, args.start, args.to)
    if args.points and args.video != "stills":
        track = read_points(args.points, evened(track, times, 0.07), times)
    move = {"source": args.source, "license": args.license, **within(convert(track, times, not args.once, args.stands, not args.points, planted))}
    face = json.load(open(args.points)).get("face") if args.points else None
    if face and any(any(row[1:]) for row in face):          # [time, smile, mouth open, brows, eyes narrowed], read off at the move's own frames
        move["face"] = faces(face, [move["length"] * k / (len(move["hips"]) - 1) for k in range(len(move["hips"]))])
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, args.name + ".json"), "w", newline="\n") as f:
        json.dump(move, f, separators=(",", ":")); f.write("\n")
    print(args.name, move["length"], "s", len(move["hips"]), "frames")
    sys.stdout.flush()


if __name__ == "__main__":
    main()
