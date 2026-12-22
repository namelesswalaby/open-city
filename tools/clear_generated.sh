#!/bin/bash
# Godot's generated files in a slot's own checkout (Dave, 2026-12-22, after items 819 and 821 lost their
# rebase to them): an UNTRACKED file whose name ends in .uid or .import, where origin/main tracks that
# same path, is taken away; Godot made it, and the committed one must win (a uid is the same everywhere).
# Any other untracked file at a path origin/main tracks stays, and is named. Never git clean, never a stash.
# Run in the checkout to be moved. Called by tools/hooks/pre-rebase (a builder's own git pull --rebase) in
# a slot's checkout only. Log lines go to stderr and, when the watcher set it, to $OC_WATCH_LOG.
#   bash tools/clear_generated.sh             clear this checkout
#   bash tools/clear_generated.sh --selftest  the check: CLEARGEN: PASS or FAIL  (--break: clear nothing)
say() { printf 'clear_generated: %s\n' "$*" >&2; [ -n "$OC_WATCH_LOG" ] && printf '%s clear_generated: %s\n' "$(date '+%F %T')" "$*" >>"$OC_WATCH_LOG"; return 0; }

clear_here() {
  git rev-parse -q --verify origin/main >/dev/null 2>&1 || return 0
  # NUL-separated, read as NUL-separated (Codex 850): a name holding a newline is one name, never two
  git ls-files --others --exclude-standard -z | while IFS= read -r -d '' f; do
    [ -n "$f" ] || continue
    git cat-file -e "origin/main:$f" 2>/dev/null || continue   # origin/main does not track it: not in the way
    case "$f" in
      *.uid|*.import)
        if [ "$OC_CLEARGEN_BREAK" = 1 ]; then say "kept (break) $f"; else rm -f -- "$f" && say "removed $f (Godot's, tracked on origin/main)"; fi ;;
      *) say "left $f (untracked, and origin/main tracks it: not Godot's, so a person decides)" ;;
    esac
  done
}

selftest() {
  t=$(mktemp -d "${TMPDIR:-/tmp}/cleargen.XXXXXX") || { echo "CLEARGEN: FAIL (no temp folder)"; exit 1; }
  ( set -e; cd "$t"
    git init -q -b main up; cd up; git config user.email t@t; git config user.name t
    echo a > a.gd; echo "uid://k" > k.gd.uid; git add a.gd k.gd.uid; git commit -qm one
    git clone -q "$t/up" "$t/slot"
    echo "uid://incoming" > b.gd.uid; echo "[remap]" > c.png.import; echo x > d.gd
    git add b.gd.uid c.png.import d.gd; git commit -qm two ) || { echo "CLEARGEN: FAIL (setup)"; exit 1; }
  cd "$t/slot" && git fetch -q origin && git rev-parse -q --verify origin/main >/dev/null \
    || { cd / && rm -rf "$t"; echo "CLEARGEN: FAIL (setup: no slot checkout with origin/main)"; exit 1; }
  odd=$(printf 'odd\nk.gd.uid'); printf 'uid://odd\n' > "$odd"   # stays: one name holding a newline; read as two, its second line is a tracked file
  echo "uid://mine" > b.gd.uid      # must go: untracked .uid that origin/main tracks
  echo "uid://local" > e.gd.uid     # stays: untracked .uid that origin/main does not have
  echo "local" > d.gd               # stays: untracked .gd (origin/main tracks it, but it is not Godot's)
  echo "[remap]" > c.png.import     # must go: untracked .import that origin/main tracks
  out=$(clear_here 2>&1)
  ok=1
  [ -e b.gd.uid ] && { echo "still there: b.gd.uid"; ok=0; }
  [ -e c.png.import ] && { echo "still there: c.png.import"; ok=0; }
  [ -e e.gd.uid ] || { echo "removed, but must stay: e.gd.uid"; ok=0; }
  [ -e "$odd" ] || { echo "removed, but must stay: the name holding a newline"; ok=0; }
  [ -e k.gd.uid ] || { echo "removed a tracked file: k.gd.uid (a name was split at its newline)"; ok=0; }
  [ "$(cat d.gd 2>/dev/null)" = local ] || { echo "removed or changed, but must stay: d.gd"; ok=0; }
  printf '%s\n' "$out" | grep -q "left d.gd" || { echo "d.gd was not named"; ok=0; }
  cd / && rm -rf "$t"
  [ "$ok" = 1 ] && echo "CLEARGEN: PASS (2 generated files removed, 1 untracked .uid and 1 untracked .gd kept and named)" || { echo "CLEARGEN: FAIL"; exit 1; }
}

case "$1" in
  --selftest) [ "$2" = --break ] && OC_CLEARGEN_BREAK=1; selftest ;;
  *) clear_here ;;
esac
