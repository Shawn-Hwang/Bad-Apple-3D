# 编辑与渲染 v8

[English](RENDER.md) · [首页](../README.zh-CN.md)

## 用 Blender 查看

用 Blender 4.5 直接打开 `Bad_Apple_Master.blend`，无需运行安装脚本、联网或提供原片和音乐。在 **02 Camera** 工作区从场景菜单选中分镜。换个角度看，能发现有些模型会互相重叠、改变比例，配合主摄影机形成特定剪影。

想在 Blender 里听自己的配乐，可在 **01 Edit** 工作区的空闲通道 **1** 添加声音条，把起点移到 **−1 帧**，再另存副本。第一幅画面在第 1 帧，声音提前两帧，与制作版约 33 毫秒的偏移相符。

## 在 Linux 上使用成片渲染器

先解压完整工程包，确认 `project/` 与 `print.sh` 在同一层。命令行流程适用于 Linux x86-64、Bash、Python 3.12 及以上版本，实测 Blender 4.5.17 LTS。自编渲染器使用 CPU。工具需要数 GB 可用空间，渲染序列还需额外空间。制作三板和双机位视频时，系统 Python 还需 Pillow，以及安装在 `/usr/share/fonts/` 的 Noto Sans CJK Bold、DejaVu Sans Mono 和 Nimbus Sans 字体。

```bash
python3 tools/verify.py --project
./prepare.sh
./print.sh --frames 1075 3817 4327 12561
./print.sh --start 12545 --end 12585 --out review/hands
```

[准备脚本](../prepare.sh)会按需从 Blender 官网下载 Blender，从 PyPI 获取 Pillow、imageio-ffmpeg 和可选的 Zig，逐一检查 [SHA-256](../src/deps.py)。优先使用已有的 C 编译器。可复用 `.tools/blender` 和 `.tools/ffmpeg` 中的兼容程序。Blender 自带 Python 使用 `.tools/lib` 中单独安装的 Pillow。离线安装时，先按 `src/deps.py` 指定的文件名将归档文件放入 `.tools/`。如果解压时丢失执行权限，运行 `chmod +x ./*.sh showcase/*.sh`。

## 可选配乐

```bash
./audio.sh "/path/to/a track.wav"
```

请使用自己有权使用的音频。脚本将音频转成 44.1 kHz 立体声 AAC，移除元数据，补静音或截取到 219.15 秒。输出为 `media/music.m4a` 和 `project/With_local_audio.blend`。后者以相对路径引用配乐，静音总工程保持不变。更换音乐前请先移走这两个文件。导出脚本会自动使用本地配乐。如果修改了带声音的副本，渲染时请给 `print.sh` 加上 `--master project/With_local_audio.blend`。

## 生成预览和整片

```bash
./print.sh --start 1 --end 180
./encode.sh 180
./print.sh --skip
./encode.sh
```

前两条生成 `output/Preview_180.mp4`，后两条生成 `output/Bad_Apple_3D_v8.mp4`。编码器读取 `renders/master/` 中连续编号的灰度图。只有在续跑未修改的工程时才使用 `--skip`。修改动作后请重新渲染对应帧。低分辨率测试可加 `--width 480 --out review/draft`，避免覆盖正式帧。

## 第二机位与重建时间轴

```bash
./showcase/compile.sh
./showcase/run.sh --frames 1075 3817 4327 12561
```

第二机位直接读取**分镜文件**。灰模输出到 `.cache/studio/frames/`，[32 个选段](../notes/verification.md)的分色视角输出到 `.cache/studio/orbit/`。成片机位读取**总工程**。修改总工程不会反向写回分镜。

- 正片全部渲染后，运行 `./proof.sh --skip` 生成双语双机位验证片。未导入音乐时保持静音。
- [在线观看三板对照](https://shawn-hwang.github.io/Bad-Apple-3D/?lang=zh#studio)无需准备文件。自行重新导出三板对照时才需要匹配的 30 fps 原片。将自备视频命名为 `bad_apple_original.mp4` 放到根目录，等正片和灰模序列完成后运行 `./compare.sh`。
- 从分镜重新组装时间轴时，在工程副本中运行 `./master.sh --out project/Rebuilt.blend`，再运行 `./print.sh --master project/Rebuilt.blend --frames 12561`。组装脚本会从分镜源码更新共享效果模块和曝光表。这条流程从已有分镜开始，不重放历次建模会话。
- 建议使用根目录脚本。分镜目录保留了不同制作阶段的程序。部分旧检查和迁移工具依赖前版工程、原片或制作缓存。`archive/production/` 中的内部打包脚本仅供阅读。

## 验证

运行 `./print.sh --test`，在 `review/test/` 查看抽样渲染，并与[测试记录](CHECKS.md)中的像素指纹数量对照。Blender 或编译器的差异可能影响个别边缘像素。Linux 具备 `zstd` 命令时，还可对刚解压的完整工程运行以下检查，核对媒体与路径。自行导入音乐的副本会触发音轨检查。

```bash
.tools/blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P tools/clean_blends.py -- --source . --verify
```
