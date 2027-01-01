"""Build both releases on macOS. See --help for the template-free pack test."""
import argparse
import hashlib
import json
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
GODOT = "/Applications/Godot.app/Contents/MacOS/Godot"
NOTICES = ("LICENSE.txt", "COPYRIGHT.txt")
EXCLUDE = {".uid", ".import", ".md", ".py", ".pyc"}
RUNTIME = ("tools/step_systems.gd", "tools/step_systems.gd.uid")


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", *args], cwd=ROOT).decode().strip()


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
        yield path


def copy_file(source, target):
    if source.is_symlink() or not source.is_file():
        raise ValueError("missing or linked input file")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def copy_songs(source, digest, dest):
    if source.is_dir():
        if digest:
            raise ValueError("--songs-sha256 is for a tar")
        if source.is_symlink() or source.resolve() in dest.resolve().parents:
            raise ValueError("linked songs folder or output inside songs folder")
        for path in source.rglob("*"):
            if path.is_symlink():
                raise ValueError("link in songs folder")
            if path.is_file():
                copy_file(path, dest / path.relative_to(source))
        return
    if not digest:
        raise ValueError("a songs tar requires --songs-sha256")
    with source.open("rb") as stream:
        sha = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(chunk)
        if sha.hexdigest() != digest.lower():
            raise ValueError("songs SHA-256 mismatch")
        stream.seek(0)
        with tarfile.open(fileobj=stream, mode="r:*") as archive:
            for entry in archive:
                path = PurePosixPath(entry.name)
                if path.is_absolute() or ".." in path.parts or "\\" in entry.name:
                    raise ValueError("unsafe songs path")
                if entry.isdir():
                    continue
                if not entry.isfile():
                    raise ValueError("non-file in songs tar")
                for prefix in (SONGS, Path(SONGS.name)):
                    if prefix in path.parents:
                        path = path.relative_to(prefix)
                        break
                target = dest / path
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(entry) as data, target.open("xb") as out:
                    shutil.copyfileobj(data, out)


def stage(project, loose):
    # Scenes refer to imported models by res://. Keep their original paths.
    for path in public_mods():
        copy_file(ROOT / path, loose / path)
        if "radio" not in path.parts and "off_air" not in path.parts:
            copy_file(ROOT / path, project / path)
            for suffix in (".import", ".uid"):
                sidecar = Path(str(path) + suffix)
                if (ROOT / sidecar).is_file():
                    copy_file(ROOT / sidecar, project / sidecar)
    for name in ("core", "icon.svg", "icon.svg.import", *RUNTIME):
        path = ROOT / name
        if path.is_dir():
            shutil.copytree(path, project / name, ignore=shutil.ignore_patterns(".*", "__pycache__"))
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
    parser.add_argument("--songs", type=Path, help="mod folder or tar with mod.json at its root")
    parser.add_argument("--songs-sha256")
    parser.add_argument("--pack-only", action="store_true", help="make a test PCK and loose mods without templates")
    parser.add_argument("--windows-only", action="store_true", help="export and check only the Windows zip")
    args = parser.parse_args()
    output = args.output.resolve()
    if output == ROOT or ROOT in output.parents:
        parser.error("output must be outside the checkout")
    dirty = bool(git("status", "--porcelain", "--untracked-files=all"))
    if dirty and not args.dirty:
        parser.error("unclean checkout, use --dirty for a marked test build")
    if args.songs_sha256 and not args.songs:
        parser.error("--songs-sha256 needs --songs")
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
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as temp:
        work = Path(temp)
        project, loose = work / "project", work / "loose"
        project.mkdir()
        if args.songs:
            copy_songs(args.songs, args.songs_sha256, loose / SONGS)
            if not (loose / SONGS / "mod.json").is_file():
                raise ValueError("songs need mod.json")
        stage(project, loose)
        presets(project, templates, args.windows_only)
        copy_file(ROOT / "LICENSE", loose / "LICENSE")
        copy_file(ROOT / "docs/credits.md", loose / "docs/credits.md")
        (loose / "BUILD.txt").write_text(f"{label}\n{git('rev-parse', 'HEAD')}\n")
        godot(project, "--import")
        notices(project, loose)
        if args.pack_only:
            godot(project, "--export-pack", "Windows", str(loose / "OpenCity.pck"))
            loose.rename(output / (label + " pack"))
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
            check(path, bool(args.songs))
            packages.append(path)
        for path in packages:
            path.replace(output / path.name)
            print(path.name)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError, tarfile.TarError, zipfile.BadZipFile) as error:
        sys.exit(f"BUILD: FAIL {error}")
