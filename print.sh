#!/bin/bash
set -eu
cd "$(dirname "$0")"
export BLENDER_USER_CONFIG="$PWD/.cache/blender" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
if [ ! -f .cache/depth.so ] || [ src/depth.c -nt .cache/depth.so ];then ./compile.sh;fi
nice -n 14 .tools/blender -b --factory-startup -t 2 --python-exit-code 1 -P src/print_master.py -- "$@"
