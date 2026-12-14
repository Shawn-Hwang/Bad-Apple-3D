"""Contact sheet for visual review. Never imported by the 3D project."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
def font(px,bold=False):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if bold else 'Regular')+'.ttc',px,index=2)
page=Image.new('RGB',(1856,1472),'#111722')
d=ImageDraw.Draw(page)
def label(x,y,text,size,color='#f8f7f1',bold=False,anchor='lm'):
    d.text((x,y),text,font=font(size,bold),anchor=anchor,fill=color)
light='#bdcddc'
gold='#ffcc72'
label(35,50,'帕秋莉　·　转身时的书角',40,bold=True)
label(1820,52,'最右一列为同帧的侧面或斜侧面机位',25,light,anchor='rm')
for j,col in enumerate(('原片','v5','v5.3','v5.3　夹书近景')):
    label(128+j*425+208,125,col,27,gold if j>=2 else light,j>=2,'mm')
for i,f in enumerate((881,886,934,962)):
    t=2*f-1
    y=155+i*324
    label(19,y+143,f'F{f:04}',24)
    label(19,y+182,f'{(f-1)/30:.2f} s',20,light)
    for j,path in enumerate([f'../.cache/ref/{f:04}.png',f'../../v5/.cache/hd/{t:05}.png',f'.cache/hd/{t:05}.png',f'.cache/lab/{t:05}.png']):
        img=Image.open(path)
        if j==3:img=img.crop((720,0,1440,540))
        page.paste(img.resize((416,312),Image.Resampling.LANCZOS),(128+j*425,y))
page.save('review/Corner.jpg',quality=96,subsampling=0)
