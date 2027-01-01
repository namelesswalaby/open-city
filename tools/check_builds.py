"""Check a release zip against this checkout without extracting or launching it."""
import argparse
import json
from pathlib import Path, PurePosixPath
import plistlib
import re
import stat
import struct
import sys
import zipfile

from make_builds import ROOT, SONGS, NOTICES, public_mods, version
from make_builds import CLAUDE, STORIES, verify_songs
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


def check_pack(data, words, proof=False):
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
        require(not name.startswith(("docs/", "tools/")) or name == "tools/step_systems.gd"
                or (proof and name == "tools/radio.gd"),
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


def check_radio(names, read, songs):
    prefix = SONGS.as_posix() + "/"
    files = {name[len(prefix):] for name in names if name.casefold().startswith(prefix)}
    require(songs or not files, "unexpected songs")
    if songs:
        verify_songs(files, lambda name: read(prefix + name))
    for folder, dial, count in ((CLAUDE, 103.5, 70), (Path("mods/example/radio/open_frequency"), 88.1, 1)):
        station = folder.as_posix() + "/station.json"
        require(station in names, "missing " + station)
        data = json.loads(read(station))
        require(not data.get("off_air") and data.get("dial") == dial, "wrong dial or off air " + station)
        tracks = [item["file"] for item in data["tracks"]]
        require(len(set(tracks)) == count, "wrong track count " + station)
        require(not STORIES.intersection(tracks), "archived story on air")
        if dial == 88.1:
            require(tracks == ["notice.ogg"] and data["tracks"][0].get("kind") == "hosts",
                    "missing example notice")
        for track in tracks:
            name = folder.as_posix() + "/" + track
            require(name in names and read(name), "missing or empty track " + name)
        require(read(station) == (ROOT / station).read_bytes(), "wrong station list " + station)


def check_proof(path, label, songs):
    names = {file.relative_to(path).as_posix() for file in path.rglob("*") if file.is_file()}
    read = lambda name: (path / name).read_bytes()
    check_radio(names, read, songs)
    check_loose(names, read, label)
    words = patterns()
    with (path / "OpenCity.pck").open("rb") as data:
        check_pack(data, words, proof=True)
    for name in names:
        if not name.endswith((".pck", ".glb", ".png", ".wav", ".mp3", ".ogg")):
            check_text(read(name), words)


def patterns():
    return [re.compile(r"(?<![A-Za-z0-9])" + re.escape(word) + r"(?![A-Za-z0-9])", re.I)
            for word in private_words()]


def check_loose(names, read, label):
    for name in ("LICENSE", "docs/credits.md", *("licences/godot-" + f for f in NOTICES)):
        require(name in names and read(name), "missing " + name)
    for name in ("LICENSE", "docs/credits.md"):
        require(read(name) == (ROOT / name).read_bytes(), "wrong " + name)
    required = {p.as_posix() for p in public_mods()}
    missing = sorted(required - names)
    require(not missing, "missing loose mod file " + next(iter(missing), ""))
    build = read("BUILD.txt").decode()
    require(re.fullmatch(re.escape(label) + r"\n[0-9a-f]{40,64}\n", build), "invalid build record")
    return required


def check(path):
    label = f"Open City {version()}"
    match = re.fullmatch(re.escape(label) + r"( dirty)?( no songs)? (mac\.zip|windows\.zip|pack)", path.name)
    require(match, "wrong package name or version")
    label += (match[1] or "") + (match[2] or "")
    songs = not match[2]
    if match[3] == "pack":
        return check_proof(path, label, songs)
    mac = match[3] == "mac.zip"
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
        check_radio(names, package.read, songs)
        required = check_loose(names, package.read, label)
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
        pack = check_program(package, mac)
        words = patterns()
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

    args = parser.parse_args()
    for path in args.packages:
        if path.is_dir() and not path.name.endswith(" pack"):
            labels = [f"Open City {version()}" + suffix for suffix in ("", " no songs", " dirty", " dirty no songs")]
            found = [label for label in labels if (path / (label + " mac.zip")).is_file()]
            require(found, "missing Mac package")
            for label in found:
                for platform in ("mac", "windows"):
                    check(path / f"{label} {platform}.zip")
        else:
            check(path)
    print("BUILDS: PASS")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, RuntimeError, struct.error) as error:
        sys.exit(f"BUILDS: FAIL {error}")
