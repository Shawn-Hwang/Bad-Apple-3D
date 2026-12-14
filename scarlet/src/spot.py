"""Read-only visual dailies, independent of the render process. Run from scarlet/."""
from pathlib import Path
import os,sys,subprocess
from PIL import Image,ImageDraw,ImageFont
import argparse
p=argparse.ArgumentParser()
p.add_argument('tag')
p.add_argument('frames',type=int,nargs='+')
p.add_argument('-c',type=int,default=2)
p.add_argument('-w',type=int,default=268)
p.add_argument('-d',default='ref,old')
p.add_argument('-a',type=int,default=2)
p.add_argument('-s',type=int,default=0)
p.add_argument('--crop',nargs=4,type=float,default=(0,0,1,1))
p.add_argument('--motion',action='store_true')
q=p.parse_args()
nums=q.frames if not q.s else list(range(*q.frames,q.s))
if 'new' in q.d:
    subprocess.run(['./render.sh','scarlet','--times',*[str((f-1)/30) for f in nums],
        '--half','--width',str(max(480,4*int(q.w/(q.crop[2]-q.crop[0])/4))),'--aa',str(q.a),
        '--out','.cache/'+q.tag]+(['--motion'] if q.motion else []),check=True)
paths={'ref':'../.cache/ref/{f:04}.png','old':'../../v5.3/.cache/hd/{d:05}.png','new':'.cache/'+q.tag+'/{d:05}.png','hd':'.cache/hd/{d:05}.png'}
keys=q.d.split(',')
w=q.w;h=w*3//4
g=max(1,len(keys))*(w+4)+49
page=Image.new('RGB',(q.c*g,((len(nums)-1)//q.c+1)*(h+5)),'#132034')
d=ImageDraw.Draw(page)
for j,f in enumerate(nums):
 x=j%q.c*g;y=j//q.c*(h+5)
 d.text((x+2,y+h//2-8),str(f),font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',16),fill='#f1e2d0')
 for i,k in enumerate(keys):
    src=Image.open(paths.get(k,'.cache/'+k+'/{d:05}.png').format(f=f,d=2*f-1))
    if q.crop!=(0,0,1,1):
        src=src.crop(tuple(int(t*s) for t,s in zip(q.crop,src.size+src.size)))
    page.paste(src.resize((w,h),Image.Resampling.LANCZOS),(x+46+i*(w+4),y+2))
page.save('review/'+q.tag+'.jpg',quality=97)
