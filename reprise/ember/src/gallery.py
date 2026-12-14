"""Build review/Comparison.jpg from the supplied original and two PNG sequences.

Run from v5 with python3 src/gallery.py after the HD frames are ready.
Inputs are strictly for reviewing the animation. No shot imports this script.
"""
from functools import lru_cache
from pathlib import Path
import argparse
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
if sys.version_info[:2] == (3, 11):
    sys.path.insert(0, str(ROOT / '.tools/lib'))
from PIL import Image, ImageDraw, ImageFont


# One-based 30 Hz frame numbers. Times refer to the first picture, not audio PTS.
MOMENTS = (
    (408,  '空中翻转', '苹果的果柄在原片和 v5 中朝左下方，在 v4 中朝上。'),
    (945,  '抱书转身', '对照宽袖的高度，以及画面右侧露出的书角。'),
    (1961, '树下的短发', '发梢向右翘起，与肩膀之间留出一道空隙。'),
    (2995, '月下低头', '对照背后的发束。v5 的长辫比原片更突出。'),
    (3682, '兔耳下折', '两只耳朵弯向不同方向，画面右侧的耳尖更低。'),
    (3730, '回身伸指', '原片与 v5 的手臂已伸平，v4 仍在转身。'),
    (4931, '举起葫芦', '看瓶口与嘴唇的接触点，再比较举瓶时的肘部高度。'),
    (6280, '双手化太极', '看指尖到黑白分界线的距离。原片的双手分得更开。'),
    (6510, '灵梦转身', '注意蝴蝶结是否入画，以及苹果和脸之间的距离。'),
)
SMALL = (512, 384)
HD = (1440, 1080)
INK, TEXT, SUB, GOLD, LINE = '#111722', '#F6F4EE', '#BECDDD', '#FFCC72', '#465367'


def source_pictures(movie):
    """Decode in presentation order. Select by source index without seeking."""
    ffmpeg = ROOT / '.tools/ffmpeg'
    selector = '+'.join(f'eq(n,{f - 1})' for f, *_ in MOMENTS)
    data = subprocess.check_output([
        str(ffmpeg) if ffmpeg.is_file() else 'ffmpeg',
        '-v', 'error', '-threads', '2', '-filter_threads', '1', '-i', str(movie),
        '-map', '0:v:0', '-vf', f"select='{selector}'", '-fps_mode', 'passthrough',
        '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-',
    ])
    stride = SMALL[0] * SMALL[1] * 3
    if len(data) != len(MOMENTS) * stride:
        raise ValueError(f'Expected {len(MOMENTS)} pictures at 512 × 384 from {movie}')
    return [Image.frombytes('RGB', SMALL, data[k:k + stride])
            for k in range(0, len(data), stride)]


def picture(path, size):
    with Image.open(path) as im:
        if im.size != size:
            raise ValueError(f'{path}: expected {size}, found {im.size}')
        return im.convert('RGB')


def triplets(original, v4, hd):
    pairs = [(v4 / f'{f:04d}.png', hd / f'{2*f-1:05d}.png') for f, *_ in MOMENTS]
    missing = [str(path) for pair in pairs for path in pair if not path.is_file()]
    if missing:
        raise FileNotFoundError('Missing render(s)\n' + '\n'.join(missing))
    refs = source_pictures(original)
    for ref, (a, b) in zip(refs, pairs):
        yield ref, picture(a, SMALL), picture(b, HD)


@lru_cache(None)
def font(size, family='Sans', bold=False):
    if family == 'Mono':
        name = 'DejaVuSansMono' + ('-Bold' if bold else '') + '.ttf'
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/' + name, size)
    name = f'Noto{family}CJK-' + ('Bold' if bold else 'Regular') + '.ttc'
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/' + name, size, index=2)


def compose(rows):
    """The right panel is always placed 1:1. No crop or silhouette processing."""
    w, h = HD
    margin, gap, head, bar, foot = 92, 28, 358, 155, 174
    width = 2 * margin + 3 * w + 2 * gap
    height = head + (h + bar) * len(MOMENTS) + foot
    page = Image.new('RGB', (width, height), INK)
    draw = ImageDraw.Draw(page)
    end = width - margin
    left = [margin + i * (w + gap) for i in range(3)]

    def text(x, y, content, face, color=TEXT, right=False):
        # Centre on actual glyph bounds so Latin numerals and CJK baselines agree.
        x0, y0, x1, y1 = draw.textbbox((0, 0), content, font=face)
        draw.text((x - (x1 if right else x0), y - (y1 + y0)//2),
                  content, font=face, fill=color)

    text(margin, 127, 'Bad Apple!!   剪影对照', font(111, 'Serif', True))
    text(end, 138, '同一行取自同一时刻。原片与 v4 等比放大，v5 保留原尺寸。', font(55), SUB, True)
    columns = [('原片', '512 × 384     30 fps'), ('v4', '512 × 384     30 fps'),
               ('v5', '1440 × 1080     60 fps')]
    for i, (label, specs) in enumerate(columns):
        x = left[i]
        color = GOLD if i == 2 else TEXT
        text(x, 280, label, font(73, bold=True), color)
        text(x + 244, 282, specs, font(48, 'Mono'), GOLD if i == 2 else SUB)
        draw.rectangle((x, head-7, x+w-1, head-3), fill=GOLD if i == 2 else LINE)

    for i, ((frame, title, caption), images) in enumerate(zip(MOMENTS, rows, strict=True)):
        y = head + i * (h + bar)
        mid = y + bar//2
        minutes, remainder = divmod(frame - 1, 1800)
        stamp = f'{minutes:02}:{remainder/30:05.2f}'
        text(margin, mid, stamp, font(61, 'Mono', True), GOLD)
        text(margin+392, mid, title, font(65, bold=True))
        text(left[1], mid, caption, font(53), TEXT)
        text(end-498, mid, f'原片 / v4   F{frame:04d}', font(49), SUB, True)
        text(end, mid, f'v5   F{2*frame-1:05d}', font(49, bold=True), GOLD, True)
        for x, im in zip(left, images, strict=True):
            page.paste(im if im.size == HD else im.resize(HD, Image.Resampling.LANCZOS),
                       (x, y+bar))

    text(margin, height-89, '时间从首帧起算，精确到百分之一秒。核对节奏和动作衔接时，请结合视频观看。', font(47), SUB)
    text(end, height-89, 'v5 帧号 = 原片帧号 × 2 − 1', font(47), SUB, True)
    return page


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--original', type=Path, default=ROOT / 'bad_apple_original.mp4')
    p.add_argument('--v4', type=Path, default=ROOT.parent / 'v4/.cache/frames')
    p.add_argument('--hd', type=Path, default=ROOT / '.cache/hd')
    p.add_argument('--out', type=Path, default=ROOT / 'review/Comparison.jpg')
    args = p.parse_args()
    page = compose(triplets(args.original, args.v4, args.hd))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    page.save(args.out, format='JPEG', quality=96, subsampling=0)
    print(args.out, page.size)


if __name__ == '__main__':
    main()
