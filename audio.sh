#!/bin/bash
# Convert the first audio stream of a local file. No source media are distributed.
set -euo pipefail
if [[ $# != 1 || $1 == --help ]]; then
    echo 'Usage: ./audio.sh "/path/to/your song.wav"'
    echo 'Creates media/music.m4a and a separate project/With_local_audio.blend.'
    exit 0
fi
test -f "$1" || { echo "Select a local file." >&2; exit 1; }
input="$(realpath -- "$1")"
cd "$(dirname "$0")"
test -f project/Bad_Apple_Master.blend || { echo 'Extract the project ZIP from Releases first.' >&2; exit 1; }
mkdir -p media .cache/blender
if [[ -e media/music.m4a || -e project/With_local_audio.blend ]]; then
    echo 'A local soundtrack or edit exists. Move both aside first to keep your edits.' >&2
    exit 1
fi
export BLENDER_USER_CONFIG="$PWD/.cache/blender" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
# 13,146 frames plus the original two-frame audio lead.
nice -n 14 .tools/ffmpeg -v error -nostdin -n -threads 2 -i "$input" -map 0:a:0 -vn -map_metadata -1 -map_chapters -1 \
    -af 'aresample=44100,asetpts=N/SR/TB,apad' -t 219.15 -ac 2 -ar 44100 -c:a aac -b:a 192k "media/.music-$$.m4a"
mv "media/.music-$$.m4a" media/music.m4a
nice -n 14 .tools/blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P tools/add_audio.py
