#!/bin/bash
set -eu
cd "$(dirname "$0")"
export BLENDER_USER_RESOURCES="$PWD/.cache/blender" BLENDER_USER_EXTENSIONS="$PWD/.cache/blender/extensions"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 BLENDER_USER_CONFIG="$PWD/.cache/blender"
if [ ! -f .cache/depth.so ] || [ src/depth.c -nt .cache/depth.so ];then ./compile.sh;fi
for shot in offer bite;do
    nice -n 14 .tools/blender -b -t 2 --factory-startup --python-exit-code 1 -P src/angles.py -- --only "$shot" &
    pid[$( [ "$shot" = offer ] && echo 0 || echo 1 )]=$!
done
wait "${pid[0]}"
wait "${pid[1]}"
