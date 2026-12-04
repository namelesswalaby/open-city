"""Work out the angles for an arm pose from where the hand should be.

    python tools/arm_pose.py right -0.19 1.40 0.50
    python tools/arm_pose.py left  -0.19 1.45 0.84

The point is in the figure model's own space, in metres: x to the figure's left (so the
right hand is at negative x), y up from the feet, z ahead. It prints the two entries for
a pose in the figure file (mods/<mod>/figures/<name>.json, under "poses"): the upper arm
as [x, y, z] and the forearm as one number. If the point is out of reach the arm points
at it, straight, and the tool says how far short the hand falls.

The measurements below are base:person's (art/person.py): shoulder joints 0.265 m either
side of the middle and 1.44 m up, 0.30 m from shoulder to elbow, 0.325 m from elbow to
the middle of the hand. Change them for another figure.
"""
import math
import sys

SHOULDER_X, SHOULDER_Y = 0.265, 1.44
UPPER, FORE = 0.30, 0.325


def arm(side, hand):
    """side: +1 for the left arm, -1 for the right. Returns (upper [x, y, z], forearm x, where the hand ends up, how far the point was)."""
    s = (SHOULDER_X * side, SHOULDER_Y, 0.0)
    d = [hand[i] - s[i] for i in range(3)]
    yaw = math.atan2(d[0], d[2])                     # turn the whole arm about the upright axis to face the point
    ahead, up = math.hypot(d[0], d[2]), d[1]
    far = math.hypot(ahead, up)
    reach = min(far, UPPER + FORE - 0.004)
    ahead, up = ahead * reach / far, up * reach / far
    below = math.atan2(-up, ahead)                   # how far below level the line from shoulder to hand runs
    bend = math.acos((UPPER * UPPER + reach * reach - FORE * FORE) / (2 * UPPER * reach))
    down = below + bend                              # the upper arm points this far below level (the elbow hangs down)
    upper_x = -(math.pi / 2 - down)
    elbow = (UPPER * math.cos(down), -UPPER * math.sin(down))
    rise = math.atan2(up - elbow[1], ahead - elbow[0])
    fore_x = -(math.pi / 2 + rise) - upper_x
    ends = (s[0] + math.sin(yaw) * ahead, s[1] + up, s[2] + math.cos(yaw) * ahead)
    return [round(upper_x, 3), round(yaw, 3), 0], round(fore_x, 3), tuple(round(c, 3) for c in ends), far


if __name__ == "__main__":
    if len(sys.argv) != 5 or sys.argv[1] not in ("left", "right"):
        sys.exit(__doc__)
    name = "l" if sys.argv[1] == "left" else "r"
    upper, fore, ends, far = arm(1 if name == "l" else -1, [float(a) for a in sys.argv[2:5]])
    print('"upper_arm_%s": %s, "forearm_%s": %s' % (name, upper, name, fore))
    short = far - (UPPER + FORE - 0.004)
    print("the hand ends up at %s%s" % (ends, "  (%.2f m short of the point: out of reach)" % short if short > 0 else ""))
