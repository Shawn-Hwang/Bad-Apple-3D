#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p .cache/hd .cache/log output
if [ ! -f .cache/depth.so ] || [ src/depth.c -nt .cache/depth.so ]; then ./compile.sh;fi
exec python3 src/batch.py "$@"
