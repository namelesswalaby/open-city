#!/bin/bash
# Tries the two launchers (launcher/OpenCity.bat under PowerShell, launcher/OpenCity.command)
# on a Mac against a stand-in for GitHub on this machine, so nothing is fetched from
# anywhere: the game's zip is made from this checkout's last commit, and the "download" of
# Godot is a zip of the Godot installed here. For each launcher: a first fetch; an update
# to a newer commit that has NO zip, so it can only be had by fetching the files that
# changed (one changed, two added, one of those empty and one with a space in its name,
# one removed), which keeps a player's own mod; the game after that passes the load check
# with the Godot it fetched; a start with nothing new; a start with no network; a first
# start with no network, which has to stop and say so; a newer commit one of whose changed
# files comes back as something other than the file listed, and whose zip cannot be had
# (nothing of it gets into the game, nothing is left behind, the old game starts); a newer
# commit with the same version number and no list of files, which has to fall back on the
# whole zip; a start while the game is running from these files (nothing is fetched under
# it); and a Godot download that does not match Godot's published checksum, which must not
# be used.
# The game itself is not started (OC_NO_START). Ends LAUNCHER: PASS or FAIL (and exit code 1).
#     tools/launcher_test.sh         (about five minutes; needs pwsh, and no copy of the game running)
#     OC_LAUNCHERS=/some/folder tools/launcher_test.sh     the two launchers in that folder instead
# What it cannot try: cmd handing the .bat to Windows PowerShell 5, and GitHub itself.
cd "$(dirname "$0")/.." || exit 1
ROOT=$PWD
[ -f "$ROOT/project.godot" ] || { echo "LAUNCHER: NOT RUN, this is not the project's folder"; exit 2; }
T="$ROOT/.test/launcher"
PORT=8765
GODOT_APP="${OC_GODOT_APP:-/Applications/Godot.app}"
L="${OC_LAUNCHERS:-$ROOT/launcher}"      # (another folder's launchers: an older pair, or a pair broken on purpose, to show a check can fail)
failed=0; said=0
say() { said=$((said + 1)); if [ "$1" = "1" ]; then echo "LAUNCHER ok: $2"; else echo "LAUNCHER FAIL: $2"; failed=$((failed + 1)); fi; }

n=$(ps -axo pid=,command= | grep -iE '^ *[0-9]+ [^ ]*(/godot|opencity)[^ /]*( |$)' | grep -v -- '--editor' | wc -l | tr -d ' ')
if [ "$n" != "0" ]; then echo "LAUNCHER: NOT RUN, a copy of the game is running"; exit 2; fi

# (A fresh folder each run, named by the time: nothing is deleted here. .test/ is not in git.)
T="$T/$(date +%H%M%S)"
mkdir -p "$T/serve/api/repos/t/game/commits" "$T/serve/api/repos/t/game/git/trees" "$T/serve/site/t/game/archive" "$T/serve/godot/4.7.2-stable"
# Four commits. A is this checkout's last commit, as a zip and as a list of files.
# B (version 0.999) has a list of files and its changed files, but no zip.
# C (0.999 again) has a zip and no list. D (1.000) has a list, no zip, and one of its
# changed files is not the file its list names.
A=$(git rev-parse HEAD); B=bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
C=cccccccccccccccccccccccccccccccccccccccc; D=dddddddddddddddddddddddddddddddddddddddd
VA=$(git show HEAD:project.godot | sed -n 's/^config\/version="\(.*\)"$/\1/p')
GONE=tools/radio_voice/claudia/README.txt        # removed in B: a file alone in its folder, which the game does not read
NEW="mods/base/fresh/a new thing.txt"            # added in B, in a folder that is new too
EMPTY=mods/base/fresh/empty.txt                  # added in B, with nothing in it
git cat-file -e "HEAD:$GONE" 2>/dev/null || { echo "LAUNCHER: NOT RUN, $GONE is no longer in the game: pick another file for the test to remove"; exit 2; }
git archive --format=zip --prefix="game-$A/" -o "$T/serve/site/t/game/archive/$A.zip" HEAD
mkdir -p "$T/serve/raw/t/game/$A" "$T/serve/raw/t/game/$B/mods/base/fresh" "$T/serve/raw/t/game/$C" "$T/serve/raw/t/game/$D/core" "$T/c"
git show HEAD:project.godot > "$T/serve/raw/t/game/$A/project.godot"
sed 's/^config\/version=".*"$/config\/version="0.999"/' "$T/serve/raw/t/game/$A/project.godot" > "$T/serve/raw/t/game/$B/project.godot"
cp "$T/serve/raw/t/game/$B/project.godot" "$T/serve/raw/t/game/$C/project.godot"
sed 's/^config\/version=".*"$/config\/version="1.000"/' "$T/serve/raw/t/game/$A/project.godot" > "$T/serve/raw/t/game/$D/project.godot"
echo "made in the second commit" > "$T/serve/raw/t/game/$B/$NEW"
( cd "$T/c" && unzip -q "../serve/site/t/game/archive/$A.zip" && mv "game-$A" "game-$C" && cp "../serve/raw/t/game/$C/project.godot" "game-$C/project.godot" && zip -qr "../serve/site/t/game/archive/$C.zip" "game-$C" )
# D's core/main.gd: its list names one file ("what was meant"), and what is served is
# another of the same length.
{ git show HEAD:core/main.gd; echo "# what was meant"; } > "$T/meant_main.gd"
{ git show HEAD:core/main.gd; echo "# tampered with"; } > "$T/serve/raw/t/game/$D/core/main.gd"
# The lists of files, as GitHub's API gives them (git/trees/<commit>?recursive=1).
git ls-tree -r -t -l HEAD > "$T/ls_tree.txt"
python3 - "$T" "$A" "$B" "$D" "$GONE" "$NEW" "$EMPTY" <<'EOF' || { echo "LAUNCHER: NOT RUN, the lists of files could not be made"; exit 2; }
import hashlib, json, os, sys
T, A, B, D, GONE, NEW, EMPTY = sys.argv[1:8]
def blob(path):
    data = open(path, 'rb').read()
    return {"mode": "100644", "type": "blob", "sha": hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest(), "size": len(data)}
a = {}
for line in open(os.path.join(T, 'ls_tree.txt')):
    meta, path = line.rstrip('\n').split('\t', 1)
    mode, kind, sha, size = meta.split()
    a[path] = {"mode": mode, "type": kind, "sha": sha}
    if kind == 'blob':
        a[path]["size"] = int(size)
def write(commit, tree):
    out = {"sha": commit, "url": "", "tree": [dict(path=p, **tree[p]) for p in sorted(tree)], "truncated": False}
    with open(os.path.join(T, 'serve/api/repos/t/game/git/trees', commit), 'w') as f:
        json.dump(out, f, separators=(',', ':'))
write(A, a)
b = dict(a)
raw_b = os.path.join(T, 'serve/raw/t/game', B)
b['project.godot'] = blob(os.path.join(raw_b, 'project.godot'))
b[NEW] = blob(os.path.join(raw_b, NEW))
b[EMPTY] = {"mode": "100644", "type": "blob", "sha": "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391", "size": 0}
b['mods/base/fresh'] = {"mode": "040000", "type": "tree", "sha": "0" * 40}
del b[GONE]
del b[os.path.dirname(GONE)]
write(B, b)
d = dict(b)
d['project.godot'] = blob(os.path.join(T, 'serve/raw/t/game', D, 'project.godot'))
d['core/main.gd'] = blob(os.path.join(T, 'meant_main.gd'))
write(D, d)
EOF
GZ=Godot_v4.7.2-stable_macos.universal.zip
ditto -c -k --keepParent "$GODOT_APP" "$T/serve/godot/4.7.2-stable/$GZ"
# Godot's list of checksums, as its releases have it; and a second "release" whose list is wrong.
( cd "$T/serve/godot/4.7.2-stable" && shasum -a 512 "$GZ" > SHA512-SUMS.txt )
mkdir -p "$T/serve/godot_bad/4.7.2-stable"
ln "$T/serve/godot/4.7.2-stable/$GZ" "$T/serve/godot_bad/4.7.2-stable/$GZ"
echo "0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000  $GZ" > "$T/serve/godot_bad/4.7.2-stable/SHA512-SUMS.txt"
( cd "$T/serve" && exec python3 -m http.server $PORT --bind 127.0.0.1 > "$T/server.log" 2>&1 ) &
server=$!
trap 'kill $server 2>/dev/null' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do curl -s -o /dev/null "http://127.0.0.1:$PORT/" && break; perl -e 'select(undef,undef,undef,0.3)'; done

export OC_REPO=t/game OC_SITE=http://127.0.0.1:$PORT/site OC_RAW=http://127.0.0.1:$PORT/raw OC_API=http://127.0.0.1:$PORT/api OC_GODOT_SITE=http://127.0.0.1:$PORT/godot OC_NO_START=1

try() {            # name, command...
  local name=$1; shift
  local home="$T/$name"; mkdir -p "$home"
  local F="$home/OpenCityFiles"
  local out code lines errors left asked zips files
  printf '%s' "$A" > "$T/serve/api/repos/t/game/commits/main"
  out=$(OC_HOME="$home" "$@" 2>&1); code=$?
  printf '%s\n--- exit %s\n' "$out" "$code" >> "$T/$name.out.txt"
  say $([ $code = 0 ] && echo "$out" | grep -q "You have version none. The newest is $VA." && echo "$out" | grep -q "checksum matches" && [ -f "$F/game/project.godot" ] && [ -x "$F/godot/4.7.2-stable/Godot.app/Contents/MacOS/Godot" ] && [ -d "$F/game/.godot" ] && [ -f "$F/game/$GONE" ] && echo 1 || echo 0) \
    "$name: a first start fetches the game ($VA) and Godot and gets it ready (exit $code)"
  mkdir -p "$F/game/mods/my_own_mod"; echo '{"name": "mine"}' > "$F/game/mods/my_own_mod/mod.json"
  # The second commit has no zip: it can only be had by fetching the files that changed.
  asked=$(wc -l < "$T/server.log")
  printf '%s' "$B" > "$T/serve/api/repos/t/game/commits/main"
  out=$(OC_HOME="$home" "$@" 2>&1); code=$?
  printf '%s\n--- exit %s\n' "$out" "$code" >> "$T/$name.out.txt"
  zips=$(tail -n +$((asked + 1)) "$T/server.log" | grep -c "GET /site/")
  files=$(tail -n +$((asked + 1)) "$T/server.log" | grep -c "GET /raw/t/game/$B/")
  say $([ $code = 0 ] && echo "$out" | grep -q "You have version $VA. The newest is 0.999." && echo "$out" | grep -q "fetching the 3 files that changed" && echo "$out" | grep -q "took away 1 that is no longer part of the game" && ! echo "$out" | grep -q "whole game" && [ "$zips" = 0 ] && [ "$files" = 3 ] && echo 1 || echo 0) \
    "$name: a newer version is had by fetching only the files that changed (asked for $files single files, 3 expected: the version, then the two that are not empty; and for $zips zips)"
  left=$(ls "$F" | grep -v '^prepare.log' | tr '\n' ' ')
  say $([ "$(tr -d '[:space:]' < "$F/version.txt")" = "$B" ] && grep -q 'config/version="0.999"' "$F/game/project.godot" && cmp -s "$F/game/$NEW" "$T/serve/raw/t/game/$B/$NEW" && [ -f "$F/game/$EMPTY" ] && [ ! -s "$F/game/$EMPTY" ] \
      && [ ! -e "$F/game/$GONE" ] && [ ! -e "$F/game/$(dirname "$GONE")" ] && [ -d "$F/game/$(dirname "$(dirname "$GONE")")" ] && [ -f "$F/game/core/main.gd" ] && [ -f "$F/game/mods/my_own_mod/mod.json" ] && [ "$left" = "game godot version.txt " ] && echo 1 || echo 0) \
    "$name: after it the changed file is changed, the added ones are there (one of them empty), the removed one and its folder are gone, the player's own mod is kept, and nothing is left lying about ($left)"
  gtimeout -k 5 100 "$F/godot/4.7.2-stable/Godot.app/Contents/MacOS/Godot" --headless --path "$F/game" -- --host --dump=8 > "$T/$name.dump.log" 2>&1; code=$?
  lines=$(grep -c '^DUMP' "$T/$name.dump.log"); errors=$(grep -c 'ERROR\|Parse Error' "$T/$name.dump.log")
  say $([ $code = 0 ] && [ "$lines" -gt 300 ] && [ "$errors" = 0 ] && echo 1 || echo 0) "$name: the game it fetched and then updated loads with the Godot it fetched ($lines DUMP lines, $errors errors, exit $code)"
  out=$(OC_HOME="$home" "$@" 2>&1); code=$?
  printf '%s\n--- exit %s\n' "$out" "$code" >> "$T/$name.out.txt"
  say $([ $code = 0 ] && echo "$out" | grep -q "You have version 0.999, which is the newest." && ! echo "$out" | grep -q fetching && echo 1 || echo 0) "$name: with nothing new it fetches nothing"
  out=$(OC_HOME="$home" OC_API=http://127.0.0.1:9 "$@" 2>&1); code=$?
  printf '%s\n--- exit %s\n' "$out" "$code" >> "$T/$name.out.txt"
  say $([ $code = 0 ] && echo "$out" | grep -q "GitHub could not be reached, so this is the one that starts" && echo 1 || echo 0) "$name: with no network it starts what is there"
  mkdir -p "$T/$name.empty"
  out=$(OC_HOME="$T/$name.empty" OC_API=http://127.0.0.1:9 "$@" 2>&1); code=$?
  printf '%s\n--- exit %s\n' "$out" "$code" >> "$T/$name.out.txt"
  say $([ $code = 1 ] && echo "$out" | grep -q "the game is not on this computer yet" && echo 1 || echo 0) "$name: with no network and no game it stops and says so (exit $code)"
  # A changed file that is not the file the list names; and no zip to fall back on.
  printf '%s' "$D" > "$T/serve/api/repos/t/game/commits/main"
  out=$(OC_HOME="$home" "$@" 2>&1); code=$?
  printf '%s\n--- exit %s\n' "$out" "$code" >> "$T/$name.out.txt"
  left=$(ls "$F" | grep -v '^prepare.log' | tr '\n' ' ')
  say $([ $code = 0 ] && echo "$out" | grep -q "The newest is 1.000." && echo "$out" | grep -q "core/main.gd came back as something other than the file GitHub lists" && echo "$out" | grep -q "could not be fetched" && [ "$(tr -d '[:space:]' < "$F/version.txt")" = "$B" ] \
      && ! grep -q "tampered with" "$F/game/core/main.gd" && grep -q 'config/version="0.999"' "$F/game/project.godot" && [ "$left" = "game godot version.txt " ] && echo 1 || echo 0) \
    "$name: a changed file that is not the file GitHub lists is not let into the game; with no zip to be had either, the game is left as it was and nothing half fetched ($left)"
  # No list of files for this one: the whole zip, as before.
  printf '%s' "$C" > "$T/serve/api/repos/t/game/commits/main"
  out=$(OC_HOME="$home" "$@" 2>&1); code=$?
  printf '%s\n--- exit %s\n' "$out" "$code" >> "$T/$name.out.txt"
  left=$(ls "$F" | grep -v '^prepare.log' | tr '\n' ' ')
  say $([ $code = 0 ] && echo "$out" | grep -q "You have version 0.999. There is a newer build of it (ccccccc)." && echo "$out" | grep -q "so the whole game is fetched instead" && [ "$(tr -d '[:space:]' < "$F/version.txt")" = "$C" ] \
      && [ ! -e "$F/game/$NEW" ] && [ -f "$F/game/$GONE" ] && [ -f "$F/game/mods/my_own_mod/mod.json" ] && [ -d "$F/game/.godot" ] && [ "$left" = "game godot version.txt " ] && echo 1 || echo 0) \
    "$name: a newer commit with the same version number is called a newer build; with no list of its files the whole zip is fetched in the game's place, and the player's own mod is kept ($left)"
  # The game running from these files (a copy started here, with no window, and stopped by its process id).
  gtimeout -k 5 90 "$F/godot/4.7.2-stable/Godot.app/Contents/MacOS/Godot" --headless --path "$F/game" -- --host > "$T/$name.running.log" 2>&1 &
  local game=$!
  for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do pgrep -f "$F/godot/" > /dev/null && break; perl -e 'select(undef,undef,undef,0.25)'; done
  printf '%s' "$B" > "$T/serve/api/repos/t/game/commits/main"
  out=$(OC_HOME="$home" "$@" 2>&1); code=$?
  printf '%s\n--- exit %s\n' "$out" "$code" >> "$T/$name.out.txt"
  say $([ $code = 0 ] && echo "$out" | grep -q "Open City is already running here (version 0.999)" && ! echo "$out" | grep -q fetching && [ "$(tr -d '[:space:]' < "$F/version.txt")" = "$C" ] && echo 1 || echo 0) "$name: with the game running from these files nothing is fetched under it"
  pkill -P $game 2>/dev/null; kill $game 2>/dev/null
  for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do pgrep -f "$F/godot/" > /dev/null || break; perl -e 'select(undef,undef,undef,0.25)'; done
  mkdir -p "$T/$name.badsum"
  printf '%s' "$A" > "$T/serve/api/repos/t/game/commits/main"
  out=$(OC_HOME="$T/$name.badsum" OC_GODOT_SITE=http://127.0.0.1:$PORT/godot_bad "$@" 2>&1); code=$?
  printf '%s\n--- exit %s\n' "$out" "$code" >> "$T/$name.out.txt"
  say $([ $code = 1 ] && echo "$out" | grep -q "does not match the checksum Godot publishes" && [ ! -e "$T/$name.badsum/OpenCityFiles/godot" ] && [ -z "$(ls "$T/$name.badsum/OpenCityFiles" | grep -i 'godot.*zip')" ] && echo 1 || echo 0) \
    "$name: a Godot download that does not match Godot's checksum is thrown away and not run (exit $code)"
}

try windows pwsh -NoProfile -File "$L/OpenCity.bat"
try mac bash "$L/OpenCity.command"

[ "$said" = 22 ] || { echo "LAUNCHER FAIL: $said verdicts, 22 expected"; failed=$((failed + 1)); }
if [ $failed = 0 ]; then echo "LAUNCHER: PASS"; else echo "LAUNCHER: FAIL ($failed)"; exit 1; fi
