"""Read only the multi-view proof renders from check.sh."""
from pathlib import Path
import sys
if sys.version_info[:2]==(3,11):sys.path.insert(0,'.tools/lib')
from PIL import Image, ImageDraw, ImageFont
def font(px,bold=False):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if bold else 'Regular')+'.ttc',px,index=2)
canvas=Image.new('RGB',(1482,980),'#111722')
d=ImageDraw.Draw(canvas)
def label(x,y,text,size,color='#f8f7f1',bold=False,anchor='lm'):
    d.text((x,y),text,font=font(size,bold),anchor=anchor,fill=color)
light='#bdcddc'
gold='#ffcc72'
label(39,53,'帕秋莉　·　左臂夹书',41,bold=True)
label(1441,55,'每列两格取自同一时刻、同一机位',23,light,anchor='rm')
for c,(f,label0) in enumerate([(875,'斜前方'),(900,'正侧面'),(896,'斜后方近景')]):
    label(39+468*c,113,label0,24,light)
    label(226+468*c,113,f'F{f:04d}    {(f-1)/30:.2f} s',21,light,anchor='lm')
for r,(name,title,desc) in enumerate([('base','v5','肘部朝前，前臂折向背后。'),('approved','v5.3','肘部向后贴近身体，前臂向前夹住书。拇指压在封面上，四指扣住书脊。')]):
    sheet=Image.open('review/'+name+'angle0.jpg')
    y=141+r*409
    for c,panel in enumerate([0,1,4]):
        x0=panel%3*462;y0=panel//3*352
        canvas.paste(sheet.crop((x0,y0,x0+456,y0+342)),(39+468*c,y))
    label(39,y+371,title,27,gold if r else light,True)
    label(139,y+371,desc,23)
canvas.save('review/Book.jpg',quality=96,subsampling=0)
