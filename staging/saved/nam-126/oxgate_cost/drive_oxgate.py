"""tools/drive_compare.py of the copy it is started in, with one more line to drive: Oxgate's new pieces."""
import os, sys
sys.path.insert(0, os.path.join(os.getcwd(), "tools"))
import drive_compare as d
# Station Street from the stadium's east side, on west to Third and Depot, Market Road to Main, Main east to Mill Street's line,
# up Mill Street and back, Main east past the mall's north side, and down the mall's east side and along its south side.
d.LEGS["oxgate_new"] = ("-6650,7650;-7250,7650;-7750,7650;-7800,7700;-7850,7750;-7900,7800;-7950,7850;-8005,7896;-8050,7950;"
                        "-7450,7950;-7450,7650;-7450,7050;-7450,7950;-5950,7950;-5950,8450;-6350,8450", 20, 345)
a = sys.argv[1:]
legs = a[a.index("--legs") + 1].split(",") if "--legs" in a else None
sys.exit(d.run(a[1:]) if a[0] == "run" else d.compare(a[1], a[2], legs=legs))
