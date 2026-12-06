#!/bin/bash
# Open City's launcher for the Mac: keeps the game up to date and starts it. Nothing to
# install. Put this file in a folder of its own and double-click it (the first time:
# right-click, Open, since it was downloaded). Beside itself it makes "OpenCityFiles":
#     godot/    the Godot engine, fetched once from Godot's own releases on GitHub
#     game/     the game, fetched from the game's repository (your own mods in game/mods/
#               are left alone)
# Each start it asks GitHub whether there is a newer version, says which one you have and
# which is the newest, fetches it if need be, and starts the game. With no network it
# starts what is there. It downloads from github.com only and runs nothing but Godot.
#
# The first time, the whole game comes as one zip. After that an update fetches only the
# files that changed: GitHub's lists of the files of the two versions are compared, each
# changed file is fetched by itself and checked against the name git gives its contents,
# and only when every one of them is here and right is the game touched. If any of that
# does not work, the whole zip is fetched as it was the first time.
# It does what OpenCity.bat does on Windows; keep the two in step.

REPO="${OC_REPO:-namelesswalaby/open-city}"
BRANCH="${OC_BRANCH:-main}"
SITE="${OC_SITE:-https://github.com}"
RAW="${OC_RAW:-https://raw.githubusercontent.com}"
API="${OC_API:-https://api.github.com}"
GODOT_AT="${OC_GODOT_SITE:-https://github.com/godotengine/godot/releases/download}"
FALLBACK_GODOT="4.7.2-stable"
MOST_FILES=400          # an update that changes more files than this, or more bytes than
MOST_BYTES=62914560     # this (60 MB), is fetched as the whole zip: that is quicker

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

size_words() { awk -v b="$1" 'BEGIN { if (b < 1048576) printf "%d KB", (b + 1023) / 1024; else printf "%.1f MB", b / 1048576 }'; }
# The name git gives a file's contents: the SHA-1 of "blob", the length, a zero byte, and the bytes.
blob_sha() { { printf 'blob %s\0' "$(stat -f%z "$1")"; cat "$1"; } | /usr/bin/shasum -a 1 | cut -c1-40; }

# Compares GitHub's lists of the files of two commits, which are JSON. It is JavaScript run
# by the Mac's own osascript, the one thing every Mac has that reads JSON. It only reads
# the two files it is given and prints what to do: first "OK", how many files to fetch,
# how many bytes, how many to take away; then a line for each (F: fetch, D: take away).
# Anything in a list that is not a plain file with a plain name, and it prints "FULL".
TREE_DIFF='
ObjC.import("Foundation");
function list(file) {
  var text = $.NSString.stringWithContentsOfFileEncodingError(file, $.NSUTF8StringEncoding, null);
  var json = JSON.parse(ObjC.unwrap(text));
  if (json.truncated || !json.tree) throw "is not whole";
  var out = Object.create(null), n = 0;
  json.tree.forEach(function (e) {
    if (e.type == "tree") return;
    var ok = e.type == "blob" && (e.mode == "100644" || e.mode == "100755") && /^[0-9a-f]{40}$/.test(e.sha) && /^[\x20-\x7e]+$/.test(e.path) && !/[\\:*?"<>|]/.test(e.path);
    if (ok) e.path.split("/").forEach(function (part) { if (part == "" || part == "." || part == ".." || /^ |[ .]$/.test(part)) ok = false; });
    if (!ok) throw "has something in it that is not a plain file (" + e.path + ")";
    out[e.path] = e; n++;
  });
  if (!n) throw "is empty";
  return out;
}
function run(argv) {
  try {
    var old = list(argv[0]), now = list(argv[1]), lines = [], files = 0, bytes = 0, gone = 0;
    Object.keys(now).forEach(function (path) {
      var e = now[path], was = old[path];
      if (was && was.sha == e.sha && was.mode == e.mode) return;
      files++; bytes += (e.size || 0);
      lines.push(["F", e.sha, e.mode, e.size || 0, path.split("/").map(encodeURIComponent).join("/"), path].join("\t"));
    });
    Object.keys(old).forEach(function (path) {
      if (now[path]) return;
      gone++; lines.push(["D", "-", "-", "-", "-", path].join("\t"));
    });
    return ["OK", files, bytes, gone].join("\t") + "\n" + lines.join("\n");
  } catch (e) { return "FULL\t" + (typeof e == "string" ? e : "could not be read"); }
}
'

get_changes() {    # the commit the game here was made from, the newest commit
  # An update, the short way: only the files that differ between the two commits. Whatever
  # goes wrong, it says so and returns 1, nothing in the game has been touched by then (but
  # see the last step), and the whole zip is fetched instead.
  local from="${1:?}" to="${2:?}"
  local stage="$FILES/changes.new"
  echo "$from" | grep -Eq '^[0-9a-f]{40}$' || { echo "  which version is here is not known exactly"; return 1; }
  rm -rf "${FILES:?}/changes.new"; mkdir -p "$stage" || return 1
  local which
  for which in "$from" "$to"; do
    curl -fsSL --max-time 30 -A OpenCityLauncher -H "Accept: application/vnd.github+json" -o "$stage/$which.json" "$API/repos/$REPO/git/trees/$which?recursive=1" 2>/dev/null \
      || { echo "  GitHub's list of the game's files could not be had"; rm -rf "${FILES:?}/changes.new"; return 1; }
  done
  /usr/bin/osascript -l JavaScript -e "$TREE_DIFF" "$stage/$from.json" "$stage/$to.json" > "$stage/plan.txt" 2>/dev/null
  local first files bytes gone
  IFS=$'\t' read -r first files bytes gone < "$stage/plan.txt"
  if [ "$first" != "OK" ]; then echo "  GitHub's list of the game's files ${files:-could not be read}"; rm -rf "${FILES:?}/changes.new"; return 1; fi
  if [ "$files" -gt "$MOST_FILES" ] || [ "$bytes" -gt "$MOST_BYTES" ]; then echo "  a great deal changed ($files files, $(size_words "$bytes"))"; rm -rf "${FILES:?}/changes.new"; return 1; fi
  local n kind sha mode size url path dir
  if [ "$files" -gt 0 ]; then
    if [ "$files" = 1 ]; then echo "  fetching the 1 file that changed ($(size_words "$bytes")) ..."; else echo "  fetching the $files files that changed ($(size_words "$bytes")) ..."; fi
    # One curl fetches them all, over one connection: its orders go in a file. Each file is
    # kept under a number until it is checked: its own name is not trusted with anything yet.
    n=0; : > "$stage/curl.txt"
    while IFS=$'\t' read -r kind sha mode size url path; do
      [ "$kind" = "F" ] || continue
      n=$((n + 1))
      if [ "$size" = "0" ]; then : > "$stage/$n"; else printf 'url = "%s/%s/%s/%s"\noutput = "%s"\n' "$RAW" "$REPO" "$to" "$url" "$n" >> "$stage/curl.txt"; fi
    done < "$stage/plan.txt"
    if [ -s "$stage/curl.txt" ]; then
      ( cd "$stage" && curl -fsSL -g --fail-early -A OpenCityLauncher --config curl.txt ) || { echo "  a file that changed could not be fetched"; rm -rf "${FILES:?}/changes.new"; return 1; }
    fi
    n=0
    while IFS=$'\t' read -r kind sha mode size url path; do
      [ "$kind" = "F" ] || continue
      n=$((n + 1))
      if [ ! -f "$stage/$n" ] || [ "$(blob_sha "$stage/$n")" != "$sha" ]; then echo "  $path came back as something other than the file GitHub lists"; rm -rf "${FILES:?}/changes.new"; return 1; fi
    done < "$stage/plan.txt"
  fi
  # Every changed file is here and is the right one. Now the game is changed: what is no
  # longer part of it goes first, then each new file takes its place. If this stops half
  # way the mark is not moved, so the whole zip, or the next start, puts it right.
  if [ "$files" -gt 0 ] || [ "$gone" -gt 0 ]; then echo "the game changed: Godot has to look at the files once" > "$FILES/prepare.txt"; fi
  while IFS=$'\t' read -r kind sha mode size url path; do
    [ "$kind" = "D" ] || continue
    rm -f "${GAME:?}/${path:?}"
    # (and the folder it was in, if that is now empty)
    dir=$(dirname "$GAME/$path")
    while [ "${dir#"$GAME"/}" != "$dir" ] && rmdir "$dir" 2>/dev/null; do dir=$(dirname "$dir"); done
  done < "$stage/plan.txt"
  n=0
  while IFS=$'\t' read -r kind sha mode size url path; do
    [ "$kind" = "F" ] || continue
    n=$((n + 1))
    # (a folder of the same name in the way: mv would put the file inside it)
    if [ -d "$GAME/$path" ] || ! mkdir -p "$(dirname "$GAME/$path")" || ! mv -f "$stage/$n" "$GAME/$path"; then echo "  $path could not be put in its place"; rm -rf "${FILES:?}/changes.new"; return 1; fi
    if [ "$mode" = "100755" ]; then chmod 755 "$GAME/$path"; else chmod 644 "$GAME/$path"; fi
  done < "$stage/plan.txt"
  rm -rf "${FILES:?}/changes.new"
  if [ "$gone" = 1 ]; then echo "  ... and took away 1 that is no longer part of the game"; elif [ "$gone" -gt 0 ]; then echo "  ... and took away $gone that are no longer part of the game"; fi
  if [ "$files" = 0 ] && [ "$gone" = 0 ]; then echo "  (none of the game's files differ)"; fi
  printf '%s\n' "$to" > "$MARK"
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
  got=""
  if [ -n "$have" ]; then
    if get_changes "$have" "$newest"; then got=1; else echo "  ... so the whole game is fetched instead."; fi
  fi
  if [ -z "$got" ] && ! get_game "$newest"; then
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
