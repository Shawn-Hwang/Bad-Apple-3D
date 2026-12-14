"""Offline review only. No output of this module is read by the animation system."""
import sys
if sys.version_info[:2]==(3,11):sys.path.insert(0,'.tools/lib')
from PIL import Image,ImageDraw
import subprocess
def sheet(file='bad_apple_original.mp4',start=0,end=220,step=1,w=200,col=6,row=6,name='ref'):
 h=w*3//4
 p=subprocess.Popen(['.tools/ffmpeg','-loglevel','error','-threads','3','-ss',str(start),'-i',file,'-t',str(end-start),'-vf',f"select='not(mod(n,{round(step*30)}))',scale={w}:{h}:flags=area",'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
 for i in range(10000):
  b=p.stdout.read(w*h*3)
  n=i%(col*row)
  if n==0:
   if not b:break
   out=Image.new('RGB',((w+2)*col,(h+18)*row),'#20232a')
   d=ImageDraw.Draw(out);fileout=f'review/{name}_{start+i*step:06.2f}.jpg'
  if b:
   x,y=n%col*(w+2),n//col*(h+18)
   out.paste(Image.frombytes('RGB',(w,h),b),(x,y));d.text((x+4,y+h+1),f'{start+i*step:.2f}    f{round((start+i*step)*30)+1}',fill='#8cdddd')
  if not b or n==col*row-1:out.save(fileout,quality=93)
  if not b:break
 p.wait()
if __name__=='__main__':sheet(*[fn(v) for fn,v in zip([str,float,float,float,int,int,int,str],sys.argv[1:])])
