#!/bin/bash
set -eu
cd "$(dirname "$0")"
export BLENDER_USER_CONFIG="$PWD/.cache/blender"
nice -n 13 .tools/blender -b -t 2 --factory-startup --python-exit-code 1 -P src/bridge.py
