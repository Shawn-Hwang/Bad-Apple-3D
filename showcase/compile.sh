#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
mkdir -p .cache/studio
export ZIG_GLOBAL_CACHE_DIR="$PWD/.cache/zig" ZIG_LOCAL_CACHE_DIR="$PWD/.cache/ziglocal"
if command -v cc >/dev/null;then compiler=(cc);else compiler=(.tools/compiler/ziglang/zig cc);fi
nice -n 12 "${compiler[@]}" -fPIC -O3 -ffast-math -shared showcase/surface.c -o .cache/studio/surface.$$.so -lm
mv .cache/studio/surface.$$.so .cache/studio/surface.so
