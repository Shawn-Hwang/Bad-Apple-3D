#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p .cache
export ZIG_GLOBAL_CACHE_DIR="$PWD/.cache/zig"
export ZIG_LOCAL_CACHE_DIR="$PWD/.cache/ziglocal"
if command -v cc >/dev/null;then compiler=(cc);else compiler=(.tools/compiler/ziglang/zig cc);fi
nice -n 12 "${compiler[@]}" -fPIC -O3 -ffast-math -shared src/depth.c -o .cache/depth.$$.so -lm
mv .cache/depth.$$.so .cache/depth.so
