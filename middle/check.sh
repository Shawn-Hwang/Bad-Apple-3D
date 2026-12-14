#!/bin/bash
set -eu
cd "$(dirname "$0")"
export BLENDER_USER_RESOURCES="$PWD/.cache/blender" BLENDER_USER_EXTENSIONS="$PWD/.cache/blender/extensions"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 BLENDER_USER_CONFIG="$PWD/.cache/blender"
if [ ! -f .cache/depth.so ] || [ src/depth.c -nt .cache/depth.so ]; then ./compile.sh;fi
exec nice -n 16 .tools/blender -b -t 1 --factory-startup --python-exit-code 1 -P src/check_middle.py -- "$@"
