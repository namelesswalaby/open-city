"""Build both releases on macOS. See --help for the template-free pack test."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SONGS = Path("mods/namelesswalaby")
SONGS_SHA256 = "878a926894b5c3aebe181445231468148e202ed7251616fb0859a465acb8dd0a"
MANIFEST_SHA256 = "aa965b4fbb326605e1241fde40e6c7853aaab974492d906f2521b436f3a97117"
MANIFEST = "CHECKSUMS.sha256"
CLAUDE = Path("mods/base/radio/claude_radio")
STORIES = {"story_001.ogg", "story_002.ogg"}
GODOT = "/Applications/Godot.app/Contents/MacOS/Godot"
NOTICES = ("LICENSE.txt", "COPYRIGHT.txt")
EXCLUDE = {".uid", ".import", ".md", ".py", ".pyc"}
RUNTIME = ("tools/step_systems.gd", "tools/step_systems.gd.uid")


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", *args], cwd=ROOT).decode().strip()


def unclean():
    """Any change at all, but for the .import and .uid files the engine writes beside a file git has: none of those is packed."""
    tracked = set(git("ls-files", "-z").split("\0"))
    for line in git("status", "--porcelain", "-z", "--no-renames", "--untracked-files=all").split("\0"):
        name = line[3:]
        if line and not (line.startswith("?? ") and name.endswith((".import", ".uid")) and name.rsplit(".", 1)[0] in tracked):
            return True
    return False


def version():
    return re.search(r'^config/version="([0-9.]+)"$', (ROOT / "project.godot").read_text(), re.M)[1]


def public_mods():
    """Use the checkout's file list, even if a local install has extra mods."""
    for name in git("ls-files", "-z", "mods").split("\0"):
        path = Path(name)
        if not name or SONGS in path.parents or path.suffix in EXCLUDE:
            continue
        if path.name in {"README.txt", "host_script.txt"}:
            continue
        if path.parent == CLAUDE and path.name in STORIES:
            continue
        yield path


def copy_file(source, target):
    if source.is_symlink() or not source.is_file():
        raise ValueError("missing or linked input file")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def sha256(stream):
    sha = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        sha.update(chunk)
    return sha.hexdigest()


def verify_tar(source):
    if not source or not source.is_file():
        sys.exit("BUILD: FAIL Supply a songs tar with --songs or OPEN_CITY_SONGS, or choose --no-songs.")
    with source.open("rb") as stream:
        if sha256(stream) != SONGS_SHA256:
            sys.exit("BUILD: FAIL The songs tar has the wrong SHA-256.")


def verify_songs(files, read):
    """Check the exact loose file set, using the same list for folders and zips."""
    if MANIFEST not in files:
        raise ValueError("missing songs checksum list")
    data = read(MANIFEST)
    if hashlib.sha256(data).hexdigest() != MANIFEST_SHA256:
        raise ValueError("wrong songs checksum list")
    expected = {}
    for line in data.decode().splitlines():
        digest, name = line.split("  ./", 1)
        expected[name] = digest
    if len(expected) != 72:
        raise ValueError("expected 72 songs files")
    if files - expected.keys() - {MANIFEST}:
        raise ValueError("unexpected songs file")
    for name, digest in expected.items():
        if name not in files:
            raise ValueError("missing songs file " + name)
        if hashlib.sha256(read(name)).hexdigest() != digest:
            raise ValueError("songs checksum mismatch " + name)


def copy_songs(source, dest):
    with tarfile.open(source, mode="r:") as archive:
        for entry in archive:
            path = PurePosixPath(entry.name)
            if path.is_absolute() or ".." in path.parts or "\\" in entry.name:
                raise ValueError("unsafe songs path")
            if entry.isdir():
                continue
            if not entry.isfile():
                raise ValueError("non-file in songs tar")
            target = dest / path.relative_to(SONGS)
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.extractfile(entry) as data, target.open("xb") as out:
                shutil.copyfileobj(data, out)
    files = {p.relative_to(dest).as_posix() for p in dest.rglob("*") if p.is_file()}
    verify_songs(files, lambda name: (dest / name).read_bytes())


def stage(project, loose):
    tracked = set(git("ls-files", "-z").split("\0"))
    # Scenes refer to imported models by res://. Keep their original paths.
    for path in public_mods():
        copy_file(ROOT / path, loose / path)
        if "radio" not in path.parts and "off_air" not in path.parts:
            copy_file(ROOT / path, project / path)
            for suffix in (".import", ".uid"):
                sidecar = Path(str(path) + suffix)
                if sidecar.as_posix() in tracked:      # one the engine made here by itself is made again in the import
                    copy_file(ROOT / sidecar, project / sidecar)
    for name in ("core", "icon.svg", "icon.svg.import", *RUNTIME):
        path = ROOT / name
        if path.is_dir():
            for held in sorted(tracked):
                if held.startswith(name + "/"):
                    copy_file(ROOT / held, project / held)
        elif path.exists():
            copy_file(path, project / name)
    settings = (ROOT / "project.godot").read_text()
    (project / "project.godot").write_text(settings + '\n[open_city]\npackaged=true\n')


def presets(project, templates, windows_only=False):
    # Keep the editor's existing Windows preset and the old scripts independent.
    cfg = (ROOT / "export_presets.cfg").read_text()
    cfg = cfg.replace('exclude_filter="mods/*, ', 'exclude_filter="')
    cfg = cfg.replace('include_filter=""', 'include_filter="*.json"')
    cfg = cfg.replace("debug/export_console_wrapper=2", "debug/export_console_wrapper=0")
    if templates:
        template = "windows_release_x86_64.exe"
        copy_file(templates / template, project.parent / template)
        win = json.dumps("../" + template)
        cfg = cfg.replace('custom_template/release=""', "custom_template/release=" + win)
    if templates and not windows_only:
        mac = json.dumps(str(templates / "macos.zip"), ensure_ascii=False)
        cfg += f"""
[preset.1]
name="macOS"
platform="macOS"
runnable=true
export_filter="all_resources"
include_filter="*.json"
exclude_filter="preview/*, art/*"
script_export_mode=0

[preset.1.options]
custom_template/release={mac}
binary_format/architecture="universal"
application/bundle_identifier="org.namelesswalaby.opencity"
application/short_version="{version()}"
application/version="{version()}"
codesign/codesign=0
notarization/notarization=0
"""
    (project / "export_presets.cfg").write_text(cfg)


def godot(project, *args):
    command = [GODOT, "--headless", "--audio-driver", "Dummy", "--path", str(project), *args]
    process = subprocess.Popen(command, cwd=project, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    with process:
        failed = False
        for line in process.stdout:
            print(line, end="", flush=True)
            if "Parse Error" in line:
                process.kill()
                break
            if "ERROR" in line:
                failed = True
    if failed or process.returncode:
        raise ValueError("Godot failed during " + args[0])


def notices(project, loose):
    # The Mac editor embeds the official notices. Read them from the same engine as the export.
    script = project.parent / "notices.gd"
    script.write_text('''extends SceneTree
func _initialize():
    var out = FileAccess.open("LICENSE.txt", FileAccess.WRITE)
    out.store_string(Engine.get_license_text())
    out.close()
    out = FileAccess.open("COPYRIGHT.txt", FileAccess.WRITE)
    for part in Engine.get_copyright_info():
        out.store_line(part.name)
        for entry in part.parts:
            out.store_line("Files: " + ", ".join(entry.files))
            for holder in entry.copyright:
                out.store_line("Copyright: " + holder)
            out.store_line("License: " + entry.license)
    for name in Engine.get_license_info():
        out.store_line("\\n" + name + "\\n" + Engine.get_license_info()[name])
    out.close()
    quit()
''')
    godot(project, "--script", str(script))
    for name in NOTICES:
        copy_file(project / name, loose / "licences" / ("godot-" + name))


def archive(output, loose, program, mac):
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as package:
        if mac:
            with zipfile.ZipFile(program) as app:
                for item in app.infolist():
                    if item.filename.startswith("__MACOSX/"):
                        continue
                    with app.open(item) as source, package.open(item, "w") as target:
                        shutil.copyfileobj(source, target)
        else:
            for name in ("OpenCity.exe", "OpenCity.pck"):
                package.write(program / name, name)
        for path in sorted(loose.rglob("*")):
            if path.is_file():
                package.write(path, path.relative_to(loose))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--templates", type=Path, help="folder with macos.zip and windows_release_x86_64.exe")
    parser.add_argument("--dirty", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--songs", type=Path, help="songs tar (defaults to OPEN_CITY_SONGS)")
    mode.add_argument("--no-songs", action="store_true", help="mark a package without the music mod")
    parser.add_argument("--pack-only", action="store_true", help="make a test PCK and loose mods without templates")
    parser.add_argument("--windows-only", action="store_true", help="export and check only the Windows zip")
    args = parser.parse_args()
    source = args.songs or (Path(os.environ["OPEN_CITY_SONGS"]) if os.getenv("OPEN_CITY_SONGS") else None)
    if not args.no_songs:
        verify_tar(source)
    output = args.output.resolve()
    if output == ROOT or ROOT in output.parents:
        parser.error("output must be outside the checkout")
    dirty = unclean()
    if dirty and not args.dirty:
        parser.error("unclean checkout, use --dirty for a marked test build")
    templates = args.templates.resolve() if args.templates else None
    if args.pack_only and args.windows_only:
        parser.error("choose --pack-only or --windows-only")
    if not args.pack_only:
        needed = ["windows_release_x86_64.exe"]
        if not args.windows_only:
            needed.append("macos.zip")
        if not templates or not all((templates / f).is_file() for f in needed):
            parser.error("--templates must contain " + " and ".join(needed))
    label = f"Open City {version()}" + (" dirty" if dirty else "")
    if args.no_songs:
        label += " no songs"
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as temp:
        work = Path(temp)
        project, loose = work / "project", work / "loose"
        project.mkdir()
        if not args.no_songs:
            copy_songs(source, loose / SONGS)
        stage(project, loose)
        if args.pack_only:
            # The editor proof needs its driver inside the test pack.
            copy_file(ROOT / "tools/radio.gd", project / "tools/radio.gd")
        presets(project, templates, args.windows_only)
        copy_file(ROOT / "LICENSE", loose / "LICENSE")
        copy_file(ROOT / "docs/credits.md", loose / "docs/credits.md")
        (loose / "BUILD.txt").write_text(f"{label}\n{git('rev-parse', 'HEAD')}\n")
        godot(project, "--import")
        notices(project, loose)
        if args.pack_only:
            godot(project, "--export-pack", "Windows", str(loose / "OpenCity.pck"))
            from check_builds import check
            pack = work / (label + " pack")
            loose.rename(pack)
            check(pack)
            pack.rename(output / pack.name)
            return
        godot(project, "--export-release", "Windows", str(work / "OpenCity.exe"))
        targets = [("windows", work)]
        if not args.windows_only:
            godot(project, "--export-release", "macOS", str(work / "Open City.zip"))
            targets.insert(0, ("mac", work / "Open City.zip"))
        from check_builds import check
        packages = []
        for platform, program in targets:
            path = work / f"{label} {platform}.zip"
            archive(path, loose, program, platform == "mac")
            check(path)
            packages.append(path)
        for path in packages:
            path.replace(output / path.name)
            print(path.name)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError, tarfile.TarError, zipfile.BadZipFile) as error:
        sys.exit(f"BUILD: FAIL {error}")
