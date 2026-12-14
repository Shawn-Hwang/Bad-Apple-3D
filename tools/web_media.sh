#!/usr/bin/env bash
# Rebuild only the silent website videos from the v8 render exports.
# Usage: FFMPEG=.tools/ffmpeg tools/web_media.sh /path/to/v8/output [film|compare|study]
set -euo pipefail
if [[ $# -lt 1 || $# -gt 2 || ! -d "$1" ]]; then
    echo "Usage: $0 /path/to/v8/output [film|compare|study]" >&2
    exit 2
fi
root=$(cd "$(dirname "$0")/.." && pwd)
if [[ -z "${FFMPEG:-}" ]]; then
    FFMPEG=ffmpeg
    if [[ -x "$root/.tools/ffmpeg" ]]; then FFMPEG="$root/.tools/ffmpeg"; fi
fi

nice -n 15 python3 - "$root" "$1" "$FFMPEG" "${2:-all}" <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import shutil
import subprocess
import sys

root, source = map(Path, sys.argv[1:3])
ffmpeg = sys.argv[3]
out = root / "docs/site/media"
out.mkdir(exist_ok=True, parents=True)
chapters = json.loads((root / "notes/proof.json").read_text(encoding="utf-8"))
cuts = json.loads((root / "notes/edit.json").read_text(encoding="utf-8"))
# Chapter offsets are zero-based at 60 Hz. A new chapter begins on the first
# sampled 30 Hz frame it contains. Preserve the film's one-based staging clock.
film_keys = [cut["first"] - 1 for cut in cuts]
study_keys = [(chapter["offset"] + 1) // 2 for chapter in chapters]
videos = [
    ("film", "Bad_Apple_3D_v8.mp4", "scale=960:720", film_keys, 620, 16),
    ("compare", "Compare_v8_ZH.mp4", "scale=864:1080", film_keys, 1420, 19),
    ("study", "3D_Verification_v8_EN.mp4", "crop=1440:540:0:60,scale=1152:432", study_keys, 1150, 21),
]
if sys.argv[4] != "all":
    videos = [video for video in videos if video[0] == sys.argv[4]]
    if not videos:
        sys.exit("Select film, compare or study.")
for _, filename, *_ in videos:
    if not (source / filename).is_file():
        sys.exit(f"Required local export is missing: {filename}")

def encode(item, folder):
    name, filename, geometry, keys, kbps, crf = item
    dest = folder / (name + ".webm")
    if name == "compare":
        subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-y", "-threads", "2",
                        "-ss", "18.4", "-i", str(source / filename), "-filter_threads", "1",
                        "-vf", geometry + ":flags=lanczos", "-an", "-frames:v", "1",
                        "-c:v", "libwebp", "-quality", "94", str(out / "still/compare.webp")], check=True)
    cmd = [
        ffmpeg, "-nostdin", "-v", "warning", "-stats", "-stats_period", "10",
        "-threads", "2", "-filter_threads", "1", "-i", str(source / filename),
        "-map", "0:v:0", "-an", "-sn", "-dn", "-map_metadata", "-1",
        "-map_metadata:s:v", "-1", "-map_chapters", "-1",
        "-vf", f"framestep=2,settb=1/30,setpts=N,{geometry}:flags=lanczos,setsar=1",
        "-c:v", "libvpx-vp9", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-deadline", "good",
        "-threads", "6" if name == "compare" else "4", "-row-mt", "1", "-tile-columns", "1", "-g", "60",
        "-b:v", f"{kbps}k", "-crf", str(crf), "-passlogfile", str(folder / name),
        "-force_key_frames", "expr:" + "+".join(f"eq(n,{x})" for x in keys),
    ]
    print(f"Encoding {name} (30 fps, VP9)", flush=True)
    subprocess.run(cmd + ["-v", "error", "-pass", "1", "-cpu-used", "4", "-f", "null", "-"], check=True)
    subprocess.run(cmd + ["-pass", "2", "-cpu-used", "3" if name == "compare" else "2", "-cluster_time_limit",
                          "2000", "-cues_to_front", "1", str(dest)], check=True)
    print(f"{dest.name}: {dest.stat().st_size:,} bytes", flush=True)
    return dest

with TemporaryDirectory(prefix="ba-v8-web-") as tmp:
    files = [encode(video, Path(tmp)) for video in videos]
    for path in files:
        shutil.copyfile(path, out / path.name)
PY
