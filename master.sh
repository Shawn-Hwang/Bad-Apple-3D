#!/bin/bash
set -eu
cd "$(dirname "$0")"
export BLENDER_USER_RESOURCES="$PWD/.cache/blender" BLENDER_USER_CONFIG="$PWD/.cache/blender" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p project .cache notes review
python3 src/shutters.py
nice -n 14 .tools/blender -b --factory-startup -t 2 --python-exit-code 1 -P src/master.py -- "$@"
