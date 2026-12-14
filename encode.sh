#!/bin/bash
# Encode an uninterrupted sequence of 60 Hz renders. Optional argument = frame count.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p output .cache/log
export FRAMES="${FRAMES:-renders/master}"
count="${1:-13146}"
duration=$(python3 - "$count" <<'PY'
import os, sys
from pathlib import Path
n = int(sys.argv[1])
if not 1 <= n <= 13146:
    sys.exit("Use ./encode.sh [frame count from 1 through 13146].")
for d in range(1,n+1):
    frame = Path(os.environ['FRAMES']) / f"{d:05d}.png"
    if not frame.is_file() or not frame.stat().st_size:
        sys.exit(f"Missing {frame}. Run ./print.sh first.")
print(f"{n/60+.033:.6f}")
PY
)
target=Bad_Apple_3D_v8
if [[ "$count" != 13146 ]]; then target="Preview_$count"; fi
audio=()
maps=(-map 0:v:0)
if [[ -f media/music.m4a ]]; then
    audio=(-i media/music.m4a)
    maps+=(-map 1:a:0 -c:a copy)
fi
nice -n 13 .tools/ffmpeg -v warning -nostdin -y -threads 3 -filter_threads 2 -framerate 60 -start_number 1 \
  -i "$FRAMES/%05d.png" "${audio[@]}" "${maps[@]}" -map_metadata -1 -t "$duration" \
  -vf 'format=yuv420p,settb=1/60000,setpts=N*1000+1980' -enc_time_base:v 1:60000 -fps_mode passthrough \
  -c:v libx264 -threads 6 -preset fast -crf 10 -tune animation -g 120 -video_track_timescale 60000 -movie_timescale 1000 \
  -metadata title="Bad Apple!! • 3D • v8" -movflags +faststart "output/$target.next.mp4"
mv "output/$target.next.mp4" "output/$target.mp4"
echo "Saved output/$target.mp4"
