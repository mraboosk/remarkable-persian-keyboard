#!/bin/sh
# Runs ON the reMarkable (copied there by install.sh). Usage: sh remote.sh install|remove
set -eu
mode=${1:-install}
here=$(cd "$(dirname "$0")" && pwd)
xovi=${XOVI_DIR:-/home/root/xovi}
xochitl=${XOCHITL_BIN:-/usr/bin/xochitl}
fontdir=${FONT_DIR:-/home/root/.local/share/fonts}
patchdir=$xovi/exthome/qt-resource-rebuilder
target=$patchdir/mana-persian-keyboard.qmd
# sha256 of /usr/bin/xochitl for each firmware this patch was built and tested against
supported="4ab39bdf42503fe8d9e10a31a415b28b9aed6f25bd32788226c02ee23879fd13"   # reMarkable 2, 3.29.1.0
hash_file() { sha256sum < "$1" | cut -d ' ' -f1; }
restart() { echo 'Restarting the tablet interface...'; "$xovi/start"; }

if [ "$mode" = remove ]; then
  if [ ! -e "$target" ]; then echo 'Persian keyboard is not installed.'; exit 0; fi
  mv "$target" "$(mktemp "$patchdir/.mana-fa-removed.XXXXXX")"
  echo 'Persian keyboard removed (the Vazirmatn font is left in place).'
  restart; exit 0
fi
[ "$mode" = install ] || { echo "Unknown mode: $mode" >&2; exit 2; }

fw=$(hash_file "$xochitl"); ok=no
for s in $supported; do [ "$fw" = "$s" ] && ok=yes; done
if [ "$ok" != yes ]; then
  echo "Unsupported firmware: this release targets reMarkable 2 OS 3.29.1.0 ($(cat /etc/version 2>/dev/null || echo unknown))." >&2
  echo 'Installing it on another version can stop the interface from starting, so nothing was changed.' >&2
  exit 1
fi
if [ ! -x "$xovi/start" ] || [ ! -d "$patchdir" ]; then echo 'Xovi with qt-resource-rebuilder is required (see README).' >&2; exit 1; fi
if [ ! -s "$patchdir/hashtab" ]; then echo 'Run xovi/rebuild_hashtable first (see README).' >&2; exit 1; fi

if ! fc-list 2>/dev/null | grep -q Vazirmatn; then
  mkdir -p "$fontdir"
  cp "$here/fonts/Vazirmatn-Regular.ttf" "$here/fonts/OFL.txt" "$fontdir/"
  fc-cache -f "$fontdir" >/dev/null 2>&1 || true
  echo 'Installed the Vazirmatn font (SIL OFL).'
fi

new=$(hash_file "$here/mana-persian-keyboard.qmd")
if [ -e "$target" ]; then
  if [ "$(hash_file "$target")" = "$new" ]; then echo 'This version is already installed.'; restart; exit 0; fi
  backup=${BACKUP_DIR:-/home/root}/mana-persian-keyboard.qmd.bak-$(date +%Y%m%d%H%M%S)
  mv "$target" "$backup"
  echo "Previous version saved to $backup."
fi
tmp=$(mktemp "$patchdir/.mana-fa-stage.XXXXXX")
cp "$here/mana-persian-keyboard.qmd" "$tmp"
[ "$(hash_file "$tmp")" = "$new" ] || { rm -f "$tmp"; echo 'Copy check failed.' >&2; exit 1; }
mv "$tmp" "$target"
echo 'Persian keyboard installed.'
restart
