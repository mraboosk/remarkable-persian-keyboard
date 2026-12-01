#!/bin/sh
# Rebuild tablet/mana-persian-keyboard.qmd from src/ for the firmware whose hashtab you pass.
# Needs qmldiff (https://github.com/asivery/qmldiff) and the tablet's hashtab:
#   scp root@10.11.99.1:/home/root/xovi/exthome/qt-resource-rebuilder/hashtab /tmp/hashtab
#   sh scripts/build.sh /tmp/hashtab
set -eu
hashtab=${1:?usage: sh scripts/build.sh path/to/hashtab}
here=$(cd "$(dirname "$0")/.." && pwd)
cp "$here/src/mana-persian-keyboard.qmd" "$here/tablet/mana-persian-keyboard.qmd"
qmldiff hash-diffs "$hashtab" "$here/tablet/mana-persian-keyboard.qmd"
echo "Hashed. Every identifier resolved against $hashtab."
