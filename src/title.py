from PIL import Image,ImageFont,ImageDraw
from functools import lru_cache
bg='#101b28';pale='#f2f5fa';teal='#79e1ce';gold='#ffc481';sub='#a5b6c9'
def timecode(t):
    ms=round(t*1000)
    minute,ms=divmod(ms,60000)
    return f'{minute:02d}:{ms//1000:02d}.{ms%1000:03d}'

@lru_cache(None)
def font(size,mono):
    if mono:return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',size)
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',size,index=2)
def add(dr,x,y,txt,sz=24,c=pale,mono=False,anchor='lm'):
    dr.text((x,y),txt,font=font(sz,mono),anchor=anchor,fill=c)
def header(dr,x,w,i,txt,tag,c):
    dr.rounded_rectangle((x,14,x+4,45),radius=2,fill=c)
    add(dr,x+21,30,'%02d'%i,19,c,True)
    add(dr,x+64,28,txt,24,c)
    add(dr,x+w-6,31,tag,17,sub,True,'rm')
