"""Check a release zip against this checkout without extracting or launching it."""
import argparse
from pathlib import Path, PurePosixPath
import plistlib
import re
import stat
import struct
import sys
import zipfile

from make_builds import ROOT, SONGS, NOTICES, public_mods, version
from privacy import private_words


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def check_text(raw, words):
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = raw.decode("utf-16")
    elif b"\0" in raw:
        return
    else:
        text = raw.decode("utf-8", errors="replace")
    require(str(ROOT).casefold() not in text.casefold().replace("\\", "/"), "checkout path in package")
    require(not any(word.search(text) for word in words), "private word in package")


def check_pack(data, words):
    # Godot 4.7 puts the directory at the end, with offsets relative to the data base.
    magic, fmt, major, minor, _, flags, base, directory = struct.unpack("<4s5I2Q", data.read(40))
    require(magic == b"GDPC" and (fmt, major, minor) == (4, 4, 7) and flags == 2,
            "expected an unencrypted Godot 4.7 pack")
    data.seek(directory)
    count, = struct.unpack("<I", data.read(4))
    text_files = []
    for _ in range(count):
        length, = struct.unpack("<I", data.read(4))
        name = data.read(length).rstrip(b"\0").decode("utf-8")
        offset, size, _, entry_flags = struct.unpack("<QQ16sI", data.read(36))
        require(not entry_flags and base + offset + size <= directory, "invalid pack entry")
        require(not name.casefold().startswith(SONGS.as_posix() + "/"), "songs inside pack")
        require(not name.startswith(("docs/", "tools/")) or name == "tools/step_systems.gd",
                "unexpected tool or document in pack")
        if name.endswith((".gd", ".gdshader", ".gdshaderinc", ".json", ".txt", ".md", ".cfg",
                          ".import", ".remap", ".tscn", ".tres", ".svg", ".xml", ".ini", ".csv")):
            text_files.append((base + offset, size))
    for offset, size in sorted(text_files):
        data.seek(offset)
        check_text(data.read(size), words)


def check_program(package, mac):
    if mac:
        contents = "Open City.app/Contents/"
        info = plistlib.loads(package.read(contents + "Info.plist"))
        executable = contents + "MacOS/" + info["CFBundleExecutable"]
        require(package.getinfo(executable).external_attr >> 16 & 0o111, "Mac program lacks execute permission")
        with package.open(executable) as program:
            magic = program.read(4)
        require(magic in (b"\xca\xfe\xba\xbe", b"\xca\xfe\xba\xbf", b"\xcf\xfa\xed\xfe"), "expected 64-bit Mac program")
        pack = contents + "Resources/Open City.pck"
    else:
        with package.open("OpenCity.exe") as program:
            require(program.read(2) == b"MZ", "expected Windows program")
        pack = "OpenCity.pck"
    return pack


def check(path, songs=False):
    label = f"Open City {version()}"
    match = re.fullmatch(re.escape(label) + r"( dirty)? (mac|windows)\.zip", path.name)
    require(match, "wrong package name or version")
    mac = match[2] == "mac"
    with zipfile.ZipFile(path) as package:
        files = [item for item in package.infolist() if not item.is_dir()]
        names = {item.filename for item in files}
        require(len(names) == len(files), "duplicate file")
        for item in files:
            name = item.filename
            parts = PurePosixPath(name).parts
            require(not name.startswith("/") and "\\" not in name and ".." not in parts
                    and not stat.S_ISLNK(item.external_attr >> 16), "unsafe package path")
        prefix = SONGS.as_posix() + "/"
        has_songs = any(name.casefold().startswith(prefix) for name in names)
        require(songs or not has_songs, "unexpected songs")
        require(not songs or prefix + "mod.json" in names, "missing songs mod")
        for name in ("LICENSE", "docs/credits.md", *("licences/godot-" + f for f in NOTICES)):
            require(name in names and package.getinfo(name).file_size, "missing " + name)
        for name in ("LICENSE", "docs/credits.md"):
            require(package.read(name) == (ROOT / name).read_bytes(), "wrong " + name)
        required = {p.as_posix() for p in public_mods()}
        missing = sorted(required - names)
        require(not missing, "missing loose mod file " + next(iter(missing), ""))
        allowed = required | {"LICENSE", "docs/credits.md", "BUILD.txt", "OpenCity.exe", "OpenCity.pck"}
        allowed.update("licences/godot-" + f for f in NOTICES)
        for name in names:
            if mac and name.startswith("Open City.app/Contents/"):
                require(not {"tools", "docs"}.intersection(PurePosixPath(name).parts),
                        "unexpected tool or document")
                continue
            if songs and name.startswith(prefix):
                require("tools" not in PurePosixPath(name).parts and not name.endswith((".py", ".pyc")), "unexpected tool")
                continue
            require(name in allowed and (not mac or name not in ("OpenCity.exe", "OpenCity.pck")), "unexpected file")
        build = package.read("BUILD.txt").decode()
        require(re.fullmatch(re.escape(label + (match[1] or "")) + r"\n[0-9a-f]{40,64}\n", build), "invalid build record")
        pack = check_program(package, mac)
        words = [re.compile(r"(?<![A-Za-z0-9])" + re.escape(word) + r"(?![A-Za-z0-9])", re.I)
                 for word in private_words()]
        with package.open(pack) as data:
            check_pack(data, words)
        for item in files:
            name = item.filename
            if name == pack or name.endswith((".exe", ".glb", ".png", ".wav", ".mp3", ".ogg", ".icns")):
                continue
            check_text(package.read(item), words)
        require(package.testzip() is None, "damaged zip")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packages", type=Path, nargs="+", help="ZIP files or the directory containing both releases")
    parser.add_argument("--songs", action="store_true")
    args = parser.parse_args()
    for path in args.packages:
        if path.is_dir():
            for platform in ("mac", "windows"):
                check(path / f"Open City {version()} {platform}.zip", args.songs)
        else:
            check(path, args.songs)
    print("BUILDS: PASS")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, RuntimeError, struct.error) as error:
        sys.exit(f"BUILDS: FAIL {error}")
