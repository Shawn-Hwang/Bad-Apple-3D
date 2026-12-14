"""Editorial panels. The reference has no path into build, film or angles."""
import os,sys,subprocess as sp,math
from pathlib import Path
sys.path.insert(0,'.tools/lib')
from PIL import Image, ImageFont, ImageDraw
from functools import lru_cache
root=Path('.cache'); out=Path('output')
old=Path(os.environ.get('V5_FRAMES','../v5/.cache/hd'))
teal='#79e1ce'; gold='#ffc481'; pale='#f2f5fa'; sub='#a5b6c9'; bg='#101b28'
@lru_cache(None)
def font(size,mono=False):
    if mono:return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',size)
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',size,index=2)
def add(dr,x,y,text,sz=24,color=pale,mono=False,anchor='lm'):
    dr.text((x,y),text,font=font(sz,mono),anchor=anchor,fill=color)
def template(lab):
    w,h=(1440,672) if lab else (1920,612)
    image=Image.new('RGB',(w,h),bg);dr=ImageDraw.Draw(image)
    heads=[('01','三维运镜',pale),('02','掌心与唇部',teal)] if lab else [('01','原片',pale),('02','v5',gold),('03','v5.3',teal)]
    for i,(n,txt,col) in enumerate(heads):
        x=i*(720 if lab else 640)+23
        add(dr,x,32,n,18,col,True);add(dr,x+44,31,txt,25,col)
    add(dr,w-24,33,'v5.3   /   3D' if lab else '60 FPS',18,sub,True,'rm')
    return image
def shot(d):
    return next(title for end,title in [(438,'转身'),(489,'托起苹果'),(565,'慢慢靠近'),(610,'张口 · 停顿'),(655,'合唇 · 收手'),(709,'蓄力'),(714,'抛出'),(733,'袖摆上扬'),(889,'沿用 v5 空中段'),(917,'接住苹果'),(951,'掠过扫帚'),(990,'送向唇边'),(1009,'张口'),(1022,'咬下果肉'),(1046,'合拢'),(1063,'移开苹果')] if d<end)
def panel(image,d,index,count,lab):
    w,h=image.size;dr=ImageDraw.Draw(image)
    for x in ([720] if lab else [640,1280]):dr.line((x,64,x,h-69),fill='#55606b',width=1)
    y=h-34
    add(dr,22,y,'%.3f s'%((d-1)/60+1/30),20,pale,True)
    add(dr,175,y,'F %04d'%d,17,sub,True)
    x0,x1=310,w-338
    dr.line((x0,y,x1,y),fill='#3c4f60',width=3)
    cur=x0+round((x1-x0)*index/(count-1))
    dr.line((x0,y,cur,y),fill=teal,width=3)
    for mark in (441,587,713,889,1009,1046):
        x=x0+round((x1-x0)*(mark-421-(156 if lab and mark>=889 else 0))/(count-1))
        dr.line((x,y-6,x,y+6),fill=pale if x<=cur else sub,width=2)
    dr.ellipse((cur-5,y-5,cur+5,y+5),fill=teal)
    actor='灵梦' if d<733 else ('魔理沙' if d>=889 else '苹果')
    add(dr,w-24,y,actor+'    /    '+shot(d),22,teal if d<733 or d>=889 else gold,False,'rm')
def encode(lab):
    temp=template(lab);w,h=temp.size
    dest='Apple_3D' if lab else 'Apple_Compare'
    frames=([*range(421,733),*range(889,1063)] if lab else list(range(421,1063)))
    if lab:
        sp.run(['.tools/ffmpeg','-nostdin','-v','error','-y','-i','media/Offer.wav','-i','media/Bite.wav','-filter_complex','[0:a]afade=t=out:st=5.196:d=0.004[a];[1:a]afade=t=in:st=0:d=0.004[b];[a][b]concat=n=2:v=0:a=1','.cache/demo.wav'],check=True)
    audio='.cache/demo.wav' if lab else 'media/Both.wav'
    file=out/(dest+'.tmp.mp4')
    cmd=['.tools/ffmpeg','-v','error','-nostdin','-y','-filter_threads','2','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-framerate','60','-i','-','-i',audio,'-c:v','libx264','-crf','13' if lab else '12','-preset','medium','-threads','3','-g','60','-pix_fmt','yuv420p','-c:a','aac','-b:a','288k','-movflags','+faststart',str(file)]
    p=sp.Popen(cmd,stdin=sp.PIPE)
    for j,d in enumerate(frames):
        image=temp.copy();name=f'{d:05d}.png'
        if lab:image.paste(Image.open(root/'lab'/name),(0,64))
        else:
            b=old/name
            for i,path in enumerate([root/'ref'/('%04d.png'%((d+1)//2)),b,b if 733<=d<889 else root/'hd'/name]):
                image.paste(Image.open(path).resize((640,480),Image.Resampling.LANCZOS),(640*i,64))
        panel(image,d,j,len(frames),lab)
        if d in (587,714,1009,1025,1053):image.save('review/%s_F%04d.jpg'%(dest,d),quality=96)
        p.stdin.write(image.tobytes())
    p.stdin.close()
    if p.wait():raise RuntimeError(dest)
    file.replace(out/(dest+'.mp4'))
    print(dest,len(frames),flush=True)
if __name__=='__main__':encode('proof' in sys.argv)
