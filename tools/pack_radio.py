"""Validate the archive and install the radio in a Windows staging folder."""
import argparse
from pathlib import Path
import shutil
import sys

from check_builds import check_radio
from make_builds import CLAUDE, SONGS, STORIES, copy_songs, verify_tar


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--songs", type=Path)
    mode.add_argument("--no-songs", action="store_true")
    args = parser.parse_args()
    if not args.songs and not args.no_songs:
        verify_tar(args.path)
        return
    root = args.path
    if args.songs:
        verify_tar(args.songs)
    if (root / SONGS).exists():
        shutil.rmtree(root / SONGS)
    for story in STORIES:
        (root / CLAUDE / story).unlink(missing_ok=True)
    if args.songs:
        copy_songs(args.songs, root / SONGS)
    names = {path.relative_to(root).as_posix() for path in (root / "mods").rglob("*") if path.is_file()}
    check_radio(names, lambda name: (root / name).read_bytes(), not args.no_songs)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"BUILD: FAIL {error}")
