"""Compares the game's land, square for square, with tools/check_scatter.py's (the kept Python
copy of DEVLOG.md "Windows 28", part 3). tools/land.gd (-- --host --map=base:region --land)
writes every open square's land as the game works it out and runs this:

    python tools/land_compare.py GAME_LANDS.txt HEDGED [MAP.json] [--break=...]

GAME_LANDS.txt has one line a square: "i j name plot u v colour" ("-" where there is none).
HEDGED is the number of hedged lines the game counted. check_scatter.py is run in this
process (its own verdicts are not this check's: its fixed numbers may be for another map) and
its own "lands" and "hedged" are compared. And every square the game does not find open must be built on
with approval (tools/built_squares.py, NAM-90). Ends LANDCOMPARE: PASS or FAIL (and exits 1).
"""
import contextlib, io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import built_squares
flags = [a for a in sys.argv[1:] if a.startswith("--")]   # passed on to check_scatter.py (--break=earth, to show this can fail)
pos = [a for a in sys.argv[1:] if not a.startswith("--")]
game_path, game_hedged = pos[0], int(pos[1])
map_path = pos[2] if len(pos) > 2 else os.path.join(HERE, "..", "mods", "base", "maps", "region.json")

argv = sys.argv
src = open(os.path.join(HERE, "check_scatter.py"), encoding="utf-8").read()
py = {"__file__": os.path.join(HERE, "check_scatter.py"), "__name__": "check_scatter"}
sys.argv = [os.path.join(HERE, "check_scatter.py"), map_path] + flags
with contextlib.redirect_stdout(io.StringIO()):
    try:
        exec(compile(src, "check_scatter.py", "exec"), py)
    except SystemExit:
        pass                        # (it ends with its own verdict and exit code)
sys.argv = argv

lands, hedged = py["lands"], py["hedged"]
game = {}
for line in open(game_path, encoding="utf-8"):
    f = line.split()
    if len(f) != 7:
        continue
    plot = None if f[3] == "-" else (f[3], int(f[4]), int(f[5]))
    game[(int(f[0]), int(f[1]))] = (f[2], plot, None if f[6] == "-" else f[6])

differ = [k for k in lands if game.get(k) != lands[k]]
extra = [k for k in game if k not in lands]
print("LANDCOMPARE: %d squares in Python, %d in the game; %d differ%s; %d only in the game; hedged lines: Python %d, the game %d" % (
    len(lands), len(game), len(differ), (" (first %s: Python %s, the game %s)" % (differ[0], lands[differ[0]], game.get(differ[0]))) if differ else "",
    len(extra), hedged, game_hedged))
lost, back = built_squares.compare(set(game))
print("LANDCOMPARE: " + built_squares.said(lost, back))
ok = lands and not differ and not extra and hedged == game_hedged and not lost and not back
print("LANDCOMPARE: %s" % ("PASS" if ok else "FAIL"))
sys.exit(0 if ok else 1)
