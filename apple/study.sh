#!/bin/bash
set -eu
cd "$(dirname "$0")"
dest=.cache/${1:-study}
mkdir -p "$dest"
./build.sh offer bite >"$dest/build" 2>&1
./render.sh offer bite --width 1024 --aa 2 --half --out "$dest" --times $(python3 -c 'print(*[(i-1)/30 for i in (244,275,285,291,294,299,305,313,320,323,332,343,484,490,493,497,499,501,503,504,505,506,508,509,510,513,516,521,526,528)])') >"$dest/log" 2>&1
nice -n 14 .tools/blender -b --factory-startup -t 2 --python-exit-code 1 -P src/contacts.py -- --sample >"$dest/contacts" 2>&1
cp review/contacts.csv "$dest/check.csv"
