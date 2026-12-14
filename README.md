# Bad Apple!! in 3D

[简体中文](README.zh-CN.md) · [**Watch the film**](https://shawn-hwang.github.io/Bad-Apple-3D/?lang=en) · [**Download v8.0**](https://github.com/Shawn-Hwang/Bad-Apple-3D/releases/tag/v8.0) · [21 production prompts](prompts/README.md) · [From v1 to v8](docs/HISTORY.md) · [32 camera studies](notes/verification_EN.md)

What does the silhouette hide? Watch the tip of a falling petal become the bow of a boat. Then watch the same movement from outside the film camera.

![Three clips from v8, with the final silhouette on the left and a second camera on the right. A witch takes flight, a petal unfolds into a boat, and two hands curl into a rotating symbol.](docs/images/two-views.gif)

*Both panels come from the Blender project. The right-hand camera uses color to distinguish parts of the models. This short preview runs at 20 fps. The full animation runs at 60 fps.*

This is a fan-made, AI-assisted recreation of the **Bad Apple!!** silhouette video. The production started with a Chinese brief and evolved through shot-by-shot feedback. Characters, props, cameras and transitions were built in Blender with Python. A small C rasterizer draws the evaluated meshes. The original video served as reference for timing, posing and review.

**Watch on YouTube**  ·  [P1 — Full film](https://youtu.be/LC7Fd62wyv0)  ·  [P2 — Three-way comparison](https://youtu.be/IfZOxp_xro4)  ·  [P3 — Transitions and camera moves](https://youtu.be/Xl3YtynRW0g)

## Choose a starting point

The **bilingual project page** shows the v8 film, a three-panel comparison with the original and a two-camera study of 32 transitions and camera moves. Compare 11 shots across versions and read all 21 prompts in the original Chinese or in English. [See how to view the page locally or publish it with GitHub Pages.](docs/PAGES.md)

| I want to… | Start here |
|---|---|
| See how the project was directed | [Read the original brief](prompts/v1.md), then [the final hand revisions](prompts/v8.md). |
| Inspect the animation in Blender | Download **Bad_Apple_Master.blend** from Releases and open it in **Blender 4.5 LTS**. |
| Edit individual shots or reproduce the rendering pipeline | Download **Bad-Apple-3D-v8.0.zip** from Releases. It includes the master, shot files, source, prompts and documentation. |
| Read the implementation | Browse [scene assembly](src/master.py), [mesh projection](src/render.py), [depth testing](src/depth.c) and [motion trails](src/exposure.py). |

The current repository includes the site, three silent 30 fps previews, the prompts, code and documentation. The editable Blender files are separate release assets. The project opens without sound. Reference footage appears in the comparison panel only. The standalone original video, soundtrack and full-resolution 60 fps exports are excluded.

## Open the edit

The master contains **42 scene strips** from 15 continuous takes, **13,146 frames** at **1440 × 1080**, and 15 cameras. The **01 Edit** workspace shows the sequence. To explore a shot, switch to **02 Camera**, choose the scene from the scene selector and orbit out of the camera view. Save a copy before editing. Several shots share geometry and animation.

| Master frame | Try this |
|---:|---|
| 1075 | [Compare the rider in profile with the view from behind the broom.](docs/images/view-01075.jpg) |
| 3817 | [Look past the tree to see where the two characters stand.](docs/images/view-03817.jpg) |
| 4327 | [Watch the camera travel around the hull.](docs/images/view-04327.jpg) |
| 12555–12569 | Step through the thumb closing against the palm in **37 Mirror** and **38 Circulation**. |
| 12642 | [Look at the two curved fields outside the disc.](docs/images/view-12642.jpg) |

## Render a frame

On Linux x86-64, open a terminal in the **extracted full project** and run the following commands. The setup uses local tools under `.tools/`. See the [rendering guide](docs/RENDER.md) for prerequisites, audio, other platforms and full-film commands.

```bash
python3 tools/verify.py --project
./prepare.sh
./print.sh --frames 1075 3817 4327 12561
```

Open `renders/master/01075.png`. Blender's native preview is useful for posing. The custom renderer also evaluates subframe poses, exposure trails and shot-specific compositing. These affect the finished image.

## Explore the production

- [Version history and technical notes](docs/HISTORY.md) trace an apple core, a ceramic shard and the space between two hands through successive revisions.
- [Shot list](notes/edit.json) records the edit in one-based 30 Hz authoring frames. Master frame **d = 2F − 1**.
- [Verification notes](docs/CHECKS.md) describe re-render tests and small differences from the production cache.
- [Thumbnail prompts](docs/thumbnail-prompts.md) and the [AI-generated website illustration](docs/hero-art.md) are documented separately. The GIF, film and camera study use project renders. The comparison also shows the original footage in the lower left.

This is an unofficial Touhou Project fan work. No license for the original video, soundtrack or underlying characters is offered here. See [project scope](docs/SCOPE.md).
