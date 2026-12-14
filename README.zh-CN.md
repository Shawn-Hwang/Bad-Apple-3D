# 用 Blender 从零制作 Bad Apple!!

[English](README.md) · [**观看正片**](https://shawn-hwang.github.io/Bad-Apple-3D/?lang=zh) · [**下载 v8.0**](https://github.com/Shawn-Hwang/Bad-Apple-3D/releases/tag/v8.0) · [21 条创作提示词](prompts/README.md) · [从 v1 到 v8](docs/HISTORY.zh-CN.md) · [32 段转场与运镜](notes/verification.md)

一片花瓣怎样变成船？先看左边的黑白剪影，再看右边的船头。换个机位，就能看出花瓣的缺口和船身的关系。

![v8 三段工程预览。左侧为成片，右侧为分色空间视角，依次展示魔理沙起飞、花瓣成舟和双手变成太极。](docs/images/two-views.gif)

*两边都来自同一套三维工程。右侧用颜色区分模型部件。这里的动图为 20 fps，总工程为 60 fps。*

这是一部由人提出创作方向、逐镜反馈，AI 协助编写程序和制作动画的东方 Project 同人作品。角色、道具、动作、转场和摄影机由 Blender 与 Python 构建。导出时，C 语言光栅化程序会读取动画在各时刻的实际三维网格。原片用于观察动作、测量时序和比较效果。

**在 B 站观看有声完整版**  ·  [P1 完整复刻](https://www.bilibili.com/video/BV17GCSz8Exk/?p=1)  ·  [P2 三板对照](https://www.bilibili.com/video/BV17GCSz8Exk/?p=2)  ·  [P3 转场与三维运镜](https://www.bilibili.com/video/BV17GCSz8Exk/?p=3)

## 从哪里开始

[中文项目页](https://shawn-hwang.github.io/Bad-Apple-3D/?lang=zh)站内静音，可直接播放 P1 正片、P2 中文三板对照和 P3 双机位验证片。P2 上方是 v8 成片，左下角是原片，右下角是 Blender 灰模。镜头拆解区可逐段查看 32 个双机位镜头。[英文项目页](https://shawn-hwang.github.io/Bad-Apple-3D/?lang=en)使用 YouTube。

页面另有 11 组跨版本画面对比和 21 条中英双语提示词。[查看本地浏览和 GitHub Pages 发布方法](docs/PAGES.md)。

| 想做什么 | 推荐入口 |
|---|---|
| 看创作过程和提示词 | 从[最初的制作要求](prompts/v1.md)读起，也可以直接看[最后几次对双手转场的逐帧反馈](prompts/v8.md)。 |
| 直接看模型和动画 | 在 Releases 下载 **Bad_Apple_Master.blend**，用 **Blender 4.5 LTS** 打开。 |
| 修改分镜或复现成片渲染 | 在 Releases 下载 **Bad-Apple-3D-v8.0.zip**，里面有总工程、分镜、源码、提示词和文档。 |
| 研究代码 | 依次看[组装时间轴](src/master.py)、[投影网格](src/render.py)、[深度测试](src/depth.c)和[动作残影](src/exposure.py)。 |

Git 仓库和 GitHub 自动生成的 **Source code** 压缩包包含项目页、静音网页预览、提示词、源码和文档。Blender 文件单独放在 Releases。工程默认静音。原片画面仅用于 P2 三板对照，发布包不提供独立原视频、音频或全分辨率的 60 fps 导出视频。

## 打开总工程

总工程有 **42 个场景条、15 组连续镜头、15 台摄影机**。全长 **13,146 帧**，画面 **1440 × 1080，60 fps**。在 **01 Edit** 工作区浏览剪辑。切换到 **02 Camera**，从场景菜单进入具体分镜，就可以离开摄影机视角观察模型。建议先另存副本，有些镜头共享角色和动画数据。

| 总工程帧号 | 观察内容 |
|---:|---|
| 1075 | [从魔理沙身后看扫帚和飞行姿态](docs/images/view-01075.jpg) |
| 3817 | [绕到树后看两人与树的站位](docs/images/view-03817.jpg) |
| 4327 | [看摄影机怎样绕过船头](docs/images/view-04327.jpg) |
| 12555–12569 | 在 **37 Mirror** 和 **38 Circulation** 中逐帧看拇指如何扣到掌缘 |
| 12642 | [观察太极图外缘的两块曲面](docs/images/view-12642.jpg) |

## 试渲染

在 Linux x86-64 上，解压**完整工程包**，进入含有 `prepare.sh` 的目录。准备脚本将依赖安装到工程内的 `.tools/`。环境要求、自备音乐、其他平台和整片渲染见[渲染指南](docs/RENDER.zh-CN.md)。

```bash
python3 tools/verify.py --project
./prepare.sh
./print.sh --frames 1075 3817 4327 12561
```

打开 `renders/master/01075.png` 查看结果。Blender 原生预览方便调整动作，最终黑白画面还依赖自编渲染器对分帧姿势、残影与逐镜合成的处理。

## 继续阅读

- [历版制作记录](docs/HISTORY.zh-CN.md)讲解苹果核、杯子碎片和双手转场的改进过程。
- [剪辑表](notes/edit.json)以每秒 30 帧编排。从 1 起算，原片帧号 F 对应总工程帧号 **d = 2F − 1**。
- [验证记录](docs/CHECKS.md)说明清理前后的复渲测试，以及与旧渲染缓存的少量差异。
- [视频封面提示词](docs/thumbnail-prompts.md)和[项目页 AI 头图说明](docs/hero-art.md)单独收录。本文的动图、正片和双机位视频均取自工程渲染。三板对照另在左下角展示原片。

本项目为非官方东方 Project 同人作品，不授予原视频、配乐或原作角色的使用许可。详见[项目范围](docs/SCOPE.md)。
