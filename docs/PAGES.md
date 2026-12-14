# Project page · 项目主页

[English](#english) · [项目页](index.html) · [README](../README.zh-CN.md)

## 在线播放

[中文主页](https://shawn-hwang.github.io/Bad-Apple-3D/?lang=zh)站内静音。**有声完整版请到 B 站观看** · [P1 完整复刻](https://www.bilibili.com/video/BV17GCSz8Exk/?p=1) · [P2 三板对照](https://www.bilibili.com/video/BV17GCSz8Exk/?p=2) · [P3 转场与三维运镜](https://www.bilibili.com/video/BV17GCSz8Exk/?p=3)

中文页的 P2 直接播放 v8 中文三板对照。上方是成片，左下角是原片，右下角是 Blender 灰模。网页不单独提供原视频或音频。[英文主页](https://shawn-hwang.github.io/Bad-Apple-3D/?lang=en)在点击播放后加载 YouTube。

## 本地查看

打开 `docs/index.html` 即可离线使用，无需启动服务器。界面按浏览器语言选择中文或英文，右上角可以切换。没有设置仓库地址时，下载区会显示随包文档。完整发行包的主文件位于 `project/Bad_Apple_Master.blend`。

三部静音预览均为 30 fps，浏览器需支持 WebM 和 VP9。正片为 960 × 720，三板对照为 864 × 1080，双机位为 1152 × 432。双机位的左侧为成片，右侧为同一时刻的分色三维画面。滑杆的两侧均为项目不同版本的实际渲染。

## 部署

1. 将包含本页的仓库推送到 GitHub。保留 `docs/.nojekyll`、`docs/index.html` 和完整的 `docs/site/` 目录。
2. 按 [GitHub Pages 的发布来源设置](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)在仓库的 **Settings → Pages** 选择 **Deploy from a branch**，选择存有网站的分支（例如 `main`）和 `/docs` 后保存。
3. 默认的项目地址 `https://用户名.github.io/仓库名/` 会自动提供仓库和下载链接。使用自定义域名时，在 [config.js](site/config.js) 的 `repository` 字段填入 `用户名/仓库名`。
4. 在 [GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository) 发布 `v8.0` 标签，为该版本添加三个同名附件 `Bad-Apple-3D-v8.0.zip`、`Bad_Apple_Master.blend`、`SHA256SUMS.txt`。源码快照用 GitHub 根据标签生成的 ZIP。缺少标签或附件时，相应的下载链接不能使用。
5. 在 [config.js](site/config.js) 中按 `film`、`compare`、`study` 设置三个入口。中文外链使用 `bilibili` 中的 BV 号和从 1 开始的分 P 序号，英文播放器使用 `youtube` 中的 11 位视频 ID。
6. 部署后到实际网址试播，核对四个下载链接。在两个 README 中填入正式项目地址。

## 直接分享某一处

把下列后缀加在项目页网址末尾，保留网址中仓库名之后的斜杠。

| 后缀 | 内容 |
| --- | --- |
| `?lang=zh&shot=9#studio` | 第 9 个双机位片段，树下两人 |
| `?lang=en&shot=10#studio` | 花瓣成舟，英文 |
| `?version=v8#evolution` | v7 与 v8 的双手转场滑杆 |
| `?prompt=p20#prompts` | 第 20 条反馈，手指间隙与弯曲 |

## English

Open [index.html](index.html) in a browser with VP9 support for the silent 30 fps previews. The [English site](https://shawn-hwang.github.io/Bad-Apple-3D/?lang=en) loads YouTube on request. Playback on the [Chinese site](https://shawn-hwang.github.io/Bad-Apple-3D/?lang=zh) is silent. Watch the full videos with sound on Bilibili via the [P1 film](https://www.bilibili.com/video/BV17GCSz8Exk/?p=1), [P2 comparison](https://www.bilibili.com/video/BV17GCSz8Exk/?p=2) and [P3 camera studies](https://www.bilibili.com/video/BV17GCSz8Exk/?p=3) links.

P2 on the Chinese site plays the silent v8 comparison directly. The finished film appears above the original footage on the lower left and the Blender clay view on the lower right. The site provides no standalone original video or audio file.

Publish the repository’s `/docs` directory through [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site). Keep `.nojekyll` and `site/` alongside `index.html`. The project URL supplies the GitHub owner and repository. For a custom domain, set `repository` to `owner/repo` in [config.js](site/config.js).

Attach `Bad-Apple-3D-v8.0.zip`, `Bad_Apple_Master.blend` and `SHA256SUMS.txt` to the `v8.0` release. GitHub provides the tagged source ZIP. Test the download links after the release is live. Set the English YouTube IDs and the Chinese Bilibili link IDs and one-based part numbers in [config.js](site/config.js).

## Maintenance · 维护

The site is static. Its checked-in scripts, styles and media work without a build step. When changing the prompt archive, camera notes, version captions or Markdown guides, refresh the data bundle from the repository root with Python 3 and `markdown-it-py` installed.

网站无需构建即可查看。更新提示词、镜头说明、历版对照文字或 Markdown 指南之后，在安装了 `markdown-it-py` 的 Python 3 环境中，从仓库根目录执行以下命令。

```sh
python3 tools/build_site.py
python3 tools/verify.py
```

[build_site.py](../tools/build_site.py) reads [the English translations](site/prompts-en.json), [Chinese prompts](../prompts/README.md), [chapter metadata](../notes/proof.json) and [version pairs](site/media/evolution/index.json). It regenerates `site/data.js` for offline use. The optional `--local` flag writes a private edition one directory above the repository for the production workspace only. Do not use this flag in a standalone checkout.

The optional [video](../tools/web_media.sh) and [still](../tools/site_stills.sh) scripts rebuild previews from the creator’s private v8 exports. They are unnecessary for deployment. See [scope](SCOPE.md) for what is included and [the key art brief](hero-art.md) for the promotional illustration.
