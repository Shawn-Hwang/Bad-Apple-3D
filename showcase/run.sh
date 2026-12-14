#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export BLENDER_USER_RESOURCES="$PWD/.cache/blender" BLENDER_USER_CONFIG="$PWD/.cache/blender" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
exec nice -n 16 .tools/blender -b -t 2 --factory-startup --python-exit-code 1 -P showcase/studio.py -- "$@"
