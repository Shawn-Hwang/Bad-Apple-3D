#!/bin/bash
set -eu
cd "$(dirname "$0")"
export BLENDER_USER_RESOURCES="$PWD/.cache/blender" BLENDER_USER_EXTENSIONS="$PWD/.cache/blender/extensions"
mkdir -p project review output media .cache
if [ $# -eq 0 ];then set -- overture scarlet lunar autumn finale;fi
export BLENDER_USER_CONFIG="$PWD/.cache/blender"
exec nice -n 12 .tools/blender -b -t 4 --factory-startup --python-exit-code 1 -P src/build.py -- "$@"
