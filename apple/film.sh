#!/bin/bash
# Render only the two new 60 Hz sections. No plates or reference input.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p .cache/{log,hd} output
if [ ! -f .cache/depth.so ] || [ src/depth.c -nt .cache/depth.so ]; then ./compile.sh; fi
render_block() {
    local n=$1 lo hi shot
    if [ "$n" -lt 732 ];then shot=offer;else shot=bite;fi
    lo=$(awk -v n="$n" 'BEGIN {print n/60}')
    hi=$(awk -v n="$n" 'BEGIN {print (n+18)/60}')
    echo "60 fps  $shot  $lo → $hi"
    ./render.sh "$shot" --start "$lo" --end "$hi" --width 1440 --half --aa 3 --motion ${RESUME:+--skip} --out "${TARGET:-.cache/hd}" >".cache/log/${TAG:-hd}-$n.log" 2>&1
}
export -f render_block
{ seq 420 18 731; seq 888 18 1061; } | awk -v l="${FROM:-420}" -v r="${UNTIL:-1062}" '$0>=l&&$0<r' | xargs -n1 -P "${JOBS:-5}" bash -ec 'render_block "$1"' _
if [ -z "${PARTIAL:-}" ];then ./encode.sh;fi
