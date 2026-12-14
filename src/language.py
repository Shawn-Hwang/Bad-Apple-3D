"""On-screen copy for the two V8 comparison and camera reels."""
from pathlib import Path

LANGUAGES=('ZH','EN')
ISO={'ZH':'zho','EN':'eng'}
COMPARE={
    'ZH': ('三维复刻','原片','Blender 灰模','30 帧/秒','60 帧/秒','Bad Apple!!  ·  v8 三维复刻、原片与 Blender 灰模'),
    'EN': ('3D Remake','Original','Blender Clay View','30 fps','60 fps','Bad Apple!!  ·  v8 3D Remake, Original and Blender Clay View')
}
VERIFY={
    'ZH': ('成片','分色空间视角','60 帧/秒','帧','Bad Apple!!  ·  v8 转场与空间运镜'),
    'EN': ('Final Film','Color-Coded 3D View','60 fps','F','Bad Apple!!  ·  v8 Transitions and Camera Moves')
}
# Keep the descriptive titles short enough to read during each move.
ENGLISH=(
    ('The Toss',        'The camera circles the stem as the apple changes hands'),
    ('Taking Flight',   'Pull back from the bite to reveal the rider in profile'),
    ('The Turn',        'Pass through the trails of stars and fall in behind the rider'),
    ('Core to Skirt',   'As the core falls, its lower edge opens into a skirt'),
    ('Fingertips',      'A close-up of the wrist connects the two figures'),
    ('The Shard',       'A shard spins into a dancer as the camera sweeps down'),
    ('Wingtips',        'Follow the glint as it leaves the hand and spreads into wings'),
    ('Arc of Light',    'Cross the boundary of light and dark into the garden'),
    ('Under the Tree',  'Orbit the tree, pass between the figures and close in on the fan'),
    ('Petal to Boat',   'The hull unfolds as the camera rounds the bow and rises'),
    ('The Bow',         'The curve of the bow becomes the line between black and white'),
    ('The Tablet',      'The tablet turns over and a dress unfolds from its tip'),
    ('Fire in Hand',    'The flame rises and hands trade places as a second figure turns'),
    ('The Full Moon',   'Two figures turn, palms meet and the moon fills the frame'),
    ('Moonlight',       'Track past the two figures at different depths on the terrace'),
    ('The Ensemble',    'Move from fingertip to moon as the players enter on the beat'),
    ('The Relay',       'Pass the violin, trumpet and keys, then move into the scene'),
    ('Four Leaves',     'A downward sweep cuts across the beam and four leaves fall'),
    ('The Courtyard',   'Sweep past the broom and skirt to reveal another figure'),
    ('Inside the Eye',  'Two figures merge, the eye opens and the camera enters the pupil'),
    ('The Fan',         'Follow the ribs of the closing fan to a figure facing away'),
    ('Wings',           'Wings unfurl between two figures after a flick of the hair'),
    ('Pen to Horn',     'The pen spins free and lines up with a horn on the forehead'),
    ('One Last Drop',   'A gentle shake, a bead along the rim, then a drop in midair'),
    ('The Doll',        'The doll falls from the hand, grows, lands and starts to run'),
    ('Reaching Out',    'A hand sweeps past the lens as the splash turns into petals'),
    ('The Parasol',     'Petals part as the camera circles the parasol and follows the arm'),
    ('Over the Shoulder', 'Move from behind to reveal a face under the brim'),
    ('The Splash',      'A bead leaves the tip and a crown of water rises into Reimu'),
    ('Reflections',     'Pull back past the shoulder to reveal two inverted figures'),
    ('Yin and Yang',    'As the hands curl, two triangular gaps turn into dots'),
    ('The Return',      'The apple lands in a hand and the opening scene returns')
)

def localize(segments,lang):
    assert len(segments)==len(ENGLISH)
    if lang=='ZH':return list(segments)
    assert lang=='EN'
    return [(a,b,name,note) for (a,b,_,_),(name,note) in zip(segments,ENGLISH)]

def languages(args):
    if not args:return LANGUAGES
    if len(args)!=1 or args[0].upper() not in LANGUAGES:raise SystemExit('Pass ZH or EN, or omit for both languages')
    return (args[0].upper(),)

def destination(reel,lang):
    return Path('output')/f'{reel}_v8_{lang}.mp4'

def encoder(blocks,threads=4):
    # Prediction stops at the edge of every horizontal strip. Without
    # this isolation a translated title can change the reconstructed
    # image, even at the same quality and with identical source frames.
    strip=blocks*2 if blocks==68 else blocks
    return ['-c:v','libx264','-threads',str(threads),'-preset','veryfast','-qp','17',
            '-x264-params',f'slice-max-mbs={strip}:keyint=1:ipratio=1:scenecut=0:bframes=0:mbtree=0:aq-mode=0:psy=0:rc-lookahead=0:no-deblock=1',
            '-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']

# V8 review guide, ordered exactly as notes/cues.json and notes/edit.json.
CUE_EN=(
    'Gourd · A gentle shake and a small recoil of the wrist',
    'Droplet · A bead gathers at the tip, narrows and falls',
    'Two hands · The triangular gaps between the fingers round out',
    'Yin and yang · The black and white fields curve around the rim',
)
DETAILS=('01_gourd','02_bead','03_hands','04_seal')
CUT_ZH=(
    '双拍换步','掌心托果','抛向空中','咬下果肉','夜空飞行','果核','魔法书','待客','瓷杯','旋舞',
    '飞星','水晶与微笑','半人半灵','西行妖','春之幽灵','渡河','天平','凤凰','两段历史','月升',
    '幽灵乐团','兔子接力','秋瀑','扫落叶','山神','睁眼','境界之扇','云中舞','对位','风信',
    '旋转的笔尖','葫芦里的最后一滴','人偶','奔跑','花风','收获的弧线','水冠','巫女归来','镜像',
    '两仪','归途','重现',
)
