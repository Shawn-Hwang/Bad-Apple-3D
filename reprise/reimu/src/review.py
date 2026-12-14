"""Make review-only media. The film path never imports this module."""
import sys, os, math,subprocess
from pathlib import Path
sys.path.insert(0,'.tools/lib')
from PIL import Image, ImageDraw,ImageFont
from functools import lru_cache
def font(n,bold=False,mono=False):
    if mono:return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',n)
    path='/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if bold else 'Regular')+'.ttc'
    return ImageFont.truetype(path,n,index=2)
base='#101923'; line='#314050';ink='#F0F4F8';dim='#a9b8c7';aqua='#5CE6CB';amber='#FFC58B'
def img(f):return Image.open(f).convert('RGB')
def hero(d,width):
    return img(f'.cache/hd/{d:05d}.png').resize((width,width*3//4),Image.Resampling.LANCZOS)
@lru_cache(2)
def ref(f):return img(f'.cache/ref/{f:04d}.png').resize((640,480),Image.Resampling.LANCZOS)
def old(d):
    path=os.environ.get('V5_FRAMES','../v5/.cache/hd')
    return img(Path(path)/f'{d:05d}.png').resize((640,480),Image.Resampling.LANCZOS)
def draw_text(dr,x,y,string,face,tone,align='lm'):
    dr.text((x,y),string,font=face,fill=tone,anchor=align)
def template(proof):
    W,H=(1600,744) if proof else (1920,624)
    im=Image.new('RGB',(W,H),base);dr=ImageDraw.Draw(im)
    items=[(0,'v5.1','灵梦  ·  换重心',aqua),(800,'01','正面全身',ink),(1200,'02','斜侧全身',ink)] if proof else [(0,'01','原片',ink),(640,'02','v5',amber),(1280,'03','v5.1',aqua)]
    for x,num,label,tone in items:
        draw_text(dr,x+24,32,num,font(18,mono=True),tone)
        draw_text(dr,x+(90 if proof and not x else 67),31,label,font(24,True),tone)
    draw_text(dr,W-24,32,'3D   /   60 FPS' if proof else '60 FPS',font(16,mono=True),dim,'rm')
    return im
def clock(dr,w,h,d):
    f=(d+1)/2
    p=30*60/138
    current=math.floor((f-144.92)/p+.36)
    color=amber if (current//2)%2 else aqua
    side='右' if (current//2)%2 else '左'
    y=h-40
    if f>=203:
        side='收势';color=ink
    draw_text(dr,24,y,'%.3f s'%((d-1)/60),mono,color)
    x0,x1=168,w-222
    dr.line((x0,y,x1,y),line,2)
    xx=x0+(x1-x0)*(d-1)/419
    dr.line((x0,y,xx,y),'#8093a5',3)
    for j in range(-11,5):
        fx=144.92+p*j
        x=x0+(x1-x0)*(fx-1)/209.5
        if x<x0 or x>x1:continue
        col=amber if (j//2)%2 else aqua
        if not j%2:dr.line((x,y+14,min(x1,x+(x1-x0)*p/209.5),y+14),col,2)
        r=6+int(5*math.exp(-((f-fx)/1.6)**2))
        dr.ellipse((x-r,y-r,x+r,y+r),fill=col if fx<=f+.3 else base,outline=col,width=2)
    dr.line((xx,y-18,xx,y+20),ink,3)
    stat=side+'侧   '+str(1+current%2)+' / 2' if f<203 else side
    draw_text(dr,w-26,y,stat,cap,color,'rm')
def frame(d,master,proof):
    page=master.copy();w,h=page.size
    if proof:
        page.paste(hero(d,800),(0,64));page.paste(img(f'.cache/angle/{d:05d}.png'),(800,64));joints=[800,1200]
    else:
        page.paste(ref((d+1)//2),(0,64));page.paste(old(d),(640,64));page.paste(hero(d,640),(1280,64));joints=[640,1280]
    dr=ImageDraw.Draw(page)
    for x in joints:dr.line((x-1,64,x-1,h-81),line,2)
    clock(dr,w,h,d)
    return page
if __name__=='__main__':
    mono=font(20,mono=True);cap=font(23,True)
    proof='angles' in sys.argv
    layout=template(proof)
    title='Reimu_3D' if proof else 'Reimu_Compare'
    if 'test' in sys.argv:
        frame(289,layout,proof).resize((layout.width//2,layout.height//2)).save('.cache/'+title+'.jpg',quality=95)
    else:
        out=Path('output')/(title+'.mp4')
        cmd=['.tools/ffmpeg','-nostdin','-hide_banner','-v','error','-y','-filter_threads','1','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%layout.size,'-r','60','-i','-','-i','media/Seven.wav','-t','7','-map_metadata','-1','-c:v','libx264','-preset','fast','-tune','animation','-crf','12','-g','60','-threads','3','-pix_fmt','yuv420p','-c:a','aac','-b:a','288k','-movflags','+faststart',str(out.with_suffix('.tmp.mp4'))]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
            for d in range(1,421):
                page=frame(d,layout,proof)
                proc.stdin.write(page.tobytes())
                if d==289:page.save('review/'+title+'.jpg',quality=96)
            proc.stdin.close()
            if proc.wait():raise RuntimeError('Review encode failed')
        out.with_suffix('.tmp.mp4').replace(out)
