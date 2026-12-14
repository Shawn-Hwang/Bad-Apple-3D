"""Make the four contact sheets and linked chapter guides for both languages."""
from pathlib import Path
import json
from PIL import Image,ImageDraw
from title import timecode,add,bg,sub,pale,gold,teal
from proof import segments,timeline,panels
from language import localize,CUE_EN,DETAILS,LANGUAGES,destination

PICKS=[714,1090,1310,1724,2171,2655,3029,3487,3801,4341,4660,5092,5549,5866,6283,6815,
       7295,7541,7988,8489,8813,9258,9607,9961,10451,10682,11222,11521,11748,12313,12574,12974]
def mark(d):return timecode((d-1)/60+.033)
def notes(lang,marks):
    en=lang=='EN'
    prefix='en-' if en else ''
    heading='Transitions and camera moves' if en else '转场与空间运镜'
    file=destination('3D_Verification',lang)
    if en:
        lines=['# Bad Apple!! · v8 · '+heading,'',
            f'The [verification film](../{file}) contains 32 chapters at normal speed. '
            'The finished film is on the left. A second camera shows the color-coded 3D model on the right. '
            'Frame numbers and the running clock refer to the main film.','',
            '## Four changes in v8','',
            'Select a time to open the film at that frame. The comparison shows the original and the Blender clay view below the film.','',
            '| Film | Comparison | Detail |','|---|---|---|']
    else:
        lines=['# Bad Apple!! · v8 · '+heading,'',
            f'[三维验证片](../{file}) 共 32 章，全部原速播放。左边是成片，右边是独立机位拍摄的分色模型。帧号与时间对应正片。','',
            '## 本轮精修的四处镜头','',
            '点击时间可以定位正片。三板对照的上方是成片，左下是原片，右下是 Blender 灰模。','',
            '| 正片 | 三板对照 | 局部对照 |','|---|---|---|']
    cues=json.loads(Path('notes/cues.json').read_text())
    assert len(cues)==len(DETAILS)==len(CUE_EN)
    for i,(a,b,name) in enumerate(cues,1):
        label=CUE_EN[i-1] if en else name
        detail='Still sheet (Chinese)' if en else '局部图'
        home='../output/Review.html#'+prefix
        lines.append(f'| [{mark(a)}]({home}film-{i}) | [{label}]({home}compare-{i}) | [{detail}](../review/Detail_{DETAILS[i-1]}.png) |')
    lines+=['','## '+heading,'',
        '| Chapter | Verification | Film | What to look for |' if en else '| 章节 | 验证片 | 正片起点 | 观察内容 |',
        '|---|---|---|---|']
    for i,((a,b,name,note),r) in enumerate(zip(localize(segments,lang),marks),1):
        lines.append(f"| [{i:02d}  {name}](../output/Review.html#{prefix}proof-{i:02d}) | {timecode(r['offset']/60)} | {mark(a)} | {note} |")
    lines+=['','## '+('Contact sheets' if en else '双机位预览'),'']
    for j in range(4):
        lines.append(f'- [{j*8+1:02d} – {j*8+8:02d}](../review/Studio_{j+1:02d}.jpg)')
    Path('notes/verification_EN.md' if en else 'notes/verification.md').write_text('\n'.join(lines)+'\n')

def make():
    marks=list(timeline())
    assert len(PICKS)==len(marks)==32
    Path('review').mkdir(exist_ok=True)
    for lang in LANGUAGES:notes(lang,marks)
    for j,(r,q) in enumerate(zip(marks,PICKS)):
        name=r['actor'];n=j+1
        assert r['first']<=q<=r['last']
        if not j%8:
            page=Image.new('RGB',(1504,1350),bg);dr=ImageDraw.Draw(page)
            add(dr,24,36,'Bad Apple!!',25);add(dr,222,37,'V8',20,teal,True)
            add(dr,752,36,'成片　/　分色空间视角',24,pale,False,'mm')
            add(dr,1473,38,'%02d — %02d   /   32'%(n,n+7),18,sub,True,'rm')
        x=24+736*(j%2);y=77+315*((j%8)//2)
        add(dr,x,y+18,'%02d'%n,20,gold,True)
        add(dr,x+52,y+16,name,21)
        add(dr,x+710,y+18,timecode(r['offset']/60),18,sub,True,'rm')
        for dx,view in zip((0,356),panels(q)):
            page.paste(view.resize((356,267),Image.Resampling.LANCZOS),(x+dx,y+38))
        if j%8==7:page.save('review/Studio_%02d.jpg'%(j//8+1),quality=95,subsampling=0)
if __name__=='__main__':make()
