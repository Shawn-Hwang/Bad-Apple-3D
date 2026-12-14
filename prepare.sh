#!/bin/bash
# Local Linux x86-64 bootstrap. Uses this project's private directory only.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p .cache/log review notes renders output project .tools
if ! [ -x .tools/blender ];then python3 src/deps.py blender;fi
if ! [ -x .tools/ffmpeg ];then python3 src/deps.py ffmpeg;fi
if ! [ -d .tools/lib/PIL ];then python3 src/deps.py imaging;fi
if ! command -v cc >/dev/null && ! [ -x .tools/compiler/ziglang/zig ];then python3 src/deps.py compiler;fi
for d in apple flights scarlet middle closing reprise/{reimu,book,ember,moon,trio};do
    mkdir -p "$d"/{.cache/log,review,project}
    path=../.tools
    if [[ $d == reprise/* ]];then path=../../.tools;fi
    if ! [ -e "$d/.tools" ];then ln -s "$path" "$d/.tools";fi
done
./compile.sh
.tools/blender --version | sed -n 1p
.tools/ffmpeg -hide_banner -version | sed -n 1p
