# Release checks · 交付验证

[English home](../README.md) · [中文首页](../README.zh-CN.md) · [File hashes](blends.json)

The local v8 release candidate was checked on Linux x86-64 with Blender 4.5.17 LTS. The tests used cached, digest-verified dependency archives. The source movie was absent during the rendering tests. All frame numbers below refer to the 60 fps timeline.

| Check | Result |
|---|---|
| Open, save, reopen and inspect data blocks | 46 of 46 Blender files retain their scene, camera, object, action, shape key and workspace counts. Four packed audio clips removed. |
| Public master | 42 scene strips, 17,742 objects, 6,066 actions, 1,885 shape-key data blocks, 15 cameras. No sound strips, source images, movie clips or linked libraries. |
| Fresh renders before and after cleanup | Identical pixels at 234 selected master frames and the midpoint of all 32 chapters in each alternate view (32 clay and 32 color). |
| Rebuild from the 15 supplied takes | 42 of 42 strip midpoints match the production frame cache. |
| Geometric tests | The two hands first show an isolated projected gap at 12568. Thumb-to-palm contact starts at 12569. The stored v8 geometry measurements match the new run. |
| Sound | A generated 48 kHz test tone was converted, linked by relative path and reopened in a separate copy. Silent and sound-enabled 90-frame previews both decoded successfully. The silent master was unchanged. |
| Comparison | A 12-frame sample from each language was encoded with a synthetic reference pattern. The site now offers a smaller silent comparison. The 60 fps comparison exports and production audio are excluded. |

## Reproduction limits

The comparison above uses fresh renders on both sides. Comparing the same samples to the **older v8 cached frames** instead gives three small differences. They also occur when printing the unmodified production project. Mean absolute errors are per channel on the 0–255 scale.

| Frame | View | Mean absolute error |
|---:|---|---|
| 12547 | Final silhouette | 0.17682 |
| 11884 | Color camera | 0.47138 / 0.21673 / 0.20075 |
| 12256 | Clay camera | 0.00011 / 0.00010 / 0.00008 |

The original [fingerprint list](../project/v8_fingerprint.json) covers 233 samples. The print test also renders 12547, which has no entry in that list. These checks cover a sample of the 13,146 frames. The distribution omits the old cache and the full-resolution 60 fps exports. The [three silent web previews](SCOPE.md) run at 30 fps. Use freshly rendered master frames for pixel comparisons.

## 中文摘要

46 个工程文件全部重新打开并核对，已移除 4 段嵌入音频。用相同工具分别渲染清理前后的工程，正片抽取 234 帧，灰模和分色视角各抽 32 帧，像素一致。另从 15 组连续镜头重新组装总工程，42 个场景条的中间帧都与制作缓存一致。双手接触等几何测量结果与原工程一致。静音预览与自备测试音频的预览各导出 90 帧并成功解码。

对比历史缓存时，上表三个帧在原工程和清理后工程中都可复现少量差异。原有指纹记录覆盖 233 帧，另渲染了未收录的 12547 帧。以上属于抽样验证，未逐帧比对整部成片。依赖安装使用本机已有、通过哈希校验的离线安装包。

旧缓存与全分辨率的 60 fps 导出视频未随包提供。[三部静音网页预览](SCOPE.md)均为 30 fps。比对像素时请使用从总工程重新渲染的帧。

## Repeat locally

From the extracted project, follow the [setup steps](RENDER.md). Then run the following commands.

```bash
python3 tools/verify.py --project
./print.sh --test
.tools/blender -b --factory-startup --disable-autoexec -t 2 project/Bad_Apple_Master.blend --python-exit-code 1 -P src/measure8.py
```

The renderer saves sample frames in `review/test`. The geometry check writes `review/geometry.json`. The tests use source geometry and camera controls. They do not read the original movie.
