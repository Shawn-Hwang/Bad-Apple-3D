# Editing and rendering v8

[中文](RENDER.zh-CN.md) · [Home](../README.md)

## Inspect on any platform with Blender 4.5

Open `Bad_Apple_Master.blend` directly. No installation script, network connection, reference movie or audio file is needed to inspect it. Select the scene you want to edit in **02 Camera**. A few meshes overlap or change scale to create silhouettes at particular camera angles. In the final shot the two hands, the changing negative space and the rotating disc are separate animated controls.

To hear your own soundtrack in Blender, use **01 Edit**. Add a local sound strip to free channel **1**, move its start to frame **−1** and save a copy. The first picture is at frame 1, two frames after the sound starts. This matches the approximately 33 ms lead in the original v8 export.

## Use the production renderer on Linux

Use the full release ZIP, with the top-level `project/` directory next to `print.sh`. The tested command-line environment is Linux x86-64, Bash, Python 3.12+ and Blender 4.5.17 LTS. The authoring scripts and custom renderer use the CPU. Allow several GB of free disk space for the tools and additional space for the frames. The system Python needs Pillow for the optional comparison and verification films. Their typography uses Noto Sans CJK Bold, DejaVu Sans Mono and Nimbus Sans under `/usr/share/fonts/`.

```bash
python3 tools/verify.py --project
./prepare.sh
./print.sh --frames 1075 3817 4327 12561
./print.sh --start 12545 --end 12585 --out review/hands
```

When missing, [setup](../prepare.sh) fetches Blender from download.blender.org and pinned Pillow, imageio-ffmpeg and optionally Zig wheels from PyPI. It checks the SHA-256 digests in [deps.py](../src/deps.py). A local C compiler takes precedence over Zig. Existing compatible executables at `.tools/blender` and `.tools/ffmpeg` are reused. Blender uses its own Python with a separate Pillow in `.tools/lib`. For offline setup place the exact archives named in `src/deps.py` in `.tools/` first. Keep this directory private. If your ZIP extractor lost the executable bits, run `chmod +x ./*.sh showcase/*.sh`.

## Optional local audio

```bash
./audio.sh "/path/to/a track.wav"
```

Choose a local track you may use. The script prepares stereo AAC at 44.1 kHz, removes metadata and pads or trims the track to 219.15 seconds. It creates `media/music.m4a` and a separate `project/With_local_audio.blend`. It leaves the silent master intact and refuses to overwrite an existing listening copy or audio file. Move both aside to change music. The encoder reads `media/music.m4a` when present. To render edits made to the listening copy, pass `--master project/With_local_audio.blend` to `print.sh`.

## Make a preview or the full film

```bash
./print.sh --start 1 --end 180
./encode.sh 180
./print.sh --skip
./encode.sh
```

The first two commands produce `output/Preview_180.mp4`. The last two produce `output/Bad_Apple_3D_v8.mp4`. Encoding uses the numbered grayscale images in `renders/master/`. Use `--skip` only to resume unchanged work. Edited frames must be printed again. For a quick draft, choose a separate directory with `--width 480 --out review/draft`.

## Alternate cameras and assembly

```bash
./showcase/compile.sh
./showcase/run.sh --frames 1075 3817 4327 12561
```

The alternate cameras read the **individual shot files**. The clay view goes to `.cache/studio/frames/` and the color view to `.cache/studio/orbit/` for [selected frames](../notes/verification_EN.md). The film camera reads the **master**. Editing the master does not rewrite its source shots.

- After printing the full film, run `./proof.sh --skip` for the 32-part, two-camera verification reels. With no audio input, their soundtrack is silent.
- You can [watch the comparison online](https://shawn-hwang.github.io/Bad-Apple-3D/?lang=en#studio) without supplying any files. Rebuilding the three-panel comparison requires a local matching 30 fps reference named `bad_apple_original.mp4` in the root. Run `./compare.sh` after the full film and clay views exist. The English and Chinese editions share the same camera renders.
- To rebuild the timeline from the supplied takes, run `./master.sh --out project/Rebuilt.blend` followed by `./print.sh --master project/Rebuilt.blend --frames 12561`. The assembly script refreshes the shared effects files and shutter table from the shot sources. Use a working copy. It assembles the saved takes, it does not replay every historical modeling session.
- Start with the root scripts above. Department scripts preserve individual production stages. Some old QA or migration commands reference earlier versions, external media or caches. The scripts in `archive/production/` document earlier internal exports only.

## Checks

Run `./print.sh --test` for sample renders in `review/test/`. Compare the reported fingerprint count with the [test notes](CHECKS.md). A different Blender or compiler version can affect a contour by a pixel. On Linux with the `zstd` executable available, a separate Blender audit checks the release for embedded media and local paths.

```bash
.tools/blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P tools/clean_blends.py -- --source . --verify
```

Use the audit on a fresh extract. A local listening copy will deliberately fail the no-audio check.
