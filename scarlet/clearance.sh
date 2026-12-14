#!/bin/bash
set -eu
cd "$(dirname "$0")"
export BLENDER_USER_RESOURCES="$PWD/.cache/blender" BLENDER_USER_EXTENSIONS="$PWD/.cache/blender/extensions"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 BLENDER_USER_CONFIG="$PWD/.cache/blender"
workers=$(python3 -c 'import os; cpus=os.sched_getaffinity(0); print(",".join(map(str,[22,23] if {22,23}<=cpus else sorted(cpus)[-2:])))')
exec nice -n 17 taskset -c "$workers"  .tools/blender -b -t 2 --factory-startup --python-exit-code 1 -P src/clearance.py -- "$@"
