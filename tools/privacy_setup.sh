#!/bin/sh
# Turns walaby's privacy guard on for every copy of Open City on this machine, now and later, without anyone remembering:
#   sh tools/privacy_setup.sh          the push guard, and namelesswalaby's public no-reply address as the author
#   sh tools/privacy_setup.sh --gh     the same, and a stand-in for `gh` in ~/.local/bin that reads a post before it goes up
#   sh tools/privacy_setup.sh --off    takes both away again
# Git applies these settings only in a folder whose remote is this repository. Other projects are left alone.
set -e
conf="$HOME/.config/open-city/gitconfig"
shim="$HOME/.local/bin/gh"
mine="# Open City's privacy stand-in for gh"
for form in "**/namelesswalaby/open-city*" "git@github.com:namelesswalaby/open-city*"; do
  git config --global --unset-all "includeIf.hasconfig:remote.*.url:$form.path" 2>/dev/null || true
done
if [ -f "$shim" ] && grep -q "$mine" "$shim"; then rm "$shim"; fi
if [ "$1" = --off ]; then echo "PRIVACY_SETUP: off"; exit 0; fi

mkdir -p "$(dirname "$conf")"
git config --file "$conf" core.hooksPath tools/hooks
git config --file "$conf" user.name namelesswalaby
git config --file "$conf" user.email 65389019+namelesswalaby@users.noreply.github.com
for form in "**/namelesswalaby/open-city*" "git@github.com:namelesswalaby/open-city*"; do
  git config --global --add "includeIf.hasconfig:remote.*.url:$form.path" "~/.config/open-city/gitconfig"
done

if [ "$1" = --gh ]; then
  real=$(command -v gh || true)
  if [ -z "$real" ]; then echo "PRIVACY_SETUP: no gh here, so no stand-in"
  elif [ -e "$shim" ]; then echo "PRIVACY_SETUP: another gh is already at ~/.local/bin/gh, left alone"
  else
    mkdir -p "$(dirname "$shim")"
    cp "$(dirname "$0")/privacy.py" "$(dirname "$conf")/privacy.py"
    cat > "$shim" <<EOF
#!/bin/sh
$mine (tools/privacy_setup.sh)
exec python3 "$(dirname "$conf")/privacy.py" gh "$real" "\$@"
EOF
    chmod +x "$shim"
  fi
fi

# Said only when it is so: a new folder with this remote gets the guard, and one of another project does not.
try=$(mktemp -d)
trap 'rm -rf "$try"' EXIT
git init -q "$try/a"; git -C "$try/a" remote add origin https://github.com/namelesswalaby/open-city
git init -q "$try/b"; git -C "$try/b" remote add origin https://github.com/someone/else
if [ "$(git -C "$try/a" config core.hooksPath)" = tools/hooks ] && [ "$(git -C "$try/a" config user.name)" = namelesswalaby ] \
   && [ "$(git -C "$try/b" config core.hooksPath)" != tools/hooks ]; then echo "PRIVACY_SETUP: PASS"
else echo "PRIVACY_SETUP: FAIL (git 2.36 or newer is needed; this is $(git --version))"; exit 1; fi
