#!/bin/bash
set -eu
cd "$(dirname "$0")"
export BLENDER_USER_RESOURCES="$PWD/.cache/blender" BLENDER_USER_CONFIG="$PWD/.cache/blender"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
exec nice -n 15 .tools/blender -b -t 1 --factory-startup --python-exit-code 1 -P src/retrofit.py -- "$@"
