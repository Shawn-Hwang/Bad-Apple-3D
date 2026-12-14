#!/bin/bash
set -eu
cd "$(dirname "$0")"
export BLENDER_USER_CONFIG="$PWD/.cache/blender" BLENDER_USER_RESOURCES="$PWD/.cache/blender" BLENDER_USER_EXTENSIONS="$PWD/.cache/blender/extensions"
if [ ! -f .cache/depth.so ] || [ src/depth.c -nt .cache/depth.so ];then ./compile.sh;fi
exec nice -n 14 .tools/blender -b -t 2 --factory-startup --python-exit-code 1 -P src/study.py -- "$@"
