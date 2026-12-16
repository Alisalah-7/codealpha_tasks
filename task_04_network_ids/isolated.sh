#!/bin/bash
# Disposable Linux lab only. Nothing below changes the parent network.
set -eu
cd "$(dirname "$0")"
unshare --net bash -ec '
  ip link set lo up
  ip addr add 192.0.2.10/32 dev lo
  ip addr add 198.51.100.53/32 dev lo
  ip addr add 198.51.100.80/32 dev lo
  python3 -u live_check.py
'
