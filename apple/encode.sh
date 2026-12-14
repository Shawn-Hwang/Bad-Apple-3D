#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p output
python3 - <<'PY'
from pathlib import Path
for i in (*range(421,733),*range(889,1063)):
    src=Path('.cache/hd')/f'{i:05d}.png'
    assert src.stat().st_size>500,i
    folder=Path('.cache/parts53','Reimu' if i<733 else 'Marisa')
    folder.mkdir(exist_ok=True,parents=True)
    link=folder/src.name
    if not link.is_symlink():link.symlink_to(Path('../../hd')/src.name)

PY
encode_part() {
    local n=$1 music=$2 title=$3 dur=$4
    nice -n 13 .tools/ffmpeg -v error -xerror -nostdin -y -threads 2 -filter_threads 2 -framerate 60 -start_number "$n" -i ".cache/parts53/$title/%05d.png" -i "media/$music.wav" -map 0:v:0 -map 1:a:0 -map_metadata -1 -vf format=yuv420p -c:v libx264 -threads 4 -preset slow -crf 9 -tune animation -g 60 -video_track_timescale 60000 -c:a aac -b:a 288k -t "$dur" -metadata title="Bad Apple!! • $title • v5.3" -movflags +faststart "output/${title}_v5_3.tmp.mp4"
    mv "output/${title}_v5_3.tmp.mp4" "output/${title}_v5_3.mp4"
}
encode_part 421 Offer Reimu 5.2
encode_part 889 Bite Marisa 2.9
