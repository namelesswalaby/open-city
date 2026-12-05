#!/bin/bash
# Tries the two launchers (launcher/OpenCity.bat under PowerShell, launcher/OpenCity.command)
# on a Mac against a stand-in for GitHub on this machine, so nothing is fetched from
# anywhere: the game's zip is made from this checkout's last commit, and the "download" of
# Godot is a zip of the Godot installed here. For each launcher: a first fetch; the game
# it fetched passes the load check with the Godot it fetched; an update to a newer commit
# that keeps a player's own mod; a start with nothing new; a start with no network; and
# a first start with no network, which has to stop and say so.
# The game itself is not started (OC_NO_START). Ends LAUNCHER: PASS or FAIL.
#     tools/launcher_test.sh         (about two minutes; needs pwsh, and no copy of the game running)
# What it cannot try: cmd handing the .bat to Windows PowerShell 5, and GitHub itself.
cd "$(dirname "$0")/.." || exit 1
ROOT=$PWD
[ -f "$ROOT/project.godot" ] || { echo "LAUNCHER: NOT RUN, this is not the project's folder"; exit 2; }
T="$ROOT/.test/launcher"
PORT=8765
GODOT_APP="${OC_GODOT_APP:-/Applications/Godot.app}"
failed=0; said=0
say() { said=$((said + 1)); if [ "$1" = "1" ]; then echo "LAUNCHER ok: $2"; else echo "LAUNCHER FAIL: $2"; failed=$((failed + 1)); fi; }

n=$(ps -axo pid=,command= | grep -iE '^ *[0-9]+ [^ ]*(/godot|opencity)[^ /]*( |$)' | grep -v -- '--editor' | wc -l | tr -d ' ')
if [ "$n" != "0" ]; then echo "LAUNCHER: NOT RUN, a copy of the game is running"; exit 2; fi

# (A fresh folder each run, named by the time: nothing is deleted here. .test/ is not in git.)
T="$T/$(date +%H%M%S)"
mkdir -p "$T/serve/api/repos/t/game/commits" "$T/serve/site/t/game/archive" "$T/serve/godot/4.7.2-stable"
A=$(git rev-parse HEAD); B=bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
VA=$(git show HEAD:project.godot | sed -n 's/^config\/version="\(.*\)"$/\1/p')
git archive --format=zip --prefix="game-$A/" -o "$T/serve/site/t/game/archive/$A.zip" HEAD
mkdir -p "$T/serve/raw/t/game/$A" "$T/serve/raw/t/game/$B" "$T/b"
git show HEAD:project.godot > "$T/serve/raw/t/game/$A/project.godot"
sed 's/^config\/version=".*"$/config\/version="0.999"/' "$T/serve/raw/t/game/$A/project.godot" > "$T/serve/raw/t/game/$B/project.godot"
( cd "$T/b" && unzip -q "../serve/site/t/game/archive/$A.zip" && mv "game-$A" "game-$B" && cp "../serve/raw/t/game/$B/project.godot" "game-$B/project.godot" && zip -qr "../serve/site/t/game/archive/$B.zip" "game-$B" )
ditto -c -k --keepParent "$GODOT_APP" "$T/serve/godot/4.7.2-stable/Godot_v4.7.2-stable_macos.universal.zip"
( cd "$T/serve" && exec python3 -m http.server $PORT --bind 127.0.0.1 > "$T/server.log" 2>&1 ) &
server=$!
trap 'kill $server 2>/dev/null' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do curl -s -o /dev/null "http://127.0.0.1:$PORT/" && break; perl -e 'select(undef,undef,undef,0.3)'; done

export OC_REPO=t/game OC_SITE=http://127.0.0.1:$PORT/site OC_RAW=http://127.0.0.1:$PORT/raw OC_API=http://127.0.0.1:$PORT/api OC_GODOT_SITE=http://127.0.0.1:$PORT/godot OC_NO_START=1

try() {            # name, command...
  local name=$1; shift
  local home="$T/$name"; mkdir -p "$home"
  local F="$home/OpenCityFiles"
  local out code lines errors left
  printf '%s' "$A" > "$T/serve/api/repos/t/game/commits/main"
  out=$(OC_HOME="$home" "$@" 2>&1); code=$?
  say $([ $code = 0 ] && echo "$out" | grep -q "You have version none. The newest is $VA." && [ -f "$F/game/project.godot" ] && [ -x "$F/godot/4.7.2-stable/Godot.app/Contents/MacOS/Godot" ] && [ -d "$F/game/.godot" ] && echo 1 || echo 0) \
    "$name: a first start fetches the game ($VA) and Godot and gets it ready (exit $code)"
  gtimeout -k 5 100 "$F/godot/4.7.2-stable/Godot.app/Contents/MacOS/Godot" --headless --path "$F/game" -- --host --dump=8 > "$T/$name.dump.log" 2>&1; code=$?
  lines=$(grep -c '^DUMP' "$T/$name.dump.log"); errors=$(grep -c 'ERROR\|Parse Error' "$T/$name.dump.log")
  say $([ $code = 0 ] && [ "$lines" -gt 300 ] && [ "$errors" = 0 ] && echo 1 || echo 0) "$name: the game it fetched loads with the Godot it fetched ($lines DUMP lines, $errors errors, exit $code)"
  mkdir -p "$F/game/mods/my_own_mod"; echo '{"name": "mine"}' > "$F/game/mods/my_own_mod/mod.json"
  printf '%s' "$B" > "$T/serve/api/repos/t/game/commits/main"
  out=$(OC_HOME="$home" "$@" 2>&1); code=$?
  left=$(ls "$F" | grep -v '^prepare.log' | tr '\n' ' ')
  say $([ $code = 0 ] && echo "$out" | grep -q "You have version $VA. The newest is 0.999." && grep -q 'config/version="0.999"' "$F/game/project.godot" && [ -f "$F/game/mods/my_own_mod/mod.json" ] && [ "$left" = "game godot version.txt " ] && echo 1 || echo 0) \
    "$name: a newer version is fetched in its place, the player's own mod is kept, and nothing is left lying about ($left)"
  out=$(OC_HOME="$home" "$@" 2>&1); code=$?
  say $([ $code = 0 ] && echo "$out" | grep -q "You have version 0.999, which is the newest." && ! echo "$out" | grep -q fetching && echo 1 || echo 0) "$name: with nothing new it fetches nothing"
  out=$(OC_HOME="$home" OC_API=http://127.0.0.1:9 "$@" 2>&1); code=$?
  say $([ $code = 0 ] && echo "$out" | grep -q "GitHub could not be reached, so this is the one that starts" && echo 1 || echo 0) "$name: with no network it starts what is there"
  mkdir -p "$T/$name.empty"
  out=$(OC_HOME="$T/$name.empty" OC_API=http://127.0.0.1:9 "$@" 2>&1); code=$?
  say $([ $code = 1 ] && echo "$out" | grep -q "the game is not on this computer yet" && echo 1 || echo 0) "$name: with no network and no game it stops and says so (exit $code)"
}

try windows pwsh -NoProfile -File "$ROOT/launcher/OpenCity.bat"
try mac bash "$ROOT/launcher/OpenCity.command"

[ "$said" = 12 ] || { echo "LAUNCHER FAIL: $said verdicts, 12 expected"; failed=$((failed + 1)); }
if [ $failed = 0 ]; then echo "LAUNCHER: PASS"; else echo "LAUNCHER: FAIL ($failed)"; fi
