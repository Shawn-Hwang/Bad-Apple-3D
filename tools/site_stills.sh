#!/bin/bash
# Usage from the source root: ./tools/site_stills.sh <v8 production directory>
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
v8="$(realpath "$1")"
ff=${FFMPEG:-"$v8/.tools/ffmpeg"}
cd "$root/docs/site/media"
mkdir -p still
for n in 565 1105 2243 3203 4963 6083 6883 7363 9763 11043 12575 12979; do
    nice -n 15 "$ff" -hide_banner -nostdin -v error -y -filter_threads 2 -i "$v8/renders/master/$(printf '%05d' "$n").png" -vf 'scale=720:540:flags=lanczos' -frames:v 1 -c:v libwebp -quality 92 "still/$n.webp"
done
nice -n 15 "$ff" -hide_banner -nostdin -v error -y -filter_threads 2 -threads 2 -ss 0 -i "$v8/output/3D_Verification_v8_EN.mp4" -vf 'crop=1440:540:0:60' -frames:v 1 -c:v libwebp -quality 92 still/camera.webp
