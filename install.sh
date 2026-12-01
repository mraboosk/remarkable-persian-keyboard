#!/bin/sh
# Install or remove the Persian on-screen keyboard on a reMarkable 2.
# Run on your computer (macOS or Linux) with the tablet awake and connected by USB:
#   sh install.sh            install (or update) and restart the tablet interface
#   sh install.sh remove     remove it and restart
#   sh install.sh install 192.168.1.20   use another address (e.g. Wi-Fi)
# Logs in with the tablet's root password only: no SSH agent, no keys, no forwarding,
# and your ssh config files are not read.
set -eu
mode=${1:-install}
host=${2:-10.11.99.1}
if [ "$mode" != install ] && [ "$mode" != remove ]; then echo 'Usage: sh install.sh [install|remove] [tablet-address]' >&2; exit 2; fi
here=$(cd "$(dirname "$0")" && pwd)
echo "Connecting to root@$host (enter the password from Settings > General > Help > Copyrights and licenses)..."
COPYFILE_DISABLE=1 tar --format=ustar -C "$here" -cf - tablet |
  env -u SSH_AUTH_SOCK ssh -F /dev/null -o ConnectTimeout=10 -o IdentityAgent=none -o ForwardAgent=no \
    -o PubkeyAuthentication=no "root@$host" \
    "set -e; d=\$(mktemp -d /tmp/mana-fa.XXXXXX); tar -xf - -C \"\$d\"; sh \"\$d/tablet/remote.sh\" $mode; rm -rf \"\$d\""
