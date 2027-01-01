#!/usr/bin/env python3
"""Turn animations in a .glb (a humanoid in a T or A pose at rest) into moves for the game's people.

    python tools/move_from_glb.py pack.glb --out mods/base/animations --source "..." --license CC0-1.0 Idle_Loop=stand [Name=ours ...]

A move holds turns, not positions: one quaternion a bone in the figure's own space (+Z the way they face,
+X their left, +Y up; 1 is an arm or leg hanging straight down), and where the hips are, in leg lengths.
So a short person and a tall one both keep their own limbs (core/moves.gd plays it). Only the standard library.
"Name=ours:walk" is one walking cycle: it is turned to begin with the right foot flat under the body, and each ankle's path
is written too ("feet": out to the side in leg lengths, the lowest of the shoe over the ground in the same, and forward in
cycles of two steps), mended so that a foot on the
ground neither slides nor sinks, and one in the air is not lifted so high.
"""
import argparse, json, math, os, struct

FPS = 15
LIFT = 0.08         # metres no walking shoe is lifted past: the packs' clear the ground by 14 cm, a person's by 2 to 6
# ours: (the names the packs give it)
BONES = {
    "hips": ("DEF-hips", "pelvis"), "waist": ("DEF-spine.002", "spine_02"), "chest": ("DEF-spine.003", "spine_03"),
    "head": ("DEF-head", "Head"),
    "upper_l": ("DEF-upper_arm.L", "upperarm_l"), "fore_l": ("DEF-forearm.L", "lowerarm_l"), "hand_l": ("DEF-hand.L", "hand_l"),
    "upper_r": ("DEF-upper_arm.R", "upperarm_r"), "fore_r": ("DEF-forearm.R", "lowerarm_r"), "hand_r": ("DEF-hand.R", "hand_r"),
    "thigh_l": ("DEF-thigh.L", "thigh_l"), "shin_l": ("DEF-shin.L", "calf_l"), "shoe_l": ("DEF-foot.L", "foot_l"),
    "thigh_r": ("DEF-thigh.R", "thigh_r"), "shin_r": ("DEF-shin.R", "calf_r"), "shoe_r": ("DEF-foot.R", "foot_r"),
}
# Which bone ends where the next begins: that line is laid along ours, which hangs down.
NEXT = {"upper": "fore", "fore": "hand", "thigh": "shin", "shin": "shoe"}


def mul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw*bx + ax*bw + ay*bz - az*by, aw*by - ax*bz + ay*bw + az*bx, aw*bz + ax*by - ay*bx + az*bw, aw*bw - ax*bx - ay*by - az*bz)


def inv(q):
    return (-q[0], -q[1], -q[2], q[3])


def rot(q, v):
    return mul(mul(q, (v[0], v[1], v[2], 0.0)), inv(q))[:3]


def unit(q):
    n = math.sqrt(sum(c * c for c in q)) or 1.0
    return tuple(c / n for c in q)


def slerp(a, b, t):
    d = sum(x * y for x, y in zip(a, b))
    if d < 0:
        b, d = tuple(-c for c in b), -d
    if d > 0.9995:
        return unit(tuple(x + (y - x) * t for x, y in zip(a, b)))
    w = math.acos(d)
    s, e = math.sin((1 - t) * w) / math.sin(w), math.sin(t * w) / math.sin(w)
    return tuple(s * x + e * y for x, y in zip(a, b))


def from_down(v):
    """The shortest turn that takes straight down to the direction v."""
    n = math.sqrt(sum(c * c for c in v))
    x, y, z = (c / n for c in v)
    return unit((-z, 0.0, x, 1.0 - y))          # down x v = (-z, 0, x), down . v = -y


class Glb:
    def __init__(self, path):
        raw = open(path, "rb").read()
        n = struct.unpack("<I", raw[12:16])[0]
        self.doc = json.loads(raw[20:20 + n])
        self.bin = raw[20 + n + 8:]
        self.nodes = self.doc["nodes"]
        self.parent = {c: i for i, x in enumerate(self.nodes) for c in x.get("children", [])}
        self.index = {x.get("name"): i for i, x in enumerate(self.nodes)}

    def read(self, accessor):
        a = self.doc["accessors"][accessor]
        if a["componentType"] != 5126:
            raise SystemExit("only float tracks are read")
        v = self.doc["bufferViews"][a["bufferView"]]
        size = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
        at = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        step = v.get("byteStride", size * 4)
        return [struct.unpack_from("<%df" % size, self.bin, at + i * step) for i in range(a["count"])]

    def tracks(self, name):
        anim = next((a for a in self.doc["animations"] if a["name"] == name), None)
        if anim is None:
            raise SystemExit("no move named %s in the file" % name)
        out = {}
        for c in anim["channels"]:
            s = anim["samplers"][c["sampler"]]
            if c["target"]["path"] != "scale":
                out[(c["target"]["node"], c["target"]["path"])] = ([t[0] for t in self.read(s["input"])], self.read(s["output"]))
        return out

    def pose(self, tracks, t):
        """Every named bone's (turn, place) in the file's own space at time t; tracks {} is the rest pose."""
        def local(i, path, rest):
            if (i, path) not in tracks:
                return tuple(self.nodes[i].get(path, rest))
            times, values = tracks[(i, path)]
            if t <= times[0]:
                return values[0]
            for k in range(1, len(times)):
                if t <= times[k]:
                    u = (t - times[k - 1]) / (times[k] - times[k - 1])
                    a, b = values[k - 1], values[k]
                    return slerp(a, b, u) if path == "rotation" else tuple(x + (y - x) * u for x, y in zip(a, b))
            return values[-1]
        done = {}
        def world(i):
            if i not in done:
                q, p = local(i, "rotation", (0, 0, 0, 1)), local(i, "translation", (0, 0, 0))
                if i in self.parent:
                    pq, pp = world(self.parent[i])
                    q, p = mul(pq, q), tuple(a + b for a, b in zip(pp, rot(pq, p)))
                done[i] = (unit(q), p)
            return done[i]
        return {ours: world(next(self.index[n] for n in names if n in self.index)) for ours, names in BONES.items()}


def convert(glb, name):
    rest = glb.pose({}, 0)
    lay = {}
    for b in BONES:
        part, _, side = b.partition("_")
        lay[b] = (0, 0, 0, 1)
        if part in NEXT:
            a, z = rest[b][1], rest[NEXT[part] + "_" + side][1]
            lay[b] = from_down(tuple(q - p for p, q in zip(a, z)))
        elif part == "hand":
            lay[b] = lay["fore_" + side]
    leg = math.dist(rest["thigh_l"][1], rest["shin_l"][1]) + math.dist(rest["shin_l"][1], rest["shoe_l"][1])
    sole = rest["shoe_l"][1][1]
    tracks = glb.tracks(name)
    length = max(t[0][-1] for t in tracks.values())
    count = max(2, round(length * FPS) + 1)
    last, hips, turns = {}, [], {b: [] for b in BONES}
    for k in range(count):
        now = glb.pose(tracks, length * k / (count - 1))
        for b in BONES:
            q = unit(mul(mul(now[b][0], inv(rest[b][0])), lay[b]))
            if b in last and sum(x * y for x, y in zip(q, last[b])) < 0:
                q = tuple(-c for c in q)
            last[b] = q
            turns[b].append([round(c, 4) for c in q])
        mid = [(p + q) / 2 for p, q in zip(now["thigh_l"][1], now["thigh_r"][1])]
        mid[1] -= sole                            # above the ankles' own height, which the game adds back
        hips.append([round(c / leg, 4) for c in mid])
    return {"length": round(length, 4), "loop": name.endswith("_Loop"), "hips": hips, "turns": turns}


def walk_cycle(move):
    """Turn the cycle to begin where the game's does, and write the ankles' mended paths (see the top)."""
    turns, n = move["turns"], len(move["hips"]) - 1
    size, tall = 0.83, 0.08                       # the rig's leg and ankle height, metres (core/human_rig.gd)
    sole = ((0, -0.08, 0.19), (0, -0.08, -0.08))  # toe and heel from the ankle
    def foot(side, k):
        s = 1 if side == "_l" else -1
        at = [h * size for h in move["hips"][k]]
        for bone, v in (("hips", (0.09 * s, 0, 0)), ("thigh" + side, (0, -0.42, 0)), ("shin" + side, (0, -0.41, 0))):
            at = [a + b for a, b in zip(at, rot(turns[bone][k], v))]
        at[1] += tall
        ends = [rot(turns["shoe" + side][k], v) for v in sole]
        i = 0 if ends[0][1] < ends[1][1] else 1
        return at, at[1] + ends[i][1], ends[i][2] - sole[i][2]      # (how far a rolled foot's touching end is from where it is flat)
    # The stretch a foot is down for: from its heel landing, ahead, to its toe leaving, behind.
    paths = {}
    down = {}
    for side in ("_l", "_r"):
        feet = [foot(side, k) for k in range(n)]
        front = max(range(n), key=lambda k: feet[k][0][2])
        held = [front]
        while len(held) < n and feet[(held[-1] + 1) % n][1] < 0.006 and feet[(held[-1] + 1) % n][0][2] < feet[held[-1]][0][2] + 0.01:
            held.append((held[-1] + 1) % n)
        paths[side], down[side] = feet, held
    # How far the ground goes by in a frame, from the middle of each foot's stretch, where it is flat.
    rates = []
    for side in paths:
        flat = [k for k in down[side] if abs(paths[side][k][0][1] - tall) < 0.004]
        a, b = paths[side][flat[0]][0][2], paths[side][flat[-1]][0][2]
        rates.append((a - b) / (down[side].index(flat[-1]) - down[side].index(flat[0])))
    rate = sum(rates) / len(rates)
    stride = rate * n
    # Where in the cycle the right ankle goes by under the body.
    held = down["_r"]
    z = [paths["_r"][k][0][2] for k in held]
    i = next(i for i in range(len(z) - 1) if z[i] >= 0 > z[i + 1])
    start = held[0] + i + z[i] / (z[i] - z[i + 1])
    out = {}
    for side, off in (("_l", 0.5), ("_r", 0.0)):
        fixed = [None] * n
        # A flat foot's ankle is under the body at phase `off`; what is on the ground goes back evenly.
        for k in range(n):
            at, low, _ = paths[side][k]
            fixed[k] = [abs(at[0]), max(0.0, low), at[2], 0.0]
        for j, k in enumerate(down[side]):
            at, low, rolled = paths[side][k]
            phase = ((k - start) / n - off + 0.5) % 1.0 - 0.5
            want = -phase * stride - rolled
            fixed[k] = [abs(at[0]), 0.0, want, want - at[2]]
        # In the air the mending fades from what it was at the toe's leaving to what it is at the heel's landing.
        air = [(down[side][-1] + 1 + j) % n for j in range(n - len(down[side]))]
        a, b = fixed[down[side][-1]][3], fixed[down[side][0]][3]
        for j, k in enumerate(air):
            fixed[k][2] += a + (b - a) * (j + 1) / (len(air) + 1)
            fixed[k][1] *= LIFT / (fixed[k][1] + LIFT)
        out[side] = fixed
    def sample(track, t, turn):
        k = math.floor(t); u = t - k
        a, b = track[k % n], track[(k + 1) % n]
        return unit(slerp(a, b, u)) if turn else [x + (y - x) * u for x, y in zip(a, b)]
    times = [start + j for j in range(n + 1)]
    move["feet"] = {side: [[round(p[0] / size, 4), round(p[1] / size, 4), round(p[2] / stride, 4)]
                           for p in (sample(out[side], t, False) for t in times)] for side in out}
    move["hips"] = [[round(c, 4) for c in sample(move["hips"][:n], t, False)] for t in times]
    for bone in turns:
        new = []
        for t in times:
            q = sample(turns[bone][:n], t, True)
            if new and sum(x * y for x, y in zip(q, new[-1])) < 0:
                q = tuple(-c for c in q)
            new.append([round(c, 4) for c in q])
        turns[bone] = new
    move["stride"] = round(stride / size, 4)
    print("  down for %d and %d of %d frames, two steps %.3f m, mended by up to %.3f m along" % (
        len(down["_l"]), len(down["_r"]), n, stride, max(abs(p[3]) for side in out for p in out[side])))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("glb"); ap.add_argument("moves", nargs="+", help="Name=ours"); ap.add_argument("--out", required=True)
    ap.add_argument("--source", required=True); ap.add_argument("--license", required=True)
    args = ap.parse_args()
    glb = Glb(args.glb)
    os.makedirs(args.out, exist_ok=True)
    for pair in args.moves:
        theirs, _, ours = pair.partition("=")
        ours, _, kind = ours.partition(":")
        move = {"source": args.source + ", " + theirs, "license": args.license, **convert(glb, theirs)}
        if kind == "walk":
            walk_cycle(move)
        with open(os.path.join(args.out, ours + ".json"), "w", newline="\n") as f:
            json.dump(move, f, separators=(",", ":"))
            f.write("\n")
        print(ours, move["length"], "s", len(move["hips"]), "frames")


if __name__ == "__main__":
    main()
