"""Render QA only. Display corresponding source and reconstruction pictures."""
from pathlib import Path
import subprocess
import sys
if sys.version_info[:2]==(3,11):sys.path.insert(0,'.tools/lib')
from PIL import Image,ImageDraw,ImageFont

def select_expr(frames):
 # Keep the expression tree shallow even for large QA batches.
 if len(frames)<28:return "+".join("eq(n,%d)"%(f-1) for f in frames)
 n=len(frames)//2
 return "("+select_expr(frames[:n])+")+("+select_expr(frames[n:])+")"

def decode(file,frames,width):
 h=width*3//4
 vf="select='"+select_expr(frames)+f"',scale={width}:{h}:flags=area"
 p=subprocess.Popen(['.tools/ffmpeg','-v','error','-threads','2','-filter_threads','2','-i',file,'-vf',vf,'-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'],stdout=subprocess.PIPE)
 imgs=[Image.frombytes("L",(width,h),p.stdout.read(width*h)) for f in frames]
 assert p.wait()==0
 return imgs
def paired(nums,name='review/paired.jpg',width=320,cols=2,other='output/Bad_Apple_3D.mp4'):
 frames=sorted(set(nums))
 ref=decode('bad_apple_original.mp4',frames,width)
 if Path(other).is_dir():new=[Image.open(Path(other)/f'{f:04d}.png').convert('L').resize(im.size,Image.Resampling.BOX) for f,im in zip(frames,ref)]
 else:new=decode(other,[2*f-1 for f in frames] if other.endswith('Bad_Apple_3D.mp4') and '..' not in other else frames,width)
 large=width>220
 bord=28 if large else 5
 gap=6 if large else 2
 th=44 if large else 18
 h=width*3//4
 w=2*width+gap
 row=h+th
 ow=cols*(w+bord)+bord
 head=74 if large else 0
 out=Image.new('RGB',(ow,head+row*((len(nums)+cols-1)//cols)+bord),'#111722')
 d=ImageDraw.Draw(out)
 mono=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',16 if large else 11)
 def font(px):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',px,index=2)
 if large:
    d.text((bord,38),'BAD APPLE!!    同帧对照',font=font(28),anchor='lm',fill='#f5f3f0')
    d.text((ow-bord,41),'512 × 384    /    30 fps    /    6573 frames',font=mono,anchor='rm',fill='#abbccf')
    d.line((bord,head-3,ow-bord,head-3),fill='#465367',width=1)
 for j,(f,a,b) in enumerate(zip(frames,ref,new)):
    x=bord+(j%cols)*(bord+w)
    y=head+row*(j//cols)
    if large:
        d.text((x,y+th*.51),'原片',font=font(17),fill='#bbcadb',anchor='lm')
        d.text((x+width+gap,y+th*.51),'三维复刻',font=font(17),fill='#ffcc72',anchor='lm')
    d.text((x+w-2,y+th*.51),f'F {f:04d}   {(f-1)/30:06.2f} s',font=mono,fill='#b3bfd4',anchor='rm')
    out.paste(a,(x,y+th));out.paste(b,(x+width+gap,y+th))
 out.save(name,quality=96,subsampling=0)
if __name__=='__main__':
 if len(sys.argv)>1:paired(list(range(*map(int,sys.argv[1:4]))),'review/testpair.jpg',144,4,sys.argv[4])
 else:paired([289,601,1141,1625,1987,2697,3076,3434,4372,4712,5545,6310])
