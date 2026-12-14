# From the first cut to v8

[中文](HISTORY.zh-CN.md) · [Production prompts](../prompts/README.md) · [Shot list](../notes/edit.json)

Watch the edge of the apple core at **00:28**. Its ridges open into pleats. At **01:11**, follow the notch in the petal as it becomes the stern of the boat. Which part of the old shape can the eye keep following as the new one appears?

This guide follows the production versions. The links point to the **v8** implementation. Earlier versions had different cuts and sometimes different rigs. Times refer to the full film.

## Reading the timeline

The v8 master has **42 scene strips from 15 takes**. In [the edit list](../notes/edit.json), entries with the same `take` share objects and a camera in the master. An edit to a shared object can affect more than one strip. For example, shots 11–14 all have `take: 1741`.

- `F` counts from 1 at 30 Hz in the edit list and many choreography scripts.
- `d` counts from 1 at 60 Hz in the Blender master. Use **d = 2F − 1**. The next master frame samples the pose half a staging frame later.
- The time from the first picture is `(d − 1) / 60` seconds. In the original production export the first picture followed the start of the audio by 33 ms.

## What changed

| Version | Where to look | Animation decision |
| --- | --- | --- |
| v1 | Full film | The first complete cut used 40 shots, 6,573 frames and a 512 × 384 image at 30 fps. The film camera shows the black-and-white outline. A second view reveals the pose behind it. |
| v2 | 00:28 · 01:03 | In [`seed_skin`](../flights/src/metamorph.py), 25 rings of 80 points describe the core and the skirt lining. Shape keys control the bend and a temporary bulge. In [the grove](../middle/src/grove.py), two characters and a tree have separate positions in space, so moving the camera changes which branches hide each figure. |
| v3 | 01:10–01:15 | The continuity review covered all 39 cuts in the original edit. In [`boat_geometry`](../middle/src/ferry.py), both faces of the petal share their vertex order with the hull. The boat levels out at F2153. The camera continues around the bow, reaching a head-on view at F2173. |
| v4 | 00:38 · 01:04 | A 138 BPM timing guide helped separate knee compression, weight transfer and the delayed movement of hair and cloth. Of ten remaining transitions between sets, six were combined into continuous scenes. Four retained separate sets with matching motion at the cut. |
| v5 | Full film | The master moved to 1440 × 1080 at 60 fps, preserving the 4∶3 frame. [`native_rate`](../src/master.py) moves both the animation keys and their Bézier handles onto the new clock. Blender evaluates the intermediate poses. |
| v5.1 | 00:00–00:07 | [Reimu's opening](../reprise/reimu/src/reimu.py) has two dips on each supporting leg. In the master, compare d289, d305 and d315 for the first dip, recovery and shorter second dip. The waist leads the shoulders across. |
| v5.2 | 00:07–00:18 | [The offer](../apple/src/offer.py) tracks the apple relative to Reimu's upper lip. Her wrist and sleeve continue after release. [Marisa’s bite](../apple/src/bite.py) leaves a mark in the apple's own coordinates. The airborne spin between the two shots stayed as it was in v5. |
| v5.3 | 00:29 · 01:39 · 01:51 | The full cut incorporated the opening studies and smaller mouth movements. The [book](../reprise/book/src/reading.py) rests against the upper body with fingers curved around its spine. The moonlit pair hold still between gestures. A camera drop reveals the [trio](../reprise/trio/src/trio.py) on the percussion cue. |
| v6 | 00:43–00:49 | Two points on a [porcelain shard](../scarlet/src/loom.py) lead into the dancer's sleeves. [Exposure sampling](../src/exposure.py) keeps the leading pose sharp and layers fainter, earlier poses behind it. |
| v7 | 02:05 · 02:47 · 02:57 | The [jump](../middle/src/aerial.py) faces the audience, with the torso folding after the arm falls. One drop stretches from the gourd rim. The [runner's outstretched hand](../closing/src/stride7.py) still carries the rise and fall of her stride. |
| v8 | 02:46 · 03:16 · 03:29–03:30 | A [smaller wrist arc](../closing/src/gourd8.py) steadies the gourd. In the later [droplet shot](../closing/src/bead8.py), the camera, bead and thin liquid bridge use one point in world space. The bridge is connected at d11762 and separates at d11763. The final hand transition is detailed below. |

## Inside the final turn

Step between **37 Mirror** and **38 Circulation**. Look first at the empty space between each thumb and palm. Then watch the surrounding black and white fields.

| Staging frame F | Master frame d | What to inspect |
| --- | --- | --- |
| 6278 | 12555 | [Four fingers draw together](../closing/src/fold8.py) while the thumb stays open. |
| 6281 | 12561 | The fingertips curl inward. The [boundary between the fields](../closing/src/seam8.py) runs almost flat across the middle before turning. |
| 6284.5 | 12568 | A small opening first reads in the camera projection of each isolated hand. |
| 6285 | 12569 | The thumb pad reaches the palm at the roots of the fingers. The fingertips stay clear of the thumb. |
| 6304 | 12607 | The [outer fields](../closing/src/interlace8.py) curve away from the rotating disc along its tangents. |

[`measure8.py`](../src/measure8.py) checks projected openings and 3D mesh contact separately. That distinction explains the one-frame gap between the two events. It also gives a useful debugging rule. If a gesture reads too early, inspect the camera angle and the space between the fingers before moving the contact key.

The final image depends on the camera and the print pass. [`render.py`](../src/render.py) reads the evaluated meshes, [`depth.c`](../src/depth.c) resolves which triangles are visible, and [`closing_fx.py`](../src/closing_fx.py) sets the spacing and opacity of the hand trails. An alternate camera can reveal intentional overlaps and scale changes that disappear in the finished silhouette.
