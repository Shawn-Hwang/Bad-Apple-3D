#!/bin/bash
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 BLENDER_USER_CONFIG="$PWD/.cache/blender"
nice -n 14 .tools/blender -b -t 2 --factory-startup --python-exit-code 1 -P src/sky.py
