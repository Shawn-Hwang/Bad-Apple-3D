# Project page · 项目主页

[English](#english) · [项目页](index.html) · [README](../README.zh-CN.md)

## 在线播放

[中文主页](https://shawn-hwang.github.io/Bad-Apple-3D/?lang=zh)默认静音，P1、P2、P3 各有直达 B 站的链接，站内不加载 B 站播放器。[英文主页](https://shawn-hwang.github.io/Bad-Apple-3D/?lang=en)在点击播放后加载 YouTube。

- **P1 正片、P3 分色双机位与镜头拆解区**均可在中文页选择本地音轨。建议使用与原片起点一致的 3 分 39 秒完整配乐。P3 和镜头拆解区会按 32 章的切点自动重排，也可直接使用已剪好的约 159 秒 P3 音轨。
- **P2 原片对照**可选择本地原片，与 v8 同步并排播放。要同时看成片、原片和 Blender 灰模，请打开 P2 的 B 站链接。

音轨支持 MP3、M4A、WAV，具体取决于浏览器。可随时调整音量、更换或移除音轨。所选文件仅在浏览器内处理，刷新页面后需重新选择。

## 本地查看

打开 `docs/index.html` 即可离线使用，无需启动服务器。界面按浏览器语言选择中文或英文，右上角可以切换。没有设置仓库地址时，下载区会显示随包文档。完整发行包的主文件位于 `project/Bad_Apple_Master.blend`。

正片和双机位影片分别使用 960 × 720 和 1152 × 432 的 30 fps 无声 VP9 预览，浏览器需要支持 WebM。双机位的左侧为成片，右侧为同一时刻的分色三维画面。滑杆的两侧均为项目不同版本的实际渲染。对照原片时可选择自己设备上的视频，只在本机播放。若手头的原片片头长度不同，画面可能不同步。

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

Open [index.html](index.html) in a browser with VP9 support for the silent 30 fps previews. The [English site](https://shawn-hwang.github.io/Bad-Apple-3D/?lang=en) loads YouTube on request. The [Chinese site](https://shawn-hwang.github.io/Bad-Apple-3D/?lang=zh) plays local previews and links to each part on Bilibili without embedding its player.

On the Chinese site, select a local 3:39 soundtrack for the film (P1), the two-camera reel (P3) or the inline shot viewer. Both study players automatically recut the full track to match the 32 chapters. They also accept an already edited P3 track of about 159 seconds. MP3, M4A and WAV support varies by browser. Adjust the volume, replace the track or remove it at any time. Files stay in the browser and the selection clears on reload.

For P2, select a local copy of the original to play it alongside v8. Matching start times keep the two videos in sync. The Bilibili link opens the three-panel version with the Blender clay view.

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
