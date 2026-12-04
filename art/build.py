"""Builds Open City's models by running their scripts in Blender, with no window.

    python art/build.py            every model script in art/
    python art/build.py person     just art/person.py

Blender is found from the OC_BLENDER environment variable, or the usual install places.
"""
import glob
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLACES = [
    os.environ.get("OC_BLENDER", ""),
    shutil.which("blender") or "",
    r"G:\Steam\steamapps\common\Blender\blender.exe",
    r"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe",
] + sorted(glob.glob(r"C:\Program Files\Blender Foundation\*\blender.exe"), reverse=True) + [
    "/Applications/Blender.app/Contents/MacOS/Blender",
]


def main():
    blender = next((p for p in PLACES if p and os.path.exists(p)), None)
    if not blender:
        sys.exit("Blender not found. Set OC_BLENDER to the full path of blender.exe.")
    names = sys.argv[1:] or sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(HERE, "*.py")) if not p.endswith("build.py"))
    failed = 0
    for name in names:
        script = os.path.join(HERE, name + ".py")
        run = subprocess.run([blender, "--background", "--factory-startup", "--python-exit-code", "1", "--python", script],
                             capture_output=True, text=True)
        lines = [l for l in run.stdout.splitlines() if l.startswith("OC_BUILD")]
        if run.returncode != 0 or not lines:
            failed += 1
            print("FAILED", name)
            print(run.stdout[-3000:])
            print(run.stderr[-3000:])
        else:
            print("\n".join(lines))            # a script may build several models
    sys.exit(1 if failed else 0)


main()
