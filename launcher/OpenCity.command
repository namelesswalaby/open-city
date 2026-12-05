#!/bin/bash
# Open City's launcher for the Mac: keeps the game up to date and starts it. Nothing to
# install. Put this file in a folder of its own and double-click it (the first time:
# right-click, Open, since it was downloaded). Beside itself it makes "OpenCityFiles":
#     godot/    the Godot engine, fetched once from Godot's own releases on GitHub
#     game/     the game, fetched from the game's repository; fetched again when there is
#               a newer version (your own mods in game/mods/ are carried over)
# Each start it asks GitHub whether there is a newer version, says which one you have and
# which is the newest, fetches it if need be, and starts the game. With no network it
# starts what is there. It downloads from github.com only and runs nothing but Godot.
# It does what OpenCity.bat does on Windows; keep the two in step.

REPO="${OC_REPO:-namelesswalaby/open-city}"
BRANCH="${OC_BRANCH:-main}"
SITE="${OC_SITE:-https://github.com}"
RAW="${OC_RAW:-https://raw.githubusercontent.com}"
API="${OC_API:-https://api.github.com}"
GODOT_AT="${OC_GODOT_SITE:-https://github.com/godotengine/godot/releases/download}"
FALLBACK_GODOT="4.7.2-stable"

HERE="${OC_HOME:-$(cd "$(dirname "$0")" && pwd)}"
[ -n "$HERE" ] && [ -d "$HERE" ] || { echo "Open City's launcher stopped: it could not tell which folder it is in."; exit 1; }
FILES="$HERE/OpenCityFiles"
GAME="$FILES/game"
MARK="$FILES/version.txt"

fail() { echo; echo "Open City's launcher stopped: $1"; [ -z "$OC_NO_START" ] && read -r -p "Press Return to close." _; exit 1; }
fetch_text() { curl -fsSL --max-time 20 -A OpenCityLauncher -H "Accept: application/vnd.github.sha" "$1" 2>/dev/null; }
fetch_file() {     # url, to, what
  echo "  fetching $3 ..."
  rm -f "${2:?}.part"
  # (Half a download is not left lying about.)
  curl -fL --progress-bar -A OpenCityLauncher -o "$2.part" "$1" || { rm -f "${2:?}.part"; return 1; }
  [ "$(stat -f%z "$2.part" 2>/dev/null || echo 0)" -gt 1000 ] || { rm -f "${2:?}.part"; return 1; }
  mv -f "$2.part" "$2"
}
version_in() { sed -n 's/^config\/version="\(.*\)"$/\1/p' "$1" 2>/dev/null | head -1; }
godot_wanted() {
  local v=""
  [ -f "$GAME/launcher.json" ] && v=$(sed -n 's/.*"godot"[^"]*"\([^"]*\)".*/\1/p' "$GAME/launcher.json" | head -1)
  echo "${v:-$FALLBACK_GODOT}"
}
godot_path() { echo "$FILES/godot/$1/Godot.app/Contents/MacOS/Godot"; }

get_godot() {      # version
  local version="${1:?}"
  local exe; exe=$(godot_path "$version")
  [ -x "$exe" ] && return 0
  echo "The Godot engine ($version) is not here yet. This happens once."
  local asset="Godot_v${version}_macos.universal.zip"
  fetch_file "$GODOT_AT/$version/$asset" "$FILES/$asset" "Godot $version" || return 1
  # Checked against the list of checksums Godot publishes beside its downloads: what is
  # about to be run is the program Godot released, or it is not run.
  local wanted got
  wanted=$(curl -fsSL --max-time 20 -A OpenCityLauncher "$GODOT_AT/$version/SHA512-SUMS.txt" 2>/dev/null | awk -v f="$asset" '{ n = $2; sub(/^\*/, "", n); if (n == f) print tolower($1) }' | head -1)
  got=$(/usr/bin/shasum -a 512 "$FILES/$asset" | awk '{ print tolower($1) }')
  if [ -z "$wanted" ]; then rm -f "${FILES:?}/${asset:?}"; echo "  Godot's list of checksums could not be read, so the download was not used"; return 1; fi
  if [ "$got" != "$wanted" ]; then rm -f "${FILES:?}/${asset:?}"; echo "  the download of Godot does not match the checksum Godot publishes, so it was not used"; return 1; fi
  echo "  ... and it is the file Godot published (checksum matches)"
  rm -rf "${FILES:?}/godot/${version:?}"; mkdir -p "$FILES/godot/$version"
  /usr/bin/ditto -x -k "$FILES/$asset" "$FILES/godot/$version" || return 1
  rm -f "${FILES:?}/${asset:?}"
  [ -x "$exe" ]
}

get_game() {       # commit
  local commit="${1:?}"
  fetch_file "$SITE/$REPO/archive/$commit.zip" "$FILES/game.zip" "the game" || return 1
  rm -rf "${FILES:?}/game.new"; mkdir -p "$FILES/game.new"
  /usr/bin/ditto -x -k "$FILES/game.zip" "$FILES/game.new" || return 1
  rm -f "${FILES:?}/game.zip"
  # (GitHub's zip has one folder in it, named after the repository and the commit.)
  local new; new=$(find "$FILES/game.new" -mindepth 1 -maxdepth 1 -type d | head -1)
  [ -n "$new" ] && [ -f "$new/project.godot" ] || { echo "  what was fetched is not the game (no project.godot in it)"; return 1; }
  if [ -d "$GAME" ]; then
    # Carried over: what Godot worked out about the files, and any mod of the player's own.
    [ -d "$GAME/.godot" ] && mv "$GAME/.godot" "$new/.godot"
    for mod in "$GAME"/mods/*/; do
      [ -d "$mod" ] || continue
      local name; name=$(basename "$mod")
      [ -e "$new/mods/$name" ] || { echo "  keeping your mod: $name"; cp -R "$mod" "$new/mods/$name"; }
    done
    rm -rf "${FILES:?}/game.old"; mv "$GAME" "$FILES/game.old"; mv "$new" "$GAME"; rm -rf "${FILES:?}/game.old"
  else
    mv "$new" "$GAME"
  fi
  rm -rf "${FILES:?}/game.new"
  printf '%s\n' "$commit" > "$MARK"
  echo "the game changed: Godot has to look at the files once" > "$FILES/prepare.txt"
}

prepare_game() {   # godot version
  [ ! -f "$FILES/prepare.txt" ] && [ -d "$GAME/.godot" ] && return 0
  echo "Getting the game ready (a minute or two the first time, seconds after an update) ..."
  "$(godot_path "$1")" --headless --path "$GAME" --import > "$FILES/prepare.log" 2>&1
  [ -d "$GAME/.godot" ] || return 1
  rm -f "${FILES:?}/prepare.txt"
}

echo "Open City"; echo
[ "$REPO" = "OWNER/REPOSITORY" ] && fail "this copy of the launcher was not told where the game is kept."
mkdir -p "$FILES"

have=""; have_version="none"
if [ -f "$MARK" ] && [ -f "$GAME/project.godot" ]; then have=$(tr -d '[:space:]' < "$MARK"); have_version=$(version_in "$GAME/project.godot"); fi
newest=$(fetch_text "$API/repos/$REPO/commits/$BRANCH" | tr -d '[:space:]')
echo "$newest" | grep -Eq '^[0-9a-f]{40}$' || newest=""

# Is a copy of the game that this launcher started still running (its Godot is in OpenCityFiles)?
running=""
[ -n "$have" ] && pgrep -f "$FILES/godot/" > /dev/null 2>&1 && running=1

if [ -n "$running" ]; then
  # (Its files are in use: fetching a newer game now would change them under it.)
  echo "Open City is already running here (version $have_version). Starting another copy of the same; it will look for a newer version when no copy is running."
elif [ -z "$newest" ]; then
  [ -z "$have" ] && fail "GitHub could not be reached, and the game is not on this computer yet. Check the network and start this again."
  echo "You have version $have_version. GitHub could not be reached, so this is the one that starts."
elif [ "$newest" = "$have" ]; then
  echo "You have version $have_version, which is the newest."
else
  fetch_text "$RAW/$REPO/$newest/project.godot" > "$FILES/newest_project.txt"
  newest_version=$(version_in "$FILES/newest_project.txt"); rm -f "${FILES:?}/newest_project.txt"
  if [ "${newest_version:-?}" = "$have_version" ]; then echo "You have version $have_version. There is a newer build of it ($(printf '%s' "$newest" | cut -c1-7))."
  else echo "You have version $have_version. The newest is ${newest_version:-?}."; fi
  if ! get_game "$newest"; then
    [ -z "$have" ] && fail "the game could not be fetched."
    echo "  the newer one could not be fetched; starting the one you have."
  fi
fi

godot=$(godot_wanted)
get_godot "$godot" || fail "Godot could not be fetched."
[ -n "$running" ] || prepare_game "$godot" || fail "Godot could not prepare the game: see $FILES/prepare.log"

if [ -n "$OC_NO_START" ]; then echo "Ready. (Not started: OC_NO_START is set.)"; exit 0; fi
echo "Starting ..."
nohup "$(godot_path "$godot")" --path "$GAME" > "$FILES/game.log" 2>&1 &
[ -n "$OC_SAY_PID" ] && echo "started as process $!"
exit 0
