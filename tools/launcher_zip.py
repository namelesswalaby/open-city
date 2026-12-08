"""Makes launcher/OpenCity-launcher.zip, the one link a Windows player is sent, and checks
that it has not fallen behind the files it holds.

The zip holds a folder "OpenCity" with two files:
    OpenCity.bat   launcher/OpenCity.bat, as it is in the repository
    Read me.txt    launcher/zip-readme.txt: unzip first, double-click, what Windows may ask

Both are written with Windows line ends (CRLF), whatever this checkout has. The zip is the
same bytes every time it is made from the same files (fixed dates, fixed order), so making
it again with nothing changed leaves git with nothing to commit.

Usage:
    python tools/launcher_zip.py            make it again if it is behind (says which)
    python tools/launcher_zip.py --check    LAUNCHERZIP: PASS, or FAIL if it is behind
    python tools/launcher_zip.py --check --rev HEAD
                                            the same, for the files as committed at HEAD
                                            (the push guard, tools/hooks/pre-push)
    python tools/launcher_zip.py --run      Windows: unzip it and start the .bat with
                                            nothing to fetch (tools/build_launcher.ps1 does)
Any machine with Python can run it: the Mac can mend a stale zip too.
"""
from __future__ import annotations  # "str | None" on the Mac's Python 3.9 (the push guard runs this)

import io
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZIP = "launcher/OpenCity-launcher.zip"
# (what is in the zip) <- (where it comes from in the repository)
HOLDS = [
    ("OpenCity/OpenCity.bat", "launcher/OpenCity.bat"),
    ("OpenCity/Read me.txt", "launcher/zip-readme.txt"),
]
STAMP = (2026, 12, 6, 0, 0, 0)  # every entry's date: fixed, so the bytes do not change


def lf(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n")


def crlf(data: bytes) -> bytes:
    return lf(data).replace(b"\n", b"\r\n")


def read(path: str, rev: str | None) -> bytes | None:
    if rev is None:
        p = ROOT / path
        return p.read_bytes() if p.exists() else None
    got = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=ROOT, capture_output=True)
    return got.stdout if got.returncode == 0 else None


def make(sources: dict[str, bytes]) -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for inside, _ in HOLDS:
            info = zipfile.ZipInfo(inside, STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            info.create_system = 0  # (made "on" Windows: no Unix permissions to carry)
            z.writestr(info, crlf(sources[inside]))
    return out.getvalue()


def behind(zip_bytes: bytes | None, sources: dict[str, bytes]) -> list[str]:
    """What is wrong with the zip, in words; empty when it holds exactly the files."""
    if zip_bytes is None:
        return [f"{ZIP} is missing"]
    try:
        z = zipfile.ZipFile(io.BytesIO(zip_bytes))
    except zipfile.BadZipFile:
        return [f"{ZIP} is not a zip"]
    wrong = []
    names = z.namelist()
    want = [inside for inside, _ in HOLDS]
    for extra in sorted(set(names) - set(want)):
        wrong.append(f"it holds {extra}, which it should not")
    for inside, src in HOLDS:
        if inside not in names:
            wrong.append(f"it has no {inside}")
            continue
        held = z.read(inside)
        if lf(held) != lf(sources[inside]):
            wrong.append(f"its {inside} is not the repository's {src}")
        elif held != crlf(held):
            wrong.append(f"its {inside} has Unix line ends (cmd and Notepad want CRLF)")
    return wrong


def run_it() -> int:
    """Windows only: unzip it into a folder with a space and an apostrophe in its name (in
    .test/, which git leaves out), start the .bat there through cmd with every address
    pointed at nothing, and see it get as far as saying GitHub could not be reached, with
    its OpenCityFiles folder made beside it."""
    import os
    import shutil
    if os.name != "nt":
        print("LAUNCHERZIP note: --run starts the .bat through cmd, so it runs on Windows only")
        return 0
    d = ROOT / ".test" / "launcher_zip" / "a tester's folder"
    shutil.rmtree(d, ignore_errors=True)
    zipfile.ZipFile(ROOT / ZIP).extractall(d)
    bat = d / HOLDS[0][0]
    nowhere = "http://127.0.0.1:9"
    env = dict(os.environ, OC_API=nowhere, OC_SITE=nowhere, OC_RAW=nowhere)
    try:
        p = subprocess.run(["cmd.exe", "/c", str(bat)], cwd=bat.parent, env=env, stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        print("LAUNCHERZIP: FAIL (the unzipped .bat did not finish in 120 s)")
        return 1
    # (cmd's exit code is the pause's, 0: the .bat pauses on a failure so the window stays open)
    ok = "GitHub could not be reached" in p.stdout and (bat.parent / "OpenCityFiles").is_dir()
    shutil.rmtree(d.parent, ignore_errors=True)
    if not ok:
        for line in p.stdout.strip().splitlines()[-6:]:
            print("   " + line)
    print("LAUNCHERZIP " + ("ok" if ok else "FAIL") + ": unzipped, the .bat starts through cmd and, with nothing to fetch, says GitHub could not be reached")
    return 0 if ok else 1


def main() -> int:
    args = sys.argv[1:]
    if "--run" in args:
        return run_it()
    check = "--check" in args
    rev = args[args.index("--rev") + 1] if "--rev" in args else None
    sources = {}
    for inside, src in HOLDS:
        data = read(src, rev)
        if data is None:
            print(f"LAUNCHERZIP: FAIL ({src} not found)")
            return 1
        sources[inside] = data
    if "--break" in args:   # P100: a source changed since the zip was made (the check must go red)
        k = next(iter(sources))
        sources[k] = sources[k] + b"\n"
    wrong = behind(read(ZIP, rev), sources)
    if check:
        if wrong:
            for w in wrong:
                print(f"LAUNCHERZIP note: {w}")
            print(f"LAUNCHERZIP: FAIL ({ZIP} is behind: make it again with `python tools/launcher_zip.py` and commit it)")
            return 1
        print(f"LAUNCHERZIP: PASS ({ZIP} holds the repository's {', '.join(s for _, s in HOLDS)})")
        return 0
    if not wrong:
        print(f"LAUNCHERZIP note: {ZIP} is up to date with {', '.join(s for _, s in HOLDS)}; left as it is")
        return 0
    for w in wrong:
        print(f"LAUNCHERZIP note: it was behind: {w}")
    data = make(sources)
    (ROOT / ZIP).write_bytes(data)
    again = behind(data, sources)
    print(f"LAUNCHERZIP note: made {ZIP}, {len(data):,} bytes; commit it")
    print("LAUNCHERZIP: " + ("PASS" if not again else "FAIL (" + "; ".join(again) + ")"))
    return 0 if not again else 1


if __name__ == "__main__":
    sys.exit(main())
